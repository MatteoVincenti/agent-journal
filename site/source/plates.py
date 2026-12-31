"""The smaller plates: five things to ask of the journal, the installation in layers and the folder."""

import parts as part
from iso import P, box, el, g, lines, on, path, prism, rect, ring, slab, words
from plant import clip, inside


def card(x, y, z, d=74, h=46, m=""):
    """A sheet standing in a drawer, facing right."""
    a = y + d - 8
    return (
        box(x - 1.5, y, z, 1.5, d, h, 0, m)
        + lines("x", x, [((a, z + h - 10), (y + 18, z + h - 10))], "o")
        + lines(
            "x",
            x,
            [
                ((a, z + h - 18), (y + 10, z + h - 18)),
                ((a, z + h - 25), (y + 14, z + h - 25)),
                ((a, z + h - 32), (y + 30, z + h - 32)),
            ],
        )
    )


def find():
    """A drawer comes out and one card rises."""
    x, y = -72, -56
    out = slab(x - 14, y - 14, 0, 124, 140, 10) + box(x, y, 10, 84, 112, 122, 5)
    out += "".join(part.drawer("x", x + 84, y + 5, 14 + 38.5 * i, 102, 35) for i in range(3))
    out += on("y", y + 112, rect(x + 12, 88, 40, 26, 2), "p") + lines(
        "y", y + 112, [((x + 17, 96 + 6 * i), (x + 46, 96 + 6 * i)) for i in range(3)]
    )
    front = x + 84
    drawer = box(front, y + 7, 53, 66, 98, 22, 0) + on("z", 75, rect(front, y + 10, 62, 92), "l")
    for i in range(7):
        c = card(front + 8 + 8 * i, y + 17, 57, 78, 30)
        drawer += (
            f'<g clip-path="url(#rim)">{g("mv up", card(front + 8 + 8 * i, y + 17, 57, 78, 58, "a"))}</g>' if i == 3 else c
        )
    drawer += box(front + 62, y + 5, 52, 4, 102, 36, 0) + part.drawer("x", front + 66, y + 5, 52, 102, 35)
    return clip("rim", (front, front + 62, y + 9, y + 105, 75, 175)) + out + drawer


def share():
    """One note goes from a project to another."""
    out = slab(-62, -112, 0, 116, 224, 14)
    out += words("x", 54, 104, 2.5, "harbor-web", 18) + words("x", 54, -22, 2.5, "atlas-api", 18)
    out += part.terminal(-50, 48, 14, 34, 50, 48, who="claude") + part.terminal(-50, -98, 14, 34, 50, 48, who="codex")
    out += on("z", 14, rect(2, -100, 44, 200, 4), "d") + part.ghost(4, -98, 14, 40, 54, 9)
    return out + part.note(4, 44, 14) + g("mv send", part.note(4, 44, 14))


def recheck():
    """A rule passes under the gate. Its sources are read again."""
    out = part.belt_y(-46, -122, 122, 0, 92)
    back = box(-70, -16, 0, 14, 32, 118, 2)
    front = box(56, -16, 0, 14, 32, 118, 2) + box(-74, -20, 118, 148, 40, 18, 4)
    front += (
        "".join(on("y", 20, rect(-60 + 11 * i, 123, 6, 8, 1), "k") for i in range(4))
        + ring("y", 20, 58, 127, 4)
        + ring("x", 70, 0, 60, 7)
        + ring("x", 70, 0, 60, 3)
    )
    rule = g("mv pass", part.rule(-39, 40, 20, cover="a"))
    beam = g("mv scan", on("y", 0, rect(-52, 20, 104, 98), "z") + lines("y", 0, [((-52, 62), (52, 62))], "h"))
    return back + out + rule + beam + front


