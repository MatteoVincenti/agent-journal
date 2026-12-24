# Optional contributor tools

These snapshots support explicit design and browser tasks in the checkout. The Journal installer distributes [the public skill](../skills/journal/) separately. No browser, web framework or design engine is a dependency of the vault script.

The [source inventory](skills/sources.json) records the source revision or version and the SHA-256 of each local tree. The original skill instructions are named `UPSTREAM.md` so they cannot become extra installer entry points. Internal [entry points](../.agents/skills/) select those instructions without inheriting tool grants. Treat the upstream examples as reference material. Use only the requested capabilities and the project's [maintenance procedure](../docs/rules/skills/keep-skills-updated.md).

| Source | Included material | Attribution |
| --- | --- | --- |
| [Impeccable](https://github.com/pbakaus/impeccable) 4.13.20 | Client-specific procedures and five specialist roles per client. Shared launcher files for engine 0.1.55. No native engine bundled. | [Apache 2.0](licenses/impeccable.txt), [modern-screenshot](licenses/modern-screenshot.txt) |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/a38d04c3d5c298c851dbe5e6ee1965ee3de42cb5) | Local search and data, brand, design, design-system, ui-styling, banner-design and slides. | [Next Level Builder](licenses/pro-max.txt), [Phosphor](licenses/phosphor.txt), [UI styling](skills/ui-styling/LICENSE.txt), font notices below |
| [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/tree/f86bda736bdb4cf7391e097b74adb0c2c8b700d0) | Instructions and guides. | [Apache 2.0](licenses/modern-web-guidance.txt) |
| [shadcn/ui](https://github.com/shadcn-ui/ui/tree/b37b8de86abf8da35698ac8a0249118959330ed6) | Skill, references, supporting files and upstream evaluations. | [MIT](licenses/shadcn.txt) |
| [AI Elements](https://github.com/vercel/ai-elements/tree/3f8282d135ca36a51120a3400c9ff5e12bc1dc51) | Component guidance, snippets and tooling. | [Vercel notice](licenses/ai-elements.txt) and [Apache 2.0](licenses/modern-web-guidance.txt) |
| [Playwright](https://github.com/microsoft/playwright) 1.66.1 | CLI and trace procedures matched to the files in the local `playwright-core` distribution. | [Licence](licenses/playwright/LICENSE) and [notice](licenses/playwright/NOTICE) |

The [bundled font directory](skills/ui-styling/canvas-fonts/) includes family-specific Open Font License notices. Additional notices accompany [IBM Plex Serif](licenses/IBMPlexSerif-OFL.txt) and [Instrument Serif](licenses/InstrumentSerif-OFL.txt). The search data for other fonts is a catalogue. Check the rights of the specific asset before publication.

Third-party material retains its own terms. Git preserves the snapshot bytes and attributes these paths as vendored. The project validates their digests separately from linting its own Python code. A pinned script can still initiate downloads, make billable requests or write files when run. Check the [tool guide](../docs/guides/design/choose-design-tools.md) before use.

## Local adaptations

The digests identify the packaged trees after the changes below. Preserve these differences on refresh and verify them against the named upstream version.

- Under `design/scripts`, the icon, logo and CIP generators omit the automatic `.env` loader, including the two lookups in a user's Claude configuration. They can still read process variables. Inspect options in the source. Keep authorized runs isolated.
- The shadcn CLI and customization guides point to [Updating Components](skills/shadcn/UPSTREAM.md#updating-components) after the entry point rename.
- The UI Styling snapshot excludes the generated `scripts/.coverage` database and `scripts/tests/coverage-ui.json` report.
