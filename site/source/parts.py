"""The machines of the plant. Each function returns SVG at a position in the plant."""

import math

from iso import P, box, el, g, lines, on, path, prism, rect, ring, rounded, slab, words  # noqa: F401
from marks import lying

W, D = 46, 62


def writing(x, y, z, w=W, d=D, heading="o", text="d"):
    """What every piece carries on its top, from the first sheet to the last rule: a heading and three lines."""
    left = y + d - 9
    return lines("z", z, [((x + 9, left), (x + 9, y + d * 0.4))], heading) + lines(
        "z",
        z,
        [
            ((x + w * 0.42, left), (x + w * 0.42, y + 9)),
            ((x + w * 0.6, left), (x + w * 0.6, y + 14)),
            ((x + w * 0.78, left), (x + w * 0.78, y + d * 0.5)),
        ],
        text,
    )


def sheet(x, y, z, w=W, d=D, m=""):
    """A brief: one Markdown sheet lying flat. Its folded corner is yellow."""
    fold = 11
    outline = rounded([(x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + d), (x, y + d)])
    corner = [(x + w - fold, y), (x + w, y + fold), (x + w - fold, y + fold)]
    return (
        prism(outline, "z", z, z + 1.8, m)
        + on("z", z + 1.8, corner, "ra" if m else "ta")
        + on("z", z + 1.8, corner, "o")
        + writing(x, y, z + 1.8, w, d, "o", "e1" if m else "d")
    )


def note(x, y, z, w=W, d=D, h=9, m=""):
    """A note: the same sheet, bound. Its spine is yellow."""
    top, spine = z + h, min(round(w * 0.13, 1), 8)
    return (
        box(x, y, z, w, d, h, 3, m)
        + on("y", y + d, rect(x + 1, z, spine - 1, h), "la")
        + on("z", top, rect(x + 1, y + 1, spine - 1, d - 1), "ta")
        + lines("z", top, [((x + spine, y), (x + spine, y + d))], "o")
        + lines("y", y + d, [((x + spine, z), (x + spine, top))], "o")
        + lines(
            "x",
            x + w,
            [((y + 4, z + h * 0.35), (y + d - 4, z + h * 0.35)), ((y + 4, z + h * 0.65), (y + d - 4, z + h * 0.65))],
        )
        + lines(
            "y",
            y + d,
            [((x + 4, z + h * 0.35), (x + w - 4, z + h * 0.35)), ((x + 4, z + h * 0.65), (x + w - 4, z + h * 0.65))],
        )
        + writing(x, y, top, w, d)
    )


def terminal(x, y, z, w=30, d=44, h=42, glyph=True, who=None):
    """An agent: a terminal with its prompt on the glass, or with the mark of the agent that it is."""
    face = x + w
    out = box(x, y, z, w, d, h, 5)
    out += on("x", face, rect(y + 5, z + 9, d - 10, h - 15, 3), "k")
    a, b, u = y + d - 11, z + h - 13, d / 44
    out += (
        el(
            "s",
            path([P(face, a, b), P(face, a - 7 * u, b - 6 * u), P(face, a, b - 14 * u)], False),
            path([P(face, a - 11 * u, b - 14 * u), P(face, a - 20 * u, b - 14 * u)], False),
        )
        if glyph and not who
        else ""
    )
    if who:
        out += emblem(who, x, y, z, w, d, h)
    out += lines("x", face, [((y + 7, z + 4.5), (y + 16, z + 4.5))]) + ring("x", face, y + d - 9, z + 4.5, 1.3)
    out += lines("y", y + d, [((x + 7 + 4 * i, z + 9), (x + 7 + 4 * i, z + h - 12)) for i in range(4)])
    return out


def emblem(who, x, y, z, w, d, h, tone="mk"):
    """The mark of an agent in the middle of the glass of its terminal."""
    if who == "opencode":
        who, size = "opencode-dark", min((d - 10) / 1.6, (h - 15) / 1.8)
    else:
        size = min((d - 10) * 0.72, (h - 15) * 0.92)
    return lying(who, x + w, y + d / 2, z + 9 + (h - 15) / 2, size, tone)


