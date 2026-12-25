/* The text, the links and the drawings are complete without this file. It moves the plant, follows the scroll and copies the commands. */
const $ = (query, root = document) => root.querySelector(query);
const $$ = (query, root = document) => [...root.querySelectorAll(query)];
const root = document.documentElement;
root.classList.add("prints");
/* The files of the steps are written one word at a time, in reading order. */
for (const pre of document.querySelectorAll(".step .file pre code")) {
  const words = [];
  for (const line of pre.children) {
    const parts = line.textContent.match(/\S+\s*/g).map((text) => Object.assign(document.createElement("i"), { textContent: text }));
    line.replaceChildren(...parts);
    words.push(...parts);
  }
  words.forEach((word, i) => { word.style.transitionDelay = `${Math.round(i * 400 / words.length)}ms`; });
  new IntersectionObserver(([entry], self) => { if (entry.isIntersecting) { pre.closest(".file").classList.add("out"); self.disconnect(); } }).observe(pre);
}
const still = matchMedia("(prefers-reduced-motion: reduce)");
let paused = false;
const rests = () => still.matches || paused;
const C = Math.cos(Math.PI / 6);
const project = (x, y, z = 0) => [(x - y) * C, (x + y) / 2 - z];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const line = (t) => t;
const both = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
const fall = (t) => t * t;
const glide = (t) => t * t * (3 - 2 * t);
const span = (t, a, b, ease = both) => ease(clamp((t - a) / (b - a)));

/* ---- The plant. The opening shows the whole of it, in a wide and in a short drawing, and each step shows its own station.
   Each of these five places has its own state, so that a step that is not at work is a still picture of what it does. ---- */
const stages = $$(".stage"), stage = $(".stage:not(.short)");
const views = [...stages, ...$$(".scene")];
const NAMES = ["s1", "s2", "s3", "n1", "n2", "n3", "li0", "li1", "li2", "dr0", "dr1", "dr2", "nib", "made", "cover", "hop", "kept0", "kept1", "kept2", "head", "aim", "flap", "seat", "push", "copy", "b1 .slat", "b2x .slat", "b2y .slat", "b3 .slat"];
const REST = { a: 0, q: 0, k: 0, b: 0, c: 0, d: 0, hop: 0 };
const places = [stages, ...$$(".step:not(.hero)").map((step) => $$(".scene", step))].map((drawn) => ({
  part: Object.fromEntries(NAMES.map((name) => [name.split(" ")[0], drawn.flatMap((view) => $$(`.${name}`, view))])),
  lit: drawn.flatMap((view) => $$(".lit", view)), at: { ...REST }, was: { ...REST }, rolled: [0, 0, 0], queue: false,
}));
let here = places[0], { part, lit, at, was, rolled } = here;
const go = (index) => { here = places[index]; ({ part, lit, at, was, rolled } = here); };
const place = (els, x = 0, y = 0, z = 0) => {
  const [u, v] = project(x, y, z);
  for (const el of els) el.style.transform = `translate(${u.toFixed(2)}px, ${v.toFixed(2)}px)`;
};
const show = (els, on) => { for (const el of els) el.style.visibility = on ? "visible" : "hidden"; };

/* The story has five movements. Each has its own clock, in seconds, and the drawing depends on nothing else:
   a: three briefs go from the agents to the keeper. k: the keeper opens three drawers. b: three notes go to the curator.
   c: the curator writes and a draft stops under the press. d: the yes stamps it, files it and takes it back to the agents.
   q: briefs that wait in the inbox go on to the keeper. hop: the filed rule joins a stack, so that its place is free for the next one. */
const SHEET = { rest: [14, -88, -186], from: [36, -18, -72], stop: [-46, -116, -186], start: [0.9, 0.45, 0], out: 0.4, speed: 210, gone: -262, full: 1.75 };
const DRAWER = [0, 0.35, 0.7];
const NOTE = { rest: [294, 204, 90], start: [0, 0.5, 1], corner: 204, end: 410, speed: 230 };
const PEN = [0.2, 1.1], DRAFT = 200, SEAT = 195;
const ROUNDS = 3, SWAY = 8 * Math.PI / 2.6;
const HIT = 0.16, TRAY = 1.3, HOME = 2.9;
const HOPS = [[74, -88], [0, -88], [74, 0]];
const END = { a: 2.75, q: 1.05, k: 1.9, b: 2.8, c: 2.1, d: 3.3, hop: 1 };
let clock = 0, called = 0, label = 0, kept = 0, sway = 0;

