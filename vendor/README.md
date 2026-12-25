# Optional contributor tools

These snapshots support explicit design tasks in the checkout. The Journal installer distributes [the public skill](../skills/journal/) separately. No browser, web framework or design engine is a dependency of the vault script.

The [source inventory](skills/sources.json) records the source revision or version and the SHA-256 of each local tree. The original skill instructions are named `UPSTREAM.md` so they cannot become extra installer entry points. Internal [entry points](../.agents/skills/) select those instructions without inheriting tool grants. Treat the upstream examples as reference material. Use only the requested capabilities and the project's [maintenance procedure](../docs/rules/skills/keep-skills-updated.md).

| Source | Included material | Attribution |
| --- | --- | --- |
| [Blender Skills](https://github.com/arjun988/blender-skills/tree/7b6c2b12b00c9774d4e504f785db32ce9761f250) | `blender-director`, `blender-modeler`, `rendering` and `meshy-3d` procedures. No Blender file, add-on or service key bundled. | [MIT](licenses/blender-skills.txt) |
| [Impeccable](https://github.com/pbakaus/impeccable) 4.13.20 | Client-specific procedures and five specialist roles per client. Shared launcher files for engine 0.1.55. No native engine bundled. | [Apache 2.0](licenses/impeccable.txt), [modern-screenshot](licenses/modern-screenshot.txt) |
| [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/tree/f86bda736bdb4cf7391e097b74adb0c2c8b700d0) 1.0.5 | Search procedure and 217 local guides to browser features. No command-line package bundled. | Code [Apache 2.0](licenses/modern-web-guidance.txt). Guides by the Modern Web Guidance contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), unchanged |
| [Playwright](https://github.com/microsoft/playwright/tree/v1.66.1/packages/playwright-core/src/tools/skills) 1.66.1 | `playwright-cli` and `playwright-trace` procedures. No browser or package bundled. | [Apache 2.0 and notice](licenses/playwright.txt) |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/a38d04c3d5c298c851dbe5e6ee1965ee3de42cb5) | Local search and data, brand, design, design-system, ui-styling, banner-design and slides. | [Next Level Builder](licenses/pro-max.txt), [Phosphor](licenses/phosphor.txt), [UI styling](skills/ui-styling/LICENSE.txt), font notices below |

The [bundled font directory](skills/ui-styling/canvas-fonts/) includes family-specific Open Font License notices. Additional notices accompany [IBM Plex Serif](licenses/IBMPlexSerif-OFL.txt) and [Instrument Serif](licenses/InstrumentSerif-OFL.txt). The search data for other fonts is a catalogue. Check the rights of the specific asset before publication.

Third-party material retains its own terms. Git preserves the snapshot bytes and attributes these paths as vendored. The project validates their digests separately from linting its own Python code. A pinned script can still initiate downloads, make billable requests or write files when run. Check the [tool guide](../docs/guides/design/choose-design-tools.md) before use.

## Local adaptations

The digests identify the packaged trees after the changes below. Preserve these differences on refresh and verify them against the named upstream version.

- Under `design/scripts`, the icon, logo and CIP generators omit the automatic `.env` loader, including the two lookups in a user's Claude configuration. They can still read process variables. Inspect options in the source. Keep authorized runs isolated.
- Modern Web Guidance and Playwright are unchanged except for the name `UPSTREAM.md`. The upstream Playwright component testing skill is left out because this repository has no components.
- [.mwgrc](../.mwgrc) turns off the usage data that the Modern Web Guidance command line sends by default.
- Blender Skills shares one `references` folder among all its skills. Here it is part of `blender-director`, and the other procedures link to it. The two references on MCP describe the Blender Lab server and its tool names. The other skills of that source are left out, although the routing tables still name them.
- The UI Styling snapshot excludes the generated `scripts/.coverage` database and `scripts/tests/coverage-ui.json` report.
