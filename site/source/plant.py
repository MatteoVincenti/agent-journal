"""The plant of the opening: where each machine stands and in which order it is drawn."""

import math

import parts as part
from iso import P, box, el, g, lines, n, on, path, rect, slab, words

TOP = 34  # the height of every belt
KEEPER, DESK, SEAT, STOP = (-30, -300), (227, -482), (642, -462), (447, -462)
ROUTE = [(668, -374), (668, -176), (140, -176), (140, 20), (76, 20)]
# On a small screen the agents and the keeper stand on a floor above the desk and the press. These are its place on the
# drawing and the way back: along the lower floor, straight up, and on to the agents.
FLOOR = (375, -450)
BACK = [(668, -374, 0), (668, -176, 0), (317, -176, 0), (317, -176, 440.5), (293, -176, 440.5)]


def trail(points, r=26, kind="h"):
    """A route on the floor with rounded corners."""
    out, last = "", len(points) - 1
    for i, p in enumerate(points):
        if i in (0, last):
            u, v = P(*p)
            out += f"{'M' if not i else 'L'}{n(u)} {n(v)}"
            continue
        ends = []
        for q in (points[i - 1], points[i + 1]):
            k = min(r / sum(abs(b - a) for a, b in zip(p, q)), 0.5)
            ends.append(P(*[a + (b - a) * k for a, b in zip(p, q)]))
        (a, b), (c, d), (e, f) = ends[0], P(*p), ends[1]
        out += f"L{n(a)} {n(b)}Q{n(c)} {n(d)} {n(e)} {n(f)}"
    return f'<path class="{kind}" d="{out}"/>'