def grow():
    """Approved rules drop into one casing."""
    out = slab(-92, -76, 0, 184, 152, 12) + box(-78, -62, 12, 156, 124, 48, 8)
    out += words("y", 62, -64, 26, "SKILL.md", 17) + lines("y", 62, [((36, 26), (62, 26)), ((36, 33), (62, 33))])
    out += (
        "".join(ring("x", 78, y, 36, 3) for y in (-48, 48))
        + on("x", 78, rect(-34, 22, 68, 28, 3), "p")
        + lines("x", 78, [((-26, 30), (26, 30)), ((-26, 36), (26, 36)), ((-26, 42), (6, 42))])
    )
    for i, x in enumerate((-62, -16, 30)):
        out += on("z", 60, rect(x, -46, 32, 92, 3), "k")
        out += el(
            "h", *[path([P(a, b, 60), P(a, b, 104)], False) for a, b in ((x + 3, 43), (x + 29, 43), (x + 29, -43))]
        )
        out += g(
            f"mv drop d{i}",
            box(x + 3, -43, 104, 26, 86, 34, 3)
            + lines("x", x + 29, [((-37, 104 + 8 * k), (37, 104 + 8 * k)) for k in range(1, 3)])
            + box(x + 2, -44, 130, 28, 88, 8, 3, "a"),
        )
    return out


def forget():
    """One project's drawer leaves. The outline shows what would go before anything does."""
    x, y = -80, -56
    out = slab(x - 12, y - 14, 0, 116, 140, 10) + box(x, y, 10, 78, 112, 122, 5)
    front = x + 78
    out += "".join(part.drawer("x", front, y + 5, 14 + 38.5 * i, 102, 35) for i in (0, 2)) + on(
        "x", front, rect(y + 5, 52.5, 102, 35, 2), "k"
    )
    drawer = box(front + 34, y + 7, 53, 58, 98, 26, 0) + on("z", 79, rect(front + 38, y + 11, 50, 90), "l")
    drawer += "".join(part.ghost(front + 40 + 17 * i, y + 16, 80, 9, 80, 34) for i in range(3))
    drawer += box(front + 92, y + 5, 52, 4, 102, 36, 0) + part.drawer("x", front + 96, y + 5, 52, 102, 35, "ta")
    return (
        out
        + el(
            "h",
            path([P(front, y + 105, 53), P(front + 34, y + 105, 53)], False),
            path([P(front, y + 7, 79), P(front + 34, y + 7, 79)], False),
        )
        + g("mv leave", drawer)
    )


def layers():
    """What the installation leaves on the computer: the journal, the skill and the agents, one above the other."""
    base = g("base", slab(-128, -108, 0, 256, 216, 14, 12))
    journal = (
        base
        + g("", chest(-112, -84, 14, 138, 128, 62))
        + box(42, -84, 14, 72, 128, 40, 4)
        + words("x", 114, 36, 28, "journal.py", 20)
        + on("z", 54, rect(48, -78, 60, 116, 3), "d")
    )
    skill = (
        base
        + part.note(-96, -84, 14, 118, 168, 22)
        + words("y", 84, -84, 20, "SKILL.md", 17)
        + "".join(part.note(44, y, 14, 60, 76) for y in (-84, 8))
    )
    clients = base + "".join(
        part.terminal(-70, y, 14, 38, 42, 48, who=who) + part.sheet(6, y + 1, 14, 32, 40)
        for who, y in (("claude", -96), ("codex", -46), ("copilot", 4), ("opencode", 54))
    )
    # The guides hang from the highest layer behind all of them, and end on the lowest.
    posts = g(
        "layer l2", el("h", *[path([P(u, v, -LIFT[1]), P(u, v, 0)], False) for u, v in ((-122, 102), (122, -102))])
    )
    return (
        '<defs><clipPath id="floor"><path d="M-230-700H230V-6H-230z"/></clipPath></defs>',
        f'<g clip-path="url(#floor)">{posts}</g>',
        g("layer l0", journal),
        g("layer l1", skill),
        g("layer l2", clients),
    )


LIFT = (232, 412)  # how far the second and the third layer rise


