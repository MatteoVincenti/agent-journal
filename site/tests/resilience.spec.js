import { expect, test } from "@playwright/test";

test("exactly one drawing appears as the opening changes size", async ({ page, browserName }) => {
  // At twice the default text size, 1401px falls between 43.75em and 43.8em.
  const size = browserName === "chromium" ? 32 : 16;
  if (browserName === "chromium") {
    const session = await page.context().newCDPSession(page);
    await session.send("Page.setFontSizes", { fontSizes: { standard: size, fixed: 26 } });
  }
  await page.goto("./");
  await expect(page.locator("html")).toHaveCSS("font-size", size + "px");
  const edge = 43.75 * size;
  for (const width of [edge, edge + 1, edge + 2]) {
    await page.setViewportSize({ width, height: 844 });
    const drawing = page.locator(".stage:visible");
    await expect(drawing, width + "px").toHaveCount(1);
    await expect(drawing.locator(width <= edge ? ".small-plant" : ".whole")).toBeVisible();
  }
});

for (const disabled of [true, false]) {
  test.describe(disabled ? "without JavaScript" : "when page.js fails to load", () => {
    test.use({ javaScriptEnabled: !disabled, viewport: { width: 390, height: 844 }, reducedMotion: "reduce" });

    test("the phone menu leaves its destination in sight", async ({ page }) => {
      if (!disabled) await page.route("**/page.js", route => route.abort());
      await page.goto("./");
      await page.getByText("Menu", { exact: true }).click();
      const menu = page.getByRole("navigation", { name: "Page" });
      const next = page.locator(".lead a");
      await next.focus();
      await next.scrollIntoViewIfNeeded();
      expect(await next.evaluate((link) => {
        const { x, y } = link.getClientRects()[0];
        return link.contains(document.elementFromPoint(x + 3, y + 3));
      })).toBe(true);
      await menu.getByRole("link", { name: "FAQ" }).click();
      const heading = page.getByRole("heading", { name: "Frequently asked questions" });
      await expect(heading).toBeInViewport({ ratio: 1 });
      await expect(menu).not.toBeInViewport();
    });
  });
}

test("forced colours show both the choice of agent and keyboard focus", async ({ page }) => {
  await page.emulateMedia({ forcedColors: "active", reducedMotion: "reduce" });
  await page.goto("./");
  for (const picker of [page.locator(".begin"), page.locator("#install")]) {
    const choice = picker.getByRole("radio", { name: "All four" });
    const label = picker.getByText("All four", { exact: true });
    await expect(choice).toBeChecked();
    await expect(label).toHaveCSS("text-decoration-line", "underline");
    await expect(label).toHaveCSS("outline-style", "none");
    await choice.focus();
    await expect(label).toHaveCSS("outline-style", "solid");
    await expect(label).toHaveCSS("text-decoration-line", "underline");
  }
});

test("forced colours distinguish a selected tab or answer from focus", async ({ page }) => {
  await page.emulateMedia({ forcedColors: "active", reducedMotion: "reduce" });
  await page.goto("./");
  await page.locator(".session .pick").first().click();
  for (const selector of ['.tabs [aria-selected="true"]', '.session .pick[aria-pressed="true"]']) {
    const control = page.locator(selector).first();
    await control.evaluate(el => el.blur());
    await expect(control).toHaveCSS("text-decoration-line", "underline");
    await expect(control).toHaveCSS("outline-style", "none");
    await page.keyboard.press("Tab");
    await control.focus();
    await expect(control).toHaveCSS("outline-style", "solid");
  }
});

test("the selected question changes shape as well as colour", async ({ page }) => {
  await page.goto("./");
  const questions = page.locator("#beside").getByRole("radio");
  const [first, next] = [questions.first(), questions.nth(1)];
  const width = radio => radio.evaluate(el => parseFloat(getComputedStyle(el).borderTopWidth));
  expect(await width(first)).toBeGreaterThan(await width(next));
  await next.check();
  expect(await width(next)).toBeGreaterThan(await width(first));
});

test("controls keep their focus ring without :has()", async ({ page }) => {
  // Make the CSS parser reject :has() rules, including feature queries.
  await page.route("**/style.css", async route => {
    const response = await route.fetch();
    await route.fulfill({ response, body: (await response.text()).replaceAll(":has(", ":unsupported(") });
  });
  await page.goto("./");
  for (const selector of [".tree dt button", ".agent-card h3 button", ".col h3 button", ".tries input"]) {
    const control = page.locator(selector).first();
    await control.focus();
    await expect(control, selector).toHaveCSS("outline-style", "solid");
  }
  const ability = page.locator(".col h3 button").first();
  if (await ability.getAttribute("aria-expanded") !== "true") await ability.press("Enter");
  await ability.focus();
  await expect(ability).toHaveAttribute("aria-expanded", "true");
  await expect(ability).toHaveCSS("outline-color", await ability.evaluate(el => getComputedStyle(el).color));
});
