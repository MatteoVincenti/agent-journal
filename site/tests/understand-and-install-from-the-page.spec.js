import { expect, test } from "@playwright/test";
import { hard, moves, outside, unreadable } from "./page.js";

const CODE = "https://github.com/MatteoVincenti/agent-journal";
const PROFILE = "https://www.matteovincenti.com/en/profile";
const DRAFT = "The journal suggests nothing: TST-12 is still a draft.";

/** Record what the page copies, without touching the clipboard of the computer. */
const record = (page, blocked = false) => page.addInitScript((refuse) => {
  const writeText = async (text) => {
    if (refuse) throw new Error("blocked");
    window.copied = text;
  };
  Object.defineProperty(navigator, "clipboard", { value: { writeText } });
}, blocked);

test("the first screen says what it is and shows the install command", async ({ page }) => {
  await page.goto("./");
  const logo = page.getByRole("banner").getByRole("img", { name: "Agent journal" });
  await expect(logo).toBeInViewport({ ratio: 1 });
  expect(await logo.evaluate((el) => el.naturalWidth)).toBeGreaterThan(0);
  await expect(page.getByRole("heading", { level: 1 })).toBeInViewport({ ratio: 1 });
  const lead = page.locator(".lead");
  await expect(lead).toContainText("Agent journal is a shared memory for Claude Code, Codex, GitHub Copilot CLI and OpenCode.");
  await expect(lead).toBeInViewport({ ratio: 1 });
  await expect(page.getByRole("button", { name: "Copy install command" })).toBeInViewport({ ratio: 1 });
  // On a small phone the last lines of the command are under the edge, and its button is above them.
  await expect(page.getByText("npx skills add").first()).toBeInViewport({ ratio: 0.5 });
});

test("the whole page moves when the visitor scrolls", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  // A drawing or a text that stays still while the rest moves looks like a page that does not scroll.
  const tops = () => page.evaluate(() => [...document.querySelectorAll("main .stage, main .panel, main .scene, main h3")].filter((el) => el.checkVisibility()).map((el) => Math.round(el.getBoundingClientRect().top + scrollY)));
  const before = await tops();
  for (const share of [0.1, 0.2, 0.3, 0.4]) {
    await page.evaluate((part) => scrollTo(0, document.body.scrollHeight * part), share);
    expect(await tops(), `${share * 100}% of the page`).toEqual(before);
  }
});

test("the lit label of the drawing keeps its colours under the pointer", async ({ page, isMobile }) => {
  test.skip(isMobile, "a phone has no pointer");
  await page.goto("./");
  for (const number of ["1", "2", "3", "4", "5"]) {
    const colours = await page.evaluate((number) => {
      const stage = [...document.querySelectorAll(".stage")].find((el) => el.checkVisibility()), label = stage.querySelector(`[data-tag="${number}"]`);
      label.style.transition = "none";
      const look = () => { stage.dataset.now = number; const { backgroundColor, color } = getComputedStyle(label); return backgroundColor + color; };
      const lit = look();
      label.classList.add("over");
      const over = look();
      label.classList.remove("over");
      return [lit, over];
    }, number);
    expect(colours[1], `label ${number}`).toBe(colours[0]);
  }
});

test("the line above each section crosses the whole page", async ({ page }) => {
  await page.goto("./");
  const short = await page.evaluate(() => [...document.querySelectorAll("main .step, main > section, .line .intro")].filter((el) => el.checkVisibility() && parseFloat(getComputedStyle(el).borderTopWidth) && Math.abs(el.getBoundingClientRect().width - document.documentElement.clientWidth) > 1).map((el) => el.id || el.className));
  expect(short).toEqual([]);
});

test("each link of the header stops at its section", async ({ page }) => {
  const menu = page.getByText("Menu", { exact: true });
  const places = { "How it works": "How it works", "What you can ask": "What you can ask", Limits: "Limits", FAQ: "Frequently asked questions", Contribute: "Contribute", Install: "Install it with one command and one prompt" };
  for (const [name, title] of Object.entries(places)) {
    await page.goto("./");
    // The button of the header stays outside the menu.
    if (name !== "Install" && await menu.isVisible()) await menu.click();
    await page.getByRole("banner").getByRole("link", { name: name === "Install" ? /^Install/ : name }).click();
    const heading = page.getByRole("heading", { name: title, exact: true });
    // A section that opens during the scroll would leave the heading at the bottom of the window.
    await expect.poll(() => heading.evaluate((el) => el.getBoundingClientRect().top / innerHeight), title).toBeLessThan(0.5);
    await expect(heading).toBeInViewport({ ratio: 1 });
  }
});

test("the opening leads to the whole prompt and to the answers that go into it", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("link", { name: "Read it and add your answers" }).click();
  await expect(page.getByRole("heading", { name: "Give this to your agent" })).toBeInViewport({ ratio: 1 });
  await expect(page.locator("#cmd-prompt")).toBeVisible();
  await expect(page.getByRole("group", { name: "Your answers, added to the prompt" })).toBeVisible();
});

test("each label of the drawing leads to its step", async ({ page }) => {
  await page.goto("./");
  const steps = { "An agent proposes a brief": "An agent proposes a brief", "The keeper files a note": "The keeper files a note", "The curator drafts a rule": "The curator drafts a rule", "You approve the rule": "You approve the rule", "Then every agent can find it": "Codex, later" };
  for (const [label, step] of Object.entries(steps)) {
    await page.goto("./");
    await page.getByRole("link", { name: label, exact: true }).click();
    await expect(page.getByRole("heading", { level: 3, name: step }).or(page.locator("figcaption", { hasText: step }))).toBeInViewport({ ratio: 1 });
  }
});

