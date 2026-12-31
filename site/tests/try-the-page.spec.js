import { expect, test } from "@playwright/test";

/* What a visitor can try on the page: each control says what it did in words, not only in the drawing. */
test.beforeEach(async ({ page }) => { await page.goto("./"); });

test("the switch shows what the other agents receive with and without the journal", async ({ page }) => {
  const section = page.locator("#shared"), power = section.getByRole("switch", { name: "Shared journal" }), ticks = section.locator(".got");
  await section.locator(".art").scrollIntoViewIfNeeded();
  await expect(power).toBeChecked();
  await expect(ticks.first()).toBeVisible({ timeout: 10_000 });
  await power.click();
  await expect(power).not.toBeChecked();
  await expect(section.getByRole("status")).toContainText("The lesson stays in the session that learned it.");
  for (const tick of await ticks.all()) await expect(tick).toBeHidden();
  // The board of the drawing does the same as the button.
  await section.locator(".board .groove").click({ force: true });
  await expect(power).toBeChecked();
});

test("an answer to the agent is written in the session and in the list", async ({ page }) => {
  const session = page.locator(".session"), row = page.locator("[data-of=brief]");
  await session.getByRole("button", { name: "Yes, save it" }).click();
  await expect(session.getByRole("status")).toHaveText("Added. 3 briefs waiting, oldest 26 h.");
  await expect(row).toContainText("Yes: waits in the inbox");
  await session.getByRole("button", { name: "No" }).click();
  await expect(session.getByRole("status")).toHaveText("Nothing is saved.");
  await expect(row).toContainText("No: not saved");
});

test("no brief leaves the agent before the yes", async ({ page }) => {
  const step = page.locator("#brief"), sent = step.locator(".scene .s1").first(), waiting = step.locator(".scene .s3").first();
  await step.getByRole("button", { name: "Yes, save it" }).scrollIntoViewIfNeeded();
  await expect(waiting).toBeVisible();
  await expect(sent).toBeHidden();
  await step.getByRole("button", { name: "Yes, save it" }).click();
  // The drawing moves only while it is in view. On a phone it stands above the answer.
  await step.locator(".scene").scrollIntoViewIfNeeded();
  await expect(sent).toBeVisible();
  await step.getByRole("button", { name: "No" }).click();
  await step.locator(".scene").scrollIntoViewIfNeeded();
  await expect(sent).toBeHidden();
});

test("the brief and the note are two tabs that the arrows move between", async ({ page }) => {
  const brief = page.getByRole("tab", { name: "The brief" }), note = page.getByRole("tab", { name: "The note" });
  await brief.click();
  await expect(page.getByRole("tabpanel", { name: "The brief" })).toContainText("inbox/inbox.md");
  await brief.press("ArrowRight");
  await expect(note).toBeFocused();
  await expect(page.getByRole("tabpanel", { name: "The note" })).toContainText("wiki/entries/JRN-3");
  await expect(page.getByRole("tabpanel", { name: "The brief" })).toBeHidden();
});

test("the approval of the rule changes its badge everywhere", async ({ page }) => {
  await expect(page.locator(".thread [data-rule]")).toHaveText(/Draft/);
  await page.getByRole("button", { name: "Yes, approve TST-12" }).click();
  await expect(page.locator(".thread [data-rule] .yes")).toBeVisible();
  await expect(page.locator("[data-of=rule]")).toContainText("Yes: the rule counts");
  await page.getByRole("button", { name: "Reset the demo" }).click();
  await expect(page.locator("[data-of=rule]")).toContainText("Asks you");
});

test("the messages are answered one at a time and only the first can be reached", async ({ page }) => {
  const pile = page.locator(".pile"), yes = pile.getByRole("button", { name: "Yes" });
  const names = ["share", "global", "release", "purge"];
  for (const [i, name] of names.entries()) {
    await expect(yes).toHaveCount(1);
    await yes.click();
    await expect(page.locator(`[data-of=${name}]`)).toContainText("Yes: ");
    if (i < names.length - 1) await expect(yes).toBeFocused();
  }
  await expect(pile.getByRole("button", { name: "Ask me again" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(yes).toBeFocused();
  await expect(page.locator("[data-of=share]")).toContainText("Asks you");
});

test("each agent card shows what that agent gets", async ({ page }) => {
  const agents = page.locator("#agents");
  await agents.getByRole("button", { name: "Copilot CLI" }).click();
  await expect(agents.getByRole("button", { name: "Copilot CLI" })).toHaveAttribute("aria-pressed", "true");
  await expect(agents.locator("[data-agent=copilot] .ledger")).toBeVisible();
  await expect(agents.locator("[data-agent=claude] .ledger")).toBeHidden();
});

test("the OpenCode card distinguishes the shared skill from the optional plugin", async ({ page }) => {
  const agents = page.locator("#agents"), card = agents.getByRole("button", { name: "OpenCode", exact: true });
  const ledger = agents.locator("[data-agent=opencode] .ledger");
  await expect(agents.locator(".agent-card")).toHaveCount(4);
  await card.click();
  await expect(card).toHaveAttribute("aria-pressed", "true");
  await expect(ledger).toBeVisible();
  await expect(ledger).toContainText(/shared skill|~\/\.agents\/skills\/journal/i);
  await expect(ledger.locator("div").filter({ hasText: "Search and record" })).toContainText(/yes|shared skill/i);
  await expect(ledger.locator("div").filter({ hasText: "Suggestions when you ask" })).toContainText(/plugin/i);
  await expect(agents).toContainText(/optional plugin/i);
  await agents.getByRole("button", { name: "Codex", exact: true }).click();
  await expect(card).toHaveAttribute("aria-pressed", "false");
  await expect(ledger).toBeHidden();
  await expect(agents.locator("[data-agent=codex] .ledger")).toBeVisible();
});

test("a double click on an answer answers one message", async ({ page }) => {
  await page.locator(".pile").getByRole("button", { name: "Yes" }).dblclick();
  await expect(page.locator("[data-of=share]")).toContainText("Yes: ");
  await expect(page.locator("[data-of=global]")).toContainText("Asks you");
});

test("an answered list stays inside a narrow page with large text", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await page.addStyleTag({ content: "html { font-size: 200% !important; }" });
  await page.locator(".session").getByRole("button", { name: "Yes, save it" }).click();
  await page.getByRole("button", { name: "Yes, approve TST-12" }).click();
  await expect(page.locator("[data-of=rule]")).toContainText("Yes: the rule counts");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});

test("each question opens its answer and leaves the others as they are", async ({ page }) => {
  const rows = page.locator("#faq details");
  await expect(rows.first().getByRole("paragraph")).toBeVisible();
  for (const row of (await rows.all()).slice(1)) {
    await expect(row.getByRole("paragraph")).toBeHidden();
    await row.locator("summary").press("Enter");
    await expect(row.getByRole("paragraph")).toBeVisible();
  }
  await expect(rows.first().getByRole("paragraph")).toBeVisible();
});

test("a printed page shows every message, both files, all four lists and every answer", async ({ page }) => {
  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".agent-card .ledger")).toHaveCount(4);
  for (const part of [".stack > li", ".pane", ".agent-card .ledger", "#faq p"]) for (const each of await page.locator(part).all()) await expect(each).toBeVisible();
});

