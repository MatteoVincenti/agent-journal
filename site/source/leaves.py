"""Icons, and the Markdown files that go round the journal."""

from iso import P, box, el, g, lines, n, on, prism, rect, rounded, slab, words
from plates import chest

STROKE = 'fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"'


def icon(d, size=16):
    return f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 16 16" aria-hidden="true"><path {STROKE} d="{d}"/></svg>'


ICONS = {
    "arrow": icon("M2.5 8h10M9 4.5 12.5 8 9 11.5"),
    "copy": icon("M5.5 5.5h8v8h-8zM10.5 3v-.5h-8v8H3")
    .replace("<path", '<path class="ic"')
    .replace("</svg>", f'<path class="ok" {STROKE} d="M3 8.5 6.5 12 13 4.5"/></svg>'),
    "tick": icon("M3 8.5 6.5 12 13 4.5"),
    "folder": icon("M1.5 3h4.7l1.6 2h6.7v8.5h-13z"),
    "pause": icon("M5.5 3.5v9M10.5 3.5v9")
    .replace("<path", '<path class="hold"')
    .replace("</svg>", f'<path class="play" {STROKE} d="M5 3.5 12.5 8 5 12.5z"/></svg>'),
}

FILES = [
    ("entries", "JRN-3"),
    ("guidelines", "TST-12"),
    ("inbox", "Brief"),
    ("entries", "JRN-1"),
    ("raw", "Raw"),
    ("entries", "JRN-4"),
]
W, H, R = 112, 118, 290


def ellipse(r, z, kind):
    u, v = P(0, 0, z)
    return f'<ellipse class="{kind}" cx="{n(u)}" cy="{n(v)}" rx="{n(r * 1.2247)}" ry="{n(r * 0.7071)}"/>'


def rim(inner, outer, h):
    """The track: a flat ring with a body. One sees its near side, and the far side through the hole."""

    def size(r):
        return (r * 1.2247, r * 0.7071)

    def arc(r, u, v, sweep):
        return "A{} {} 0 0 {} {} {}".format(*map(n, size(r)), sweep, n(u), n(v))

    def whole(r):
        return f"M{n(-size(r)[0])} 0" + arc(r, size(r)[0], 0, 1) + arc(r, -size(r)[0], 0, 1) + "z"

    def wall(kind, r, side, end):
        a, b = size(r)
        sweep = int(side * end > 0)
        return el(
            kind,
            f"M{n(side * a)} 0"
            + arc(r, 0, end * b, sweep)
            + f"V{n(end * b + h)}"
            + arc(r, side * a, h, 1 - sweep)
            + "z",
        )

    a, b = size(inner)
    far = wall("r", inner, -1, -1) + wall("l", inner, 1, -1) + el("o", f"M{n(-a)} {h}" + arc(inner, a, h, 1))
    top = f'<path class="t" fill-rule="evenodd" d="{whole(outer)}{whole(inner)}"/>'
    a, b = size(outer)
    near = wall("l", outer, -1, 1) + wall("r", outer, 1, 1) + el("o", f"M{n(-a)} 0V{h}" + arc(outer, a, h, 0) + "V0")
    return far + top + near + el("o", whole(outer), whole(inner))


def file(i, kind, name):
    """A sheet that stands on the track. All of them face the same way, like every other plate of the drawing."""
    a, fold = -W / 2, 20
    outline = rounded([(a, 6), (a + W, 6), (a + W, 6 + H - fold), (a + W - fold, 6 + H), (a, 6 + H)])
    corner = [(a + W - fold, 6 + H), (a + W - fold, 6 + H - fold), (a + W, 6 + H - fold)]
    out = (
        slab_foot()
        + prism(outline, "y", -2, 0)
        + on("y", 0, corner, "l")
        + on("y", 0, corner, "o")
    )
    if kind == "inbox":
        out += on("y", 0, corner, "ta") + on("y", 0, corner, "o")
    if kind == "entries":
        out += on("y", 0, rect(a, 6, 9, H), "ta") + on("y", 0, rect(a, 6, 9, H), "o")
    if kind == "guidelines":
        band = [
            (a, H - 54),
            (a + W, H - 54),
            (a + W, 6 + H - fold),
            (a + W - fold, 6 + H - fold),
            (a + W - fold, 6 + H),
            (a, 6 + H),
        ]
        out += on("y", 0, band, "ta") + on("y", 0, band, "o")
    band = [
        (a, H - 54),
        (a + W, H - 54),
        (a + W, 6 + H - fold),
        (a + W - fold, 6 + H - fold),
        (a + W - fold, 6 + H),
        (a, 6 + H),
    ]
    out += g("hat", on("y", 0, band, "k")) + words("y", 0, a + 11, H - 46, name, 25, "w")
    out += lines(
        "y",
        0,
        [
            ((a + 11, y), (a + 11 + (W - 24) * s, y))
            for y, s in zip(range(int(H - 62), 14, -11), (0.95, 0.8, 0.9, 0.55))
        ],
    )
    return g("file", g("", out), data_kind=kind, data_i=i)


def slab_foot():
    return prism(rect(-26, -8, 52, 16, 3), "z", 0, 6)


def ring():
    """The journal in the middle and its files around it. The script moves them along the track."""
    import math

    track = rim(R - 30, R + 30, 12) + ellipse(R + 24, 0, "d") + ellipse(R - 24, 0, "d")
    placed = []
    for i, entry in enumerate(FILES):
        a = math.radians(45 + 60 * i)
        x, y = R * math.cos(a), R * math.sin(a)
        u, v = P(x, y)
        placed.append((x + y, f'<g class="seat-{i}" transform="translate({n(u)} {n(v)})">{file(i, *entry)}</g>'))
    placed.sort()
    back, front = "".join(f for d, f in placed if d < 0), "".join(f for d, f in placed if d >= 0)
    middle = slab(-112, -120, -12, 224, 228, 24, 12) + chest(-94, -104, 12, 188, 96, 74, 5, size=26)
    middle += g("script", box(-94, 46, 12, 188, 44, 34, 3) + words("y", 90, -82, 22, "journal.py", 27))
    # Further back than the centre, so that the sheet at the front leaves the name of the script free.
    return track + g("back", back) + f'<g class="middle" transform="translate(0 -24)">{middle}</g>' + g("front", front)