function draw() {
  for (let i = 0; i < 3; i++) {
    const t = at.a - SHEET.start[i], run = SHEET.from[i] - SHEET.speed * Math.max(0, t - SHEET.out);
    const y = (here.queue ? Math.max(run, SHEET.stop[i]) : run) - SHEET.speed * at.q, out = at.a > 0 && t > 0 && y > SHEET.gone;
    show(part[`s${i + 1}`], out);
    if (out) place(part[`s${i + 1}`], -52 * (1 - span(t, 0, SHEET.out)), y - SHEET.rest[i]);
    const k = at.k - DRAWER[i], open = at.k ? span(k, 0, 0.45) - span(k, 0.75, 1.2) : 0;
    show(part[`dr${i}`], open > 0.01);
    place(part[`dr${i}`], -30 * (1 - open));
    const way = at.b ? (at.b - NOTE.start[i]) * NOTE.speed : 0, home = NOTE.rest[i], moving = way > 0 && way < NOTE.end;
    const spot = (d) => [60 + Math.min(d, NOTE.corner), -276 - Math.max(0, d - NOTE.corner)];
    show(part[`n${i + 1}`], moving);
    if (moving) { const [x, v] = spot(way), [hx, hy] = spot(home); place(part[`n${i + 1}`], x - hx, v - hy); }
    show(part[`li${i}`], at.c ? at.c < PEN[1] : (scene || label !== 2) && way >= NOTE.end - 20);
  }
  const stroke = clamp((at.c - PEN[0]) / (PEN[1] - PEN[0])) * 4;
  place(part.nib, 0, stroke > 0 && stroke < 4 ? 14 - 34 * Math.abs(((stroke + 0.5) % 2) - 1) : 0);
  /* The draft waits under the press. The yes stamps it, opens the gate and sends it to its place. */
  const travel = span(at.d, 0.5, TRAY), down = span(at.d, 0, HIT, fall) - span(at.d, 0.3, 0.6), calls = (here === places[4] || (here === places[0] && label === 4)) && at.c === END.c && !at.d;
  if (!calls) called = clock;
  sway = calls && clock - called < SWAY ? 3 * Math.sin((clock - called) * 2.6) : Math.abs(sway) > 0.01 ? sway * 0.8 : 0;
  root.classList.toggle("waiting", calls);
  show(part.made, !at.hop && (at.d > 0 || at.c > PEN[1]));
  place(part.made, at.d ? SEAT * travel : -DRAFT * (1 - span(at.c, PEN[1], END.c)));
  show(part.cover, at.d >= HIT && !at.hop);
  show(part.hop, at.hop > 0);
  const over = span(at.hop, 0.22, 0.74), [hx, hy] = HOPS[kept % 3];
  if (at.hop) place(part.hop, hx * over, hy * over, 60 * span(at.hop, 0, 0.3) - 25 * span(at.hop, 0.72, 1, fall));
  for (let i = 0; i < 3; i++) show(part[`kept${i}`], i < kept);
  place(part.head, 0, 0, 132 - 63 * down + sway);
  show(part.aim, at.c === END.c && at.d < HIT);
  place(part.flap, 0, 0, -16 * span(at.d, 0.35, 0.5));
  show(part.seat, travel < 0.98 || at.hop > 0);
  place(part.push, 0, 0, -7 * (span(at.d, 0, 0.06) - span(at.d, 0.25, 0.45)));
  const back = span(at.d, TRAY, HOME, glide);
  show(part.copy, back > 0 && back < 1);
  if (back > 0) for (const el of part.copy) place([el], ...way(back, el.classList.contains("short") ? SHORT : ROUTE));
  /* The agents show the tick where the story has reached them, not in the steps that come before the yes. */
  lit.forEach((el, i) => { el.style.visibility = !at.hop && at.d > HOME + 0.1 * (i % 3) ? "visible" : "hidden"; });
  /* The rollers turn only when they carry something. */
  const seat = (d) => span(d, 0.5, TRAY) * SEAT, press = (c) => span(c, PEN[1], END.c) * DRAFT;
  rolled[0] += ((here.queue && at.a > SHEET.full ? 0 : at.a - was.a) + at.q - was.q) * SHEET.speed;
  rolled[1] += (at.b - was.b) * NOTE.speed;
  rolled[2] += seat(at.d) - seat(was.d) + press(at.c) - press(was.c);
  Object.assign(was, at);
  const slat = (els, axis, moved, gap) => place(els, axis ? 0 : moved % gap, axis ? -(moved % gap) : 0);
  slat(part.b1, 1, rolled[0], 276 / 25);
  slat(part.b2x, 0, rolled[1], 160 / 15);
  slat(part.b2y, 1, rolled[1], 90 / 8);
  slat(part.b3, 0, rolled[2], 275 / 25);
  if (stage.dataset.now !== `${label}`) for (const el of stages) el.dataset.now = label;
  /* The answer changes when the press stamps the rule, at the same time as the button. */
  tell(approved && (here !== places[4] || at.d >= HIT));
}

