"""Three-section ornate reception counter with inset stone and five metal uprights."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition
from raccoon_bar_crane import triangulate

NAMES = {f"shisan_rpd4_{i}" for i in range(90, 96)}
GROUPS = {
    "S": ["shisan_rpd4_90", "shisan_rpd4_91", "shisan_rpd4_92"],
    "E": ["shisan_rpd4_95", "shisan_rpd4_94", "shisan_rpd4_93"],
}
PREFIX = "reception_room_platform_"
K = 78.383666
STONE = 0.88
X0, X1 = -0.40, 2.40
BACK, FRONT = -0.42, 0.40


def hull(points):
    points = sorted(set(points))

    def c(a, b, d):
        return (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])

    lo = []
    hi = []
    for p in points:
        while len(lo) > 1 and c(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in points[::-1]:
        while len(hi) > 1 and c(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def outward_smooth_normals(m):
    for fi, ns in list(m.face_normals.items()):
        ps = m.faces[fi][0]
        crosses = []
        for i in range(1, len(ps) - 1):
            a = [ps[i][j] - ps[0][j] for j in range(3)]
            b = [ps[i + 1][j] - ps[0][j] for j in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            le = math.sqrt(sum(v * v for v in n))
            crosses.append(tuple(v / le for v in n))
        mean = tuple(sum(n[j] for n in crosses) for j in range(3))
        le = math.sqrt(sum(v * v for v in mean))
        flat = tuple(v / le for v in mean)
        m.face_normals[fi] = [
            n if all(sum(a * b for a, b in zip(n, c)) > 1e-7 for c in crosses) else flat
            for n in ns
        ]


def build_whole(f, images, art):
    source = Image.new("RGBA", (384, 384))
    offset = 80 if f == "S" else 208
    origin = offset + 64
    for i, n in enumerate(GROUPS[f]):
        v, im = art[n]
        gx, gy = (i, 0) if f == "S" else (0, i)
        source.alpha_composite(
            im, (offset + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
        )

    def world(p):
        return (p[1], p[0], p[2]) if f == "E" else p

    def project(p):
        x, y, z = world(p)
        return origin + 64 * (x - y), 224 + 32 * (x + y) - K * z

    def raw(p):
        x, y = project(p)
        x, y = int(x), int(y)
        return (
            source.getpixel((x, y)) if 0 <= x < 384 and 0 <= y < 384 else (0, 0, 0, 0)
        )

    m = Mesh()
    parts = []

    def solid(label, c):
        key = PREFIX + f + "_" + label
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (*c, 255))
        return key

    def recover(label, size, point, shade=1, accept=lambda c, p: True):
        key = PREFIX + f + "_" + label
        if key in images:
            return key
        w, h = size
        seeds = {}
        for y in range(h):
            for x in range(w):
                p = point(x / (w - 1), y / (h - 1))
                c = raw(p)
                if c[3] > 220 and accept(c, p):
                    seeds[x, y] = tuple(min(255, round(t / shade)) for t in c[:3])
        if not seeds:
            raise ValueError("No original physical finish " + label)
        queue = deque(seeds)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seeds:
                    seeds[q] = seeds[x, y]
                    queue.append(q)
        im = Image.new("RGBA", size)
        for p, c in seeds.items():
            im.putpixel(p, (*c, 255))
        images[key] = im
        return key

    def wood(c, p):
        return c[0] > c[1] * 1.35 and c[1] > c[2] * 1.1

    def stone(c, p):
        return max(c[:3]) - min(c[:3]) < 65 and c[1] > 0.74 * c[0]

    woodkey = recover(
        "original_wood",
        (40, 56),
        lambda u, v: (-0.27 + 0.65 * u, 0.362, 0.78 - 0.55 * v),
        0.79 if f == "S" else 0.755,
        wood,
    )
    dark = solid("hidden_wood", (57, 25, 12))
    metal = solid("silver", (141, 149, 147))
    goldedge = solid("crest_edge", (112, 84, 20))
    earth = solid("base_hidden", (74, 49, 29))

    def stone_point(u, v):
        x = -0.25 + 2.50 * u
        # Uprights project far behind their bases onto the photographed stone; recover that entire occlusion from the bare left stone field.
        if 0.45 < x < 1.65:
            x = -0.22 + (x - 0.45) % 0.62
        return (x, BACK + (0.22 - BACK) * v, STONE)

    stonekey = recover("original_stone", (160, 48), stone_point, 0.9531089, stone)
    samples = []
    for x in [0.72, 0.89, 1.06, 1.23, 1.40]:
        px, py = project((x, 0.08, STONE + 0.018))
        for yy in range(round(py) - 2, round(py) + 2):
            for xx in range(round(px) - 3, round(px) + 4):
                c = source.getpixel((xx, yy))
                if (
                    c[3] > 220
                    and c[1] >= c[0]
                    and c[2] > 0.92 * c[0]
                    and 120 < c[0] < 230
                ):
                    samples.append(c[:3])
    if samples:
        images[metal] = Image.new(
            "RGBA",
            (4, 4),
            (
                *[
                    min(255, round(sum(c[j] for c in samples) / len(samples) / 0.86))
                    for j in range(3)
                ],
                255,
            ),
        )
    lip = recover(
        "original_front_rail",
        (128, 12),
        lambda u, v: (X0 + (X1 - X0) * u, 0.22 + 0.18 * v, 0.96),
        0.9531089,
        wood,
    )

    def face(ps, key, uv=None):
        if uv is None:
            uv = (
                [(0, 1), (1, 1), (1, 0), (0, 0)][: len(ps)]
                if len(ps) <= 4
                else [(0.5, 0.5)] * len(ps)
            )
        if f == "E":
            m.face([world(p) for p in ps[::-1]], key, uv[::-1])
        else:
            m.face(ps, key, uv)

    def box(label, x0, x1, y0, y1, z0, z1, keys):
        start = len(m.faces)
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, g, h, j = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for i, ps in enumerate(
            [
                (a, d, c, b),
                (e, g, h, j),
                (a, b, g, e),
                (d, j, h, c),
                (a, e, j, d),
                (b, c, h, g),
            ]
        ):
            key = keys.get(i, dark) if isinstance(keys, dict) else keys
            uv = (
                [(0, 0), (1, 0), (1, 1), (0, 1)]
                if i == 1
                else (
                    [(0, 1), (0, 0), (1, 0), (1, 1)]
                    if i == 3
                    else [(0, 1), (1, 1), (1, 0), (0, 0)]
                )
            )
            face(ps, key, uv)
        parts.append((label, start, len(m.faces)))

    def prism(label, loop, z0, z1, key, edgekeys=None):
        if (
            sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1]))
            < 0
        ):
            loop = loop[::-1]
        start = len(m.faces)
        vertices, indices = triangulate(loop, [])
        for ids in indices:
            tri = [vertices[i] for i in ids]
            face([(x, y, z0) for x, y in tri[::-1]], key, [(0.5, 0.5)] * 3)
            face([(x, y, z1) for x, y in tri], key, [(0.5, 0.5)] * 3)
        for i, (a, b) in enumerate(zip(loop, loop[1:] + loop[:1])):
            ps = [
                (a[0], a[1], z0),
                (b[0], b[1], z0),
                (b[0], b[1], z1),
                (a[0], a[1], z1),
            ]
            k = edgekeys.get(i, key) if edgekeys else key
            uv = None
            if "_original_panel_" in k:
                index = int(k.rsplit("_", 1)[1])
                lo, hi = [(-0.35, 0.50), (0.50, 1.50), (1.50, 2.35)][index]
                uv = [
                    (
                        max(0, min(1, (x - lo - 0.08) / (hi - lo - 0.16))),
                        max(0, min(1, (0.82 - z) / 0.64)),
                    )
                    for x, y, z in ps
                ]
            face(ps, k, uv)
        parts.append((label, start, len(m.faces)))

    # The central front is genuinely set back from the flanking decorated end panels.
    profile = [
        (-0.35, -0.40),
        (2.35, -0.40),
        (2.35, 0.36),
        (1.50, 0.36),
        (1.50, 0.24),
        (0.50, 0.24),
        (0.50, 0.36),
        (-0.35, 0.36),
    ]
    plinth = [
        (-0.40, -0.44),
        (2.40, -0.44),
        (2.40, 0.40),
        (1.50, 0.40),
        (1.50, 0.28),
        (0.50, 0.28),
        (0.50, 0.40),
        (-0.40, 0.40),
    ]
    basefinish = recover(
        "original_base",
        (128, 12),
        lambda u, v: (X0 + 2.8 * u, 0.40, 0.12 - 0.12 * v),
        0.79 if f == "S" else 0.755,
        wood,
    )
    prism("floor_plinth", plinth, 0, 0.125, basefinish)
    panelkeys = []
    for i, (lo, hi, y) in enumerate(
        [(-0.35, 0.50, 0.36), (0.50, 1.50, 0.24), (1.50, 2.35, 0.36)]
    ):
        panelkeys.append(
            recover(
                "original_panel_" + str(i),
                (48, 64),
                lambda u, v, lo=lo, hi=hi, y=y: (
                    lo + 0.08 + (hi - lo - 0.16) * u,
                    y,
                    0.82 - 0.64 * v,
                ),
                0.79 if f == "S" else 0.755,
                lambda c, p, i=i: wood(c, p)
                and not (i == 1 and 0.65 < p[0] < 1.30 and 0.25 < p[2] < 0.78),
            )
        )
    endkey = recover(
        "original_end",
        (48, 64),
        lambda u, v: (2.35, -0.40 + 0.76 * u, 0.83 - 0.65 * v),
        0.755 if f == "S" else 0.79,
        wood,
    )
    prism(
        "stepped_cabinet",
        profile,
        0.12,
        0.845,
        woodkey,
        {0: endkey, 1: endkey, 2: panelkeys[2], 4: panelkeys[1], 6: panelkeys[0]},
    )
    box(
        "stone_slab",
        -0.25,
        2.25,
        BACK,
        0.22,
        0.84,
        STONE,
        {1: stonekey, 2: stonekey, 3: stonekey},
    )
    box(
        "front_rail",
        X0,
        X1,
        0.22,
        FRONT,
        0.875,
        0.96,
        {1: lip, 3: woodkey, 5: woodkey, 4: woodkey},
    )
    # End rails form the observed raised U-shaped rim, with an open rear over the inset stone.
    for i, (x0, x1, z) in enumerate([(X0, -0.25, 0.99), (2.25, X1, 1.025)]):
        rail = recover(
            "original_end_rail_" + str(i),
            (16, 64),
            lambda u, v, x0=x0, x1=x1, z=z: (
                x0 + (x1 - x0) * u,
                BACK + (FRONT - BACK) * v,
                z,
            ),
            0.9531089,
            wood,
        )
        box(
            "end_rail_" + str(i),
            x0,
            x1,
            BACK,
            FRONT,
            0.875,
            z,
            {1: rail, 3: woodkey, 4: woodkey, 5: woodkey},
        )
    for i, (lo, hi, y) in enumerate(
        [(-0.35, 0.50, 0.36), (0.50, 1.50, 0.24), (1.50, 2.35, 0.36)]
    ):
        for side, x in enumerate((lo, hi - 0.055)):
            box(
                "panel_" + str(i) + "_post_" + str(side),
                x,
                x + 0.055,
                y,
                y + 0.020,
                0.13,
                0.875,
                woodkey,
            )
        for side, (z0, z1) in enumerate([(0.14, 0.19), (0.80, 0.875)]):
            box(
                "panel_" + str(i) + "_rail_" + str(side),
                lo + 0.055,
                hi - 0.055,
                y,
                y + 0.018,
                z0,
                z1,
                woodkey,
            )
    # Recover the shield's actual contour and original relief graphic rather than replacing it with a label.
    goldpts = []
    for py in range(198, 240):
        for px in range(174, 206) if f == "S" else range(210, 242):
            c = source.getpixel((px, py))
            if (
                c[3] > 220
                and c[0] > 90
                and 0.64 * c[0] < c[1] < 0.9 * c[0]
                and c[1] > c[2] * 1.8
            ):
                # Inverse projection on the known mounted panel plane; E artwork mirrors the X/Y profile.
                dd = (px - origin) / 64
                x = dd + 0.275 if f == "S" else 0.275 - dd
                z = (224 + 32 * (x + 0.275) - py) / K
                goldpts.append((x, z))
    outline = hull(goldpts)
    # The brighter inner gold mask omits the dark beveled border; restore that observed full shield extent.
    cx = (min(x for x, z in outline) + max(x for x, z in outline)) / 2
    cz = (min(z for x, z in outline) + max(z for x, z in outline)) / 2
    outline = [(cx + (x - cx) * 1.17, cz + (z - cz) * 1.40) for x, z in outline]
    if len(outline) < 4:
        raise ValueError("Missing source shield")
    start = len(m.faces)
    verts, inds = triangulate(outline, [])
    gx0, gx1 = min(x for x, z in outline), max(x for x, z in outline)
    gz0, gz1 = min(z for x, z in outline), max(z for x, z in outline)

    def shield_inside(p):
        flag = False
        x, z = p[0], p[2]
        for a, b in zip(outline, outline[1:] + outline[:1]):
            if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (
                b[1] - a[1]
            ) + a[0]:
                flag = not flag
        return flag

    gold = recover(
        "original_crest",
        (40, 48),
        lambda u, v: (gx0 + (gx1 - gx0) * u, 0.275, gz1 - (gz1 - gz0) * v),
        0.79 if f == "S" else 0.755,
        lambda c, p: shield_inside(p),
    )
    for ids in inds:
        tri = [verts[i] for i in ids]
        face([(x, 0.24, z) for x, z in tri], goldedge, [(0.5, 0.5)] * 3)
        face(
            [(x, 0.275, z) for x, z in tri[::-1]],
            gold,
            [((x - gx0) / (gx1 - gx0), (gz1 - z) / (gz1 - gz0)) for x, z in tri[::-1]],
        )
    for a, b in zip(outline, outline[1:] + outline[:1]):
        face(
            [
                (a[0], 0.24, a[1]),
                (a[0], 0.275, a[1]),
                (b[0], 0.275, b[1]),
                (b[0], 0.24, b[1]),
            ],
            goldedge,
        )
    parts.append(("shield_plaque", start, len(m.faces)))

    def add_primitive(label, fn):
        obj = Mesh()
        fn(obj)
        start = len(m.faces)
        for ps, k, uv in obj.faces:
            face(ps, k, uv)
        parts.append((label, start, len(m.faces)))

    for i, x in enumerate([0.72, 0.89, 1.06, 1.23, 1.40]):
        y = 0.08
        add_primitive(
            "upright_" + str(i) + "_base",
            lambda obj, x=x: obj.frustum(
                x,
                y,
                STONE,
                0.058,
                0.058,
                0.008,
                solid("metal_base_shadow", (73, 79, 76)),
                20,
            ),
        )
        add_primitive(
            "upright_" + str(i) + "_base_cap",
            lambda obj, x=x: obj.frustum(
                x, y, STONE + 0.006, 0.058, 0.047, 0.014, metal, 20
            ),
        )
        stemkey = solid("dark_fourth_stem", (45, 47, 45)) if i == 3 else metal
        path = [
            (x, y, STONE + 0.017),
            (x, y - 0.025, STONE + 0.055),
            (x, y - 0.075, STONE + 0.11),
            (x, y - 0.105, STONE + 0.172),
        ]
        for j, (a, b) in enumerate(zip(path, path[1:])):
            add_primitive(
                "upright_" + str(i) + "_stem_" + str(j),
                lambda obj, a=a, b=b: obj.segment(
                    a, b, 0.009 if i != 3 else 0.013, stemkey, 10
                ),
            )
        if i == 3:
            add_primitive(
                "upright_" + str(i) + "_thick_upper",
                lambda obj, x=x: obj.segment(
                    (x, y - 0.072, STONE + 0.105),
                    (x, y - 0.112, STONE + 0.18),
                    0.019,
                    stemkey,
                    12,
                ),
            )
        add_primitive(
            "upright_" + str(i) + "_head",
            lambda obj, x=x: obj.ellipsoid(
                x,
                y - 0.108,
                STONE + 0.176,
                0.019,
                0.025,
                0.023,
                stemkey,
                sides=12,
                rings=6,
            ),
        )
    # Curved metal normals remain independent of the flat carved wood and stone fields.
    m.smooth({metal, solid("dark_fourth_stem", (45, 47, 45))})
    outward_smooth_normals(m)
    m.authored_parts = parts
    m.source_origin = origin
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All six original counter sections are required")
    f = props["Facing"]
    whole = build_whole(f, images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = (
        [(i, 0) for i in range(3)] if f == "S" else [(0, i) for i in range(3)]
    )
    out = partition(whole.transformed(dx=-gx, dy=-gy), p)
    out.smooth({PREFIX + f + "_silver", PREFIX + f + "_dark_fourth_stem"})
    outward_smooth_normals(out)
    return (
        out,
        "Original ornate three-cell reception platform with stepped front panels, finite shield relief, inset stone surface, raised wooden U rim and five silver uprights; exclusive source cell",
    )