test("the rule reaches a later session only after the visitor approves it", async ({ page }) => {
  await page.goto("./#approve");
  const answer = page.getByRole("figure", { name: "Codex, later" }).getByRole("status");
  await expect(answer).toContainText(DRAFT);
  await page.getByRole("button", { name: "Yes, approve TST-12" }).click();
  await expect(answer).toContainText("TST-12 Wait for a ready signal", { timeout: 10_000 });
  await expect(page.getByText("Opens the rule: poll the port, then start the tests.")).toBeVisible();
  // The visitor sees the answer change without looking for it, on a phone too.
  await expect(answer).toBeInViewport({ ratio: 1 });
  await page.getByRole("button", { name: "Reset the demo" }).click();
  await expect(answer).toContainText(DRAFT);
});

test("each step shows its own picture before its turn and without motion", async ({ page }) => {
  // The sheets, the notes, the draft: what each drawing carries when nothing moves.
  const carried = () => page.evaluate(() => [...document.querySelectorAll(".step:not(.hero) .scene")].map((view) => [...view.querySelectorAll(".sheet, .note, .made")].some((el) => el.style.visibility === "visible")));
  await page.goto("./");
  expect(await carried()).toEqual([true, true, true, true]);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.reload();
  expect(await carried()).toEqual([true, true, true, true]);
});

test("the drawing starts in the first view of a low window, under the whole box with the two steps", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto("./");
  await expect(page.locator(".begin")).toBeInViewport({ ratio: 1 });
  await expect(page.getByRole("link", { name: "The keeper files a note" })).toBeInViewport({ ratio: 1 });
});

test("one ability opens at a time with its real command", async ({ page }) => {
  await page.goto("./");
  const abilities = page.locator("#ask");
  const review = abilities.getByText("journal.py review --tool"), purge = abilities.getByText("journal.py purge --project");
  await abilities.getByRole("button", { name: "Recheck after an upgrade" }).click();
  await expect(review).toBeVisible();
  await expect(purge).toBeHidden();
  await abilities.getByRole("button", { name: "Forget a project" }).click();
  await expect(purge).toBeVisible();
  await expect(review).toBeHidden();
  await expect(abilities.getByRole("button", { expanded: true })).toHaveCount(1);
});

test("the text of the ability that the visitor presses comes into view", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 640 });
  await page.goto("./");
  const title = page.locator("#ask").getByRole("button", { name: "Forget a project" });
  // The window ends just under the title, so its text is out of sight.
  await title.evaluate((el) => scrollTo({ top: el.getBoundingClientRect().bottom + scrollY - innerHeight + 40, behavior: "instant" }));
  await title.click();
  await expect(page.locator("#ask").getByText("The first run is a rehearsal.")).toBeInViewport({ ratio: 1 });
  await expect(title).toBeInViewport({ ratio: 1 });
});

test("the title that the visitor presses stays in view", async ({ page }) => {
  await page.goto("./");
  for (const name of ["Recheck after an upgrade", "Find advice", "Forget a project"]) {
    const title = page.locator("#ask").getByRole("button", { name });
    await title.scrollIntoViewIfNeeded();
    await title.click();
    await expect(title, name).toBeInViewport({ ratio: 1 });
  }
});

test("the keyboard opens an ability with Enter and not by passing over it", async ({ page, browserName }) => {
  await page.goto("./");
  const titles = page.locator("#ask").locator("h3 button");
  // The page stays still while the keyboard goes through the titles.
  await titles.first().focus();
  for (let i = 0; i < 12; i += 1) {
    await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
    const reached = await page.evaluateHandle(() => document.activeElement);
    if (!(await reached.evaluate((el) => el.closest("#ask")))) return;
    const title = await reached.evaluate((el) => el.matches("h3 button"));
    if (title) { expect(await reached.getAttribute("aria-expanded")).toBe("false"); await page.keyboard.press("Enter"); }
    if (title) await expect.poll(() => reached.getAttribute("aria-expanded")).toBe("true");
    await expect.poll(() => reached.evaluate((el) => { const box = el.getBoundingClientRect(); return box.top >= 0 && box.bottom <= innerHeight; }), await reached.textContent()).toBe(true);
  }
});

test("the keyboard keeps each row of the folder in view on the way back", async ({ page, browserName }) => {
  await page.goto("./");
  const rows = page.locator("#files").locator(".tree button");
  await rows.last().focus();
  for (let i = await rows.count() - 1; i >= 0; i -= 1) {
    const row = rows.nth(i);
    await expect(row).toBeFocused();
    // The drawing stays at the top of a small screen, so a row can be in the window and still be covered.
    await expect.poll(() => row.evaluate((el) => { const box = el.getBoundingClientRect(); return el.contains(document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2)); }), await row.textContent()).toBe(true);
    // The whole row, with its description, and not only its name.
    await expect.poll(() => row.evaluate((el) => { const box = el.closest("div").getBoundingClientRect(); return box.top >= 0 && box.bottom <= innerHeight; }), await row.textContent()).toBe(true);
    await page.keyboard.press(browserName === "webkit" ? "Alt+Shift+Tab" : "Shift+Tab");
  }
});

test("the menu closes when the focus leaves it", async ({ page, browserName }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./");
  await page.getByText("Menu", { exact: true }).click();
  const last = page.locator(".menu a").last();
  await last.focus();
  await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
  await expect(last).toBeHidden();
});

