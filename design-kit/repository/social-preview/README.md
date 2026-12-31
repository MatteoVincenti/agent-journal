# Social preview

Approved on 2026-12-27

- Source [Editable drawing](social-preview.svg) `640be65729545ba7b4cd51c23ad114ac9091424bdc66796ea73b4ad2031db2ee`
- Export [Social preview](../../../assets/social-preview.png) 1280x640 `e8624a333ec74fa40df040ea3818d9fecf7ced62e90084fe4e4338315b3ef114`

## What it shows

The owner chose [the stack of approved rules](../../shared/logo/README.md) from four logo proposals and requested its use in the repository preview. On 31 December 2026 the owner requested an update for the OpenCode release. The caption now reads “Shared memory for Claude Code, Codex, Copilot CLI and OpenCode”. The drawing keeps the three generic terminals that send sheets along a conveyor to a press. The yellow covers carry the same check mark as the logo.

The export was checked at full size and at 300 and 160 pixels wide on light and dark backgrounds. At 160 pixels the name and yellow covers remain visible. At that size the caption and prompt signs are too small to read.

## Use it

Upload the PNG in the repository settings on GitHub under **Social preview**. Committing the file alone does not change the preview that GitHub shows for links to the repository. The [project page](../../../site/README.md) has its own image.

## Construction

The SVG contains three editable groups or elements named `logo`, `caption` and `plant`. It loads no external files. The logo uses the outlines of [the light version](../../../assets/logo.svg). The caption uses Host Grotesk 1.003 by The Host Grotesk Project Authors at weight 400. The [font](../../../site/public/fonts/host-grotesk.woff2) and its [SIL Open Font License 1.1](../../../site/public/fonts/host-grotesk-OFL.txt) are embedded in the SVG. A vector editor may need the font installed.

The illustration uses the [opening drawing](../../../site/source/plant.py) with the standard prompt of [the terminal](../../../site/source/parts.py) on each screen. It omits the station labels and uses thicker outlines to keep the machines distinct in a small preview.

## Export it again

Follow the [browser test setup](../../../DEVELOPMENT.md#test-the-project-page) for the page's test packages and Chrome. From the repository root, run the following command to replace `assets/social-preview.png`. Playwright serves the SVG from memory at the test address.

```bash
(
cd site || exit 1
node --input-type=module <<'JS'
import { chromium } from "@playwright/test";
import { readFile } from "node:fs/promises";
const drawing = await readFile("../design-kit/repository/social-preview/social-preview.svg");
const browser = await chromium.launch({ channel: "chrome", args: ["--disable-gpu"] });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 640 } });
  await page.route("**/*", route => route.fulfill({ contentType: "image/svg+xml", body: drawing }));
  await page.goto("https://preview.test/social-preview.svg");
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: "../assets/social-preview.png" });
} finally {
  await browser.close();
}
JS
)
```

The export used Playwright 1.66.1 and Google Chrome 159.0.8154.113 on macOS. After a change, check the exported PNG, then renew the [approval and hashes](../../../.agents/skills/prepare-image/references/check-and-record.md).