/* The way back on the floor, from the rules to the agents */
const ROUTE = [[668, -374], [668, -176], [140, -176], [140, 20], [96, 20]], SHORT = [[668, -374], [668, -176], [317, -176], [317, -176, 440.5], [300, -176, 440.5]];
function way(t, route) {
  const points = route.map(([x, y, z = 0]) => [x, y, z]), legs = points.slice(1).map((to, i) => to.reduce((sum, v, k) => sum + Math.abs(v - points[i][k]), 0));
  let left = t * legs.reduce((sum, leg) => sum + leg, 0), i = 0;
  while (i < legs.length - 1 && left > legs[i]) left -= legs[i++];
  return points[i].map((v, k) => v + (points[i + 1][k] - v) * left / legs[i] - points[0][k]);
}

/* ---- The direction. A script is a generator that receives the time since the last frame. ---- */
function* wait(seconds) { let t = 0; while (t < seconds) t += yield; }
function* run(key, to = END[key], seconds = Math.abs(to - at[key]), ease = line) {
  const from = at[key];
  for (let t = 0; t < seconds; ) { t += yield; at[key] = from + (to - from) * ease(clamp(t / seconds)); }
  at[key] = to;
}
function* then(...parts) { for (const each of parts) typeof each === "function" ? each() : yield* each; }
function* all(...parts) {
  let live = parts.filter((each) => !each.next().done);
  while (live.length) { const dt = yield; live = live.filter((each) => !each.next(dt).done); }
}
const zero = (...keys) => { for (const key of keys) at[key] = was[key] = 0; };
const say = (number) => { label = number; };

const HALF = 1.2, OPEN = 0.95; // the notes on their way, and the drawers they come from
/* The three notes come out of the drawers, one after the other. */
const keeping = (until) => all(run("k", until ? OPEN : END.k), then(wait(at.b ? 0 : 0.45), run("b", until ?? END.b)));
/* The rule in the tray leaves its place and lands on a stack. */
function* hop(seconds) {
  yield* run("hop", 1, seconds);
  kept = Math.min(HOPS.length, kept + 1);
  zero("hop", "c", "d");
}
/* Before the story starts again, what is still on its way arrives quickly. Nothing appears or disappears in the open. */
function* clear() {
  const rush = ["k", "b"].filter((key) => at[key]).map((key) => run(key, END[key], 0.35));
  if (at.a) rush.push(here.queue ? then(run("a", Math.max(at.a, SHEET.full), 0.15), run("q", END.q, 0.6)) : run("a", END.a, 0.35));
  yield* all(...rush);
  zero("a", "q", "k", "b");
  here.queue = false;
  if (at.d >= TRAY) { yield* run("d", END.d, 0.25); yield* hop(0.6); }
  if (at.d) yield* run("d", 0, 0.3);
  if (at.c > PEN[1]) yield* run("c", PEN[1], 0.4, both);
  zero("c");
}

