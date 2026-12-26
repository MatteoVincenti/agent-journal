/* What several tests need to know about the page */

/** True if a drawing changes or an animation runs during the next frames. A scroll may first replace one still picture with another. */
export const moves = (page) => page.evaluate(async () => {
  const look = () => [...document.querySelectorAll("svg [style], svg [transform]")].map((el) => el.style.cssText + el.getAttribute("transform")).join();
  const frame = () => new Promise(requestAnimationFrame);
  await frame();
  await frame();
  const first = look();
  for (let i = 0; i < 40; i += 1) {
    await frame();
    if (look() !== first || document.getAnimations().some((one) => one.playState === "running")) return true;
  }
  return false;
});

/** The words and controls that leave the window on one side. The drawings may cross the margins. */
export const outside = (page, width) => page.evaluate((limit) => {
  const wrong = [...document.querySelectorAll("h1, h2, h3, p, dt, dd, li, a, button, summary, code")].filter((el) => {
    const box = el.getBoundingClientRect();
    return el.checkVisibility() && !el.closest(".vh, .skip") && box.width && (box.left < -1 || box.right > limit + 1);
  });
  const names = wrong.map((el) => `${el.tagName} ${el.textContent.trim().slice(0, 40)}`);
  return document.documentElement.scrollWidth > limit ? [`the page is ${document.documentElement.scrollWidth} pixels wide`, ...names] : names;
}, width);

/** The words that another text covers, or that a box cuts. The drawings have their own lettering, so they are left out. */
export const unreadable = (page) => page.evaluate(() => {
  const name = (el) => `"${el.textContent.trim().replace(/\s+/g, " ").slice(0, 40)}"`;
  const lines = [], wrong = new Set(), words = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (words.nextNode()) {
    const el = words.currentNode.parentElement, range = document.createRange();
    if (!words.currentNode.textContent.trim() || el.closest("svg, script, .vh, .skip") || !el.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
    range.selectNodeContents(words.currentNode);
    // The box of a line is taller than its letters.
    for (const { left, right, top, bottom, height, width } of range.getClientRects()) if (width > 1) lines.push({ el, left, right, top: top + height * 0.18, bottom: bottom - height * 0.18 });
    for (let box = el; box !== document.body; box = box.parentElement) if (getComputedStyle(box).textOverflow === "ellipsis" && box.scrollWidth > box.clientWidth) wrong.add(`${name(box)} is cut`);
  }
  lines.sort((a, b) => a.top - b.top);
  lines.forEach((a, i) => {
    for (let j = i + 1; j < lines.length && lines[j].top < a.bottom - 1.5; j += 1) {
      const b = lines[j];
      if (!a.el.contains(b.el) && !b.el.contains(a.el) && Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1.5) wrong.add(`${name(a.el)} meets ${name(b.el)}`);
    }
  });
  return [...wrong];
});

/** The controls that a finger can miss: their target is lower or narrower than 44 pixels. A link inside a sentence is as tall as its line. */
export const hard = (page) => page.evaluate(() => {
  const wrong = [];
  for (const el of document.querySelectorAll("a[href], button, summary, label")) {
    if (!el.checkVisibility({ visibilityProperty: true }) || el.closest(".vh, .skip") || el.matches("p a, dd a") && !el.closest(".cell")) continue;
    el.scrollIntoView({ block: "center", behavior: "instant" });
    const box = el.getBoundingClientRect(), x = box.left + box.width / 2, y = box.top + box.height / 2;
    // A row of the folder and a column of the abilities take the finger for their button.
    const whole = el.closest(".tree > div, .col") ?? el, hit = (dx, dy) => whole.contains(document.elementFromPoint(x + dx, y + dy));
    if (![[0, -21], [0, 21], [-21, 0], [21, 0]].every(([dx, dy]) => hit(dx, dy))) wrong.push(`${el.textContent.trim().replace(/\s+/g, " ").slice(0, 40)} ${Math.round(box.width)} by ${Math.round(box.height)}`);
  }
  return wrong;
});
