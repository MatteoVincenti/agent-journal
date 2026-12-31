"""Exercise the plugin's JSON boundary without starting a client or using a personal vault."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "skills/journal/journal.py"


class OpenCodeHookTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="journal-opencode-")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.project = self.home / "journal-demo"
        self.project.mkdir()
        self.vault = self.home / "vault"
        for name in ("tools", "wiki/entries", "wiki/topics", "wiki/projects", "raw/entries", "inbox"):
            (self.vault / name).mkdir(parents=True)
        (self.vault / "wiki/index.md").touch()
        self.inbox = self.vault / "inbox/inbox.md"
        self.env = dict(PATH=os.environ["PATH"], HOME=str(self.home), TMPDIR=str(self.home),
                        JOURNAL_VAULT=str(self.vault), PYTHONUTF8="1")

    def tool(self, *args, text=""):
        result = subprocess.run([sys.executable, "-B", str(TOOL), *args], input=text, capture_output=True,
                                text=True, cwd=self.home, env=self.env)
        self.assertEqual((0, ""), (result.returncode, result.stderr))
        return result.stdout

    def hook(self, kind, **fields):
        event = {"session_id": "first", "cwd": str(self.project), **fields}
        return self.tool("hook", kind, "--client", "opencode", text=json.dumps(event))

    def test_prompt_selects_project_and_suppresses_repeats(self):
        entry = dict(title="Pin the quokka linter", keywords="quokka, linter, E42", summary="Pin version 1.2.",
                     applies_when="The quokka linter reports E42.", entry_type="Lesson", author="OpenCode",
                     date="2026-12-18", confidence="Verified", topics=["testing"], projects=["journal-demo"],
                     what_to_do="Pin version 1.2.", what_happened="The linter failed.", context="A test.",
                     evidence="The example printed E42.", history="- 2026-12-18 OpenCode recorded it.",
                     briefs=["## Brief 2026-12-18T08:00Z OpenCode journal-demo\nThe example printed E42."])
        self.assertIn("Created JRN-1", self.tool("new", "--create-hubs", text=json.dumps(entry)))
        question = "Why does the quokka linter report E42?"
        for prompt in ("Hello", "How do I uninstall quokka?", "Change the font size"):
            self.assertEqual("", self.hook("prompt", prompt=prompt))
        self.assertEqual("", self.hook("prompt", prompt=question, session_id=""))
        self.assertEqual("", self.hook("prompt", prompt=question, cwd="journal-demo"))
        self.assertEqual("", self.hook("prompt", prompt=question, cwd=str(self.home)))
        hint = json.loads(self.hook("prompt", prompt=question))["hookSpecificOutput"]
        self.assertEqual("UserPromptSubmit", hint["hookEventName"])
        self.assertIn("JRN-1", hint["additionalContext"])
        self.assertEqual("", self.hook("prompt", prompt=question))
        self.assertIn("JRN-1", self.hook("prompt", prompt=question, session_id="second"))

    def test_work_notice_appears_once(self):
        opened = self.tool("work", "open", "--project", "journal-demo", "--title", "Set limits", "--author", "OpenCode",
                           text="Goal: Set the limits.\nPlan:\n- [ ] Save changes\nNext step: Read defaults.")
        code = re.search(r"WRK-1 code: (\w+)", opened)[1]
        self.assertEqual("", self.hook("post-tool", tool_input={"command": "journal.py work open --project journal-demo"},
                                       tool_response={"output": opened, "exit_code": 0}))
        self.tool("work", "update", "WRK-1", "--author", "Codex", "--code", code, text="Next step: Save the choices.")
        self.assertEqual("", self.hook("prompt", prompt="ok", session_id="second"))
        self.assertIn("Save the choices.", self.hook("prompt", prompt="ok"))
        self.assertEqual("", self.hook("prompt", prompt="ok"))

    def added(self):
        shown = self.tool("add", "--author", "OpenCode", "--project", "journal-demo",
                          text="What happened: Lint failed.\nWhat to do next time: Pin it.\nEvidence: `quokka E42`.")
        return dict(tool_input={"command": "journal.py add --author OpenCode --project journal-demo"},
                    tool_response={"output": shown, "exit_code": 0})

    def test_quotes_use_only_prior_outputs(self):
        event = self.added()
        event["prior_outputs"] = ["private tool output: quokka E42"]
        self.assertEqual("", self.hook("post-tool", **event))
        self.assertEqual("", self.hook("post-tool", **event))
        self.assertEqual(1, self.inbox.read_text().count("Grounding: 1 of 1"))
        self.assertFalse(any(b"private tool output" in p.read_bytes() for p in self.home.rglob("*") if p.is_file()))
        event = self.added()
        event["tool_input"]["command"] += " # quokka E42"
        notice = self.hook("post-tool", **event, prior_outputs=["unexpected output", "Evidence: quokka E42"])
        warning = json.loads(notice)["hookSpecificOutput"]
        self.assertEqual("PostToolUse", warning["hookEventName"])
        self.assertIn("Unmatched quotes", warning["additionalContext"])
        self.assertIn("Grounding: 0 of 1", self.inbox.read_text())

    def test_missing_or_invalid_outputs_skip_quote_check(self):
        event = self.added()
        transcript = self.home / "unrelated.jsonl"
        transcript.write_text('{"role":"tool","content":"quokka E42"}\n')
        event["transcript_path"] = str(transcript)
        for items in (None, [], "quokka E42", ["quokka E42", 1], ["quokka E42"] * 1025, ["quokka E42", "é" * 1048576]):
            if items is not None:
                event["prior_outputs"] = items
            self.assertIn("Quote check skipped", self.hook("post-tool", **event))
        self.assertNotIn("Grounding:", self.inbox.read_text())
        event["prior_outputs"] = ["quokka E42"]
        self.assertEqual("", self.hook("post-tool", **event))
        self.assertIn("Grounding: 1 of 1", self.inbox.read_text())

    def test_stop_uses_message_count_once(self):
        self.assertEqual("", self.hook("stop", message_count=39, has_added=False))
        self.assertEqual("", self.hook("stop", message_count=40, has_added=True))
        self.assertEqual("", self.hook("stop", message_count=40, has_added=False, stop_hook_active=True))
        result = json.loads(self.hook("stop", message_count=40, has_added=False))
        self.assertEqual("block", result["decision"])
        self.assertIn("Close a session", result["reason"])
        self.assertEqual("", self.hook("stop", message_count=41, has_added=False))
        self.env["JOURNAL_RETRO_LINES"] = "2"
        self.assertIn("block", self.hook("stop", session_id="second", message_count=2, has_added=False))
        self.assertEqual("", self.tool("hook", "stop", "--client", "codex",
                                       text=json.dumps(dict(session_id="third", message_count=40, has_added=False))))

    def test_malformed_events_are_silent(self):
        event = self.added()
        for code in (1, False, None, "0"):
            event["tool_response"]["exit_code"] = code
            self.assertEqual("", self.hook("post-tool", **event, prior_outputs=["quokka E42"]))
        event["tool_response"] = dict(output="", exit_code=0, stdout=event["tool_response"]["output"])
        self.assertEqual("", self.hook("post-tool", **event, prior_outputs=["quokka E42"]))
        self.assertNotIn("Grounding:", self.inbox.read_text())
        self.env["JOURNAL_RETRO_LINES"] = "1"
        for fields in ({"message_count": True}, {"message_count": "50"}, {"has_added": 0}, {"has_added": None},
                       {"session_id": 5}, {"session_id": " "}):
            self.assertEqual("", self.hook("stop", **{"message_count": 50, "has_added": False, **fields}))
        self.assertEqual("", self.hook("stop", message_count=50))
        self.assertEqual("", self.hook("stop", has_added=False))
        self.assertFalse(list(self.home.glob("journal-retro-*")))
