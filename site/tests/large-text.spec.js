import { expect, test } from "@playwright/test";
import { outside } from "./page.js";

/* A reader can double the text size of the browser. Playwright sets it only when it starts Chrome, so this test has its own file. */
test.use({ launchOptions: { args: ["--blink-settings=defaultFontSize=32,defaultFixedFontSize=32"] }, viewport: { width: 390, height: 844 } });

test("the page holds together with text twice as large", async ({ page }) => {
  await page.goto("./");
  await expect(page.locator("html")).toHaveCSS("font-size", "32px");
  expect(await outside(page, 390)).toEqual([]);
  const [bar, logo] = await Promise.all([page.getByRole("banner"), page.getByRole("banner").getByRole("img")].map((el) => el.boundingBox()));
  expect(logo.y - bar.y, "room above the logo").toBeGreaterThan(4);
  expect(bar.y + bar.height - logo.y - logo.height, "room below the logo").toBeGreaterThan(4);
  await page.getByText("Menu", { exact: true }).click();
  await page.getByRole("navigation", { name: "Page" }).getByRole("link", { name: "Install" }).click();
  await expect(page.getByRole("heading", { level: 2, name: "Install it with one command and one prompt" })).toBeInViewport();
});