test("a question without advice receives nothing", async ({ page }) => {
  const received = page.locator(".gets").getByRole("status");
  await page.getByRole("radio", { name: "How do I remove a git worktree that still holds files?" }).check();
  await expect(received).toContainText("JRN-1 Remove a git worktree that still holds untracked files");
  await page.getByRole("radio", { name: "Rename this button to Save" }).check();
  await expect(received).toContainText("nothing");
});

test("the answers go into the prompt and stop at their limits", async ({ page }) => {
  const card = page.locator(".setup"), prompt = page.locator("#cmd-prompt");
  await expect(prompt).not.toContainText("My answers");
  await card.getByRole("button", { name: "Fewer briefs" }).click();
  await card.getByRole("button", { name: "Fewer days" }).click();
  await card.getByRole("switch", { name: "Look for a new release once a day" }).click();
  await expect(page.locator("#cmd-prompt")).toContainText("My answers: Import at 35 waiting briefs or after 2 days (48 hours). Turn off the daily check for a new release.");
  await card.getByRole("button", { name: "Fewer days" }).click();
  await expect(card.getByRole("button", { name: "Fewer days" })).toHaveAttribute("aria-disabled", "true");
  await card.getByRole("button", { name: "Fewer days" }).click({ force: true });
  await expect(prompt).toContainText("after 1 day (24 hours)");
});

test("OpenCode picks up the next step recorded by Codex", async ({ page }) => {
  const panel = page.locator("#handoff");
  await expect(panel.getByRole("heading", { name: "Pick up where you left off" })).toBeVisible();
  await expect(panel.locator("figure").first()).toContainText("WRK-12");
  const reply = panel.locator("details p");
  await expect(reply).toBeHidden();
  await panel.getByText("Continue WRK-12", { exact: true }).press("Enter");
  await expect(reply).toBeVisible();
  await expect(reply).toContainText("Codex");
  await expect(reply).toContainText("checkout test");
  await expect(reply).toContainText("fixed delay");
  await panel.getByText("Continue WRK-12", { exact: true }).press("Space");
  await expect(reply).toBeHidden();
});

test("choosing OpenCode also shows four agents in the drawings", async ({ page }) => {
  await page.locator(".begin").getByRole("radio", { name: "OpenCode" }).check();
  await expect(page.locator(".stage.whole, .stage .whole").first().locator(".st .term")).toHaveCount(4);
  await expect(page.locator("#shared .got")).toHaveCount(3);
  await expect(page.locator("#shared .opencode")).toHaveCount(1);
  await expect(page.locator(".rig .layer use[href*=opencode]")).toHaveCount(1);
});

test("the installer stays under the pointer when the agent changes", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.evaluate(() => document.fonts.ready);
  const picker = page.locator("#install .picker");
  await picker.evaluate(el => el.scrollIntoView({ block: "center" }));
  const top = (await picker.boundingBox()).y;
  for (const name of ["OpenCode", "Codex", "All four"]) {
    await picker.getByRole("radio", { name }).check();
    await expect.poll(async () => Math.abs((await picker.boundingBox()).y - top), { timeout: 1250 }).toBeLessThan(2);
  }
});

test("the setup link and the whole client card respond to a tap", async ({ page }) => {
  const link = page.locator(".begin .read a");
  expect((await link.boundingBox()).height).toBeGreaterThanOrEqual(44);
  const card = page.locator("[data-agent=opencode] .face");
  await card.click({ position: { x: 8, y: 8 } });
  await expect(card.getByRole("button")).toHaveAttribute("aria-pressed", "true");
  await page.locator("#handoff summary").click({ position: { x: 8, y: 12 } });
  await expect(page.locator("#handoff details p")).toBeVisible();
});
