import { expect, test } from "@playwright/test";

// Keep the confirmation visible until the visitor acts, even on a slow machine.
test.beforeEach(async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.clock.install({ time: new Date("2026-01-01T12:00:00Z") });
  await page.clock.pauseAt(new Date("2026-01-01T12:01:00Z"));
  await page.addInitScript(() => {
    window.writes = [];
    const writeText = (text) => new Promise((resolve, reject) => window.writes.push({ text, resolve, reject }));
    Object.defineProperty(navigator, "clipboard", { value: { writeText } });
  });
  await page.goto("./");
});

test("choosing OpenCode clears the confirmation for the previous command", async ({ page }) => {
  const button = page.getByRole("button", { name: "Copy install command" });
  await button.click();
  await page.evaluate(() => window.writes[0].resolve());
  await expect(page.getByRole("button", { name: "Copied" })).toBeVisible();
  await page.locator("#install").getByRole("radio", { name: "OpenCode" }).check();
  await expect(page.locator("#cmd-first")).toContainText("git clone");
  await expect(button).toBeVisible();
  await expect(page.locator("#said")).toBeEmpty();
  await button.click();
  expect(await page.evaluate(() => window.writes[1].text)).toBe(await page.locator("#cmd-first").textContent());
});

test("changing an answer clears the confirmation and announces the revised prompt", async ({ page }) => {
  const button = page.getByRole("button", { name: "Copy prompt for the agent" });
  await button.click();
  await page.evaluate(() => window.writes[0].resolve());
  await expect(page.getByRole("button", { name: "Copied" })).toBeVisible();
  await page.getByRole("button", { name: "Fewer briefs" }).click();
  await expect(button).toBeVisible();
  await page.clock.runFor(3000);
  await expect(page.locator("#said")).toContainText("35 waiting briefs");
});

test("a late refusal cannot select the new command after a keyboard change", async ({ page }) => {
  await page.getByRole("button", { name: "Copy install command" }).click();
  await page.locator(".begin").getByRole("radio", { name: "All four" }).press("ArrowRight");
  await expect(page.locator("#cmd-first")).toContainText("--symlink");
  await page.evaluate(() => window.writes[0].reject());
  await expect(page.getByText("Not copied: the browser refused.")).not.toBeAttached();
  expect(await page.evaluate(() => getSelection().toString())).toBe("");
  await expect(page.locator("#said")).toBeEmpty();
});

test("a late result cannot confirm a command after switching away and back", async ({ page }) => {
  const button = page.getByRole("button", { name: "Copy install command" });
  await button.click();
  const opening = page.locator(".begin");
  await opening.getByRole("radio", { name: "OpenCode" }).check();
  await opening.getByRole("radio", { name: "All four" }).check();
  await page.evaluate(() => window.writes[0].resolve());
  await expect(button).toBeVisible();
  await expect(page.locator("#said")).toBeEmpty();
});

test("a late refusal cannot replace a successful retry on the same button", async ({ page }) => {
  const button = page.getByRole("button", { name: "Copy install command" });
  await button.click();
  await button.click();
  await page.evaluate(() => window.writes[1].resolve());
  await expect(page.locator("#said")).toHaveText("Copied to the clipboard");
  await page.evaluate(() => window.writes[0].reject());
  await expect(page.getByText("Not copied: the browser refused.")).not.toBeAttached();
  await expect(page.locator("#said")).toHaveText("Copied to the clipboard");
});