test("the link to the Python check opens the part that holds it", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("link", { name: "check yours" }).click();
  await expect(page.getByRole("button", { name: "Copy the Python check" })).toBeInViewport({ ratio: 1 });
  // An address that somebody shares opens the same part.
  await page.goto("about:blank");
  await page.goto("./#python");
  await expect(page.getByRole("button", { name: "Copy the Python check" })).toBeInViewport({ ratio: 1 });
});

test("the opening links OpenCode users to a tagged installation", async ({ page }) => {
  await page.goto("./");
  const version = await page.locator("footer dd [data-fact=version]").textContent();
  await page.locator(".lead").getByRole("link", { name: "OpenCode" }).click();
  for (const area of [".begin", "#install"]) {
    await expect(page.locator(area).getByRole("radio", { name: "OpenCode" })).toBeChecked();
    await expect(page.locator(area).locator(".one").first()).toHaveText(`git clone --depth 1 --branch v${version} ${CODE}`);
  }
  const setup = page.locator("#install").getByRole("link", { name: "clone the release with Git" });
  await expect(setup).toBeInViewport();
  await expect(setup).toHaveAttribute("href", `${CODE}/blob/v${version}/skills/journal/SETUP.md#step-2-get-the-files`);
  await expect(page.locator("#install").getByRole("link", { name: "OpenCode setup" })).toHaveAttribute("href", `${CODE}/blob/v${version}/skills/journal/SETUP.md#opencode`);
});

test("the OpenCode link opens the answer with the setup guide for this release", async ({ page }) => {
  await page.goto("./");
  const version = await page.locator("footer dd [data-fact=version]").textContent();
  const answer = page.locator("#opencode").getByRole("paragraph");
  await expect(answer).toBeHidden();
  await page.locator("#agents").getByRole("link", { name: /OpenCode/ }).click();
  await expect(answer).toBeInViewport();
  await expect(answer).toContainText("~/.agents/skills/journal");
  await expect(answer).toContainText("2.7.0 and 1.19.6");
  await expect(answer).toContainText("current turn");
  await expect(answer.getByRole("link", { name: "OpenCode setup" })).toHaveAttribute("href", `${CODE}/blob/v${version}/skills/journal/SETUP.md#opencode`);
});

test("a row of the folder shows its file at the same time", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  const row = page.locator("#files").getByRole("button", { name: "wiki/guidelines/" });
  await row.scrollIntoViewIfNeeded();
  await row.click();
  await expect(row).toBeInViewport({ ratio: 1 });
  await expect(page.locator(".ring .file.up")).toBeInViewport({ ratio: 0.9 });
});