def screen(x, y, z, w=30, d=44, h=42, who=None):
    """The same glass when a rule has arrived: yellow, with the mark of the agent or a tick."""
    face, u = x + w, d / 44
    a, b = y + d - 13, z + h - 20
    return (
        on("x", face, rect(y + 5, z + 9, d - 10, h - 15, 3), "ta")
        + on("x", face, rect(y + 5, z + 9, d - 10, h - 15, 3), "o")
        + (
            emblem(who, x, y, z, w, d, h, "mk lit-mark")
            if who and who != "opencode"
            else el("e2", path([P(face, a, b - 2 * u), P(face, a - 6 * u, b - 8 * u), P(face, a - 18 * u, b + 4 * u)], False))
        )
    )


def belt_y(x, y0, y1, z=0, w=46, legs=()):
    """A roller belt along y. The rollers show their ends on the right side."""
    top = z + 20
    out = "".join(box(x + 4, y, 0, w - 8, 7, top - 12, 0) for y in legs)
    out += box(x, y0, top - 12, w, y1 - y0, 12, 0)
    count = round((y1 - y0) / 11)
    step = (y1 - y0) / count
    out += "".join(ring("x", x + w, y0 + step * (i + 0.5), top - 6, 3.6, "q") for i in range(count))
    out += lines("z", top, [((x + 5, y0), (x + 5, y1)), ((x + w - 5, y0), (x + w - 5, y1))])
    return out + lines(
        "z", top, [((x + 5, y0 + step * i), (x + w - 5, y0 + step * i)) for i in range(1, count)], "f slat"
    )


def belt_x(y, x0, x1, z=0, w=60, legs=()):
    """The same belt along x, with the roller ends on the left side."""
    top = z + 20
    out = "".join(box(x, y + 4, 0, 7, w - 8, top - 12, 0) for x in legs)
    out += box(x0, y, top - 12, x1 - x0, w, 12, 0)
    count = round((x1 - x0) / 11)
    step = (x1 - x0) / count
    out += "".join(ring("y", y + w, x0 + step * (i + 0.5), top - 6, 3.6, "q") for i in range(count))
    out += lines("z", top, [((x0, y + 5), (x1, y + 5)), ((x0, y + w - 5), (x1, y + w - 5))])
    return out + lines(
        "z", top, [((x0 + step * i, y + 5), (x0 + step * i, y + w - 5)) for i in range(1, count)], "f slat"
    )


def pulled(x, y, z, d, h, out=30):
    """A drawer that has come out along x, with the notes it holds."""
    body = box(x, y + 2, z, out, d - 4, h * 0.62, 0) + on("z", z + h * 0.62, rect(x, y + 5, out - 3, d - 10), "l")
    cards = "".join(
        on("x", x + 5 + 6 * i, rect(y + 8, z + 6, d - 16, h * 0.72, 1), "p") for i in range(int((out - 6) / 6))
    )
    return body + cards + box(x + out - 4, y, z, 4, d, h, 0) + drawer("x", x + out, y, z, d, h)


def drawer(axis, c, a, b, w, h, label=""):
    """The front of a drawer: a plate, a label holder and a pull."""
    mid = a + w / 2
    return (
        on(axis, c, rect(a, b, w, h, 2), "p")
        + (on(axis, c, rect(mid - w * 0.22, b + h * 0.52, w * 0.44, h * 0.27, 1), label) if label else "")
        + on(axis, c, rect(mid - w * 0.22, b + h * 0.52, w * 0.44, h * 0.27, 1), "o" if label else "d")
        + lines(axis, c, [((mid - w * 0.12, b + h * 0.28), (mid + w * 0.12, b + h * 0.28))], "o")
    )


def mouth(axis, c, a, b, w, h):
    """An opening with rubber strips, as on a baggage scanner."""
    strips = [((a + w * k / 6, b + 3), (a + w * k / 6, b + h - 2)) for k in range(1, 6)]
    return on(axis, c, rect(a, b, w, h, 3), "m") + lines(axis, c, strips, "j")