/* Where each place starts, and the still picture of its own action. The opening starts empty. */
const STARTS = [{}, { a: SHEET.full }, { k: OPEN, b: HALF }, { b: HALF }, { c: END.c }];
const POSES = [{ a: SHEET.full, k: OPEN, b: HALF, c: END.c }, STARTS[1], STARTS[2], { b: HALF, c: END.c }, STARTS[4]];
const scripts = [
  function* story() {
    yield* clear();
    yield* wait(0.45);
    for (;;) {
      say(1);
      yield* all(run("a"), then(wait(1.6), () => say(2), wait(0.15), all(run("k"), then(wait(0.45), run("b", 1.9), () => say(3), run("b")))));
      zero("a", "k");
      at.c = 0.01;
      zero("b");
      yield* run("c");
      say(4);
      yield* wait(1.2);
      yield* run("d", TRAY);
      say(5);
      yield* run("d");
      yield* wait(1.6);
      if (kept === HOPS.length) break;
      say(0);
      yield* hop(0.9);
      yield* wait(0.3);
    }
    /* At the end the next briefs and notes already wait on the belts. */
    here.queue = true;
    yield* all(run("a"), then(wait(1), keeping(HALF)));
  },
  function* briefs() {
    /* The briefs stop one behind the other: this is the inbox. After a while the next session takes them in. The last three stay. */
    here.queue = true;
    for (let i = 0; i < ROUNDS; i++) {
      if (at.a) { yield* run("a", Math.max(at.a, SHEET.full)); yield* wait(0.9); yield* run("q"); zero("a", "q"); yield* wait(0.4); }
      yield* run("a");
    }
  },
  function* notes() {
    for (let i = 1; i < ROUNDS; i++) { yield* keeping(); zero("k", "b"); yield* wait(0.6); }
    yield* keeping(HALF);
  },
  function* draft() {
    if (at.c > PEN[1]) { yield* run("c", PEN[1], 0.4, both); zero("c"); }
    yield* run("b");
    at.c = Math.max(at.c, 0.01);
    zero("b");
    yield* run("c");
    yield* wait(0.8);
    yield* run("b", HALF);
  },
  function* approval() {
    if (approved) yield* yes(); else if (at.d) yield* undo();
  },
];
function* yes() {
  if (at.d < TRAY) yield* run("d", TRAY);
  yield* run("d");
}
function* undo() { yield* run("d", 0, 0.7, both); }
let script = null, scene = 0;
function direct(next) { script = next; script.next(); wake(); }
/* One still picture of a place. The step of the visitor's yes shows the last decision. */
function picture(index, pictures) {
  go(index);
  Object.assign(at, REST, pictures[index], index === 4 && approved ? { d: END.d } : {});
  Object.assign(was, at);
  here.queue = index < 2 && at.a > 0;
  draw();
}
/* Where the device asks for less motion, and on a visit that starts paused, every place shows its still picture. */
function pose() {
  label = 0;
  for (const index of places.keys()) picture(index, POSES);
  go(scene);
}
const steps = $$(".step");
function enter(next) {
  scene = next;
  go(scene);
  script = null;
  if (!rests()) direct(scripts[next]());
}

/* ---- Scroll ---- */
const header = $(".top"), links = $$(".top nav a[href^='#']"), get = $(".get");
const chapters = [["how", ".line"], ["", "#files"], ["ask", "#ask"], ["install", "#install"], ["limits", "#limits"], ["contribute", "#contribute"]].map(([name, query]) => ({ name, el: $(query) }));
function look() {
  const middle = innerHeight * 0.5;
  let next = 0;
  for (const el of steps) if (el.getBoundingClientRect().top <= middle) next = +el.dataset.scene;
  if (next !== scene) enter(next);
  let current = "";
  for (const chapter of chapters) if (chapter.el.getBoundingClientRect().top < innerHeight * 0.4) current = chapter.name;
  if (scene === 0) current = "";
  for (const link of links) link.hash === `#${current}` ? link.setAttribute("aria-current", "true") : link.removeAttribute("aria-current");
  get.classList.toggle("here", current === "install");
  layers();
}

/* ---- Time ---- */
/* The drawing is worked out again only while something moves. */
let last = 0, running = 0;
const near = new Set();
const busy = () => script || sway || (root.classList.contains("waiting") && clock - called < SWAY);
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000 || 0);
  last = now;
  clock += dt;
  if (script?.next(dt).done) script = null;
  draw();
  running = near.size && !document.hidden && !rests() && busy() ? requestAnimationFrame(frame) : 0;
}
function wake() {
  if (rests()) return;
  if (!running && near.size && !document.hidden) { last = performance.now(); running = requestAnimationFrame(frame); }
}
const watch = new IntersectionObserver((entries) => { for (const entry of entries) entry.isIntersecting ? near.add(entry.target) : near.delete(entry.target); wake(); });
/* The answer of the later session follows the drawing, so the clock runs while either of them is in view. */
[...views, $(".talk")].forEach((view) => watch.observe(view));
document.addEventListener("visibilitychange", wake);
still.addEventListener("change", () => { rests() ? pose() : enter(scene); });
addEventListener("scroll", look, { passive: true });
addEventListener("resize", look);