test("each row of the folder can be chosen with the keyboard", async ({ page }) => {
  await page.goto("./");
  const row = page.locator("#files").getByRole("button", { name: "raw/" });
  await row.focus();
  await expect(page.locator(".tree > .on")).toHaveText(/raw\//);
});

test("the commands and the prompts can be copied", async ({ page }) => {
  await record(page);
  await page.goto("./");
  await page.getByText("Update a journal you already have").click();
  await page.getByText("Remove it", { exact: true }).click();
  await page.getByText("If something does not work").click();
  const texts = {
    "Copy install command": /^npx skills add MatteoVincenti\/agent-journal@v\d+\.\d+\.\d+ --skill journal -g -a claude-code -a codex -a github-copilot$/,
    "Copy the command": /^npx skills add MatteoVincenti\/agent-journal@v\d+\.\d+\.\d+ --skill journal -g -a claude-code -a codex -a github-copilot$/,
    "Copy prompt for the agent": /^Set up a development journal[^]+step 7\.$/,
    "Copy the Python check": /^python3 -c "import sqlite3; [^]+print\('ok'\)"$/,
    "Copy the setup prompt": /^Set up a development journal[^]+step 7\.$/,
    "Copy the update command": /^npx skills add MatteoVincenti\/agent-journal@v\d+\.\d+\.\d+ --skill journal -g -a claude-code -a codex -a github-copilot$/,
    "Copy the update prompt": /^I installed the new skill[^]+$/,
    "Copy the removal prompt": /^Read ~\/\.agents\/skills\/journal\/SETUP\.md and follow "Remove it"\.[^]+$/,
  };
  for (const [name, text] of Object.entries(texts)) {
    await page.getByRole("button", { name, exact: true }).click();
    await expect(page.getByText("Copied to the clipboard")).toBeAttached();
    expect(await page.evaluate(() => window.copied)).toMatch(text);
  }
});

test("a second copy keeps its own message", async ({ page }) => {
  await record(page);
  await page.clock.install();
  await page.goto("./");
  await page.getByRole("button", { name: "Copy install command" }).click();
  await page.clock.runFor(2000);
  await page.getByRole("button", { name: "Copy prompt for the agent" }).click();
  // The message of the first copy would leave now.
  await page.clock.runFor(1000);
  await expect(page.getByText("Copied to the clipboard")).toBeAttached();
  await page.clock.runFor(2000);
  await expect(page.getByText("Copied to the clipboard")).not.toBeAttached();
});

test("a blocked copy of the prompt from the opening shows the prompt, selected", async ({ page }) => {
  await record(page, true);
  await page.goto("./");
  await page.getByRole("button", { name: "Copy prompt for the agent" }).click();
  await expect(page.getByText("Not copied: the browser refused.")).toBeInViewport({ ratio: 1 });
  expect(await page.evaluate(() => getSelection().toString())).toContain("Finish with the report");
  expect(await page.evaluate(() => getSelection().anchorNode.parentElement.closest("#prompt") !== null)).toBe(true);
});

test("the notice on permissions stands beside the first command", async ({ page }) => {
  await page.goto("./");
  const notice = page.locator(".start").getByRole("link", { name: "read its files first" });
  await expect(notice).toHaveAttribute("href", new RegExp(`^${CODE}/tree/v\\d+\\.\\d+\\.\\d+/skills/journal$`));
  // The click fails if the drawing lies over the link.
  await notice.click({ trial: true });
});

test("a row of the folder marks every file of its kind", async ({ page }) => {
  await page.goto("./");
  for (const [row, files] of [["wiki/entries/", 3], ["raw/", 1], ["tools/journal.py", 0]]) {
    await page.locator("#files").getByRole("button", { name: row }).click();
    await expect(page.locator(".ring .same")).toHaveCount(files);
    await expect(page.locator(".tree > .at")).toContainText(row);
  }
  await expect(page.locator(".ring")).toHaveClass(/tool/);
});

test("only one row of the folder is pressed when the pointer and the keyboard are on two rows", async ({ page, isMobile }) => {
  test.skip(isMobile, "A phone has no pointer that hovers.");
  await page.goto("./");
  const rows = page.locator("#files").locator(".tree button"), pressed = page.locator("#files").getByRole("button", { pressed: true });
  await rows.first().focus();
  await expect(pressed).toHaveText("inbox/");
  await rows.nth(3).hover();
  await expect(pressed).toHaveText("raw/");
  await page.locator("#files h2").hover();
  await expect(pressed).toHaveText("inbox/");
});

test("a blocked copy selects the text and says so", async ({ context }) => {
  // The button names the keys, and "Ctrl+C" is longer than "⌘C".
  for (const platform of ["MacIntel", "Linux x86_64"]) {
    const page = await context.newPage();
    await record(page, true);
    await page.addInitScript((value) => Object.defineProperty(Navigator.prototype, "platform", { get: () => value }), platform);
    await page.goto("./");
    for (const name of ["Copy install command", "Copy the command"]) {
      const button = page.getByRole("button", { name, exact: true }), before = await button.evaluate((el) => el.offsetWidth);
      await button.click();
      expect(await page.locator(".solid.refused").evaluate((el) => el.offsetWidth), "the button keeps its width").toBe(before);
      await expect(page.getByText("The browser refused to copy. The text is selected")).toBeAttached();
      await expect(page.getByText("Not copied: the browser refused.")).toBeInViewport({ ratio: 1 });
      expect(await page.evaluate(() => getSelection().toString())).toContain("npx skills add");
      // The selected text is the one next to the button that the visitor pressed.
      expect(await page.evaluate(() => { const box = getSelection().getRangeAt(0).getBoundingClientRect(); return box.top >= 0 && box.bottom <= innerHeight; }), name).toBe(true);
    }
  }
});

test("each choice of the agents changes every copy of the command", async ({ page }) => {
  await record(page);
  await page.goto("./");
  const box = page.locator(".begin"), top = await page.locator(".stage:visible").evaluate((el) => el.offsetTop);
  // Claude Code alone needs the link: without it the installer copies the skill into a folder where the setup does not look.
  const agents = { "Claude Code": "-a claude-code --symlink", "Codex": "-a codex", "Copilot CLI": "-a github-copilot", "All four": "-a claude-code -a codex -a github-copilot" };
  for (const [name, options] of Object.entries(agents)) {
    await box.getByRole("radio", { name }).check();
    await expect(page.locator("#install").getByRole("radio", { name })).toBeChecked();
    for (const id of ["cmd-first", "cmd-install", "cmd-again"]) expect(await page.locator(`#${id}`).textContent(), id).toMatch(new RegExp(`^npx skills add MatteoVincenti/agent-journal@v\\d+\\.\\d+\\.\\d+ --skill journal -g ${options}$`));
    await page.getByRole("button", { name: "Copy install command" }).click();
    expect(await page.evaluate(() => window.copied)).toBe(await page.locator("#cmd-first").textContent());
  }
  await page.locator("#install").getByRole("radio", { name: "Codex" }).check();
  await expect(box.getByRole("radio", { name: "Codex" })).toBeChecked();
  expect(await page.locator(".stage:visible").evaluate((el) => el.offsetTop), "the drawing keeps its place").toBe(top);
});

test("choosing OpenCode copies the tagged Git command and the prompts for the clone", async ({ page }) => {
  await record(page);
  await page.goto("./");
  const opening = page.locator(".begin"), install = page.locator("#install");
  const version = await page.locator("footer dd [data-fact=version]").textContent();
  const clone = `git clone --depth 1 --branch v${version} ${CODE}`;
  const guide = "agent-journal/skills/journal/SETUP.md";
  await expect(opening.getByRole("radio", { name: "All four" })).toBeChecked();
  await opening.getByRole("radio", { name: "OpenCode" }).check();
  await expect(install.getByRole("radio", { name: "OpenCode" })).toBeChecked();
  await page.getByText("Update a journal you already have").click();
  for (const id of ["cmd-first", "cmd-install", "cmd-again"]) expect(await page.locator(`#${id}`).textContent(), id).toBe(clone);
  for (const id of ["cmd-prompt", "cmd-update"]) await expect(page.locator(`#${id}`)).toContainText(guide);
  for (const [name, id] of [
    ["Copy install command", "cmd-first"],
    ["Copy prompt for the agent", "cmd-prompt"],
    ["Copy the command", "cmd-install"],
    ["Copy the setup prompt", "cmd-prompt"],
    ["Copy the update command", "cmd-again"],
    ["Copy the update prompt", "cmd-update"],
  ]) {
    await page.evaluate(() => { window.copied = null; });
    await page.getByRole("button", { name, exact: true }).click();
    const copied = await page.evaluate(() => window.copied);
    expect(copied, name).toBe(await page.locator(`#${id}`).textContent());
    expect(copied, name).not.toContain("-a opencode");
  }
});

test("switching from OpenCode to Codex restores the installer and its prompts", async ({ page }) => {
  await page.goto("./");
  const opening = page.locator(".begin"), install = page.locator("#install");
  const version = await page.locator("footer dd [data-fact=version]").textContent();
  await opening.getByRole("radio", { name: "Codex" }).check();
  const setup = await page.locator("#cmd-prompt").textContent(), update = await page.locator("#cmd-update").textContent();
  await install.getByRole("radio", { name: "OpenCode" }).check();
  await expect(opening.getByRole("radio", { name: "OpenCode" })).toBeChecked();
  await expect(page.locator("#cmd-first")).toContainText("git clone");
  await install.getByRole("radio", { name: "Codex" }).check();
  await expect(opening.getByRole("radio", { name: "Codex" })).toBeChecked();
  for (const id of ["cmd-first", "cmd-install", "cmd-again"]) {
    await expect(page.locator(`#${id}`)).toHaveText(`npx skills add MatteoVincenti/agent-journal@v${version} --skill journal -g -a codex`);
  }
  await expect(page.locator("#cmd-prompt")).toHaveText(setup);
  await expect(page.locator("#cmd-update")).toHaveText(update);
});

test("the arrows of the keyboard choose the agent", async ({ page }) => {
  await page.goto("./");
  await page.locator(".begin").getByRole("radio", { name: "All four" }).focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.locator(".begin").getByRole("radio", { name: "Claude Code" })).toBeFocused();
  await expect(page.locator("#cmd-first")).toContainText("--symlink");
});

