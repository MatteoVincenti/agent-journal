---
type: rule
status: stable
description: Which part of the project page to review after a change in the software, and the check that finds stale facts.
read_when: Preparing a release or changing a command, a default, a client, the setup or the contribution route
tags: [documentation, release, website]
requires: [rules/content/editorial-direction.md]
related: [guides/publish-project-page.md, research/content/search-and-sharing.md, rules/development/test-web-pages.md]
applies_to: [scripts/check_page.py, site/public/**, site/source/**, tests/test_page.py]
---

# Change the page with the software it describes

A visitor installs what the page says. Update the page in the pull request that changes the behaviour, so that both reach `main` together. The page describes the latest release. A feature that only exists on `main` waits for the release that contains it. A planned feature stays off the page.

The page is in [site/](../../../site/README.md). A merge into `main` that changes `site/public` [publishes it](../../guides/publish-project-page.md).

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

## Mark the facts

Put `data-fact` on the element that shows a fact, so that the check can compare it with the file that owns it:

| `data-fact` | Compared with |
| --- | --- |
| `version`, `release-date` | The newest stable release in `CHANGELOG.md` |
| `install`, `prompt` | The blocks in `README.md` |
| `changes` | The newest stable release in `CHANGELOG.md`. Write the number by hand in `value`, after you have read “Recent changes” again and corrected it. |
| `python` | The command in `SETUP.md` that tests Python and SQLite FTS5 |
| `briefs`, `hours`, `entries` | The defaults in `journal.py`. Write the number in `value` when the text says it in another way, as in `<data data-fact="hours" value="72">three days</data>`. |
| `command` | The help of `journal.py`, for a command written without the name of the script |

In the head, the check compares the version and the date of the structured data with the changelog, and the addresses of the shared link with the canonical one. It also reads each line that starts with `journal.py`, each version written as `v1.2.3` and each link to a file of this repository.

## Build and check

Edit the text in `site/source/page.html`. The script takes the version, the date, the install command and the prompts from the repository. The list “Recent changes” is written by hand. Its number stays at the old release until you change it, so the check stops a release that forgets the list.

```sh
python3 site/source/make.py
python3 -m scripts.check_page
```

The check reads `site/public/index.html`, or the file that you name after it. Each stale fact gives one line and the exit code is 1. The [page test](../../../tests/test_page.py) runs the same comparison in CI and builds the page again, so a release that leaves it behind cannot pass.

The check cannot tell whether a sentence is still true, whether a sample output is still what the tool prints or whether a new feature deserves a place. Use the first table for that. Then run the [browser tests](../../../DEVELOPMENT.md#test-the-project-page). After the release, [compare the online page](../../guides/publish-project-page.md#check-it-after-a-release) with the repository.
