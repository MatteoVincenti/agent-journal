"""Run explicitly in a disposable Linux container with OPENCODE_BIN set to the CLI path.

The CLI loads the plugin and runs the shell. Only the model is scripted. Inspect each
request at the provider boundary before returning any assistant content or tool calls.
"""

import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from test_journal import SKILL, JournalTest, guide

QUESTION = "Why did the quokka linter report E42?"
TITLE = "Pin the quokka linter"
NUDGE = "Before you stop: if this session found something"


class Provider(BaseHTTPRequestHandler):
    """Return one predetermined shell call per model request, then finish the turn."""

    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != self.server.route + "/chat/completions":
            self.send_error(404)
            return
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        # Ignore auxiliary metadata requests. Never send a tool call on those.
        task = any(tool["function"]["name"] == self.server.shell for tool in data.get("tools", []))
        if task:
            self.server.requests.append(data["messages"])
        index = len(self.server.requests)
        delta = {"role": "assistant", "content": "Fixture complete"}
        reason = "stop"
        if task and index <= len(self.server.commands):
            command = self.server.commands[index - 1]
            tool = self.server.shell if command else "skill"
            args = dict(command=command, description="Run the invented journal example") if command else {
                "id" if self.server.shell == "shell" else "name": "journal"}
            call = dict(index=0, id=f"call_{index}", type="function",
                        function=dict(name=tool, arguments=json.dumps(args)))
            delta = {"role": "assistant", "tool_calls": [call]}
            reason = "tool_calls"

        base = dict(id=f"chatcmpl-demo{index}", created=int(time.time()), model="fixture")
        if data.get("stream"):
            chunks = []
            for content, finish in ((delta, None), ({}, reason)):
                choice = dict(index=0, delta=content, finish_reason=finish)
                chunk = dict(base, object="chat.completion.chunk", choices=[choice])
                chunks.append("data: " + json.dumps(chunk) + "\n\n")
            body = ("".join(chunks) + "data: [DONE]\n\n").encode()
            mime = "text/event-stream"
        else:
            choice = dict(index=0, message=delta, finish_reason=reason)
            body = json.dumps(dict(base, object="chat.completion", choices=[choice])).encode()
            mime = "application/json"
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def fixture(home, server):
    vault, config = home / "vault", home / ".config/opencode"
    project = home / "journal-demo"
    project.mkdir()
    (config / "plugins").mkdir(parents=True)
    env = dict(HOME=str(home), TMPDIR=str(home), XDG_CONFIG_HOME=str(home / ".config"),
               XDG_CACHE_HOME=str(home / ".cache"), XDG_DATA_HOME=str(home / ".local/share"),
               XDG_STATE_HOME=str(home / ".local/state"), PATH=f"{Path(sys.executable).parent}:/usr/bin:/bin",
               SHELL="/bin/sh", LANG="C.UTF-8", NO_COLOR="1", PYTHONDONTWRITEBYTECODE="1", npm_config_offline="true",
               OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1", OPENCODE_DISABLE_SHARE="1",
               OPENCODE_DISABLE_PROJECT_CONFIG="1", OPENCODE_DISABLE_LSP_DOWNLOAD="1",
               OPENCODE_EXPERIMENTAL_DISABLE_FILEWATCHER="1", OPENCODE_DISABLE_DEFAULT_PLUGINS="1")
    if server.shell == "bash" and (rg := shutil.which("rg")):
        env["PATH"] += os.pathsep + str(Path(rg).parent)
    for marker in ('mkdir -p "$VAULT/tools"', "<<'FILL'", "put() {", "put() {"):
        block = guide(marker)
        for client in ("CLAUDE", "CODEX", "COPILOT"):
            block = block.replace(client + "=yes", client + "=no")
        subprocess.run(["bash", "-c", block], check=True, stdout=subprocess.DEVNULL,
                       env=dict(env, SRC=str(SKILL), VAULT=str(vault)), cwd=home)
    shutil.copyfile(vault / "setup/instructions.md", config / "AGENTS.md")
    shutil.rmtree(vault / "setup")
    env["JOURNAL_VAULT"] = str(vault)
    script = vault / "tools/journal.py"
    entry = JournalTest.draft(title=TITLE, projects=[project.name], keywords="quokka, linter, E42")
    for args, content in ((["update", "--check", "off"], ""), (["new", "--create-hubs"], entry)):
        subprocess.run([sys.executable, script, *args], input=content, env=env, cwd=project, text=True, check=True)

    brief = ("What happened: The imaginary linter failed.\n"
             "What to do next time: Run the linter before the build.\n"
             "Evidence: The terminal showed `quokka output 712` and `invented output 743`.\n")
    marker = "echo 'quokka output 712'"
    send = "printf '%s' " + shlex.quote(brief)
    add = f'python3 "{script}" add --author OpenCode --project journal-demo --type Lesson'
    server.route = "/" + secrets.token_urlsafe(16) + "/v1"
    address = f"http://127.0.0.1:{server.server_port}{server.route}"
    provider = dict(npm="@ai-sdk/openai-compatible", name="Local fixture",
                    options=dict(baseURL=address, apiKey="invented"),
                    models={"fixture": dict(name="fixture", tool_call=True, limit=dict(context=64000, output=4000))})
    read = f'python3 "{script}" work read WRK-1'
    permissions = {server.shell: {"*": "deny", marker: "allow", send: "allow", add: "allow", read: "allow"},
                   "skill": {"journal": "allow"},
                   "external_directory": {f"{home}/*": "allow"}}
    settings = dict(enabled_providers=["probe"], model="probe/fixture", small_model="probe/fixture",
                    provider={"probe": provider}, permission=permissions, share="disabled", autoupdate=False,
                    snapshot=False, lsp=False, formatter=False)
    (config / "opencode.json").write_text(json.dumps(settings), encoding="utf-8")
    # OpenCode attempts an npm install in writable config roots before loading
    # plugins. This local plugin only uses built-ins. Leave plugins/ writable.
    config.chmod(0o555)
    return env, project, config / "plugins/agent-journal.js", marker, f"{send} | {add}", read