/* ---- The visitor's yes ---- */
const answer = $(".answer"), does = $(".does"), again = $(".again"), button = $(".approve");
const RULE = "TST-12 Wait for a ready signal and never for a fixed time [All projects / Tests that start a server]";
const BEFORE = [answer.textContent, does.textContent], AFTER = [RULE, "Opens the rule: poll the port, then start the tests."];
[answer, does].forEach((el, i) => { el.parentNode.dataset.full = AFTER[i]; });
let approved = false, told = false;
function tell(value) {
  if (value === told) return;
  told = value;
  root.classList.toggle("told", value);
  [answer, does].forEach((el, i) => { el.textContent = (value ? AFTER : BEFORE)[i]; });
}
function decide(value) {
  approved = value;
  root.classList.toggle("yes", value);
  button.classList.toggle("done", value);
  value ? button.setAttribute("aria-disabled", "true") : button.removeAttribute("aria-disabled");
  again.hidden = !value;
  if (!value) button.focus();
  /* The button can be pressed while the step before it is still at work. */
  if (!rests()) return enter(4);
  picture(4, POSES);
  go(scene);
}
/* The rows that are about to change come into view, if the button was near the edge of the window. */
const accept = () => { if (approved) return; decide(true); $(".talk [role=status]").scrollIntoView({ block: "nearest" }); };
button.addEventListener("click", accept);
/* The button of the drawing does the same. */
for (const post of $$(".scene .post")) { post.classList.add("live"); post.addEventListener("click", accept); }
again.addEventListener("click", () => decide(false));
/* Every machine is part of the link of its label. */
for (const el of $$(".whole [data-on]")) {
  const tag = $(`.whole [data-tag="${el.dataset.on}"]`);
  if (!tag?.href) continue;
  el.classList.add("live");
  el.addEventListener("pointerenter", () => tag.classList.add("over"));
  el.addEventListener("pointerleave", () => tag.classList.remove("over"));
  el.addEventListener("click", () => tag.click());
}

/* ---- What you can ask: one lit at a time ---- */
/* Without the script there is nothing to press, so the script makes the buttons. */
function pressable(place) {
  const press = Object.assign(document.createElement("button"), { type: "button" });
  press.append(...place.childNodes);
  place.append(press);
  return press;
}
const cols = $$(".col");
cols.forEach((col) => pressable($("h3", col)));
/* The band under the columns is as high as the longest of its five texts, at any text size. */
function room() {
  const box = $(".cols");
  box.style.removeProperty("--more");
  if (!stacked()) box.style.setProperty("--more", `${Math.max(...cols.map((col) => $(".more", col).offsetHeight))}px`);
}
/* What the keyboard reaches comes into view at once. A smooth scroll that began before the layout changed would go on
   to a place that is no longer right, and only a scroll that moves ends it. */
function reach(el, block = "nearest") {
  scrollBy({ top: 1, behavior: "instant" });
  el.scrollIntoView({ block, behavior: "instant" });
}
const stacked = () => getComputedStyle($(".cols")).display !== "grid";
function light(col, pressed = null) {
  const title = pressed && $("h3", pressed), top = title?.getBoundingClientRect().top;
  repeats = 0;
  for (const el of cols) { el.classList.toggle("on", el === col); el.classList.toggle("run", el === col); $("h3 button", el).setAttribute("aria-expanded", el === col); }
  /* On a small screen the card above closes. The title that was pressed stays under the finger. */
  const moved = title ? title.getBoundingClientRect().top - top : 0;
  /* Two short scrolls also end a smooth one that began before the card above closed. */
  if (title && stacked()) for (const top of [moved + 1, -1]) scrollBy({ top, behavior: "instant" });
  /* Enter can come while the page still scrolls to the title that the keyboard has reached. */
  if (title && stacked()) { const box = title.getBoundingClientRect(); if (box.top < header.offsetHeight || box.bottom > innerHeight) reach(title); }
  /* Side by side, the text stands under the columns: it comes into view when it is under the edge of the window. */
  if (pressed && !stacked()) $(".more", pressed).scrollIntoView({ block: "nearest" });
}
/* The lit machine repeats its work twice while it is in view, then it rests. */
let replay = 0, repeats = 0;
function repeat() {
  const col = $(".col.on");
  if (!col || repeats >= 2 || rests() || $(".col.peek")) return;
  repeats += 1;
  col.classList.remove("run");
  setTimeout(() => $(".col.on")?.classList.add("run"), 1200);
}
new IntersectionObserver(([entry]) => {
  clearInterval(replay);
  if (entry.isIntersecting && !rests()) { repeats = 0; replay = setInterval(repeat, 6000); }
}, { threshold: 0.3 }).observe($(".cols"));
cols.forEach((col) => {
  const head = $("h3 button", col);
  col.addEventListener("pointerenter", (event) => { if (event.pointerType === "mouse") col.classList.add("peek", "run"); });
  col.addEventListener("pointerleave", () => { col.classList.remove("peek"); col.classList.toggle("run", col.classList.contains("on")); });
  /* Stacked on a small screen, the open one also closes. Side by side there is always one open. */
  col.addEventListener("click", (event) => { if (!event.target.closest(".more")) light(stacked() && col.classList.contains("on") ? null : col, col); });
  /* Stacked, a title waits for Enter, so that the page does not move while the keyboard goes through the list. */
  head.addEventListener("focus", () => { if (head.matches(":focus-visible")) reach(head); });
});
/* The first one lights by itself when it comes into view, unless the visitor has already chosen another. On a small screen the
   columns are stacked and the first one is open from the start: opened later, it would push away the section that a link leads to. */
