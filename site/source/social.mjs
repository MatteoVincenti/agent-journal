/* Photograph the card of the shared link, 1200 by 630, and the two icons that cannot be SVG: npm run social */
import { execFileSync } from "node:child_process";
import { readFile } from "node:fs/promises";
import { chromium } from "@playwright/test";

const file = (path) => new URL(path, import.meta.url);
const card = execFileSync("python3", ["-B", file("make.py").pathname, "--card", ...process.argv.slice(2)], { encoding: "utf8", maxBuffer: 1e7 });
const TYPES = { css: "text/css", svg: "image/svg+xml", woff2: "font/woff2" };
const browser = await chromium.launch({ channel: "chrome" });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
/* The page asks for the style and the fonts of public/. This address exists only in here. */
await page.route("http://card.test/**", async (route) => {
  const { pathname } = new URL(route.request().url());
  if (pathname === "/") return route.fulfill({ contentType: "text/html", body: card });
  return route.fulfill({ body: await readFile(file(`../public${pathname}`)), contentType: TYPES[pathname.split(".").pop()] });
});
await page.goto("http://card.test/");
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: file("../public/social.png").pathname });
/* The tab of a browser that reads no SVG, then the home screen of a phone, which wants its own ground. */
for (const [name, size, symbol, height, ground] of [["icon", 96, "symbol-16", 96, "transparent"], ["touch-icon", 180, "symbol", 120, "#fcfcfc"]]) {
  const drawing = await readFile(file(`../../assets/${symbol}.svg`), "utf8");
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>body { margin: 0; height: 100vh; display: grid; place-items: center; background: ${ground}; } svg { height: ${height}px; }</style>${drawing}`);
  await page.screenshot({ path: file(`../public/${name}.png`).pathname, omitBackground: true });
}
await browser.close();
