---
type: rule
status: stable
description: Keep Playwright in the page folder and test each result of a page story like a visitor.
read_when: Writing, running or repairing browser tests for a page
tags: [testing, website, playwright]
requires: [rules/design/start-from-a-user-story.md, rules/development/packages.md]
related: [rules/development/test-the-stories.md]
applies_to: [site/**]
verified: 2026-12-26
stale_after: 2027-03-25
---

# Test a page in real browsers

Each result in the story of a page becomes a [Playwright](https://playwright.dev/docs/best-practices) test that uses the page like a visitor. The [Python rule](test-the-stories.md) covers the tool and the vault.

The tests of the project page are in [site/tests](../../../site/tests/). They ran on 26 December 2026 with version 1.66.1 on Google Chrome and on the WebKit build of Playwright. Each one also failed on a copy of the page with the defect that it has to find.

## Keep the tools in one folder

Keep `package.json`, its lock file and the tests in `site/`, outside the folder that gets published. The root, the vault script and the installed skill stay free of Node.js. `@playwright/test` is the only package. Follow the [package rule](packages.md) and ask the owner before adding another. Keep its version equal to the one of the [skill snapshot](../../../vendor/skills/sources.json), and change the package and both Playwright skills in the same pull request.

Install and run them with the [development commands](../../../DEVELOPMENT.md#test-the-project-page). `npx --no --` runs the installed copy and downloads nothing. The command starts the server below and ends with the number of tests passed. It stops if another program already uses port 4173.

## Serve the page as GitHub does

A project site lives under a path. A server at the root hides broken addresses, so [serve.py](../../../site/serve.py) answers only under `/agent-journal/`. Like GitHub, it returns `404.html` for a missing address. The [configuration](../../../site/playwright.config.mjs) opens that address in a desktop window and a phone of Chrome, and in an iPhone of WebKit.

## Write a test

Name the file after the story, ending in `.spec.js`, and the test after the result. Playwright skips a file without that ending. The [tests of the page](../../../site/tests/understand-and-install-from-the-page.spec.js) are the example to follow. Every page also needs two tests that belong to no single result. One catches a missing file, a wrong path and a request to another site, even a blocked one. The other covers the page for a missing address.

- A browser loads a lazy image only when it comes near the window. Scroll to each one before looking for missing files.
- Open the page with `./`. A path that starts with `/` leaves the project folder.
- Find elements with `getByRole` and their visible name. Wait with `await expect(...)` and never with a pause.
- To move with the keyboard press `Tab`. The WebKit project on macOS needs `Alt+Tab`, because `Tab` alone skips links there, as in Safari.
- Set the theme, reduced motion and forced colours with `page.emulateMedia`.
- Check every width from 240 pixels to 8K. In [page.js](../../../site/tests/page.js), `outside` lists what leaves the window and `unreadable` lists text that is covered or cut. Repeat with text at 200% and with the text spacing of WCAG 2.2.
- Check the controls with a finger on phones and on tablets, upright and sideways. `hard` lists the targets below 44 pixels.
- Never reach a real service. Answer with `page.route`.
- Test movement by comparing the drawing over several frames, as [page.js](../../../site/tests/page.js) does. A list of running animations misses what a script draws.
- An option that starts the browser, such as the default text size, needs its own file. The [large text test](../../../site/tests/large-text.spec.js) runs only in Chrome.
- Run a new test on a copy of the page with the defect that it has to find.

Use [playwright-cli](../../../.agents/skills/playwright-cli/SKILL.md) to explore a page and collect locators.

## When a test fails

1. Read the message, then the trace, with [playwright-trace](../../../.agents/skills/playwright-trace/SKILL.md).
2. If the page does not do what the story says, correct the page.
3. Change the test only if the owner approved a new story or the test looked for the wrong element. Never skip it.

## What the tests cannot tell

The WebKit of Playwright is not Safari on an iPhone, and this configuration leaves out Firefox. The tests do not judge clarity or appearance, and a pass before publication says nothing about the online copy. Report these gaps and repeat the [online checks](../../../.agents/skills/publish-page/references/check-online.md#after-a-first-publication-or-a-change-of-address).

CI runs only the two Chrome projects. Run the WebKit one on your computer before a pull request that changes the page.
