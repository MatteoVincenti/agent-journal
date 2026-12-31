// Optional OpenCode server plugin. See SETUP.md before enabling it.
import { execFile } from "node:child_process"
import { readFile } from "node:fs/promises"
import { homedir } from "node:os"
import { dirname, isAbsolute, join } from "node:path"

// Never take the executable path from a project's skill, prompt or tool arguments.
async function journalVault() {
  const override = process.env.JOURNAL_VAULT
  if (override !== undefined) return isAbsolute(override) ? override : undefined
  const path = join(homedir(), ".agents", "skills", "journal", "SKILL.md")
  const skill = await readFile(path, "utf8")
  const script = /^J="(\/[^"\r\n]*\/tools\/journal\.py)"$/m.exec(skill)?.[1]
  if (script) return dirname(dirname(script))
}

// Use the same isolated Python import as the other clients. Private input travels
// over stdin. Missing tools, timeouts and malformed replies leave the request alone.
const load = "import sys; sys.path.append(sys.argv.pop(1)); import journal; journal.main()"

function hook(vault, cwd, kind, event, timeout) {
  const args = ["-I", "-S", "-c", load, join(vault, "tools"), "hook", kind, "--client", "opencode"]
  const options = {
    cwd, env: { ...process.env, JOURNAL_VAULT: vault },
    timeout, killSignal: "SIGKILL", maxBuffer: 16384,
  }
  return new Promise((resolve) => {
    const child = execFile("python3", args, options, (error, stdout) => {
      if (error || !stdout) return resolve()
      try {
        resolve(JSON.parse(stdout))
      } catch {
        resolve()
      }
    })
    child.stdin.on("error", () => resolve())
    child.stdin.end(JSON.stringify({ cwd, ...event }))
  }).catch(() => undefined)
}

function question(parts) {
  return parts.filter(p => p.type === "text" && !p.synthetic && !p.ignored && typeof p.text === "string")
    .map(p => p.text).join("\n")
}

function receipt(command, output) {
  return /\badd\s+--/.test(command) &&
    /^Added\. \d+ briefs waiting, oldest -?\d+ h\.(?: Import due: journal\.py claim)?$/m.test(output) &&
    /^Brief ID: [0-9a-f]{32}$/m.test(output)
}

// Keep only verified results still visible to this model request. Never request a transcript.
function evidence(results) {
  let outputs = [], bytes = 0, saved = false
  for (const { command, output, verified } of results) {
    if (receipt(command, output)) saved = true
    if (!verified || !outputs) continue
    bytes += Buffer.byteLength(output)
    if (bytes > 2 * 1024 * 1024 || outputs.length >= 1024) outputs = undefined
    else outputs.push(output)
  }
  return { outputs, saved }
}

async function journal(directory) {
  if (typeof directory !== "string" || !isAbsolute(directory) ||
      /^(off|0|no|false)$/i.test(process.env.JOURNAL_HOOK?.trim())) return
  const vault = await journalVault().catch(() => undefined)
  if (!vault) return
  const active = new Map()
  async function context(session_id, prompt, count, results, start = performance.now()) {
    const state = active.get(session_id) ?? { successful: new Set() }
    const { outputs, saved } = evidence(results)
    state.outputs = state.successful ? outputs : undefined
    active.delete(session_id)
    active.set(session_id, state)
    if (active.size > 8) active.delete(active.keys().next().value)

    // OpenCode has no blocking stop hook. Run both checks together before
    // the next model request so the reminder adds no second timeout.
    const due = !saved && !state.reminded && count >= (Number(process.env.JOURNAL_RETRO_LINES) || 40)
    const remaining = Math.floor(3000 - (performance.now() - start))
    if (remaining <= 0) return
    const [advice, reminder] = await Promise.all([
      prompt ? hook(vault, directory, "prompt", { session_id, prompt }, remaining) : undefined,
      due ? hook(vault, directory, "stop", { session_id, message_count: count, has_added: false }, remaining) : undefined,
    ])
    const lines = [advice?.hookSpecificOutput?.additionalContext]
    if (reminder?.decision === "block") {
      state.reminded = true
      lines.push(reminder.reason)
    }
    return lines.filter(s => typeof s === "string" && s).join("\n")
  }

  async function after(session_id, command, output) {
    if (typeof command !== "string" || typeof output !== "string" || !/Brief ID:|WRK-/.test(output)) return
    const event = { session_id, tool_input: { command }, tool_response: { output, exit_code: 0 } }
    if (/\badd\s+--/.test(command) && output.includes("Brief ID:")) {
      event.prior_outputs = active.get(session_id)?.outputs
    }
    const reply = await hook(vault, directory, "post-tool", event, 8000)
    const warning = reply?.hookSpecificOutput?.additionalContext
    if (typeof warning === "string") return warning
  }
  return { active, context, after }
}

