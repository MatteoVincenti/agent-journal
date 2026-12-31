// Run with Node 22.17 or newer. An invented Python module records the boundary
// in a disposable vault. The CLI test uses the real module and client instead.
import assert from "node:assert/strict"
import { mkdtemp, mkdir, writeFile, readFile, rm } from "node:fs/promises"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { test } from "node:test"
import plugin from "../skills/journal/opencode.js"

async function fixture(t) {
  const vault = await mkdtemp(join(tmpdir(), "journal test "))
  const env = process.env
  process.env = { PATH: env.PATH, JOURNAL_VAULT: vault, HOME: vault }
  t.after(async () => {
    process.env = env
    await rm(vault, { recursive: true, force: true })
  })
  await mkdir(join(vault, "tools"))
  await writeFile(join(vault, "tools", "journal.py"), `
import json, sys, time
from pathlib import Path
def main():
    kind = sys.argv[2]
    fields = json.load(sys.stdin)
    Path(kind).write_text(json.dumps(fields))
    if Path("stall").exists():
        time.sleep(12)
    if fields.get("prompt") == "invalid":
        print("not JSON")
    else:
        print(json.dumps({"hookSpecificOutput": {"additionalContext": "sample"}}))
`)
  const hooks = await plugin.server({ directory: vault })
  async function send(messages) {
    await hooks["experimental.chat.messages.transform"]({}, { messages })
    return messages[0].parts
  }
  async function add(sessionID, exit = 0) {
    await hooks["tool.execute.after"]({ sessionID, tool: "bash", args: { command: "journal.py add --author Owner" } },
      { metadata: { exit }, output: "Brief ID: sample" })
    return JSON.parse(await readFile(join(vault, "post-tool"), "utf8"))
  }
  return { vault, hooks, send, add }
}

function user(sessionID, text) {
  return { info: { sessionID, role: "user" }, parts: [{ type: "text", text }] }
}

function result(output, exit = 0) {
  return { type: "tool", tool: "bash", state: { output, status: "completed", metadata: { exit } } }
}

test("both slow hooks share one timeout and leave the question intact", async t => {
  const { vault, send } = await fixture(t)
  process.env.JOURNAL_RETRO_LINES = "1"
  await writeFile(join(vault, "stall"), "")
  const original = user("a", "ordinary question")
  const start = performance.now()
  assert.deepEqual(await send([original]), original.parts)
  const elapsed = performance.now() - start
  assert.ok(elapsed >= 2800 && elapsed < 4800, String(elapsed))
  for (const kind of ["prompt", "stop"]) await readFile(join(vault, kind))
})

test("only a real question reaches Python and the stored message stays intact", async t => {
  const { vault, send } = await fixture(t)
  const original = user("a", "hello")
  original.parts.push({ type: "text", text: "hidden", ignored: true }, { type: "text", text: "other", synthetic: true })
  const parts = await send([original])
  assert.equal(parts.at(-1).text, "sample")
  assert.equal(original.parts.length, 3)
  assert.equal(JSON.parse(await readFile(join(vault, "prompt"), "utf8")).prompt, "hello")
  assert.equal((await send([user("b", "invalid")])).length, 1)
  process.env.JOURNAL_VAULT = "relative"
  assert.deepEqual(await plugin.server({ directory: vault }), {})
})

test("only prior successful outputs from the same active session can support a quote", async t => {
  const { send, hooks, add } = await fixture(t)
  function step(id, ...parts) {
    return send([user(id, "prompt"), { info: { role: "assistant", sessionID: id }, parts }])
  }
  await step("a", result("first"), result("failed", 1), { type: "text", text: "assistant" })
  await step("b", result("second"))
  assert.deepEqual((await add("a")).prior_outputs, ["first"])
  assert.deepEqual((await add("b")).prior_outputs, ["second"])
  assert.equal((await add("a", 1)).session_id, "b")
  await hooks.event({ event: { type: "session.status", properties: { sessionID: "a", status: { type: "idle" } } } })
  assert.equal((await add("a")).prior_outputs, undefined)
  await step("b", result("partial"), result("é".repeat(1024 * 1024)))
  assert.equal((await add("b")).prior_outputs, undefined)
  await step("b", ...Array(1025).fill(result("text")))
  assert.equal((await add("b")).prior_outputs, undefined)
})