def arrows(points, every=104, size=9):
    """Arrowheads that show which way a route runs. They are drawn flat, so that both arms read the same."""
    out = []
    for start, stop in zip(points, points[1:]):
        long = sum(abs(b - a) for a, b in zip(start, stop))
        (a, b), (c, d) = P(*start), P(*stop)
        run = math.atan2(d - b, c - a)
        for k in range(int(long // every)):
            t = (every * (k + 0.5) + (long % every) / 2) / long
            u, v = a + (c - a) * t, b + (d - b) * t
            left, right = [(u - size * math.cos(run + turn), v - size * math.sin(run + turn)) for turn in (0.55, -0.55)]
            out.append(path([left, (u, v), right], False))
    return el("v", *out)


def zone(*blocks):
    """The outline that some boxes cover on the screen, for clipping what passes through a slot."""
    out = ""
    for x0, x1, y0, y1, z0, z1 in blocks:
        out += path([P(x0, y0, z1), P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1)])
    return out


def clip(name, *blocks):
    return f'<clipPath id="{name}"><path d="{zone(*blocks)}"/></clipPath>'


def inside(name, *parts):
    return f'<g clip-path="url(#{name})">{"".join(parts)}</g>'


def mat(name, x, y, w, d, r=18):
    """A marking on the floor that shows which station is at work."""
    return on("z", 0, rect(x, y, w, d, r), f"mat {name}")


def stations(p="", lower=False):
    """The plant as (stations, drawing) in drawing order. Every moving part is drawn where it rests in the still picture: a draft that waits under the press. p keeps the names of the clips apart when the page holds more than one drawing."""
    kx, ky = KEEPER
    dx, dy = DESK
    x, y = STOP
    sx, sy = SEAT
    out = [
        (
            "0",
            mat("m1", -102, -112, 204, 232)
            + mat("m2", kx - 30, ky - 30, 180, 170)
            + mat("m3", dx - 30, dy - 30, 180, 170)
            + mat("m4", 424, -556, 232, 340),
        )
    ]
    out.append(("5", g("route", trail(ROUTE), arrows(ROUTE))))
    # On its own, the inbox ends at the door of the next station.
    out.append(("end1", box(-2, ky + 98, 0, 62, 12, 72, 4) + part.mouth("y", ky + 110, 7, 34, 44, 28)))
    pulled = [
        inside(p + "pull", g(f"dr dr{i}", part.pulled(85, ky + 9 + 46 * c + 1.5, 63 + 25.3 * k + 1.5, 43, 22.3)))
        for i, (c, k) in enumerate(((0, 2), (1, 1), (0, 0)))
    ]
    out.append(("2", g("st", part.keeper(kx, ky), *pulled)))
    pen = g(
        "pen",
        box(dx + 24, dy + 18, 107, 5, 74, 5, 1)
        + g("nib", box(dx + 21, dy + 50, 105, 11, 13, 11, 2) + lines("x", dx + 32, [((dy + 54, 109), (dy + 59, 109))])),
    )
    out.append(
        (
            "3",
            g(
                "st",
                part.curator(dx, dy),
                *[g(f"li li{i}", light) for i, light in enumerate(part.lights(dx, dy))],
                part.sheet(dx + 37, dy + 24, 107),
                pen,
            ),
        )
    )
    out.append(("end", box(244, dy + 98, 0, 86, 12, 72, 4) + part.mouth("y", dy + 110, 252, 34, 70, 28)))
    turn = g("b2y", part.belt_y(250, dy + 110, -282, 14, 74))
    out.append(
        (
            "2 3",
            turn
            if lower
            else g("b2x", part.belt_x(-282, 90, 250, 14, 74, legs=(120, 200)))
            + turn
            + box(250, -282, 14, 74, 74, 20, 0)
            + lines("z", TOP, [((250, -245), (324, -245)), ((287, -282), (287, -208))], "f")
            + on("z", TOP, rect(255, -277, 64, 64), "d"),
        )
    )
    out.append(
        (
            "2 3",
            inside(
                p + "out",
                *[g(f"note n{i}", part.note(264, py, TOP)) for i, py in ((1, -366), (2, -276))],
                g("note n3", part.note(150, -276, TOP)),
            ),
        )
    )
    # On the lower floor the notes come from behind a door.
    out.append(("door", box(244, -282, 0, 86, 12, 72, 4)))
    out.append(("1 2", words("z", 0, 94, -84, "inbox", 26)))
    out.append(
        (
            "1",
            g(
                "st",
                slab(-78, -84, 0, 156, 176, 14),
                *[
                    g(f"term term{i}", part.terminal(-62, py, 14, d=35, who=who), g("lit", part.screen(-62, py, 14, d=35, who=who)))
                    for i, (who, py) in enumerate((("claude", -75), ("codex", -34), ("copilot", 7), ("opencode", 48)))
                ],
            ),
        )
    )
    out.append(("1 2", g("b1", part.belt_y(6, ky + 110, 86, 14, 56, legs=(-160, -110)))))
    out.append(
        (
            "1 2",
            inside(p + "in", *[g(f"sheet s{i}", part.sheet(11, py, TOP)) for i, py in ((3, -186), (2, -88), (1, 14))]),
        )
    )
    out.append(("2 3", words("floor", 0, 128, -184, "notes", 26)))
    column, arm = part.press(456, -522)
    out.append(("4", column))
    out.append(("3 4", g("b3", part.belt_x(-464, dx + 120, sx - 20, 14, 74, legs=(400, 540)))))
    out.append(
        (
            "4",
            slab(sx - 20, -568, 0, 164, 194, TOP, 12)
            + words("x", sx + 144, -390, 8, "rules", 26)
            + part.rule(sx, sy - 88, TOP, cover="a")
            + g("kept1", part.rule(sx, sy - 88, TOP + 35, cover="a"))
            + part.rule(sx + 74, sy - 88, TOP, cover="a")
            + g("kept0", part.rule(sx + 74, sy - 88, TOP + 35, cover="a"))
            + g(
                "seat",
                on("z", TOP, rect(sx, sy, 54, 70, 3), "h"),
                el(
                    "h",
                    *[
                        path([P(sx + a, sy + b, TOP), P(sx + a, sy + b, TOP + 35)], False)
                        for a, b in ((0, 70), (54, 70), (54, 0))
                    ],
                ),
            ),
        )
    )
    out.append(
        (
            "3 4",
            g(
                "",
                g(
                    "made",
                    *[part.note(x + 4, y + 4, TOP + 9 * i) for i in range(3)],
                    g("white", part.lid(x, y, TOP + 27)),
                    g("cover", part.lid(x, y, TOP + 27, m="a")),
                ),
                clip_path=f"url(#{p}draft)",
            ),
        )
    )
    out.append(("3 4", words("floor", 0, 426, -364, "draft", 26, anchor="end")))
    out.append(("4", inside(p + "flap", g("flap", box(508, -462, TOP, 4, 70, 14, 0)))))
    out.append(
        (
            "4",
            part.rule(sx + 74, sy, TOP, cover="a")
            + g("kept2", part.rule(sx + 74, sy, TOP + 35, cover="a"))
            + g("hop", part.rule(sx, sy, TOP, cover="a")),
        )
    )
    plate, rod = part.head(x - 2, y - 2, 0)
    aim = el("h", *[path([P(x + a, y + b, TOP + 35), P(x + a, y + b, 132)], False) for a, b in ((0, 70), (54, 0))])
    out.append(("4", g("aim", aim) + g("head", rod, plate) + arm + inside(p + "rod", g("head", rod))))
    out.append(("4", g("post", part.post(566, -294))))
    out.append(("5", g("copy", part.sheet(ROUTE[0][0] - 23, ROUTE[0][1] - 31, 0, m="a"))))
    clips = (
        "<defs>"
        + clip(p + "in", (-32, 62, -84, 92, TOP, 60), (6, 62, ky + 110, 92, TOP, 60))
        + clip(
            p + "out",
            *([] if lower else [(90, 324, -282, -208, TOP, 56)]),
            (250, 324, dy + 110, -282 if lower else -208, TOP, 56),
        )
    )
    clips += (
        clip(p + "pull", (85, 140, ky + 6, ky + 104, 60, 160))
        + clip(p + "draft", (dx + 120, 820, -470, -384, TOP, 71))
        + clip(p + "flap", (500, 520, -464, -390, TOP, 60))
    )
    # The rod is seen again where it leaves the top of the arm.
    a, b, c = P(469, -422, 204), P(479, -422, 204), P(479, -432, 204)
    return (
        clips
        + f'<clipPath id="{p}rod"><path d="{path([(a[0] - 1, -430), (c[0] + 1, -430), (c[0] + 1, c[1]), b, (a[0] - 1, a[1])])}"/></clipPath></defs>',
        out,
    )


BOX = (-165, -362, 1340, 620)
# A station on its own, for the small screens: its frame holds the whole of what it shows.
SCENES = {1: (-158, -178, 392, 288), 2: (-48, -318, 682, 392), 3: (276, -236, 684, 338), 4: (588, -328, 592, 552)}
# Where each label points, and from which side.
TAGS = {
    1: (-50, -56, 56),
    2: (-25, -295, 143),
    3: (232, -477, 107),
    4: (566, -232, 84),
    5: (598, -176, 0),
    "1s": (-50, -56, 56),
    "2s": (-25, -295, 143),
    "3s": (232, -477, 107),
    "4s": (644, -228, 0),
    "5s": (420, -176, 0),
}


def plant():
    clips, parts = stations()
    return clips + "".join(f'<g data-on="{names}">{drawing}</g>' for names, drawing in parts if names[0].isdigit())


def scene(number):
    clips, parts = stations(f"k{number}")
    return clips + "".join(
        drawing
        for names, drawing in parts
        if str(number) in names.split() or names == {1: "end1", 2: "end"}.get(number)
    )


SMALL = (176, -778, 1010, 1010)


def small():
    """The plant for a phone. Both floors are drawn at the same size, and the rule goes back up to the agents."""
    clips, parts = stations("s")
    above = [drawing for names, drawing in parts if names in ("1", "1 2", "2", "2 3", "end")]
    out = f'<g transform="translate({FLOOR[0]} {FLOOR[1]})">{clips}{"".join(above)}</g>'
    clips, parts = stations("t", lower=True)
    out += clips + g("route", trail(BACK), arrows(BACK))
    for names, drawing in parts:
        if 'class="copy"' in drawing:
            out += drawing.replace('class="copy"', 'class="copy short"')
        elif names in ("2 3", "door", "3", "3 4", "4") and ">notes<" not in drawing:
            out += drawing
    return out


def spot(number, frame=BOX):
    """The place of a label as a share of the drawing."""
    u, v = P(*TAGS[number])
    if number in ("1s", "2s"):
        u, v = u + FLOOR[0], v + FLOOR[1]
    return f"left:{(u - frame[0]) / frame[2] * 100:.2f}%;top:{(v - frame[1]) / frame[3] * 100:.2f}%"