function* resultsV1(messages) {
  for (const { info, parts } of messages) {
    if (info.role !== "assistant") continue
    for (const { type, tool, state } of parts) {
      if (type !== "tool" || state?.status !== "completed" || typeof state.output !== "string") continue
      if (tool === "bash" && state.metadata?.exit !== 0) continue
      yield { command: tool === "bash" ? state.input?.command : undefined, output: state.output, verified: true }
    }
  }
}

async function server({ directory }) {
  const client = await journal(directory)
  if (!client) return {}
  return {
    event: async ({ event: { type, properties } }) => {
      if (type === "session.status" && properties.status?.type === "idle") client.active.delete(properties.sessionID)
      if (type === "session.deleted") client.active.delete(properties.info?.id)
    },
    "experimental.chat.messages.transform": async (_, { messages }) => {
      const index = messages.findLastIndex(m => m.info.role === "user")
      if (index < 0) return
      const user = messages[index]
      const id = user.info.sessionID
      if (!id || messages.some(m => m.info.sessionID !== id)) return
      const prompt = index === messages.length - 1 ? question(user.parts) : ""
      const text = await client.context(id, prompt, messages.length, resultsV1(messages))
      if (text) messages[index] = { ...user, parts: [...user.parts, { type: "text", synthetic: true, text }] }
    },
    "tool.execute.after": async ({ tool, sessionID, args }, result) => {
      if (tool !== "bash" || result?.metadata?.exit !== 0) return
      const warning = await client.after(sessionID, args?.command, result.output)
      if (warning) result.output += "\n" + warning
    },
  }
}

// V2 sends a tool call and its result in different messages, without an exit
// status. Pair them by call ID and check the execution we saw in this session.
// A receipt is still visible after restarting, when the exit status is gone.
function* resultsV2(messages, successful) {
  const calls = new Map()
  for (const { role, id, content } of messages) {
    if (!Array.isArray(content)) continue
    for (const part of content) {
      if (role === "assistant" && part.type === "tool-call") {
        calls.set(part.id, { id, name: part.name, command: part.input?.command })
      }
      if (role !== "tool" || part.type !== "tool-result") continue
      const call = calls.get(part.id)
      calls.delete(part.id)
      if (!call || call.name !== part.name) continue
      // Appending a warning turns a single text result into a list of parts.
      const { type, value } = part.result ?? {}
      const output = type === "text" ? value : type === "content" && Array.isArray(value)
        ? value.filter(p => p.type === "text").map(p => p.text).join("\n") : undefined
      if (typeof output !== "string") continue
      const verified = successful?.has(JSON.stringify([call.id, part.id, part.name]))
      yield { command: part.name === "shell" ? call.command : undefined, output, verified }
    }
  }
}

async function setup(ctx) {
  const directory = ctx.location.directory
  const client = await journal(directory)
  if (!client) return
  const { active } = client
  await ctx.session.hook("context", async ({ sessionID, messages, system }) => {
    if (!sessionID || !messages.length) return
    const start = performance.now()
    // A server can handle several projects. Read only the session's metadata.
    const session = await ctx.session.get({ sessionID }, { signal: AbortSignal.timeout(1000) }).catch(() => undefined)
    if (session?.location?.directory !== directory) {
      active.delete(sessionID)
      return
    }
    const last = messages.at(-1)
    const prompt = last.role === "user" && Array.isArray(last.content) ? question(last.content) : ""
    const results = resultsV2(messages, active.get(sessionID)?.successful)
    const text = await client.context(sessionID, prompt, messages.length, results, start)
    if (text) system.push({ type: "text", text })
  })
  await ctx.tool.hook("execute.after", async ({ sessionID, messageID, id, tool, input, status, result }) => {
    const state = active.get(sessionID)
    if (!state || status !== "completed") return
    if (tool === "shell" && result?.metadata?.exit !== 0) return
    if (messageID && id && state.successful) {
      state.successful.add(JSON.stringify([messageID, id, tool]))
      // Never compare quotes against a silently truncated set of results.
      if (state.successful.size > 1024) state.successful = undefined
    }
    if (tool !== "shell") return
    const warning = await client.after(sessionID, input?.command, result.output?.output)
    if (warning && Array.isArray(result.content)) result.content.push({ type: "text", text: warning })
  })

  const controller = new AbortController()
  async function forgetFinished() {
    const types = ["session.execution.succeeded", "session.execution.failed", "session.execution.interrupted"]
    for await (const event of ctx.event.subscribe({ types, signal: controller.signal })) {
      active.delete(event.data.sessionID)
    }
  }
  forgetFinished().catch(() => active.clear())
  return () => { controller.abort(); active.clear() }
}

export default { id: "agent-journal", server, setup }