def keeper(x, y, w=120, d=110, low=52, high=84, rows=3, cols=2, entry=(29, 62), leave=(18, 74)):
    """The cabinet: sheets enter on the left, notes leave on the right. The drawers are the archive."""
    out = box(x - 7, y - 7, 0, w + 14, d + 14, 7, 6)
    out += box(x, y, 7, w, d, low, 4)
    left, right = y + d, x + w
    out += mouth("y", left, x + entry[0], 31, entry[1], 24) + mouth("x", right, y + leave[0], 31, leave[1], 24)
    out += "".join(ring("y", left, x + 10, z, 1.6) + ring("y", left, x + w - 10, z, 1.6) for z in (14, 52))
    out += box(x + 5, y + 5, 7 + low, w - 10, d - 10, high, 4)
    dw, dh = (d - 18) / cols, (high - 8) / rows
    for r in range(rows):
        out += "".join(
            drawer("x", right - 5, y + 9 + dw * c + 1.5, 7 + low + 4 + dh * r + 1.5, dw - 3, dh - 3)
            for c in range(cols)
        )
    out += words("y", left - 5, x + 16, 7 + low + 32, "keeper", 27)
    return out + on("z", 7 + low + high, rect(x + 10, y + 10, w - 20, d - 20, 3), "d")


def curator(x, y, w=120, d=110, low=66, high=34, entry=(23, 74), leave=(18, 74)):
    """The desk: three notes enter, one draft leaves. A pen writes the rule on its top."""
    out = box(x - 7, y - 7, 0, w + 14, d + 14, 7, 6) + box(x, y, 7, w, d, low, 4)
    left, right = y + d, x + w
    out += mouth("y", left, x + entry[0], 31, entry[1], 24) + mouth("x", right, y + leave[0], 31, leave[1], 41)
    out += "".join(ring("y", left, x + 10, z, 1.6) + ring("y", left, x + w - 10, z, 1.6) for z in (14, 66))
    out += box(x + 5, y + 5, 7 + low, w - 10, d - 10, high, 4)
    slots = [rect(x + 18 + 30 * i, 7 + low + 8.5, 22, 17, 2) for i in range(3)]
    out += "".join(on("y", left - 5, slot, "p") for slot in slots)
    top = 7 + low + high
    return (
        out
        + on("z", top, rect(x + 10, y + 10, w - 20, d - 20, 3), "d")
        + words("x", right - 5, y + d - 14, 7 + low + 9, "curator", 25)
    )


def lights(x, y, d=110, low=66):
    """The three windows of the desk, filled one by one."""
    face, z = y + d - 5, 7 + low

    def glyph(a):
        return on("y", face, rect(a, z + 11, 9, 12, 1), "leaf") + lines(
            "y", face, [((a + 2, z + 15.5 + 3 * k), (a + 7, z + 15.5 + 3 * k)) for k in range(2)], "vein"
        )

    return [on("y", face, rect(x + 18 + 30 * i, z + 8.5, 22, 17, 2), "k") + glyph(x + 24.5 + 30 * i) for i in range(3)]


def press(x, y, h=262, arm=176, reach=70):
    """The press, the tallest machine of the line: a column behind the belt, an arm over it and a lamp that calls. Returns the column and the arm."""
    column = (
        box(x - 14, y - 14, 0, 64, 64, 9, 6)
        + "".join(ring("z", 9, a, b, 2.4) for a in (x - 7, x + 43) for b in (y - 7, y + 43))
        + box(x, y, 9, 36, 36, h - 9, 5)
    )
    column += lines("x", x + 36, [((y + 9, 26), (y + 9, h - 14)), ((y + 27, 26), (y + 27, h - 14))]) + lines(
        "y", y + 36, [((x + 9, h - 18 - 7 * i), (x + 27, h - 18 - 7 * i)) for i in range(4)]
    )
    column += (
        box(x + 10, y + 10, h, 16, 16, 5, 2)
        + g("lamp", box(x + 11, y + 11, h + 5, 14, 14, 15, 5))
        + g("lamp on", box(x + 11, y + 11, h + 5, 14, 14, 15, 5, "a"))
    )
    beam = (
        box(x + 4, y + 36, arm, 28, reach, 28, 4)
        + lines(
            "x",
            x + 32,
            [((y + 44, arm + 8), (y + 28 + reach, arm + 8)), ((y + 44, arm + 20), (y + 28 + reach, arm + 20))],
        )
        + on("z", arm + 28, rect(x + 8, y + 85, 20, 20, 3), "d")
    )
    return column, beam


