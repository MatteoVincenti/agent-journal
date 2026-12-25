"""Isometric line drawing for the plates. x runs right and down, y left and down, z up. One unit is one SVG pixel."""

import math

C = math.cos(math.pi / 6)


def P(x, y, z=0):
    return (x - y) * C, (x + y) / 2 - z


def n(v):
    return f"{v:.1f}".removesuffix(".0").replace("-0.", "-.").removeprefix("0") or "0"


def path(points, close=True):
    out, last = "", None
    for u, v in points:
        now = n(u), n(v)
        if now != last:
            out += ("M" if last is None else "L") + now[0] + ("" if now[1].startswith("-") else " ") + now[1]
            last = now
    return out + ("z" if close else "")


def el(kind, *paths):
    d = "".join(paths)
    return f'<path class="{kind}" d="{d}"/>' if d else ""


def g(name, *parts, **attrs):
    more = "".join(f' {key.replace("_", "-")}="{value}"' for key, value in attrs.items())
    return f'<g class="{name}"{more}>{"".join(parts)}</g>'


def rounded(points, r=0, steps=5):
    """A convex outline as (a, b, corner): corner is 2 for a sharp edge, 1 where a curve starts or ends, 0 inside it."""
    if not isinstance(r, (list, tuple)):
        r = [r] * len(points)
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(points, points[1:] + points[:1]))
    if area < 0:
        points, r = points[::-1], r[::-1]
    out = []
    for i, (a, b) in enumerate(points):
        if not r[i]:
            out.append((a, b, 2))
            continue
        (pa, pb), (qa, qb) = points[i - 1], points[(i + 1) % len(points)]
        d1, d2 = math.atan2(b - pb, a - pa), math.atan2(qb - b, qa - a)
        turn = (d2 - d1) % (2 * math.pi)
        cut = r[i] * math.tan(turn / 2)
        ca, cb = a - cut * math.cos(d1) - r[i] * math.sin(d1), b - cut * math.sin(d1) + r[i] * math.cos(d1)
        for k in range(steps + 1):
            t = d1 + turn * k / steps
            out.append((ca + r[i] * math.sin(t), cb - r[i] * math.cos(t), int(k in (0, steps))))
    return out


def rect(a, b, w, h, r=0):
    return rounded([(a, b), (a + w, b), (a + w, b + h), (a, b + h)], r)


PLACE = {"z": lambda a, b, c: (a, b, c), "x": lambda a, b, c: (c, a, b), "y": lambda a, b, c: (a, c, b)}


def prism(outline, axis, c0, c1, m="", soft=True, edge="o"):
    """Extrude a convex outline and draw only what faces the reader."""

    def at(i, c):
        return P(*PLACE[axis](outline[i % len(outline)][0], outline[i % len(outline)][1], c))

    size, faces = len(outline), []
    for i in range(size):
        (a, b, _), (e, f, _) = outline[i], outline[(i + 1) % size]
        x, y, z = PLACE[axis](f - b, a - e, 0)
        tone = "" if x + y + z <= 1e-6 else max((x, "r"), (y, "l"), (z, "t"))[1]
        faces.append(tone)
    start = next(i for i in range(size) if faces[i] and not faces[i - 1])
    count = next(k for k in range(1, size + 1) if not faces[(start + k) % size])
    fills, first = [], 0
    for k in range(1, count + 1):
        if k == count or faces[(start + k) % size] != faces[(start + first) % size]:
            chain = range(start + first, start + k + 1)
            fills.append(
                el(
                    faces[(start + first) % size] + m,
                    path([at(i, c1) for i in chain] + [at(i, c0) for i in reversed(chain)]),
                )
            )
            first = k
    cap = path([at(i, c1) for i in range(size)])
    fills.append(el({"z": "t", "x": "r", "y": "l"}[axis] + m, cap))
    low = path([at(start, c1)] + [at(i, c0) for i in range(start, start + count + 1)] + [at(start + count, c1)], False)
    inner = [i for i in range(start + 1, start + count)]
    sharp = [path([at(i, c0), at(i, c1)], False) for i in inner if outline[i % size][2] == 2]
    curve = [path([at(i, c0), at(i, c1)], False) for i in inner if outline[i % size][2] == 1] if soft else []
    return "".join(fills) + el("d", *curve) + el(edge, cap, low, *sharp)


def box(x, y, z, w, d, h, r=0, m="", **more):
    return prism(rect(x, y, w, d, r), "z", z, z + h, m, **more)


def on(axis, c, points, kind, close=True):
    return el(kind, path([P(*PLACE[axis](p[0], p[1], c)) for p in points], close))


def lines(axis, c, pairs, kind="d"):
    return el(kind, *[path([P(*PLACE[axis](*p, c)), P(*PLACE[axis](*q, c))], False) for p, q in pairs])


def ring(axis, c, a, b, r, kind="d"):
    u, v = P(*PLACE[axis](a, b, c))
    turn = {"z": 0, "x": -60, "y": 60}[axis]
    spin = f' transform="rotate({turn} {n(u)} {n(v)})"' if turn else ""
    return f'<ellipse class="{kind}" cx="{n(u)}" cy="{n(v)}" rx="{n(r * 1.2247)}" ry="{n(r * 0.7071)}"{spin}/>'


def words(axis, c, a, b, text, size=12, kind="w", anchor="start"):
    """Lettering that lies on a face. It follows the bottom edge of the face from left to right. On the ground "z" runs up and "floor" runs down."""
    u, v = P(*PLACE["z" if axis == "floor" else axis](a, b, c))
    m = {"y": (C, 0.5, 0, 1), "x": (C, -0.5, 0, 1), "z": (C, -0.5, C, 0.5), "floor": (C, 0.5, -C, 0.5)}[axis]
    kind += " floor" if axis in ("z", "floor") and not c else ""
    return f'<text class="{kind}" transform="matrix({" ".join(f"{k:.3f}" for k in m)} {n(u)} {n(v)})" font-size="{size}" text-anchor="{anchor}">{text}</text>'


def slab(x, y, z, w, d, h, r=10, m="", lip=5):
    """A platform: a body and a light line where its top edge is bevelled."""
    return box(x, y, z, w, d, h, r, m) + on(
        "z", z + h, rect(x + lip, y + lip, w - 2 * lip, d - 2 * lip, max(r - lip, 2)), "d"
    )