room();
document.fonts.ready.then(room);
addEventListener("resize", room);
light(stacked() ? cols[0] : null);
$(".col.on")?.classList.remove("run");
new IntersectionObserver(([entry], self) => {
  if (!entry.isIntersecting) return;
  light($(".col.on") ?? cols[0]);
  self.disconnect();
}, { threshold: 0.45 }).observe($(".cols"));

/* ---- The track brings one file at a time to the front and names its folder. After a whole round it rests. ---- */
const ring = $(".ring"), files = $$(".file", ring).map((el) => ({ el, seat: el.parentNode, i: +el.dataset.i })), rows = $$(".tree > div"), RADIUS = 290, SIXTH = Math.PI / 3;
const turn = { angle: 0, from: 0, goal: 0, t: 1, rest: 0, held: false, kind: undefined, last: 0, running: 0, tours: 0 };
const ahead = (goal) => files.find((file) => (file.i + goal) % 6 === 0);
function carry() {
  const back = $(".back", ring), front = $(".front", ring);
  const order = files.map((file) => {
    const a = turn.angle + Math.PI / 4 + SIXTH * file.i, x = RADIUS * Math.cos(a), y = RADIUS * Math.sin(a), [u, v] = project(x, y);
    file.seat.setAttribute("transform", `translate(${u.toFixed(2)} ${v.toFixed(2)})`);
    return { file, depth: x + y };
  }).sort((a, b) => a.depth - b.depth);
  const key = order.map(({ file, depth }) => file.i + (depth < 0 ? "b" : "f")).join();
  if (key !== carry.key) { carry.key = key; for (const { file, depth } of order) (depth < 0 ? back : front).append(file.seat); }
}
function name(file) {
  const kind = turn.kind ?? file?.el.dataset.kind;
  for (const each of files) { const same = each.el.dataset.kind === kind; each.el.classList.toggle("up", each === file && same); each.el.classList.toggle("same", same); }
  for (const row of rows) { row.classList.toggle("at", row.dataset.kind === kind); row.classList.toggle("on", turn.kind !== undefined && row.dataset.kind === kind); }
  ring.classList.toggle("tool", kind === "tool");
}
function bring(goal) {
  Object.assign(turn, { from: turn.angle, goal, t: 0, rest: 0 });
  name(null);
  if (rests()) { turn.t = 1; turn.angle = goal * SIXTH; carry(); name(ahead(goal)); }
  roll();
}
function roll() { if (!turn.running && ring.dataset.near && !rests()) { turn.last = performance.now(); turn.running = requestAnimationFrame(spin); } }
function spin(now) {
  const dt = Math.min(0.05, (now - turn.last) / 1000 || 0);
  turn.last = now;
  if (turn.t < 1) {
    turn.t = Math.min(1, turn.t + dt / 0.9);
    turn.angle = turn.from + (turn.goal * SIXTH - turn.from) * both(turn.t);
    carry();
    if (turn.t === 1) name(ahead(turn.goal));
  } else if (!turn.held && turn.tours < 6 && (turn.rest += dt) > 2.2) { turn.tours += 1; bring(turn.goal - 1); }
  turn.running = ring.dataset.near && !rests() && (turn.t < 1 || turn.tours < 6) ? requestAnimationFrame(spin) : 0;
}
name(ahead(0));
new IntersectionObserver(([entry]) => {
  entry.isIntersecting ? (ring.dataset.near = 1) : delete ring.dataset.near;
  turn.tours = 0;
  roll();
}, { threshold: 0.3 }).observe(ring);
/* A row brings its file to the front under the pointer, with the keyboard and with a tap. */
rows.forEach((row) => {
  const press = pressable($("dt", row));
  press.setAttribute("aria-pressed", "false");
  const show = () => {
    turn.held = true;
    turn.kind = row.dataset.kind;
    for (const each of rows) $("dt button", each).setAttribute("aria-pressed", each === row);
    const goals = [0, 1, -1, 2, -2, 3].map((step) => turn.goal + step), goal = goals.find((each) => ahead(each).el.dataset.kind === row.dataset.kind);
    if (goal !== undefined && goal !== turn.goal) bring(goal); else name(turn.t === 1 ? ahead(turn.goal) : null);
  };
  /* When the pointer leaves, the row that has the focus is shown again. */
  const leave = () => {
    const focused = rows.find((each) => each.contains(document.activeElement));
    if (focused === row || press.getAttribute("aria-pressed") === "false") return;
    if (focused) return void focused.dispatchEvent(new Event("show"));
    press.setAttribute("aria-pressed", "false"); turn.held = false; turn.rest = 0; turn.kind = undefined; name(turn.t === 1 ? ahead(turn.goal) : null);
  };
  row.addEventListener("show", show);
  row.addEventListener("pointerenter", show);
  row.addEventListener("pointerleave", leave);
  row.addEventListener("click", () => { press.focus({ preventScroll: true }); show(); });
  /* On a small screen the drawing covers the top of the window, so the browser may think that a covered row is in view. */
  press.addEventListener("focus", () => { show(); if (press.matches(":focus-visible")) reach(row); });
  press.addEventListener("blur", leave);
});
ring.addEventListener("pointerenter", () => { turn.held = true; });
ring.addEventListener("pointerleave", () => { turn.held = false; });