def head(x, y, z, w=58, d=74):
    """The plate of the press, with its rod. The yellow band is the ink."""
    cx, cy = x + w / 2, y + d / 2
    return box(x, y, z, w, d, 5, 4, "a") + box(x, y, z + 5, w, d, 9, 4) + on(
        "z", z + 14, rect(x + 8, y + 8, w - 16, d - 16, 2), "d"
    ) + box(cx - 11, cy - 11, z + 14, 22, 22, 8, 3), box(cx - 5, cy - 5, z + 22, 10, 10, 96, 2)


def post(x, y, m="", h=122, w=72, d=66):
    """The control post. The button is the visitor's."""
    out = box(x - 6, y - 6, 0, w + 12, d + 12, 6, 6)
    profile = rounded([(x, 6), (x + w, 6), (x + w, h - 26), (x + 14, h), (x, h)], [0, 0, 3, 3, 3])
    out += prism(profile, "y", y, y + d)
    out += on("x", x + w, rect(y + 9, 18, d - 18, 30, 2), "p") + lines(
        "x", x + w, [((y + 15, 26 + 6 * i), (y + d - 15, 26 + 6 * i)) for i in range(3)]
    )
    out += lines("y", y + d, [((x + 7, 14), (x + 7, h - 12)), ((x + 11, 14), (x + 11, h - 12))])

    def slope(a, b, up=0):
        return P(x + 14 + a * (w - 14), y + b, h - 26 * a + up)

    out += el("d", path([slope(0.1, 6), slope(0.9, 6), slope(0.9, d - 6), slope(0.1, d - 6)]))

    def disc(size, up):
        return [
            slope(0.5 + size * math.cos(k * math.pi / 14) / (w - 14), d / 2 + size * math.sin(k * math.pi / 14), up)
            for k in range(28)
        ]

    base, cap, low = disc(21, 0), disc(16.5, 9), disc(16.5, 0)
    side = [cap[24]] + [low[k % 28] for k in range(24, 39)] + [cap[10]]
    out += el("t", path(base)) + el("o", path(base))
    return out + g("push", el("la", path(side)), el("ta", path(cap)), el("o", path(side, False), path(cap)))


def rule(x, y, z, w=54, d=70, cover="", notes=3):
    """A rule: the notes that prove it, stacked, under one cover."""
    return "".join(note(x + 4, y + 4, z + 9 * i) for i in range(notes)) + lid(x, y, z + 9 * notes, w, d, cover)


def lid(x, y, z, w=54, d=70, m="", h=8):
    """The cover: the text of the rule while it is a draft, a tick once it is approved."""
    out, top = box(x, y, z, w, d, h, 4, m), z + h
    if not m:
        return out + writing(x + 4, y + 4, top)
    return out + el(
        "e2",
        path(
            [P(x + w * 0.36, y + d * 0.66, top), P(x + w * 0.62, y + d * 0.56, top), P(x + w * 0.4, y + d * 0.2, top)],
            False,
        ),
    )


def ghost(x, y, z, w, d, h):
    """Where a part will go: a dashed box."""
    q = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    base, top = [P(*p, z) for p in q], [P(*p, z + h) for p in q]
    return el("h", path(top), path([top[1], base[1], base[2], base[3], top[3]], False), path([top[2], base[2]], False))