async function checkAnswer(page, id, section, phrases) {
  const row = page.locator(`#faq #${id}`);
  await row.locator("summary").click();
  const summary = await (await page.request.get("./llms.txt")).text();
  for (const phrase of phrases) {
    await expect(row.getByText(phrase)).toBeVisible();
    expect(summary).toContain(phrase);
  }
  const link = await row.getByRole("link").getAttribute("href");
  expect(link).toContain(`/README.md#${section}`);
  expect(summary).toContain(link);
}

test("a visitor can check the sources of a conclusion and review conflicting notes", async ({ page }) => {
  await page.goto("./");
  const ask = page.locator("#ask");
  await ask.getByRole("button", { name: "Recheck after an upgrade" }).click();
  await expect(ask.getByText("review --questions", { exact: true })).toBeVisible();
  await ask.getByRole("button", { name: "Find advice" }).click();
  await expect(ask.getByText("If a conclusion depends")).toBeVisible();
  await checkAnswer(page, "research", "reuse-a-conclusion", ["both source IDs and their versions"]);
  await checkAnswer(page, "review-questions", "choose-what-to-check-next", [
    "checks for missing evidence", "matching conditions", "opposing English instructions",
    "Decision marked Observed", "counts it separately", "Conflicts stay in the main report",
    "review --questions --owner-decisions", "later decision",
    "20 checks by default", "--offset 20", "--limit 5", "--all --json",
  ]);
});

test("a visitor can trace a reported failure to the original brief", async ({ page }) => {
  await page.goto("./");
  const ask = page.locator("#ask");
  await ask.getByRole("button", { name: "Recheck after an upgrade" }).click();
  await expect(ask.getByText("review --applications", { exact: true })).toBeVisible();
  await checkAnswer(page, "review-applications", "review-the-evidence", [
    "review --applications", "failures first", "suggested dates", "receipt IDs", "never changes a note or approves a rule",
  ]);
});

test("the page names the release, the limits and the ways to contribute", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByRole("contentinfo")).toContainText(/\d+\.\d+\.\d+, \d{1,2} [A-Z][a-z]+ \d{4}/);
  await expect(page.getByRole("contentinfo").getByRole("link", { name: /^Install/ })).toHaveAttribute("href", "#install");
  const signature = page.getByRole("contentinfo").getByRole("link", { name: "Matteo Vincenti" });
  await expect(signature).toHaveAttribute("href", PROFILE);
  await expect(signature).toHaveAttribute("rel", "author");
  await expect(page.locator("#contribute").getByRole("link", { name: "Matteo Vincenti" })).toHaveAttribute("href", PROFILE);
  await expect(page.locator("#limits").getByRole("listitem")).toHaveCount(5);
  await expect(page.getByText("The benefit for your work has not been measured.")).toBeVisible();
  await expect(page.locator("#faq").getByRole("heading", { level: 3 })).toHaveCount(13);
  const ways = { "Report a problem": "/issues/new/choose", "Fix something small": "/blob/main/CONTRIBUTING.md", "Change something large": "/issues", "Report a vulnerability": "/blob/main/SECURITY.md" };
  for (const [name, path] of Object.entries(ways)) await expect(page.locator("#contribute").getByRole("link", { name })).toHaveAttribute("href", CODE + path);
});

test("one button at the end of the page stops everything that moves and starts it again", async ({ page }) => {
  await page.goto("./");
  await expect.poll(() => moves(page)).toBe(true);
  await page.getByRole("contentinfo").getByRole("button", { name: "Pause the motion" }).click();
  for (const place of ["#main", "#files"]) {
    await page.locator(place).evaluate((el) => el.scrollIntoView({ behavior: "instant" }));
    await expect.poll(() => moves(page), place).toBe(false);
  }
  await page.getByRole("button", { name: "Play the motion" }).click();
  await page.locator("#main").evaluate((el) => el.scrollIntoView({ behavior: "instant" }));
  await expect.poll(() => moves(page)).toBe(true);
});

