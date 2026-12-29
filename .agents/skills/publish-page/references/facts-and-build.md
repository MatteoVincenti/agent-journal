# Mark the facts, build the page and check it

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

The check reads `site/public/index.html`, or the file that you name after it. Each stale fact gives one line and the exit code is 1. The [page test](../../../../tests/test_page.py) runs the same comparison in CI and builds the page again, so a release that leaves it behind cannot pass.

The check cannot tell whether a sentence is still true, whether a sample output is still what the tool prints or whether a new feature deserves a place. Use [the table of the rule](../../../../docs/rules/content/keep-project-page-current.md#find-the-part-to-review) for that. Then run the [browser tests](../../../../DEVELOPMENT.md#test-the-project-page). After the release, [compare the online page](check-online.md#check-it-after-a-release) with the repository.