async function fixtureV2(t, delay = 0) {
  const { vault } = await fixture(t)
  const hooks = {}
  const hook = async (name, callback) => { hooks[name] = callback }
  const cleanup = await plugin.setup({
    location: { directory: vault },
    session: {
      hook,
      get: async ({ sessionID }) => {
        if (delay) await new Promise(resolve => setTimeout(resolve, delay))
        return { location: { directory: sessionID === "other" ? tmpdir() : vault } }
      },
    },
    tool: { hook },
    event: { async *subscribe() {} },
  })
  t.after(() => cleanup?.())
  const question = { id: "m1", role: "user", content: [{ type: "text", text: "question" }] }
  async function context(sessionID, ...steps) {
    const event = { sessionID, system: [], messages: [structuredClone(question), ...steps] }
    await hooks.context(event)
    assert.deepEqual(event.messages[0], question)
    return event.system
  }
  async function shell(sessionID, id, output, exit = 0, command = "echo") {
    const messageID = "message-" + id
    const input = { command }
    const result = {
      output: { output, exitCode: exit }, content: [{ type: "text", text: output }],
      metadata: { exit, status: "completed" },
    }
    await hooks["execute.after"]({ sessionID, messageID, id, tool: "shell", input, status: "completed", result })
    return [
      { id: messageID, role: "assistant", content: [
        { type: "text", text: "assistant" }, { type: "tool-call", id, name: "shell", input },
      ] },
      { role: "tool", content: [{ type: "tool-result", id, name: "shell", result: { type: "text", value: output } }] },
    ]
  }
  return { vault, context, shell }
}

test("V2 adds advice only to the outgoing system context for a new question in this project", async t => {
  const { vault, context, shell } = await fixtureV2(t)
  assert.deepEqual(await context("other"), [])
  await assert.rejects(readFile(join(vault, "prompt")), { code: "ENOENT" })
  assert.deepEqual(await context("a"), [{ type: "text", text: "sample" }])
  assert.deepEqual(await context("a", ...await shell("a", "call", "one")), [])
})

test("V2 includes session lookup in the three-second deadline", async t => {
  const { vault, context } = await fixtureV2(t, 900)
  await writeFile(join(vault, "stall"), "")
  const start = performance.now()
  assert.deepEqual(await context("a"), [])
  const elapsed = performance.now() - start
  assert.ok(elapsed >= 2800 && elapsed < 3650, String(elapsed))
  await readFile(join(vault, "prompt"))
})

test("V2 requires a successful shell call in this session to check a quote", async t => {
  const { vault, context, shell } = await fixtureV2(t)
  await context("a")
  await context("b")
  const success = await shell("a", "first", "one")
  const failed = await shell("a", "second", "failed", 1)
  const foreign = await shell("b", "third", "other session")
  await context("a", ...success, ...failed, ...foreign)
  await shell("a", "save", "Brief ID: sample", 0, "journal.py add --author Owner")
  const event = JSON.parse(await readFile(join(vault, "post-tool"), "utf8"))
  assert.deepEqual(event.prior_outputs, ["one"])
})

test("V2 skips comparison instead of forwarding a partial list of results", async t => {
  const { vault, context, shell } = await fixtureV2(t)
  for (const count of [1024, 1025]) {
    const session = String(count)
    await context(session)
    const steps = []
    for (let i = 0; i < count; i++) steps.push(...await shell(session, String(i), "ok"))
    await context(session, ...steps)
    await shell(session, "save", "Brief ID: sample", 0, "journal.py add --author Owner")
    const event = JSON.parse(await readFile(join(vault, "post-tool"), "utf8"))
    assert.equal(event.prior_outputs?.length, count === 1024 ? count : undefined)
  }
})
