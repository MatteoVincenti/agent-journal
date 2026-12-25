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
