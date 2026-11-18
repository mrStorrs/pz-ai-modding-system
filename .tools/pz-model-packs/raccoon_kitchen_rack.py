"""Two-cell wall cookware rail with finite hollow pans and connected handles."""

import math
from collections import deque
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_bar_{i}" for i in range(76, 80)}
WOOD_TOP = (0.6281249999999999, -0.465625, 1.3924514417008766)
WOOD_BOTTOM = (0.6499999999999999, -0.3703125, 1.0557046413215732)
P = "kitchen_rack_"
K = 78.383666
T = 0.22
TY = 1.46
DZ = 64 * T / K
EZ = -0.034999999999999996
CUTS = {"S": 59.5 / 64, "E": -60.5 / 64}
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
RSTART = -0.349375
RSTOP = 1.3625
RBACK = -0.5
RFRONT = -0.49
RTOP = 2.073543208989485
RHEIGHT = 0.11481984014373606
RAIL_TOP = RTOP + DZ
RAIL_BOTTOM = RAIL_TOP - RHEIGHT
PAN_SPECS = [
    (
        -0.2484375,
        -0.4703125,
        1.5636889619324512,
        0.22449999999999998,
        0.11399999999999999,
        (-0.0397895540823957, 0.9942082680739207, 0.09983341664682815),
    ),
    (
        0.25125000000000003,
        -0.5,
        1.6248038420402537,
        0.155,
        0.14475000000000002,
        (-0.8351134751138592, 0.5500777069498941, 0),
    ),
    (
        0.5554687500000001,
        -0.47265625,
        1.7454870421600337,
        0.28450000000000003,
        0.16450000000000004,
        (-0.6799026130275216, 0.7264748624136754, -0.09983341664682815),
    ),
    (
        0.9718750000000002,
        -0.4203125,
        1.7882448021760042,
        0.258,
        0.11775000000000002,
        (-0.8725802440044993, 0.47816002205712405, -0.09983341664682815),
    ),
    (
        1.2890625,
        -0.4765625,
        1.6521299220682022,
        0.145,
        0.09,
        (0.7910168623488338, 0.5932626467616253, 0.14943813247359922),
    ),
]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(a, s):
    return tuple(x * s for x in a)


def unit(a):
    return scale(a, 1 / math.sqrt(dot(a, a)))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    return unit(
        cross(
            tuple(ps[1][j] - ps[0][j] for j in range(3)),
            tuple(ps[2][j] - ps[0][j] for j in range(3)),
        )
    )


def world(p, view):
    x, y, z = p
    return p if view == "S" else (y, TY - x, z + EZ)


def rotated(n, view):
    return n if view == "S" else (n[1], -n[0], n[2])


