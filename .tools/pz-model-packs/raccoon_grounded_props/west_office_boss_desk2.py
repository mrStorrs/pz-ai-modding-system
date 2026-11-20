"""Two-cell West District executive desk with its source-visible office contents."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "west_boss_desk2_"
NAMES = {f"shisan_rpd6_{i}" for i in range(100, 104)}
K = 78.383666
TOP = 1.02
U0, U1, UM = 0.12, 1.88, 1.0
VC, VW = 0.75, 0.34
SHIFT = {"S": (-0.37, -0.63), "E": (-1.20, -0.97)}


def world(f, u, v, z):
    v += VC
    if f == "S":
        x, y = u, v
    elif f == "E":
        x, y = v, 2 - u
    else:
        raise ValueError(f)
    dx, dy = SHIFT[f]
    return (x + dx, y + dy, z)


def _rgb(art, test, default):
    pts = []
    for _, im in art.values():
        for r, g, b, a in im.convert("RGBA").getdata():
            if a > 100 and test(r, g, b):
                pts.append((r, g, b))
    if not pts:
        return default
    return tuple(sorted(p[i] for p in pts)[len(pts) // 2] for i in range(3))


def _materials(art, images):
    colors = {
        "wood": _rgb(
            art, lambda r, g, b: r > g * 1.2 and g > b * 1.08 and r < 180, (94, 49, 28)
        ),
        "leather": _rgb(
            art,
            lambda r, g, b: g > r * 1.15 and g > b * 1.1 and g > 35 and r < 130,
            (35, 72, 52),
        ),
        "brass": _rgb(
            art,
            lambda r, g, b: r > 100 and g > b * 1.25 and r > g * 1.05,
            (164, 112, 45),
        ),
        "paper": _rgb(
            art,
            lambda r, g, b: r > g * 0.9 and g > b * 0.9 and r > 130,
            (177, 170, 143),
        ),
        "dark": (
            max(
                0,
                int(
                    _rgb(
                        art,
                        lambda r, g, b: r > g * 1.2 and g > b * 1.08 and r < 180,
                        (94, 49, 28),
                    )[0]
                    * 0.55
                ),
            ),
            25,
            16,
        ),
        "green": (47, 83, 44),
        "woodlight": (130, 76, 40),
        "black": (30, 29, 24),
        "book": (96, 48, 31),
    }
    keys = {n: PREFIX + n for n in colors}
    if all(k in images for k in keys.values()):
        return keys
    for n, c in colors.items():
        k = PREFIX + n
        keys[n] = k
        if k not in images:
            images[k] = Image.new("RGBA", (8, 8), c + (255,))
    # Seed the opaque wood finish with a bounded crop from source wood pixels.
    best, bestscore = None, 0
    for _, src in art.values():
        src = src.convert("RGBA")
        if src.width < 8 or src.height < 8:
            continue
        px = src.load()
        for y in range(0, src.height - 7, 4):
            for x in range(0, src.width - 7, 4):
                score = sum(
                    1
                    for yy in range(y, y + 8)
                    for xx in range(x, x + 8)
                    if (
                        lambda q: (
                            q[3] > 150
                            and q[0] > q[1] * 1.18
                            and q[1] > q[2] * 1.05
                            and q[0] < 190
                        )
                    )(px[xx, yy])
                )
                if score > bestscore:
                    bestscore, best = score, src.crop((x, y, x + 8, y + 8))
    if best is not None and bestscore >= 40:
        base = colors["wood"]
        px = best.load()
        tex = Image.new("RGBA", (16, 16))
        dst = tex.load()
        for y in range(16):
            for x in range(16):
                q = px[x // 2, y // 2]
                dst[x, y] = tuple(
                    round(base[i] * 0.92 + q[i] * 0.08) for i in range(3)
                ) + (255,)
        images[keys["wood"]] = tex
    return keys


def _box(a, b, c, d, z0, z1, mat):
    m = Mesh()
    m.box(a, b, c, d, z0, z1, mat)
    return m


def _obox(f, a, b, c, d, z0, z1, mat):
    base = _box(a, b, c, d, z0, z1, mat)
    mapped = Mesh()
    for pts, key, uv in base.faces:
        mapped.face([world(f, x, y, z) for x, y, z in pts], key, uv)
    return mapped


def _segment(a, b, r, mat):
    m = Mesh()
    m.segment(a, b, r, mat, sides=8)
    return m


def _poly_prism(points, z0, z1, mat):
    m = Mesh()
    low = [(x, y, z0) for x, y in points]
    high = [(x, y, z1) for x, y in points]
    area = sum(
        points[i - 1][0] * p[1] - p[0] * points[i - 1][1] for i, p in enumerate(points)
    )
    if area < 0:
        low.reverse()
        high.reverse()
    m.face(list(reversed(low)), mat)
    m.face(high, mat)
    for i in range(len(high)):
        j = (i + 1) % len(high)
        m.face([low[i], low[j], high[j], high[i]], mat)
    return m


def _beam(f, a, b, r, mat):
    return _segment(world(f, *a), world(f, *b), r, mat)


def _cell(props, f):
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    return gx if f == "S" else 1 - gy


def _desk_section(f, cell, M):
    m = Mesh()
    a, b = (U0, UM - 0.001) if cell == 0 else (UM + 0.001, U1)
    # Separate leather inset and closed wooden slab, both with explicit face UVs.
    corners = [
        world(f, a, -VW, TOP),
        world(f, b, -VW, TOP),
        world(f, b, VW, TOP),
        world(f, a, VW, TOP),
    ]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    low = [(x, y, TOP - 0.065) for x, y, z in corners]
    high = [(x, y, z) for x, y, z in corners]
    m.face(list(reversed(low)), M["wood"])
    m.face(high, M["wood"], uv)
    for i in range(4):
        j = (i + 1) % 4
        m.face([low[i], low[j], high[j], high[i]], M["wood"])
    # inset leather pad with a narrow dark stitched border
    inset = [
        world(f, a + 0.045, -VW + 0.045, TOP + 0.003),
        world(f, b - 0.045, -VW + 0.045, TOP + 0.003),
        world(f, b - 0.045, VW - 0.045, TOP + 0.003),
        world(f, a + 0.045, VW - 0.045, TOP + 0.003),
    ]
    padlow = [(x, y, z - 0.006) for x, y, z in inset]
    m.face(list(reversed(padlow)), M["leather"])
    m.face(inset, M["leather"], uv)
    for i in range(4):
        j = (i + 1) % 4
        m.face([padlow[i], padlow[j], inset[j], inset[i]], M["leather"])
    # apron below both long edges
    for v in (-VW + 0.075, VW - 0.075):
        m.add(_beam(f, (a + 0.02, v, 0.928), (b - 0.02, v, 0.928), 0.045, M["dark"]))
    if cell == 0:
        # single drawer pedestal under the source-authored contents end
        m.add(_obox(f, 0.16, 0.72, -0.27, 0.27, 0.04, 0.946, M["wood"]))
        # recessed drawer and cabinet fronts on visible outer side
        m.add(_obox(f, 0.155, 0.725, -0.287, -0.264, 0.39, 0.79, M["woodlight"]))
        m.add(_obox(f, 0.20, 0.68, -0.296, -0.282, 0.43, 0.75, M["wood"]))
        for z in (0.46, 0.57, 0.68):
            m.add(_obox(f, 0.22, 0.66, -0.303, -0.291, z, z + 0.018, M["dark"]))
            m.add(
                _segment(
                    world(f, 0.44, -0.30, z + 0.035),
                    world(f, 0.52, -0.30, z + 0.035),
                    0.009,
                    M["brass"],
                )
            )
        # far-side drawer fronts remain modeled as one flush panel
        m.add(_obox(f, 0.155, 0.725, 0.266, 0.291, 0.39, 0.79, M["woodlight"]))
        for z in (0.46, 0.57, 0.68):
            m.add(
                _segment(
                    world(f, 0.44, 0.296, z + 0.035),
                    world(f, 0.52, 0.296, z + 0.035),
                    0.009,
                    M["brass"],
                )
            )
        # cabinet foot plinth
        m.add(_obox(f, 0.13, 0.75, -0.29, 0.29, 0, 0.095, M["dark"]))
    else:
        # open knee bay with a broad, closed end panel and rear crossbar
        # panel is a true thin volume in world basis
        m.add(_obox(f, 1.52, 1.80, -0.28, 0.28, 0, 0.968, M["wood"]))
        m.add(_beam(f, (1.45, 0.28, 0.08), (1.78, 0.28, 0.08), 0.035, M["dark"]))
    return m


def _lamp(f, M):
    m = Mesh()
    u, v = 0.29, -0.08
    x, y, _ = world(f, u, v, TOP)
    m.add(
        _poly_prism(
            [
                (
                    x + 0.04 * math.cos(i * math.tau / 16),
                    y + 0.04 * math.sin(i * math.tau / 16),
                )
                for i in range(16)
            ],
            TOP - 0.009,
            TOP + 0.035,
            M["brass"],
        )
    )
    m.add(
        _segment(
            world(f, u, v, TOP + 0.03), world(f, u, v, TOP + 0.504), 0.018, M["brass"]
        )
    )
    # shallow rounded green shade
    xx, yy, _ = world(f, u + 0.02, v, TOP + 0.35)
    shade = Mesh()
    shade.ellipsoid(
        xx, yy, TOP + 0.52, 0.115, 0.058, 0.04, M["green"], sides=16, rings=4
    )
    m.add(shade)
    for dv in (-0.039, 0.039):
        m.add(
            _segment(
                world(f, u - 0.04, v + dv, TOP + 0.496),
                world(f, u - 0.04, v + dv, TOP + 0.54),
                0.006,
                M["brass"],
            )
        )
    return m


def _paperstack(f, M):
    m = Mesh()
    for i, (u, v, z, dx, dy, mat) in enumerate(
        [
            (0.68, -0.10, TOP + 0.012, 0.22, 0.16, M["paper"]),
            (0.70, -0.09, TOP + 0.021, 0.19, 0.14, M["paper"]),
            (0.73, -0.08, TOP + 0.030, 0.15, 0.11, M["book"]),
        ]
    ):
        # physical rectangular layers on the writing surface
        pts = [
            world(f, u - dx / 2, v - dy / 2, z),
            world(f, u + dx / 2, v - dy / 2, z),
            world(f, u + dx / 2, v + dy / 2, z),
            world(f, u - dx / 2, v + dy / 2, z),
        ]
        mm = Mesh()
        low = [(x, y, zz - 0.015) for x, y, zz in pts]
        mm.face(list(reversed(low)), mat)
        mm.face(pts, mat)
        for j in range(4):
            k = (j + 1) % 4
            mm.face([low[j], low[k], pts[k], pts[j]], mat)
        m.add(mm)
    return m


def _books(f, M):
    m = Mesh()
    for u, v, z, w, d, h, c in [
        (1.35, 0.13, TOP - 0.005, 0.24, 0.16, 0.075, M["book"]),
        (1.38, 0.13, TOP + 0.066, 0.20, 0.14, 0.065, M["dark"]),
    ]:
        m.add(_obox(f, u - w / 2, u + w / 2, v - d / 2, v + d / 2, z, z + h, c))
    # small upright desk pennant/sign on a thin brass stem
    m.add(
        _segment(
            world(f, 1.62, 0.14, TOP - 0.007),
            world(f, 1.62, 0.14, TOP + 0.20),
            0.008,
            M["brass"],
        )
    )
    # Thin triangular pennant is a closed prism standing in the vertical u/z plane.
    tri = [(1.615, TOP + 0.193), (1.80, TOP + 0.23), (1.80, TOP + 0.08)]
    low = [world(f, u, 0.134, z) for u, z in tri]
    high = [world(f, u, 0.146, z) for u, z in tri]
    flag = Mesh()
    faces = [list(reversed(low)), high]
    for i in range(3):
        j = (i + 1) % 3
        faces.append([low[i], low[j], high[j], high[i]])
    vol = 0.0
    for face in faces:
        for i in range(1, len(face) - 1):
            A, B, C = face[0], face[i], face[i + 1]
            vol += (
                A[0] * (B[1] * C[2] - B[2] * C[1])
                + A[1] * (B[2] * C[0] - B[0] * C[2])
                + A[2] * (B[0] * C[1] - B[1] * C[0])
            ) / 6
    if vol < 0:
        faces = [list(reversed(face)) for face in faces]
    for face in faces:
        flag.face(face, M["paper"])
    m.add(flag)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    f = props.get("Facing", "S")
    M = _materials(art, images)
    cell = _cell(props, f)
    m = _desk_section(f, cell, M)
    if cell == 0:
        m.add(_lamp(f, M))
        m.add(_paperstack(f, M))
        m.add(_obox(f, 0.32, 0.49, -0.02, 0.13, TOP - 0.003, TOP + 0.065, M["black"]))
        m.add(
            _segment(
                world(f, 0.34, -0.005, TOP + 0.064),
                world(f, 0.47, -0.005, TOP + 0.064),
                0.012,
                M["dark"],
            )
        )
        for v in (-0.012, 0.122):
            m.add(
                _segment(
                    world(f, 0.33, v, TOP + 0.03),
                    world(f, 0.35, v, TOP + 0.03),
                    0.014,
                    M["black"],
                )
            )
    else:
        m.add(_books(f, M))
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    m = m.transformed(dx=-gx, dy=-gy)
    if m.triangles() > 5000:
        raise ValueError(name + " exceeds tri limit")
    return (
        m,
        "two-cell executive desk with green leather top, wood pedestal, banker lamp and office paper/books",
    )