test("a paused page is still paused at the next visit", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "Pause the motion" }).click();
  await page.reload();
  await expect(page.getByRole("button", { name: "Play the motion" })).toBeVisible();
  await expect.poll(() => moves(page)).toBe(false);
  await page.getByRole("button", { name: "Play the motion" }).click();
  await page.reload();
  await expect(page.getByRole("button", { name: "Pause the motion" })).toBeVisible();
});

test("nothing moves when the device asks for less motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  await expect(page.getByRole("button", { name: "Pause the motion" })).toBeHidden();
  for (const place of ["#how", "#curator", "#ask", "#files", "#install", "#limits"]) {
    await page.locator(place).scrollIntoViewIfNeeded();
    expect(await moves(page), place).toBe(false);
  }
  await page.getByRole("button", { name: "Yes, approve TST-12" }).click();
  await expect(page.getByText("Opens the rule: poll the port, then start the tests.")).toBeVisible();
});

test("a failed script request leaves the complete static page", async ({ page }) => {
  await page.route("**/page.js", (route) => route.abort());
  await page.goto("./");
  await expect(page.getByRole("radio", { name: "All four" })).toHaveCount(0);
  await expect(page.getByRole("button", { name: /copy|approve|pause/i })).toHaveCount(0);
  await expect(page.locator("#cmd-first")).toContainText("-a claude-code -a codex -a github-copilot");
  await expect(page.locator("#install").getByRole("link", { name: "OpenCode setup" })).toBeVisible();
  await expect(page.locator("#agents .ledger:visible")).toHaveCount(4);
  const panes = page.locator(".pane");
  await expect(page.locator(".pane:visible")).toHaveCount(2);
  const [first, second] = await panes.evaluateAll((items) => items.map((item) => item.getBoundingClientRect()));
  expect(first.bottom).toBeLessThanOrEqual(second.top);
});

test("install controls start even without the :has selector", async ({ page }) => {
  await page.addInitScript(() => {
    for (const prototype of [Document.prototype, Element.prototype]) {
      const query = prototype.querySelectorAll;
      prototype.querySelectorAll = function (selector) {
        if (selector.includes(":has(")) throw new DOMException("Unsupported selector", "SyntaxError");
        return query.call(this, selector);
      };
    }
  });
  await page.goto("./");
  await page.locator(".begin").getByRole("radio", { name: "OpenCode" }).check();
  await expect(page.locator("#cmd-first")).toContainText("git clone");
  await expect(page.locator("#cmd-install")).toContainText("git clone");
});

test("the overwrite warning precedes both installer commands and opens the update steps", async ({ page }) => {
  await page.goto("./");
  for (const [section, command] of [[".start", "#cmd-first"], ["#install", "#cmd-install"]]) {
    const warning = page.locator(section).locator(".update-note");
    await expect(warning).toContainText("npx replaces the skill folder");
    expect((await warning.boundingBox()).y).toBeLessThan((await page.locator(command).boundingBox()).y);
    await warning.getByRole("link").click();
    await expect(page.locator("#cmd-again")).toBeVisible();
    await page.locator("#update").click();
  }
  await page.evaluate(() => { scrollTo(0, 0); });
  const picker = page.locator(".begin .picker");
  const top = () => picker.evaluate((el) => el.getBoundingClientRect().top + scrollY);
  const initial = await top();
  await picker.getByRole("radio", { name: "OpenCode" }).check();
  await expect(page.locator(".update-note [data-npx]:visible")).toHaveCount(0);
  await expect(page.locator(".update-note [data-git]:visible")).toHaveCount(2);
  expect(Math.abs(await top() - initial)).toBeLessThan(2);
  await picker.getByRole("radio", { name: "Codex" }).check();
  await expect(page.locator(".update-note [data-npx]:visible")).toHaveCount(2);
});

test.describe("without JavaScript", () => {
  test.use({ javaScriptEnabled: false });

  test("the page is complete without JavaScript", async ({ page }) => {
    await page.goto("./");
    for (const name of ["An agent proposes a brief", "The keeper files a note", "The curator drafts a rule", "You approve the rule"]) await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
    for (const command of ["find git worktree", "review --tool", "purge --project"]) await expect(page.locator("#ask").getByText(`journal.py ${command}`)).toBeVisible();
    await expect(page.locator("#cmd-prompt")).toBeVisible();
    // The first command covers all three installer options. OpenCode also has a Git route.
    await expect(page.locator("#cmd-first")).toContainText("-a claude-code -a codex -a github-copilot");
    await expect(page.getByRole("radio", { name: "All four" })).toHaveCount(0);
    await expect(page.locator("#agents [data-agent=opencode] .ledger")).toBeVisible();
    await expect(page.locator("#install").getByRole("link", { name: "OpenCode setup" })).toBeVisible();
    await expect(page.getByRole("button", { name: /copy|approve|pause/i })).toHaveCount(0);
  });
});

// Between two common sizes a line can break in another place, so the test goes through all of them, from a watch to an 8K screen.
const WIDTHS = [...Array.from({ length: 146 }, (_, i) => 240 + 8 * i), 1536, 1728, 1920, 2560, 3440, 3840, 5120, 7680];

test("the page fits every width without scrolling sideways", async ({ page }) => {
  test.slow();
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  const wrong = {};
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 800 });
    const found = [...await outside(page, width), ...await unreadable(page)];
    if (found.length) wrong[width] = found;
  }
  expect(wrong).toEqual({});
});