def chest(x, y, z, w, d, h, count=6, name="journal", size=20):
    """The open folder with its files."""
    out = (
        on("y", y, rect(x, z, w, h), "l")
        + on("x", x, rect(y, z, d, h), "r")
        + el(
            "o",
            path([P(x, y + d, z + h), P(x, y, z + h), P(x + w, y, z + h)], False),
            path([P(x, y, z + h), P(x, y, z)], False),
        )
    )
    gap = (d - 26) / count
    for i in range(count):
        c, a, up = y + 12 + gap * i, x + 10 + (i % 2) * 5, h + 12 + (i * 5) % 11
        out += (
            on("y", c, rect(a, z + 6, w - 25, up - 6, 2), "p")
            + lines("y", c, [((a + 9, z + up - 8), (a + 9 + (w - 40) * 0.55, z + up - 8))], "o")
            + lines(
                "y",
                c,
                [((a + 9, z + up - 15), (a + w - 38, z + up - 15)), ((a + 9, z + up - 21), (a + w - 52, z + up - 21))],
            )
        )
    out += prism(rect(x, z, w, h, 0), "y", y + d - 3, y + d) + prism(rect(y, z, d, h, 0), "x", x + w - 3, x + w)
    return (
        out
        + words("y", y + d, x + 12, z + 12, name, size)
        + on("x", x + w, rect(y + d * 0.28, z + h * 0.3, d * 0.44, h * 0.36, 3), "ta")
        + on("x", x + w, rect(y + d * 0.28, z + h * 0.3, d * 0.44, h * 0.36, 3), "o")
        + lines("x", x + w, [((y + d * 0.36, z + h * 0.48), (y + d * 0.64, z + h * 0.48))], "o")
    )


BAYS = {"claude": -292, "codex": 44, "copilot": 178, "opencode": 310}  # where each agent stands along the line
SIDING = 206  # how far the journal stands from its place on the line


def line():
    """Four agents on one belt and a board with a switch. With the switch off the journal waits on a siding, and the lesson stays where it is."""
    deck, top = 30, 50
    names = (("Claude Code", -304), ("Codex", 32), ("Copilot CLI", 146), ("OpenCode", 284))
    receivers = ("codex", "copilot", "opencode")
    bx = 88
    board = "".join(box(x, -146, 0, 9, 9, 104, 0) for x in (bx + 24, bx + 238)) + box(bx, -150, 104, 272, 18, 58, 4)
    board += on("y", -132, rect(bx + 6, 110, 260, 46, 2), "d") + words("y", -132, bx + 16, 125, "Shared journal", 26)
    track = rect(bx + 204, 119, 50, 28, 2)
    knob = box(bx + 207, -132, 122, 21, 8, 22, 1)
    board += on("y", -132, track, "t groove") + on("y", -132, track, "o") + g("knob", knob)
    x, y, w, d = -94, -6, 112, 98
    out = slab(x - 14, y - SIDING - 14, 0, w + 28, SIDING, deck, 12) + g("board", board) + slab(-318, -114, 0, 740, 210, deck, 14)
    out += lines("z", deck, [((a, y - SIDING + 4), (a, 2)) for a in (x + 14, x + w - 14)])

    def agent(who):
        at = BAYS[who], -100, deck, 44, 64, 60
        return g(f"agent {who}", part.terminal(*at, who=who), "" if who == "claude" else g("got", part.screen(*at, who=who)))

    body = box(x, y, deck, w, d, 46, 4) + part.mouth("x", x + w, y + 10, top - 2, 78, 24)
    body += chest(x + 5, y + 5, deck + 46, w - 10, d - 10, 50, 5, size=27)
    places = "".join(
        on("z", top, rect(BAYS[who] + 2, 12, 46, 62, 3), "h") + words("z", top, BAYS[who] + 38, 55, "?", 44) for who in receivers
    )
    out += g("names", *[words("y", 96, start, 7, name, 25) for name, start in names])
    # The journal passes behind the receiving agents on its way, and stands before the first.
    out += agent("claude") + part.belt_x(6, -306, 410, deck, 74) + g("places", places)
    out += g("lesson", part.sheet(BAYS["claude"] + 2, 12, top)) + g("vacant", on("z", top, rect(x, 10, w, 66, 4), "h"))
    out += g("body", body) + "".join(agent(who) for who in receivers)
    copies = "".join(g(f"copy-{who}", part.sheet(BAYS[who] + 2, 12, top, m="a")) for who in reversed(receivers))
    return clip("exit", (x + w, 410, 0, 86, top, top + 6)) + out + inside("exit", copies)