def exercise(home, server):
    binary = Path(os.environ["OPENCODE_BIN"])
    assert binary.is_absolute() and binary.is_file(), "Set OPENCODE_BIN to the absolute path of the CLI"
    version = subprocess.check_output([binary, "--version"], env={"HOME": str(home)}, cwd=home, text=True)
    print("OpenCode", version.strip(), flush=True)
    v2 = bool(re.search(r"\bv?2\.", version))
    server.shell = "shell" if v2 else "bash"
    env, project, plugin, marker, add, read = fixture(home, server)
    vault = home / "vault"
    usage = vault / "tools/usage.tsv"

    def run(label, prompt=QUESTION, *, commands=(), cwd=project, resume=False, expected=None, **extra):
        server.requests, server.commands = [], commands
        offset = usage.stat().st_size if usage.exists() else 0
        args = [binary, "run", "--format", "json", "-m", "probe/fixture"]
        if v2:
            args.append("--standalone")
        args += ["-c"] if resume else ["--title", label]
        start = time.monotonic()
        result = subprocess.run([*args, prompt], env=dict(env, **extra), cwd=cwd,
                                capture_output=True, text=True, timeout=45)
        assert result.returncode == 0, (label, result.stderr)
        events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
        errors = [event for event in events if event["type"] == "error"]
        assert not errors, (label, errors)
        tools = [event["part"] for event in events if event["type"] == "tool_use"]
        assert len(tools) == len(commands) and all(t["state"]["status"] == "completed" for t in tools), (label, tools)
        assert len(server.requests) == len(commands) + 1, (label, len(server.requests), result.stderr)
        requests = [json.dumps(msgs) for msgs in server.requests]
        assert prompt in requests[0], label
        assert requests[0].count(f"JRN-1 {TITLE}") == int(expected == 1), label
        if expected != 1:
            assert "Journal matches." not in requests[0], label
        rows = usage.read_text(encoding="utf-8")[offset:] if usage.exists() else ""
        assert "prompt_error" not in rows and "prompt_budget" not in rows, (label, rows)
        if expected is not None:
            assert f"\tprompt\t{expected}\t" in rows, (label, rows)
        elif not commands:
            assert "\tprompt\t" not in rows, (label, rows)
        print(f"{label}: requests={len(requests)}, elapsed={time.monotonic() - start:.2f}s", flush=True)
        return requests

    run("plugin absent")
    run("load skill", "Load the journal skill.", commands=[None])
    assert any("## Find and read" in str(m["content"]) for m in server.requests[-1] if m["role"] == "tool")
    shutil.copyfile(SKILL / "opencode.js", plugin)
    run("cold search", expected=1)
    run("same session", resume=True, expected=0)
    run("new session", expected=1)
    original = env.pop("JOURNAL_VAULT")
    run("installed skill path", expected=1)
    env["JOURNAL_VAULT"] = original
    run("greeting", "Hello!")
    run("different task", "Where can I download the quokka logo?", expected=0)
    other = home / "other-project"
    other.mkdir()
    run("different project", cwd=other, expected=0)
    run("disabled", JOURNAL_HOOK="off")
    run("quote check", "Record the approved example. I expected invented output 743.", commands=[marker, add])
    outputs = [m["content"] for m in server.requests[-1] if m["role"] == "tool"]
    assert len(outputs) == 2 and "quokka output 712" in str(outputs[0]) and "Brief ID:" in str(outputs[1])
    assert "Unmatched quotes in tool output (1)" in str(outputs[1]), "Missing review warning"
    inbox = (vault / "inbox/inbox.md").read_text(encoding="utf-8")
    assert inbox.count("## Brief ") == 1 and "OpenCode journal-demo" in inbox
    assert "Grounding: 1 of 2 quoted items found in the session" in inbox, inbox
    after_add = run("saved brief", "Is the sample complete?", resume=True, expected=0, JOURNAL_RETRO_LINES="2")
    assert NUDGE not in after_add[0], "A saved brief should suppress the reminder"
    requests = run("reminder", "Run the example twice.", commands=[marker, marker], JOURNAL_RETRO_LINES="2")
    assert [r.count(NUDGE) for r in requests] == [0, 1, 0], "Expected exactly one reminder after the first command"

    def work(*args, text):
        return subprocess.check_output([sys.executable, vault / "tools/journal.py", "work", *args, "--author", "Owner"],
                                       cwd=project, env=env, input=text, text=True)

    opened = work("open", "--project", project.name, "--title", "Test the formatter",
                  text="Goal: Set the limits.\nPlan:\n- [ ] Save changes\nNext step: Read defaults.")
    code = re.search(r"WRK-1 code: (\w+)", opened)[1]
    run("follow work", "Read the work item.", commands=[read])
    work("update", "WRK-1", "--code", code, text="Next step: Compare both formatter runs.")
    notice = run("work changed", "OK", resume=True)
    assert "WRK-1 was changed" in notice[0] and "Compare both formatter runs." in notice[0]
    assert "WRK-1 was changed" not in run("work seen", "OK", resume=True)[0]

    plugin.unlink()
    run("plugin removed")
    shutil.copyfile(SKILL / "opencode.js", plugin)
    (vault / "tools/journal.py").unlink()
    run("missing script")
    print("OpenCode plugin checks passed with a scripted loopback model.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so every assertion is active.")
    with tempfile.TemporaryDirectory() as folder, HTTPServer(("127.0.0.1", 0), Provider) as loopback:
        threading.Thread(target=loopback.serve_forever, daemon=True).start()
        try:
            exercise(Path(folder).resolve(), loopback)
        finally:
            loopback.shutdown()