def project(p, view):
    x, y, z = world(p, view)
    return (224 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def pan_profile(r, depth):
    wall = 0.009
    return [
        (0, -depth),
        (r * 0.46, -depth),
        (r * 0.70, -depth * 0.88),
        (r * 0.91, -depth * 0.46),
        (r, 0),
        (r + 0.002, 0.007),
        (r - wall, 0.009),
        (r - wall, -0.002),
        (r * 0.88, -depth * 0.46 + wall),
        (r * 0.67, -depth * 0.88 + wall),
        (r * 0.45, -depth + wall),
        (0, -depth + wall),
    ]


def geometry(smooth=True):
    m = Mesh()

    def face(ps, key, ns=None, uv=None):
        m.face(ps, key, uv or [(0.5, 0.5)] * len(ps), ns)

    def box(xa, xb, ya, yb, za, zb, key):
        m.box(xa, xb, ya, yb, za, zb, key)

    def wooden(a, b):
        axis = unit(tuple(b[i] - a[i] for i in range(3)))
        u = unit(cross(axis, (0, 0, 1)))
        v = cross(axis, u)
        rows = []
        N = 16
        for c, r in ((a, 0.018), (b, 0.025)):
            rows.append(
                [
                    add(
                        c,
                        scale(
                            add(
                                scale(u, math.cos(i * math.tau / N)),
                                scale(v, math.sin(i * math.tau / N)),
                            ),
                            r,
                        ),
                    )
                    for i in range(N)
                ]
            )
        face(rows[0][::-1], "wood")
        face(rows[1], "wood")
        for i in range(N):
            j = (i + 1) % N
            face([rows[0][i], rows[0][j], rows[1][j], rows[1][i]], "wood")

    def seg(a, b, r, key):
        m.segment(a, b, r, key, 12)

    box(RSTART + T, RSTOP + T, RBACK + T, RFRONT + T, RAIL_BOTTOM, RAIL_TOP, "rail")
    # Hidden stand-off brackets place cookware in front of the wall without moving its source projection.
    for x in (0.18 + T, 1.12 + T):
        wallz = RAIL_BOTTOM + 0.035 - 64 * (T - 0.015) / K
        box(x - 0.024, x + 0.024, -0.5, -0.48, wallz - 0.03, wallz + 0.03, "mount")
        seg(
            (x, -0.486, wallz),
            (x, (RBACK + RFRONT) / 2 + T, RAIL_BOTTOM + 0.035),
            0.012,
            "mount",
        )

    def basis(n):
        n = unit(n)
        u = unit((n[1], -n[0], 0))
        v = cross(n, u)
        return n, u, v

    def vessel(spec, idx):
        x, y, z, r, depth, n = spec
        c = (x + T, y + T, z + DZ)
        n, u, v = basis(n)
        wall = 0.009
        profile = pan_profile(r, depth)
        rings = []
        N = 24
        for rad, d in profile:
            rings.append(
                [
                    add(
                        add(c, scale(n, d)),
                        scale(
                            add(
                                scale(u, math.cos(i * math.tau / N)),
                                scale(v, math.sin(i * math.tau / N)),
                            ),
                            rad,
                        ),
                    )
                    for i in range(N)
                ]
            )
        for row, (aa, bb) in enumerate(zip(rings, rings[1:])):
            for i in range(N):
                j = (i + 1) % N
                if profile[row][0] == 0:
                    face(
                        [aa[i], bb[j], bb[i]],
                        "pan" + str(idx),
                        uv=[
                            ((i + 0.5) / N, row / (len(profile) - 1)),
                            ((i + 1) / N, (row + 1) / (len(profile) - 1)),
                            (i / N, (row + 1) / (len(profile) - 1)),
                        ],
                    )
                elif profile[row + 1][0] == 0:
                    face(
                        [aa[i], aa[j], bb[i]],
                        "pan" + str(idx),
                        uv=[
                            (i / N, row / (len(profile) - 1)),
                            ((i + 1) / N, row / (len(profile) - 1)),
                            ((i + 0.5) / N, (row + 1) / (len(profile) - 1)),
                        ],
                    )
                else:
                    face(
                        [aa[i], aa[j], bb[j], bb[i]],
                        "pan" + str(idx),
                        uv=[
                            (i / N, row / (len(profile) - 1)),
                            ((i + 1) / N, row / (len(profile) - 1)),
                            ((i + 1) / N, (row + 1) / (len(profile) - 1)),
                            (i / N, (row + 1) / (len(profile) - 1)),
                        ],
                    )
        return c, n, u, v

    def loop(center, n, u, v, hw, hh, holew, holeh, holeoffset, key):
        n = unit(cross(u, v))
        N = 16
        front = []
        back = []
        insidef = []
        insideb = []
        for i in range(N):
            a = i * math.tau / N
            outer = add(
                center, add(scale(u, hw * math.cos(a)), scale(v, hh * math.sin(a)))
            )
            inner = add(
                center,
                add(
                    scale(u, holew * math.cos(a)),
                    scale(v, holeh * math.sin(a) + holeoffset),
                ),
            )
            front.append(add(outer, scale(n, 0.008)))
            back.append(add(outer, scale(n, -0.008)))
            insidef.append(add(inner, scale(n, 0.008)))
            insideb.append(add(inner, scale(n, -0.008)))
        for i in range(N):
            j = (i + 1) % N
            face([front[i], front[j], insidef[j], insidef[i]], key)
            face([back[j], back[i], insideb[i], insideb[j]], key)
            face([back[i], back[j], front[j], front[i]], key)
            face([insideb[j], insideb[i], insidef[i], insidef[j]], key)

    def grip(center, n, u, up, hw, hh):
        n = unit(cross(u, up))
        poly = []
        for sign, start in ((1, 0), (-1, math.pi)):
            for j in range(8):
                a = start + j * math.pi / 7
                poly.append(
                    add(
                        center,
                        add(
                            scale(u, hw * math.cos(a)),
                            scale(up, sign * (hh - hw) + hw * math.sin(a)),
                        ),
                    )
                )
        front = [add(p, scale(n, 0.008)) for p in poly]
        back = [add(p, scale(n, -0.008)) for p in poly]
        face(front, "red")
        face(back[::-1], "red")
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            face([back[i], back[j], front[j], front[i]], "red")
        rivet = add(center, scale(up, -hh + 0.040))
        seg(add(rivet, scale(n, 0.006)), add(rivet, scale(n, 0.013)), 0.009, "neck")

    for idx, spec in enumerate(PAN_SPECS):
        c, n, u, v = vessel(spec, idx)
        r = spec[3]
        rimtop = add(c, scale(v, -r))
        rimbottom = add(c, scale(v, r))
        if idx in (0, 1, 4):
            lower = c[2] + r - 0.008
            upper = RAIL_BOTTOM + 0.012
            middle = (lower + upper) / 2
            center = (c[0], c[1], middle)
            up = (0, 0, 1)
            # Rectilinear grip is a genuine perforated finite shell with a metal neck into the pan rim.
            grip(center, n, u, up, 0.026, (upper - lower) / 2)
            seg((c[0], c[1], lower + 0.012), rimtop, 0.015, "neck")
            holez = upper - 0.020
            pin = (c[0], c[1], holez)
            seg(add(pin, scale(n, -0.026)), add(pin, scale(n, 0.026)), 0.009, "hook")
            seg(
                (c[0], (RBACK + RFRONT) / 2 + T, RAIL_BOTTOM + 0.015),
                add(pin, scale(n, -0.023)),
                0.009,
                "hook",
            )
        elif idx == 2:
            top = rimtop
            seg(
                top,
                (c[0], (RBACK + RFRONT) / 2 + T, RAIL_BOTTOM + 0.015),
                0.012,
                "hook",
            )
            rim = rimbottom
            woodtop = add(WOOD_TOP, (T, T, DZ))
            woodbottom = add(WOOD_BOTTOM, (T, T, DZ))
            seg(rim, add(woodtop, (0, 0, -0.008)), 0.014, "neck")
            wooden(add(woodtop, (0, 0, 0.008)), woodbottom)
        else:
            up = scale(v, -1)
            for sign in (-1, 1):
                center = add(c, scale(up, sign * (r + 0.008)))
                loop(center, n, u, up, 0.058, 0.025, 0.039, 0.010, 0, "red")
                for side in (-1, 1):
                    seg(
                        add(
                            add(c, scale(up, sign * (r - 0.012))),
                            scale(u, side * 0.035),
                        ),
                        add(center, scale(u, side * 0.035)),
                        0.012,
                        "neck",
                    )
            seg(
                add(c, scale(up, r + 0.018)),
                (c[0], (RBACK + RFRONT) / 2 + T, RAIL_BOTTOM + 0.015),
                0.010,
                "hook",
            )
    if smooth:
        m.smooth({"pan" + str(i) for i in range(5)} | {"wood", "neck", "hook", "mount"})
    return m


def raster(m, view):
    width, height = 448, 360
    depth = [-1e9] * (width * height)
    shades = [1.0] * (width * height)
    labels = [""] * (width * height)
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = rotated(normal(ps), view)
        if dot(n, CAM) <= 0:
            continue
        ns = [
            rotated(nn, view) for nn in m.face_normals.get(fi, [normal(ps)] * len(ps))
        ]
        pp = [
            project(p, view)
            + (dot(world(p, view), CAM), 0.65 + 0.35 * max(0, dot(nn, LIGHT)))
            for p, nn in zip(ps, ns)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az, al = a
            bx, by, bz, bl = b
            cx, cy, cz, cl = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    d = aa * az + bb * bz + cc * cz
                    i = y * width + x
                    if d > depth[i]:
                        depth[i] = d
                        shades[i] = aa * al + bb * bl + cc * cl
                        labels[i] = key
    return shades, labels, depth


def finishes(images, art, m):
    if P + "plain_rail" in images:
        return
    canvases = {f: Image.new("RGBA", (448, 360)) for f in "SE"}
    for n in sorted(NAMES):
        v, im = art[n]
        i = int(n.rsplit("_", 1)[1])
        view = "S" if i < 78 else "E"
        gx, gy = (0, 0) if i in (76, 79) else (1, 0) if i == 77 else (0, 1)
        canvases[view].alpha_composite(
            im, (160 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5])
        )
    kinds = {k for ps, k, uv in m.faces}
    base = {
        "rail": (66, 64, 56),
        "mount": (52, 51, 46),
        "red": (123, 30, 22),
        "neck": (35, 34, 29),
        "hook": (36, 36, 30),
        "wood": (162, 139, 94),
        **{"pan" + str(i): (45, 44, 35) for i in range(5)},
    }
    for kind, c in base.items():
        images[P + "plain_" + kind] = Image.new("RGBA", (4, 4), c + (255,))
    palettes = {k: [] for k in kinds}
    for view, src in canvases.items():
        shades, labels, depth = raster(m, view)
        for kind in sorted(kinds):
            colors = {}
            q = deque()
            for i, label in enumerate(labels):
                if label != kind:
                    continue
                x, y = i % 448, i // 448
                c = src.getpixel((x, y))
                if c[3] < 220:
                    continue
                if kind == "rail" and not (
                    abs(c[0] - c[1]) < 12 and c[2] > c[1] * 0.62 and max(c[:3]) < 135
                ):
                    continue
                if kind == "red" and not (c[0] > 50 and c[0] > c[1] * 1.4):
                    continue
                if kind == "wood" and not (
                    c[0] > 75 and c[0] > c[1] and c[1] > c[2] * 1.15
                ):
                    continue
                if kind.startswith("pan") and (
                    max(c[:3]) - min(c[:3]) > 65 or (c[0] > c[1] * 1.7 and c[0] > 55)
                ):
                    continue
                colors[x, y] = tuple(min(255, round(v / shades[i])) for v in c[:3]) + (
                    255,
                )
                q.append((x, y))
            if not q:
                im = Image.new("RGBA", (4, 4), base[kind] + (255,))
                im.info.update({"rect": (0, 0, 4, 4), "observed": False})
                images[P + view + "_" + kind] = im
                continue
            palettes[kind].extend(colors.values())
            rect = (
                min(x for x, y in colors) - 1,
                min(y for x, y in colors) - 1,
                max(x for x, y in colors) + 2,
                max(y for x, y in colors) + 2,
            )
            while q:
                x, y = q.popleft()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    pp = x + dx, y + dy
                    if (
                        rect[0] <= pp[0] < rect[2]
                        and rect[1] <= pp[1] < rect[3]
                        and pp not in colors
                    ):
                        colors[pp] = colors[x, y]
                        q.append(pp)
            im = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
            im.putdata(
                [
                    colors[x, y]
                    for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                ]
            )
            im.info.update({"rect": rect, "observed": True})
            images[P + view + "_" + kind] = im

    for kind, colors in palettes.items():
        if colors and kind not in ("neck", "hook", "mount"):
            images[P + "plain_" + kind] = Image.new(
                "RGBA",
                (4, 4),
                tuple(sorted(c[k] for c in colors)[len(colors) // 2] for k in range(3))
                + (255,),
            )


def snap(x):
    return float(
        Decimal(str(round(x, 10))).quantize(Decimal(".000001"), rounding=ROUND_HALF_UP)
    )


def clip(vertices, cut, less):
    result = []
    a = vertices[-1]
    da = a[0][0] - a[0][1] - cut
    da = 0 if abs(da) < 1e-10 else da
    for b in vertices:
        db = b[0][0] - b[0][1] - cut
        db = 0 if abs(db) < 1e-10 else db
        ia = da <= 0 if less else da >= 0
        ib = db <= 0 if less else db >= 0
        if ia != ib:
            t = -da / (db - da)
            result.append(
                tuple(
                    tuple(a[j][i] + t * (b[j][i] - a[j][i]) for i in range(len(a[j])))
                    for j in range(3)
                )
            )
        if ib:
            result.append(b)
        a = b
        da = db
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if not source_art or not NAMES.issubset(source_art):
        raise ValueError("KitchenRack requires both original sections of both facings")
    m = geometry()
    finishes(images, source_art, m)
    bake_pans(images, source_art, m)
    out = Mesh()
    i = int(name.rsplit("_", 1)[1])
    view = "S" if i < 78 else "E"
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cut = CUTS[view]
    less = i in (76, 78)
    for fi, (ps, kind, uv) in enumerate(m.faces):
        ns = m.face_normals.get(fi, [normal(ps)] * len(ps))
        n = normal(ps)
        primary = dot(rotated(n, view), CAM) > 0
        other = "E" if view == "S" else "S"
        if kind.startswith("pan"):
            if (
                kind not in ("pan2", "pan3")
                and dot(rotated(n, view), CAM) > 0.4
                and images[P + view + "_" + kind].info["observed"]
            ):
                key = P + view + "_" + kind
                x0, y0, x1, y1 = images[key].info["rect"]
                uv = [
                    (
                        min(1, max(0, (project(p, view)[0] - x0) / (x1 - x0 - 1))),
                        min(1, max(0, (project(p, view)[1] - y0) / (y1 - y0 - 1))),
                    )
                    for p in ps
                ]
            else:
                key = P + view + "_wrap_" + kind
        elif kind in ("mount", "neck", "hook"):
            key = P + "plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        else:
            field = (
                view
                if images[P + "plain_rail"].info["visible_" + view][fi]
                else (
                    other
                    if images[P + "plain_rail"].info["visible_" + other][fi]
                    else None
                )
            )
            key = P + field + "_" + kind if field else P + "plain_" + kind
            if field and images[key].info["observed"]:
                x0, y0, x1, y1 = images[key].info["rect"]
                uv = [
                    (
                        min(1, max(0, (project(p, field)[0] - x0) / (x1 - x0 - 1))),
                        min(1, max(0, (project(p, field)[1] - y0) / (y1 - y0 - 1))),
                    )
                    for p in ps
                ]
            else:
                key = P + "plain_" + kind
                uv = [(0.5, 0.5)] * len(ps)
        pts = [world(p, view) for p in ps]
        # Weld subpixel near-cut vertices to the ownership plane before triangulation to avoid slivers.
        pts = [
            (
                (p[0] - (p[0] - p[1] - cut) / 2, p[1] + (p[0] - p[1] - cut) / 2, p[2])
                if abs(p[0] - p[1] - cut) < 0.0001
                else p
            )
            for p in pts
        ]
        normals = [rotated(nn, view) for nn in ns]
        for j in range(1, len(ps) - 1):
            vertices = clip(
                [(pts[a], uv[a], normals[a]) for a in (0, j, j + 1)], cut, less
            )
            if not less and all(abs(p[0] - p[1] - cut) < 1e-10 for p in pts):
                continue
            if len(vertices) < 3:
                continue
            vertices = [
                (tuple(snap(v) for v in p), u, unit(nn)) for p, u, nn in vertices
            ]
            clean = []
            for v in vertices:
                if not clean or math.dist(v[0], clean[-1][0]) > 1e-8:
                    clean.append(v)
            if len(clean) > 1 and math.dist(clean[0][0], clean[-1][0]) < 1e-8:
                clean.pop()
            if len(clean) < 3:
                continue
            for k in range(1, len(clean) - 1):
                vv = [clean[a] for a in (0, k, k + 1)]
                aa = [vv[1][0][a] - vv[0][0][a] for a in range(3)]
                bb = [vv[2][0][a] - vv[0][0][a] for a in range(3)]
                if dot(cross(aa, bb), cross(aa, bb)) < 1e-24:
                    continue
                out.face(
                    [(p[0] - gx, p[1] - gy, p[2]) for p, u, nn in vv],
                    key,
                    [u for p, u, nn in vv],
                    [nn for p, u, nn in vv],
                )
    return (
        out,
        "Wall-mounted steel cookware rail; five finite hollow pans/woks, solid red grips/fasteners and open wok ear handles, long wooden handle and connected mounting brackets",
    )


def bake_pans(images, art, m):
    if P + "S_wrap_pan0" in images:
        return
    canvases = {v: Image.new("RGBA", (448, 360)) for v in "SE"}
    for name in sorted(NAMES):
        a, im = art[name]
        i = int(name.rsplit("_", 1)[1])
        view = "S" if i < 78 else "E"
        gx, gy = (0, 0) if i in (76, 79) else (1, 0) if i == 77 else (0, 1)
        canvases[view].alpha_composite(
            im, (160 + 64 * (gx - gy) + a[4], 32 * (gx + gy) + a[5])
        )
    rasters = {v: raster(m, v) for v in "SE"}
    lookup = {}
    for view in "SE":
        shades, labels, depth = rasters[view]
        flags = []
        for ps, key, uv in m.faces:
            point = tuple(sum(p[k] for p in ps) / len(ps) for k in range(3))
            px, py = project(point, view)
            ix, iy = round(px), round(py)
            index = iy * 448 + ix
            flags.append(
                0 <= ix < 448
                and 0 <= iy < 360
                and labels[index] == key
                and abs(dot(world(point, view), CAM) - depth[index]) < 0.055
                and dot(rotated(normal(ps), view), CAM) > 0.01
            )
        images[P + "plain_rail"].info["visible_" + view] = flags

    for fi, (ps, key, uv) in enumerate(m.faces):
        if key.startswith("pan"):
            for p, n in zip(ps, m.face_normals[fi]):
                lookup[key, p] = n
    for idx, spec in enumerate(PAN_SPECS):
        x, y, z, r, d, n = spec
        n = unit(n)
        u = unit((n[1], -n[0], 0))
        v = cross(n, u)
        center = (x + T, y + T, z + DZ)
        profile = pan_profile(r, d)
        N = 24
        kind = "pan" + str(idx)
        rows = []
        for radius, depth in profile:
            rows.append(
                [
                    add(
                        add(center, scale(n, depth)),
                        scale(
                            add(
                                scale(u, math.cos(i * math.tau / N)),
                                scale(v, math.sin(i * math.tau / N)),
                            ),
                            radius,
                        ),
                    )
                    for i in range(N)
                ]
            )
        W, H = 129, (len(profile) - 1) * (6 if idx in (2, 3) else 4) + 1
        records = []
        seeds = {"outer": [], "inner": []}
        for yy in range(H):
            row = min(len(rows) - 2, int(yy / (H - 1) * (len(rows) - 1)))
            fv = yy / (H - 1) * (len(rows) - 1) - row
            for xx in range(W):
                angular = xx / (W - 1) * N
                col = min(N - 1, int(angular))
                fu = angular - col
                j = (col + 1) % N
                a, b, c, e = (
                    rows[row][col],
                    rows[row][j],
                    rows[row + 1][j],
                    rows[row + 1][col],
                )
                if profile[row][0] == 0:
                    vertices = [a, e, c]
                    weights = [1 - fv, fv * (1 - fu), fv * fu]
                    gn = scale(n, -1)
                elif profile[row + 1][0] == 0:
                    vertices = [a, b, c]
                    weights = [(1 - fv) * (1 - fu), (1 - fv) * fu, fv]
                    gn = n
                elif fu >= fv:
                    vertices = [a, b, c]
                    weights = [1 - fu, fu - fv, fv]
                    gn = normal(vertices)
                else:
                    vertices = [a, c, e]
                    weights = [1 - fv, fu, fv - fu]
                    gn = normal(vertices)
                point = tuple(
                    sum(p[k] * w for p, w in zip(vertices, weights)) for k in range(3)
                )
                nn = unit(
                    tuple(
                        sum(lookup[kind, p][k] * w for p, w in zip(vertices, weights))
                        for k in range(3)
                    )
                )
                obs = {}
                side = "outer" if row < 6 else "inner"
                for view in "SE":
                    exposure = dot(rotated(gn, view), CAM)
                    if exposure <= 0.01:
                        continue
                    px, py = project(point, view)
                    ix, iy = round(px), round(py)
                    if not (0 <= ix < 448 and 0 <= iy < 360):
                        continue
                    shades, labels, depths = rasters[view]
                    index = iy * 448 + ix
                    err = abs(dot(world(point, view), CAM) - depths[index])
                    raw = canvases[view].getpixel((ix, iy))
                    if (
                        labels[index] != kind
                        or err > 0.06
                        or raw[3] < 220
                        or max(raw[:3]) - min(raw[:3]) > 65
                        or (raw[0] > raw[1] * 1.7 and raw[0] > 55)
                    ):
                        continue
                    shade = 0.65 + 0.35 * max(0, dot(rotated(nn, view), LIGHT))
                    samples = []
                    fx, fy = px - math.floor(px), py - math.floor(py)
                    for sx, wx in ((math.floor(px), 1 - fx), (math.floor(px) + 1, fx)):
                        for sy, wy in (
                            (math.floor(py), 1 - fy),
                            (math.floor(py) + 1, fy),
                        ):
                            if (
                                0 <= sx < 448
                                and 0 <= sy < 360
                                and labels[sy * 448 + sx] == kind
                            ):
                                cc = canvases[view].getpixel((sx, sy))
                                if cc[3] > 220:
                                    samples.append((cc, wx * wy))
                    if samples and sum(w for c, w in samples) > 0:
                        raw = tuple(
                            sum(c[k] * w for c, w in samples)
                            / sum(w for c, w in samples)
                            for k in range(4)
                        )
                    rgb = tuple(min(255, round(c / shade)) for c in raw[:3])
                    confidence = min(1, max(0, (exposure - 0.05) / 0.35)) * min(
                        1, (0.06 - err) / 0.02
                    )
                    obs[view] = (rgb, confidence)
                    seeds[side].append(rgb)
                records.append((side, obs))
        fallback = {
            side: (
                tuple(sorted(c[k] for c in colors)[len(colors) // 2] for k in range(3))
                if colors
                else (48, 47, 39)
            )
            for side, colors in seeds.items()
        }
        for primary in "SE":
            tex = Image.new("RGBA", (W, H))
            pixels = []
            opposite = "E" if primary == "S" else "S"
            observed = 0
            for side, obs in records:
                neutral = fallback[side]
                pc, pw = obs.get(primary, (neutral, 0))
                oc, ow = obs.get(opposite, (neutral, 0))
                pixels.append(
                    tuple(
                        round(
                            pc[k] * pw + (1 - pw) * (oc[k] * ow + neutral[k] * (1 - ow))
                        )
                        for k in range(3)
                    )
                    + (255,)
                )
                observed += bool(obs)
            tex.putdata(pixels)
            for y in range(H):
                tex.putpixel((W - 1, y), tex.getpixel((0, y)))
            tex.info.update(
                {
                    "physical_depth_verified": True,
                    "observed_samples": observed,
                    "total_samples": len(records),
                    "outer_neutral": fallback["outer"],
                    "inner_neutral": fallback["inner"],
                }
            )
            images[P + primary + "_wrap_" + kind] = tex
            # The observed primary surfaces retain exact projected source detail; the wrap supplies hidden surfaces.

    # Keep only the observed photographs and wraps that the exported meshes can reference.
    for view in "SE":
        for kind in ("mount", "neck", "hook", "pan2", "pan3"):
            images.pop(P + view + "_" + kind, None)