/* ---- The layers of the installation ---- */
const rig = $(".rig"), moves = $$(".moves > li");
function layers() {
  if (getComputedStyle(rig.firstElementChild).position !== "sticky") return delete rig.dataset.now;
  let best = Infinity, now = "1";
  for (const el of moves) { const box = el.getBoundingClientRect(), d = Math.abs(box.top + box.height / 2 - innerHeight / 2); if (d < best) { best = d; now = el.dataset.layer; } }
  rig.dataset.now = now;
}
new IntersectionObserver(([entry], self) => { if (entry.isIntersecting) { rig.classList.add("open"); self.disconnect(); } }, { threshold: 0.3 }).observe(rig);

/* ---- What it does not do, and what a session receives: each piece tries once in view, and again under the pointer.
   It starts and ends where it stands, so that nothing jumps. ---- */
const EASE = "cubic-bezier(.65, 0, .35, 1)";
const slide = (x, y, z = 0) => { const [u, v] = project(x, y, z); return `translate(${u.toFixed(1)}px, ${v.toFixed(1)}px)`; };
const TRIES = {
  gain: [[slide(0, 0), slide(6, 0), slide(6, 0), slide(0, 0)], [0, 0.35, 0.65, 1], 2200],
  meaning: [[slide(0, 0), slide(-20, 0), slide(0, 0), slide(-20, 0), slide(0, 0)], [0, 0.25, 0.5, 0.75, 1], 2200],
  secrets: [[slide(0, 0), slide(14, 0), slide(14, 0), slide(0, 0)], [0, 0.3, 0.65, 1], 2200],
  sync: [[slide(0, 0, 0), slide(22, -20, 14), slide(22, -20, 14), slide(0, 0, 0)], [0, 0.4, 0.6, 1], 2400],
  voice: [[1, 0, 1, 0, 1], [0, 0.25, 0.5, 0.75, 1], 2400],
  file: [[slide(0, 0), slide(0, 52), slide(0, 52), slide(0, 0)], [0, 0.35, 0.45, 1], 2200],
  journal: [[slide(0, 0), slide(0, 78, 62), slide(-14, 118, 62), slide(0, 78, 62), slide(0, 0)], [0, 0.35, 0.5, 0.65, 1], 2400],
};
$$("[data-try]").forEach((el, i) => {
  const [frames, offset, duration] = TRIES[el.dataset.try], part = $(".go", el), blink = el.dataset.try === "voice";
  const go = (delay) => { if (!rests() && !part.getAnimations().length) part.animate({ [blink ? "visibility" : "transform"]: blink ? frames.map((on) => (on ? "visible" : "hidden")) : frames, offset, easing: blink ? "steps(1)" : EASE }, { duration, delay, fill: "backwards" }); };
  new IntersectionObserver(([entry], self) => { if (entry.isIntersecting) { go((i % 5) * 140); self.disconnect(); } }, { threshold: 0.7 }).observe(el);
  el.addEventListener("pointerenter", () => go(0));
});

/* ---- The band enters from the side of the pointer ---- */
$$(".join li a").forEach((el) => {
  const side = (event) => { const box = el.getBoundingClientRect(); el.style.setProperty("--from", event.clientY < box.top + box.height / 2 ? "-101%" : "101%"); };
  el.addEventListener("pointerenter", (event) => { el.classList.add("set"); side(event); el.offsetWidth; el.classList.remove("set"); });
  const leave = () => { el.classList.add("out"); setTimeout(() => el.classList.remove("out"), 450); };
  el.addEventListener("pointerleave", (event) => { side(event); leave(); });
  el.addEventListener("blur", leave);
});

