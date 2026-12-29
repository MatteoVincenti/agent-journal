---
type: rule
status: stable
description: Which part of the project page to review after a change in the software, and the check that finds stale facts.
read_when: Preparing a release or changing a command, a default, a client, the setup or the contribution route
tags: [documentation, release, website]
requires: [rules/content/editorial-direction.md]
related: [research/content/search-and-sharing.md, rules/development/test-web-pages.md]
applies_to: [scripts/check_page.py, site/public/**, site/source/**, tests/test_page.py]
---

# Change the page with the software it describes

A visitor installs what the page says. Update the page in the pull request that changes the behaviour, so that both reach `main` together. The page describes the latest release. A feature that only exists on `main` waits for the release that contains it. A planned feature stays off the page.

The page is in [site/](../../../site/README.md). A merge into `main` that changes `site/public` [publishes it](../../../.agents/skills/publish-page/SKILL.md).

## Find the part to review

| What changed | Review on the page |
| --- | --- |
| A release | Version, date, installation command, links to the tag and the list “Recent changes” in the footer |
| A command, an option or its output | Every command and every sample output. Run the sample again in an invented journal. |
| The import limits | The sentence that says when an import runs |
| The setup questions or the agent prompt | The installation steps |
| What the tool sends or receives | Every sentence about servers, the network and anonymous reports |
| A client, a hook or a requirement | The list of clients, what each one does by itself and what the visitor needs |
| Who approves what | The path from a brief to a rule |
| A limit that is fixed or found | The list of limits. Remove one only with a test that shows the new behaviour. |
| A requirement, the network, the cost, the languages or another client | The answers under “Frequently asked questions”. The build copies them to `llms.txt`. |
| Contribution, security or licence | The contribution section and the footer |
| The clients, or what the project is | Title, description, social image, structured data and `llms.txt`. The [search research](../../research/content/search-and-sharing.md) explains their words. |

If nothing on the page changes, say so in the pull request.

## Build and check

Edit the text in `site/source/page.html`, then run:

```sh
python3 site/source/make.py
python3 -m scripts.check_page
```

The [page test](../../../tests/test_page.py) runs the same comparison in CI, so a release that leaves the page behind cannot pass. The [publish-page](../../../.agents/skills/publish-page/SKILL.md) skill says [how to mark a fact](../../../.agents/skills/publish-page/references/facts-and-build.md) for the check and what the check cannot tell.
