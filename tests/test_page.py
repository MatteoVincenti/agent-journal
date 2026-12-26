"""Check an invented project page against the facts of this repository, then the real page."""

import subprocess
import sys
import unittest

from scripts.check_page import PAGE, ROOT, check, expected

SITE = "https://github.com/MatteoVincenti/agent-journal"


class PageTest(unittest.TestCase):
    def setUp(self):
        self.facts = {name: " ".join(values[0]) for name, values in expected(ROOT).items()}
        self.page = """<!doctype html><title>Invented</title><style>.v9.9.9 {{}}</style>
<link rel="canonical" href="https://example.com/page/"><meta property="og:url" content="https://example.com/page/">
<meta property="og:image" content="https://example.com/page/social.png">
<script type="application/ld+json">{{"@graph": [{{"softwareVersion": "{version}", "dateModified": "{release-day}"}}]}}</script>
<p>v<span data-fact="version">{version}</span><br><span data-fact="release-date">{release-date}</span></p>
<code data-fact="install">{install}</code><button>Copy</button><code data-fact="prompt">{prompt}</code>
<code data-fact="python">{python}</code>
<p>After <data data-fact="briefs" value="{briefs}">forty briefs</data> or
<data data-fact="hours" value="{hours}">three days</data>, then after <data data-fact="entries" value="{entries}">many notes</data>.</p>
<pre><b>journal.py review --tool "Playwright=1.70" --impact</b>
Shared rules to review: 1</pre><code data-fact="command">purge</code>
<data data-fact="changes" value="{changes}">Recent changes</data>
<a href="{site}/blob/v{version}/README.md#update-an-existing-journal">Update</a>
<a href="{site}/releases/tag/v{version}">Release</a>""".format(site=SITE, **self.facts)

    def test_a_current_page_passes(self):
        self.assertEqual([], check(self.page))

    def test_each_stale_fact_is_named(self):
        cases = {
            f'"version">{self.facts["version"]}': ('"version">newest', "version: the page says"),
            self.facts["release-date"]: ("1 January 2020", "release-date: the page says"),
            self.facts["install"]: ("npx skills add someone/else", "install: the page says"),
            self.facts["prompt"]: ("Set up a journal.", "prompt: the page says"),
            self.facts["python"]: ("python3 --version", "python: the page says"),
            f'value="{self.facts["briefs"]}"': ('value="7"', "briefs: the page says"),
            f'value="{self.facts["hours"]}"': ('value="7"', "hours: the page says"),
            f'entries" value="{self.facts["entries"]}"': ('entries" value="7"', "entries: the page says"),
            f'"changes" value="{self.facts["changes"]}"': ('"changes" value="0.0.1"', 'changes: the page says "0.0.1"'),
            "journal.py review": ("journal.py revise", "no command `revise`"),
            "--impact": ("--effect", "no option `--effect`"),
            '"command">purge': ('"command">erase', "no command `erase`"),
            "README.md#": ("MISSING.md#", "names a missing file"),
            "#update-an-existing-journal": ("#gone", "names a missing heading"),
            "releases/tag/v" + self.facts["version"]: ("releases/tag/v0.0.1", "names v0.0.1"),
            "/blob/v" + self.facts["version"]: ("/blob/old", "opens old"),
            'softwareVersion": "' + self.facts["version"]: ('softwareVersion": "0.0.1', "softwareVersion is"),
            'dateModified": "' + self.facts["release-day"]: ('dateModified": "2020-01-01', "dateModified is"),
            '"@graph": [': ('"@graph": ', "not valid JSON"),
            'og:url" content="https://example.com/page/': ('og:url" content="https://example.com/', "og:url and the canonical"),
            'og:image" content="https://example.com/page/': ('og:image" content="', "og:image is not a complete address"),
            ' data-fact="hours"': ("", 'no element has data-fact="hours"'),
            'data-fact="command"': ('data-fact="colour"', 'unknown data-fact="colour"'),
        }
        for current, (stale, problem) in cases.items():
            with self.subTest(problem):
                self.assertEqual(1, self.page.count(current))
                found = check(self.page.replace(current, stale))
                self.assertEqual(1, len(found), found)
                self.assertIn(problem, found[0])

    def test_the_project_page_matches_the_repository(self):
        self.assertEqual([], check((ROOT / PAGE).read_text(encoding="utf-8")))

    def test_the_public_files_come_from_the_current_sources(self):
        build = [sys.executable, "-B", str(ROOT / "site/source/make.py"), "--check"]
        result = subprocess.run(build, capture_output=True, text=True)
        self.assertEqual((0, ""), (result.returncode, result.stdout + result.stderr))


if __name__ == "__main__":
    unittest.main()