def small(kind):
    """The same piece at each stage, and a drawer that stays closed."""
    return {
        "sheet": lambda: part.sheet(-23, -31, 6),
        "note": lambda: part.note(-23, -31, 4),
        "draft": lambda: part.rule(-27, -35, -10),
        "closed": lambda: (
            box(-26, -34, -14, 52, 68, 38, 4)
            + part.drawer("x", 26, -30, -10, 60, 30)
            + el(
                "o", path([P(26, 7, 8), P(26, 7, 14), P(26, 4, 18), P(26, -4, 18), P(26, -7, 14), P(26, -7, 8)], False)
            )
            + on("x", 26, rect(-10, -6, 20, 15, 2), "ta")
            + on("x", 26, rect(-10, -6, 20, 15, 2), "o")
        ),
    }[kind]()


def missing(kind):
    """What the journal does not do: a real piece, and in dashes the one that is not there. The group "go" is the part that tries."""
    if kind == "gain":
        return part.ghost(10, -31, -10, 46, 62, 30) + g("go", part.note(-50, -31, -10))
    if kind == "meaning":
        # A question, the note that would answer it, and the link between them that is not found.
        def page(x, y, marks):
            return box(x, y, -8, 32, 44, 3, 3) + marks

        rows = lines("z", -5, [((-38 + 8 * i, 36), (-38 + 8 * i, 5 + 7 * i)) for i in range(3)], "e")
        question = words("z", -5, 41, -13, "?", 40)
        link = g("go", el("h", path([P(-10, 10, -8), P(10, -10, -8)], False)))
        return page(14, -42, question) + link + page(-46, -2, rows)
    if kind == "secrets":
        # A key that has passed the filter.
        grille = box(-34, -40, -22, 10, 74, 62, 3) + on("x", -24, rect(-34, -14, 62, 46, 2), "k")
        grille += lines("x", -24, [((-34 + 62 * i / 6, -14), (-34 + 62 * i / 6, 32)) for i in range(1, 6)], "s")
        bow, hole = rect(4, -34, 28, 26, 9), rect(12, -27, 12, 12, 5)
        blade = [(14, -9), (14, 36), (30, 36), (30, 29), (22, 29), (22, 23), (28, 23), (28, 16), (22, 16), (22, -9)]
        key = [on("z", -18, shape, kind) for shape, tone in ((blade, "ta"), (bow, "ta"), (hole, "t")) for kind in (tone, "o")]
        return grille + g("go", *key)
    if kind == "sync":
        # Two computers, and a sheet that stays on the first one. Where its copy would be there is only an outline.
        far = part.terminal(4, -58, -22, 26, 42, 40, glyph=False) + part.ghost(6, -54, 18, 22, 32, 3)
        return far + part.terminal(-42, 4, -22, 26, 42, 40) + g("go", part.sheet(-40, 8, 18, 22, 32))
    # A terminal whose balloon is empty and only sketched: nothing is said until someone asks.
    u, v = P(-6, 0, 34)
    balloon = f"M{u + 6:.0f} {v - 34:.0f}h52a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6h-32l-12 10v-10h-8a6 6 0 0 1-6-6v-20a6 6 0 0 1 6-6z"
    return part.terminal(-41, -12, -30, 34, 58, 50, who="copilot") + g("go", el("h", balloon))


def beside(kind):
    """What a session receives: the whole file, or the one note that answers."""
    out = (
        slab(-62, -112, 0, 116, 224, 14)
        + part.terminal(-50, -98, 14, 34, 50, 48, who="claude")
        + on("z", 14, rect(2, -100, 44, 200, 4), "d")
    )
    if kind == "file":
        pile = [part.note(4, -8, 14 + 9 * i, 40, 54, m="a" if i == 6 else "") for i in range(7)]
        return out + g("go", *pile)
    return out + chest(-54, 14, 14, 100, 90, 52, 5, size=17) + g("go", part.sheet(4, -98, 14, 40, 54, "a"))