test("the page grows on a screen larger than 2560 by 1440", async ({ page }) => {
  const share = () => page.getByRole("heading", { level: 1 }).evaluate((el) => el.offsetWidth / innerWidth);
  await page.setViewportSize({ width: 2560, height: 1440 });
  await page.goto("./");
  // The title rises into its place. On the way its lines stand over the text below.
  await page.getByRole("heading", { level: 1 }).evaluate((el) => Promise.all(el.getAnimations({ subtree: true }).map((one) => one.finished)));
  const usual = await share();
  for (const [width, height] of [[3840, 2160], [5120, 2880]]) {
    await page.setViewportSize({ width, height });
    expect(await share(), `${width} pixels`).toBeCloseTo(usual, 1);
    await expect(page.locator(".plant").first()).toBeInViewport({ ratio: 1 });
    expect([...await outside(page, width), ...await unreadable(page)]).toEqual([]);
  }
  // A wide and low window has no room for larger text.
  await page.setViewportSize({ width: 5120, height: 1440 });
  await expect(page.locator("html")).toHaveCSS("font-size", "16px");
});

test("a finger finds every control on a phone and on a tablet", async ({ page, hasTouch }) => {
  test.skip(!hasTouch, "a mouse is more precise than a finger");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  for (const [width, height] of [[240, 640], [280, 653], [320, 568], [390, 844], [844, 390], [820, 1180], [1180, 820], [1366, 1024]]) {
    await page.setViewportSize({ width, height });
    // Right after a resize WebKit can still report the header where it was.
    await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
    expect(await hard(page), `${width} by ${height} pixels`).toEqual([]);
  }
});

test("text with wider spacing stays readable", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./");
  // The values of WCAG 2.2, criterion 1.4.12.
  await page.addStyleTag({ content: "* { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; } p { margin-bottom: 2em !important; }" });
  for (const width of [320, 344, 360, 390, 768, 1024, 1280, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    expect([...await outside(page, width), ...await unreadable(page)], `${width} pixels`).toEqual([]);
  }
});

test("text twice as large stays inside the page", async ({ page }) => {
  await page.goto("./");
  await page.addStyleTag({ content: ":root { font-size: 200% }" });
  for (const width of [320, 390, 834, 1280, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    expect(await outside(page, width), `${width} pixels`).toEqual([]);
  }
});

test("the header stays on one line", async ({ page }) => {
  await page.goto("./");
  for (const width of [320, 360, 390, 600, 710, 750, 800, 860, 980, 1000, 1024, 1130, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    expect(await page.getByRole("banner").evaluate((el) => el.offsetHeight), `${width} pixels`).toBeLessThanOrEqual(65);
  }
});

test("the keyboard reaches every control in the order of the page", async ({ page, browserName }) => {
  await page.goto("./");
  const count = await page.evaluate(() => {
    // The text of an ability shows only while its title is chosen, so its button is not in the list.
    window.controls = [...document.querySelectorAll("a[href], button, summary, input:not([type=radio]:not(:checked)), [role=tabpanel]")].filter((el) => el.tabIndex >= 0 && el.checkVisibility({ visibilityProperty: true }) && !el.closest(".more"));
    return window.controls.length;
  });
  expect(count).toBeGreaterThan(20);
  let before = null;
  for (let i = 0; i < count; i += 1) {
    // Safari skips the links with Tab alone.
    await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
    let [reached, name, extra] = await page.evaluate(() => { const el = document.activeElement; return [window.controls.indexOf(el), el.textContent.trim().slice(0, 40), !!el.closest(".more")]; });
    if (extra) {
      expect(before, "the button follows its title").toBe(i - 1);
      await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
      [reached, name] = await page.evaluate(() => [window.controls.indexOf(document.activeElement), document.activeElement.textContent.trim().slice(0, 40)]);
    }
    before = reached;
    expect(reached, `control ${i} is "${name}"`).toBe(i);
  }
});

test("the keyboard can jump over the drawing", async ({ page }) => {
  await page.goto("./");
  const jump = page.getByRole("link", { name: "Skip the drawing" });
  await jump.focus();
  await expect(jump).toBeInViewport({ ratio: 1 });
  // It is on top of what surrounds it, so the visitor sees where the focus is.
  expect(await jump.evaluate((el) => { const box = el.getBoundingClientRect(); return el === document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2); })).toBe(true);
  await jump.press("Enter");
  await expect(page.getByRole("heading", { name: "How it works", exact: true })).toBeInViewport({ ratio: 1 });
});

test("a link works while the page still scrolls to it", async ({ page }) => {
  await page.goto("./");
  for (const wait of [0, 60, 120, 180, 240, 300]) {
    await page.evaluate(() => { document.activeElement.blur(); scrollTo({ top: 0, behavior: "instant" }); });
    await page.getByRole("link", { name: "Skip the drawing" }).focus();
    // The time after which the visitor presses Enter is the condition under test.
    await page.waitForTimeout(wait);
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { name: "How it works", exact: true }), `${wait} ms`).toBeInViewport({ ratio: 1 });
  }
});

test("no request leaves the site or fails", async ({ page, baseURL }) => {
  const wrong = [];
  page.on("request", (request) => {
    if (!request.url().startsWith(baseURL) && !request.url().startsWith("data:")) wrong.push(request.url());
  });
  page.on("requestfailed", (request) => wrong.push(request.url()));
  page.on("response", (response) => {
    if (response.status() >= 400) wrong.push(response.url());
  });
  page.on("pageerror", (error) => wrong.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") wrong.push(message.text());
  });
  await page.goto("./");
  for (const title of await page.getByRole("heading", { level: 2 }).all()) await title.scrollIntoViewIfNeeded();
  await expect(page.getByRole("contentinfo")).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  expect(wrong).toEqual([]);
});

