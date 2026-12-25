/* Photograph the card of the shared link, 1200 by 630: npm run social */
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
await browser.close();