/* ---- One button stops everything that moves by itself, where it is, and starts it again from there ---- */
const hold = $(".pause");
function halt(value) {
  paused = value;
  root.classList.toggle("paused", paused);
  hold.setAttribute("aria-label", paused ? "Play the motion" : "Pause the motion");
  $(".word", hold).textContent = paused ? "Play" : "Pause";
  for (const one of document.getAnimations()) if (one.constructor === Animation) paused ? one.pause() : one.play();
  if (paused) return;
  roll();
  script ? wake() : enter(scene);
}
/* The choice stays for the next visit, if the browser allows it. */
const KEY = "agent-journal-motion";
hold.addEventListener("click", () => {
  halt(!paused);
  try { paused ? localStorage.setItem(KEY, "paused") : localStorage.removeItem(KEY); } catch {}
});

/* ---- The menu of the small screens ---- */
const menu = $(".menu");
menu.addEventListener("click", (event) => { if (event.target.closest("a")) menu.open = false; });
document.addEventListener("pointerdown", (event) => { if (!menu.contains(event.target)) menu.open = false; });
menu.addEventListener("focusout", (event) => { if (event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false; });
menu.addEventListener("keydown", (event) => { if (event.key === "Escape" && menu.open) { menu.open = false; $("summary", menu).focus(); } });

/* ---- A link to something inside a closed fold opens the fold first ---- */
const reveal = (hash) => { const fold = hash && document.getElementById(hash.slice(1))?.closest("details"); if (fold) fold.open = true; };
$$("main a[href^='#']").forEach((el) => el.addEventListener("click", () => reveal(el.hash)));

/* ---- The command for the agents that the visitor uses. Every copy of it on the page follows. ---- */
const uses = $$(".mine input"), commands = $$(".one").map((el) => [el, el.innerHTML]);
for (const box of uses) box.addEventListener("change", () => {
  for (const other of uses) if (other.dataset.use === box.dataset.use) other.checked = box.checked;
  const { claude, quiet } = Object.fromEntries(uses.map((each) => [each.dataset.use, each.checked]));
  for (const [el, full] of commands) el.innerHTML = (quiet ? "<span>DISABLE_TELEMETRY=1</span> " : "") + (claude ? full : full.replace("<span>-a claude-code</span> ", ""));
  $(".linked").hidden = !claude;
  $(".also").hidden = claude;
});

/* ---- Copy. If the browser refuses, the command next to the button is selected and the button names the keys until the next action. ---- */
const live = $("#said"), mac = /Mac/.test(navigator.platform);
/* The button whose message is shown: the end of an earlier copy leaves the message of a later one in place. */
let newest = null;
const KEYS = matchMedia("(pointer: coarse)").matches ? "Selected" : `Press ${mac ? "⌘C" : "Ctrl+C"}`;
$$("[data-copy]").forEach((el) => {
  const source = document.getElementById(el.dataset.copy), box = el.closest(".cmd"), fold = $("details", box), touch = KEYS === "Selected" ? " Touch and hold it, then choose Copy." : "";
  const now = $(".now", el), text = now.textContent, why = Object.assign(document.createElement("p"), { className: "why", textContent: `Not copied: the browser refused. The text is selected.${touch}` });
  let timer;
  const reset = () => {
    clearTimeout(timer);
    for (const event of ["copy", "click"]) removeEventListener(event, reset, true);
    el.classList.remove("done", "refused");
    why.remove();
    if (newest === el) live.textContent = "";
  };
  el.addEventListener("click", async () => {
    let copied = true;
    newest = el;
    reset();
    try { await navigator.clipboard.writeText(source.textContent); } catch { copied = false; }
    now.textContent = copied ? text : KEYS;
    live.textContent = copied ? "Copied to the clipboard" : `The browser refused to copy. The text is selected, so you can copy it yourself.`;
    el.classList.add("done");
    if (copied) { timer = setTimeout(reset, 2600); return; }
    el.classList.add("refused");
    /* A text that is folded opens, so that the visitor sees what is selected. */
    if (fold) fold.open = true;
    box.append(why);
    getSelection().selectAllChildren(source);
    /* The unfolded prompt can be taller than the window: the message comes last, so it stays in view. */
    for (const el of [box, why]) el.scrollIntoView({ block: "nearest", behavior: "instant" });
    /* The message leaves on a click and not on the press before it, which would move the page under the pointer. */
    for (const event of ["copy", "click"]) addEventListener(event, reset, true);
  });
});
/* Each place takes its first picture, then the one in view starts. */
for (const index of places.keys()) picture(index, STARTS);
enter(0);
look();
try { if (localStorage.getItem(KEY)) halt(true); } catch {}
if (rests()) pose();
reveal(location.hash);