test("the address that people share leads to the page and its image", async ({ page }) => {
  await page.goto("./");
  const head = await page.evaluate(() => {
    const read = (query, name = "content") => document.querySelector(query)?.getAttribute(name);
    return {
      home: read('link[rel="canonical"]', "href"),
      address: read('meta[property="og:url"]'),
      image: read('meta[property="og:image"]'),
      texts: ['meta[name="description"]', 'meta[property="og:title"]', 'meta[property="og:description"]', 'meta[property="og:image:alt"]'].map((query) => read(query)),
      nodes: JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)["@graph"],
      lost: [...document.querySelectorAll('a[href^="#"]')].map((link) => link.hash.slice(1)).filter((id) => !document.getElementById(id)),
    };
  });
  expect(head.address).toBe(head.home);
  await expect(page.locator('meta[property="og:image:alt"]')).toHaveAttribute("content", /Four agents/);
  expect(head.texts.filter((text) => !text)).toEqual([]);
  const author = { "@id": "https://www.matteovincenti.com/#person" };
  expect(head.nodes).toHaveLength(4);
  expect(head.nodes).toEqual(expect.arrayContaining([
    expect.objectContaining({ "@type": "WebPage", url: head.home }),
    expect.objectContaining({ "@type": "Person", ...author, name: "Matteo Vincenti", url: PROFILE, sameAs: ["https://github.com/MatteoVincenti"] }),
    expect.objectContaining({ "@type": "SoftwareApplication", author, sameAs: CODE }),
    expect.objectContaining({ "@type": "SoftwareSourceCode", author, codeRepository: CODE }),
  ]));
  expect(head.lost).toEqual([]);
  expect(head.image.startsWith(head.home)).toBe(true);
  const image = await page.request.get(`./${head.image.slice(head.home.length)}`);
  expect(image.headers()["content-type"]).toBe("image/png");
  const picture = await image.body();
  expect([picture.readUInt32BE(16), picture.readUInt32BE(20)]).toEqual([1200, 630]);
  const { dateModified } = head.nodes.find((node) => node["@type"] === "SoftwareApplication");
  expect(dateModified).toMatch(/^\d{4}-\d\d-\d\d$/);
  for (const name of ["sitemap.xml", "sitemap-agent-journal.xml"]) {
    const sitemap = await page.request.get(`./${name}`);
    expect(sitemap.headers()["content-type"]).toContain("xml");
    expect(await sitemap.text()).toContain(`<loc>${head.home}</loc><lastmod>${dateModified}</lastmod>`);
  }
  const summary = await (await page.request.get("./llms.txt")).text();
  const beforeCommand = summary.split("```bash")[0];
  for (const text of ["SQLite FTS5", "Node.js", "replaces the whole folder", "#update-it"]) expect(beforeCommand).toContain(text);
  expect(summary).toMatch(/^# Agent journal\n/);
  expect(summary).toContain(`[Matteo Vincenti](${PROFILE})`);
});

test("the icon can be seen in a light and in a dark tab and has a size for the home screen", async ({ page }) => {
  await page.goto("./");
  const icons = await page.locator('link[rel="icon"], link[rel="apple-touch-icon"]').evaluateAll((links) => links.map((link) => link.getAttribute("href")));
  expect(icons).toEqual(["icon.png", "icon.svg", "touch-icon.png"]);
  for (const [name, size] of [["icon.png", 96], ["touch-icon.png", 180]]) {
    const picture = await (await page.request.get(`./${name}`)).body();
    expect([picture.readUInt32BE(16), picture.readUInt32BE(20)], name).toEqual([size, size]);
  }
  // Sample inside the spine and the yellow sheet, away from the sloping edges.
  for (const [colorScheme, spine] of [["light", [23, 24, 28, 255]], ["dark", [252, 252, 252, 255]]]) {
    await page.emulateMedia({ colorScheme });
    expect(await page.evaluate(async (scheme) => {
      const image = new Image(), context = Object.assign(document.createElement("canvas"), { width: 16, height: 16 }).getContext("2d");
      image.src = `icon.svg?${scheme}`;
      await image.decode();
      context.drawImage(image, 0, 0, 16, 16);
      const pixel = (x, y) => Array.from(context.getImageData(x, y, 1, 1).data);
      return [pixel(1, 6), pixel(8, 4)];
    }, colorScheme), colorScheme).toEqual([spine, [255, 200, 20, 255]]);
  }
});

test("a missing address shows the page of the project", async ({ page, baseURL }) => {
  const answer = await page.goto("missing/page");
  expect(answer.status()).toBe(404);
  await expect(page.getByRole("link", { name: "Skip to the content" })).toHaveAttribute("href", "#main");
  await expect(page.getByRole("heading", { level: 1, name: "Page not found" })).toBeVisible();
  await expect(page.locator("body")).toHaveCSS("background-color", "rgb(252, 252, 252)");
  await page.getByRole("link", { name: "Open the first page" }).click();
  await expect(page).toHaveURL(baseURL);
});

test("the selected OpenCode prompt survives a resize after copying is blocked", async ({ page }) => {
  await record(page, true);
  await page.goto("./");
  await page.locator(".begin").getByRole("radio", { name: "OpenCode" }).check();
  await page.getByRole("button", { name: "Copy prompt for the agent" }).click();
  const selected = () => page.evaluate(() => getSelection().toString());
  const text = await selected();
  expect(text).toContain("agent-journal/skills/journal/SETUP.md");
  const { width, height } = page.viewportSize();
  await page.setViewportSize({ width: width - 30, height });
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  expect(await selected()).toBe(text);
});
