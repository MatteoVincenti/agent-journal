# Project page

The source, the published files and the browser tests of the page for `https://matteovincenti.github.io/agent-journal/`. A merge into `main` that changes `public/` [publishes it](../.agents/skills/publish-page/SKILL.md).

| Path | What it holds |
| --- | --- |
| [`source/`](source/) | Templates, drawings and the script that joins them. Edit the text in `page.html`. |
| [`public/`](public/) | The only folder that visitors receive. The script writes `index.html`, `404.html`, `llms.txt` and the sitemap under [two names](../.agents/skills/publish-page/references/search-engines.md), and copies the logo, symbol and tab icon from [`assets/`](../assets/). Google reads the file `google*.html` to [confirm the owner](../.agents/skills/publish-page/references/search-engines.md), so keep it. Edit `style.css` and `page.js` here. |
| [`tests/`](tests/) | Browser tests, named after the [story](../docs/stories/understand-and-install-from-the-page.md) |
| [`serve.py`](serve.py), [`playwright.config.mjs`](playwright.config.mjs) | Local server and browsers of the tests |

## Change it

Run from the repository root:

```bash
python3 site/source/make.py
python3 -m scripts.check_page
```

The first command writes the pages. It needs only Python 3.9 or later, and takes the version, the date, the command and the prompts from the changelog and the guide. The second compares the result with the repository. Then run the [browser tests](../DEVELOPMENT.md#test-the-project-page).

The common questions are the rows of `<section class="faq">` in `page.html`. Copy a row to add one, with one question in `h3` and one paragraph. The script writes the same text in `llms.txt`. Correct the number of questions in the test and in the story.

The drawings are computed. `iso.py` holds the projection, `parts.py` and `leaves.py` the pieces, `plant.py` the opening scene, `plates.py` the smaller ones and `marks.py` the marks of the four agents. After a change to the opening drawing or to the title, photograph the card of the shared link again with `npm run social` from `site/`. The same command makes `icon.png` and `touch-icon.png` from the symbol. It needs the test packages and Chrome.

## Approval

The owner approved the design on 25 December 2026, after seeing the page in a browser and captures of it on a desktop, on a phone and as a shared link. It is a technical drawing on a white ground with one yellow, `#ffc814`, which at that point marked approval only. [DESIGN.md](../DESIGN.md) describes the page as it is now.

On the same day the owner approved the logo with its word in Geist Medium for this page, after comparing it in the header with the ExtraBold version and seeing it in the footer, on the shared link and in its dark and one-colour versions. They asked for the word to be better centred on the symbol. It then moved up by 3 of the 36 units of the symbol, so the space above and below it on the cover is equal.

The owner then asked for an opening that scrolls like any other page, larger and less crowded text, yellow on more drawings and a credit with a link to their site. The result also contains changes that the owner did not ask for one by one:

- the opening shows the installation in two steps, with the setup prompt folded and two checkboxes that change the command;
- the labels of the opening drawing have the numbers and the titles of the four steps;
- yellow marks the chosen row, column and install layer, and a small part of each piece of the journal;
- the page and its footer describe release 1.10.0;
- the word of the logo is centred on the symbol;
- the page for a missing address, `404.html`, is new;
- where the five columns become rows, the first is open from the start.

Ten rounds of critique followed on the same day, with a score out of 40 for each. The scores stayed between 30 and 32, and the last was 31. The owner had set 40 as the condition for publishing. After seeing captures of the whole page on a desktop and on a phone, with the list of what the critique still found, they decided to publish it as it was.

On 27 December 2026 the owner approved a renewed home, after receiving the whole page as one file to try and captures of it on a desktop and on a phone. They had asked for more things to try, terminals and messages like those of a real product, and the marks of the three agents, without a change of style. They then asked for the list of common questions and for the publication. Three rounds of critique came first. The last gave 6 out of 10 for clarity and 7 for craft, and its main defects were corrected without another score.

On the same day the owner found the opening of that home too crowded. They asked for more space, for a prompt that does not unfold, for a command ready for each agent in place of the two checkboxes, and for a header without the pause button. They approved the result for publication after receiving captures of the opening on a desktop and on a phone, of the box for each agent, of the prompt and of the end of the page, where the pause button is now. No critique with a score came before it.

They then asked for an icon in the tab. They approved the white symbol for a dark tab and the icon for the home screen after seeing both in a drawn tab, light and dark, and on a drawn phone.

On 27 December 2026 the owner chose the [stack of approved rules](../design-kit/shared/logo/README.md) from four proposals. The comparison showed the new wordmark, the symbol on light and dark backgrounds and the icon at 16 pixels. The owner asked to replace the earlier design on the page, in the README and in both link previews.

On 31 December 2026 the owner approved the interactive page with four agents and the example of a task passing from Codex to OpenCode. They also asked for a last check of spacing and click targets before publication. The changes keep the installer in place when switching agents, enlarge the link to the prompt and preserve the text selection after a blocked copy.

Record a later approval here, with its date and what the owner saw.

## Third-party material

Both fonts are the variable Latin files that Google Fonts served on 25 December 2026, unchanged. They use the SIL Open Font License 1.1, whose text is beside each file.

| File | Font | Licence |
| --- | --- | --- |
| `host-grotesk.woff2` | [Host Grotesk](https://github.com/Element-Type/HostGrotesk) 1.003 | [Text](public/fonts/host-grotesk-OFL.txt) |
| `jetbrains-mono.woff2` | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) 2.211 | [Text](public/fonts/jetbrains-mono-OFL.txt) |

The [record of the logo](../design-kit/shared/logo/README.md) names the origin of its letters.

The marks of Claude Code, Codex and GitHub Copilot belong to Anthropic, OpenAI and GitHub. [`marks.py`](source/marks.py) draws them in one colour, to name the agents that the journal works with. The Copilot mark comes from [Octicons](https://github.com/primer/octicons), whose files use the MIT licence. The other two follow the shapes in the owners' own programs. The owner of this repository decides whether the page shows them. The terms of each company are here: [Anthropic](https://www.anthropic.com/legal/trademark-guidelines), [OpenAI](https://openai.com/brand/) and [GitHub](https://brand.github.com/foundations/logo). To go back to a plain prompt sign, remove `who` from the calls to `part.terminal` and `part.screen`, and the `mark-` names from `page.html`.

The drawings, the other icons, the symbol and the code of the page were made for this repository. The tests use `@playwright/test` 1.66.1 (Apache 2.0), which is never published.

The [OpenCode brand guide](https://opencode.ai/brand) provides the light and dark logo paths. OpenCode and its logo are trademarks of Anomaly. Keep their two tones on neutral surfaces. On a yellow terminal screen show the existing check mark. The Git route for OpenCode alone follows the tagged command in the [setup guide](../skills/journal/SETUP.md#step-2-get-the-files).
