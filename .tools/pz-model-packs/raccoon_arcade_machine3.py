"""Silent Scope X cabinet, linked platform and actual mounted rifle pedestal."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_5_{i}" for i in range(92, 96)}
PROFILE = [
    (-0.45, 0),
    (0.425, 0),
    (0.425, 0.77),
    (0.20, 1.06),
    (0.20, 1.66),
    (0.39, 1.83),
    (0.39, 2.04),
    (-0.45, 1.55),
]


def textures(images, art):
    p = "arcade_machine3_"
    colors = {
        "gray": (129, 131, 125),
        "dark": (27, 30, 31),
        "black": (12, 14, 14),
        "roof": (66, 73, 82),
        "red": (170, 21, 22),
        "yellow": (188, 178, 68),
        "gold": (180, 158, 52),
        "goldlight": (206, 188, 83),
        "metal": (87, 92, 90),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    for f, ids in [("S", (92, 93)), ("E", (95, 94))]:
        key = p + "art_" + f
        if key in images:
            continue
        im = Image.new("RGBA", (320, 320))
        q = deque()
        seen = set()
        for idx in ids:
            n = f"shisan_furniture_5_{idx}"
            v, s = art[n]
            gx, gy = (0, 0) if idx in (92, 95) else ((1, 0) if f == "S" else (0, 1))
            im.alpha_composite(s, (96 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
        # Extend opaque edge colors only; the real shell supplies every silhouette.
        pix = im.load()
        for y in range(320):
            for x in range(320):
                if pix[x, y][3] >= 200:
                    seen.add((x, y))
                    q.append((x, y))
                    pix[x, y] = pix[x, y][:3] + (255,)
        while q:
            x, y = q.popleft()
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < 320 and 0 <= yy < 320 and (xx, yy) not in seen:
                    seen.add((xx, yy))
                    pix[xx, yy] = pix[x, y]
                    q.append((xx, yy))
        images[key] = im
    return {k: p + k for k in [*colors, "art_S", "art_E"]}


def proj(p, f):
    x, y, z = p
    if f == "E":
        x, y = -y, x
    return ((96 + 64 * (x - y) + 64) / 320, (224 + 32 * (x + y) - 78.383666 * z) / 320)


def face(m, ps, key, f=None):
    m.face(
        ps,
        key,
        [proj(p, f) for p in ps] if f else [(0, 1), (1, 1), (1, 0), (0, 0)][: len(ps)],
    )


def box(m, x0, x1, y0, y1, z0, z1, k, paint=None, f=None, painted=()):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (
            ps,
            paint if i - start in painted else key,
            (
                [proj(p, f) for p in ps]
                if i - start in painted
                else [(0, 1), (1, 1), (1, 0), (0, 0)]
            ),
        )


def triangles(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for j, b in enumerate(ids):
            a = ids[j - 1]
            c = ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(
                all(
                    cross(poly[u], poly[v], poly[k]) >= -1e-9
                    for u, v in [(a, b), (b, c), (c, a)]
                )
                for k in ids
                if k not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Cannot triangulate arcade profile")
    return out + [tuple(ids)]


def whole(images, art, f):
    t = textures(images, art)
    m = Mesh()
    paint = t["art_" + f]
    # Complete asymmetric silhouette is an extrusion, triangulated at concave control notch.
    for y, reverse in [(-0.50, False), (0.50, True)]:
        # The actual visible printed side is sampled from its corresponding source view.
        side_facing = "S" if y > 0 else "E"
        sidepaint = t["art_" + side_facing]
        for tri in triangles(PROFILE):
            ps = [(PROFILE[i][0], y, PROFILE[i][1]) for i in tri]
            if reverse:
                ps.reverse()
            face(m, ps, sidepaint, side_facing)
    for i, (x, z) in enumerate(PROFILE):
        xx, zz = PROFILE[(i + 1) % len(PROFILE)]
        ps = [(x, -0.50, z), (x, 0.50, z), (xx, 0.50, zz), (xx, -0.50, zz)]
        # Front display/console/marquee carry original corresponding artwork.
        face(
            m,
            ps,
            paint if i in (1, 2, 3, 4, 5) else t["roof" if i == 6 else "gray"],
            f if i in (1, 2, 3, 4, 5) else None,
        )
    # Actual screen bezel trim and raised marquee edges.
    for y in (-0.48, 0.48):
        box(m, 0.20, 0.235, y - 0.012, y + 0.012, 1.055, 1.66, t["gray"])
    box(m, 0.39, 0.415, -0.51, 0.51, 2.015, 2.045, t["gray"])
    # Linked player's platform and metal guard/tie rails.
    box(m, 0.425, 0.98, -0.29, 0.29, 0.17, 0.37, t["black"])
    box(m, 0.44, 0.94, -0.285, 0.285, 0.37, 0.385, t["metal"])
    m.face(
        [
            (0.79, -0.285, 0.38510),
            (0.94, -0.285, 0.38510),
            (0.94, 0.285, 0.38510),
            (0.79, 0.285, 0.38510),
        ],
        t["yellow"],
    )
    for i in range(10):
        y0 = -0.28 + i * 0.056
        y1 = y0 + 0.026
        m.face(
            [
                (0.79, y0, 0.38515),
                (0.94, y0, 0.38515),
                (0.94, y1, 0.38515),
                (0.79, y1, 0.38515),
            ],
            t["black"],
        )
    for y in (-0.26,):
        m.segment((0.43, y, 0.73), (0.88, y, 0.43), 0.012, t["metal"], 6)
        m.segment((0.43, y, 0.73), (0.88, y, 0.73), 0.012, t["metal"], 6)
        m.segment((0.88, y, 0.385), (0.88, y, 0.73), 0.012, t["metal"], 8)
    # Cabinet-like rifle pedestal, side illustration and service front on actual faces.
    pedestal_start = len(m.faces)
    box(m, 1.14, 1.51, -0.25, 0.25, 0, 0.96, t["dark"], paint, f, (2, 3, 5))
    for index, view in ((2, "E"), (3, "S")):
        i = pedestal_start + index
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, t["art_" + view], [proj(p, view) for p in ps])
    ring = [
        (1.12, -0.21),
        (1.18, -0.27),
        (1.48, -0.27),
        (1.54, -0.21),
        (1.54, 0.21),
        (1.48, 0.27),
        (1.18, 0.27),
        (1.12, 0.21),
    ]
    m.face([(x, y, 0.96) for x, y in ring[::-1]], t["gray"])
    m.face([(x, y, 1.04) for x, y in ring], t["gray"])
    for i, (x, y) in enumerate(ring):
        xx, yy = ring[(i + 1) % len(ring)]
        m.face([(x, y, 0.96), (xx, yy, 0.96), (xx, yy, 1.04), (x, y, 1.04)], t["gray"])
        if i in (0, 1, 2, 3, 4):
            m.segment((x, y, 1.055), (xx, yy, 1.055), 0.012, t["red"], 8)
    for y in (-0.34, 0.34):
        box(m, 1.27, 1.49, y - 0.045, y + 0.045, 0, 0.09, t["black"])
    # Mounted golden rifle has separate receiver, barrel, stock, sight and pistol grip.
    m.frustum(1.31, 0, 1.04, 0.07, 0.055, 0.035, t["black"], 12)
    m.segment((1.31, 0, 1.07), (1.27, 0, 1.19), 0.025, t["gold"], 8)
    gun_profile = [
        (1.04, 1.18),
        (1.37, 1.18),
        (1.38, 1.15),
        (1.52, 1.15),
        (1.52, 1.22),
        (1.39, 1.22),
        (1.37, 1.25),
        (1.05, 1.25),
        (1.02, 1.21),
    ]
    for y, reverse in ((-0.047, False), (0.047, True)):
        for tri in triangles(gun_profile):
            ps = [(gun_profile[i][0], y, gun_profile[i][1]) for i in tri]
            if reverse:
                ps.reverse()
            m.face(ps, t["gold"])
    for i, (x, z) in enumerate(gun_profile):
        xx, zz = gun_profile[(i + 1) % len(gun_profile)]
        m.face(
            [(x, -0.047, z), (x, 0.047, z), (xx, 0.047, zz), (xx, -0.047, zz)],
            t["gold"],
        )
    box(m, 1.51, 1.53, -0.054, 0.054, 1.15, 1.225, t["metal"])
    m.segment((1.12, 0, 1.22), (0.74, 0, 1.28), 0.016, t["goldlight"], 8)
    m.segment((1.20, 0.0, 1.25), (1.05, 0, 1.28), 0.025, t["goldlight"], 10)
    m.segment((1.05, 0, 1.28), (1.01, 0, 1.29), 0.027, t["gold"], 12)
    m.segment((1.009, 0, 1.2902), (1.005, 0, 1.2912), 0.022, t["black"], 12)
    m.segment((0.76, 0, 1.277), (0.735, 0, 1.281), 0.024, t["gold"], 12)
    m.segment((0.7345, 0, 1.2811), (0.732, 0, 1.2815), 0.013, t["black"], 10)
    m.segment((1.29, -0.01, 1.18), (1.32, -0.01, 1.10), 0.019, t["gold"], 7)
    box(m, 1.11, 1.21, -0.042, 0.042, 1.25, 1.28, t["goldlight"])
    # Small trigger guard is an actual loop rather than an opaque square.
    pts = [
        (1.29, 0.025, 1.17),
        (1.24, 0.025, 1.13),
        (1.19, 0.025, 1.15),
        (1.20, 0.025, 1.18),
    ]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        m.segment(a, b, 0.006, t["gold"], 5)
    for i in range(pedestal_start, len(m.faces)):
        ps, key, uv = m.faces[i]
        ps = [(x - 0.50, y - 0.325, z * 0.86) for x, y, z in ps]
        m.faces[i] = (
            ps,
            key,
            (
                [proj(p, "S" if key == t["art_S"] else "E") for p in ps]
                if key in (t["art_S"], t["art_E"])
                else uv
            ),
        )
    for view in ("S", "E"):
        art_key = t["art_" + view]
        field = images[art_key]
        rect = field.info.get("projection_rect")
        if rect is None:
            coords = [proj(p, view) for ps, _, _ in m.faces for p in ps]
            left = max(0, math.floor(min(u for u, v in coords) * 319) - 1)
            right = min(320, math.ceil(max(u for u, v in coords) * 319) + 2)
            top = max(0, math.floor(min(v for u, v in coords) * 319) - 1)
            bottom = min(320, math.ceil(max(v for u, v in coords) * 319) + 2)
            rect = (left, top, right, bottom)
            field = field.crop(rect)
            field.info["projection_rect"] = rect
            images[art_key] = field
        left, top, right, bottom = rect
        for i, (ps, key, uv) in enumerate(m.faces):
            if key == art_key:
                m.faces[i] = (
                    ps,
                    key,
                    [
                        (
                            (u * 319 - left) / (right - left - 1),
                            (v * 319 - top) / (bottom - top - 1),
                        )
                        for u, v in uv
                    ],
                )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Arcade machine requires all source artwork")
    f = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = whole(images, source_art, f)
    if f == "E":
        m = m.transformed(90)
        cells = ((0, 0), (0, 1))
    else:
        cells = ((0, 0), (1, 0))
    p = dict(props)
    p["_GridCells"] = cells
    m = partition(m.transformed(dx=-gx, dy=-gy), p)
    m.smooth(
        ("arcade_machine3_gold", "arcade_machine3_goldlight", "arcade_machine3_metal")
    )
    return (
        m,
        "Silent Scope X shooting arcade with original cabinet graphics, screen/instructions, player platform and mounted gold rifle pedestal",
    )
