"""Compact original DJ PA cabinet on its telescoping three-legged stand."""

import math
from PIL import Image
from model_geometry import Mesh

SOURCE_HASHES = {
    "shisan_bar_122": "caab0e8f4050c3d65640ccaad610a9eb9c7fe8905042b9726af0b75074824996",
    "shisan_bar_125": "b5a0e3a3ab89b3184aad595e8099556dd342da0bb82a11cbe3955a92d31a4e20",
}
NAMES = ("shisan_bar_122", "shisan_bar_125")
P = "dj_audio2_"
CX = -0.203125
CY = -0.1171875
PX = -0.1875
PY = -0.15625
X0 = CX - 0.171875
X1 = CX + 0.171875
Y0 = CY - 0.1015625
Y1 = CY + 0.1015625
Z0 = 1.045
ZL = 1.057
ZH = 1.623
ZT = 1.635
HANDLE_Y = (-0.17, -0.065)
HANDLE_Z = (1.19, 1.35)
ANCHORS = {"S": (0, 0), "E": (-0.03125, 0.03125)}


def color(images, key, rgb):
    key = P + key
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), rgb + (255,))
    return key


def materials(images, art):
    if all(
        P + k in images
        for k in ("grille_S", "grille_E", "shell", "handle", "pole", "metal", "foot")
    ):
        return
    canvases = {}
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases[n] = c
    for f, n, q, shade in [
        ("S", NAMES[0], (40, 85, 40, 129, 63, 140.5, 63, 96.5), 0.79),
        ("E", NAMES[1], (35, 109, 35, 153, 57, 142, 57, 98), 0.755),
    ]:
        source = canvases[n]
        crop = source.transform(
            (64, 128), Image.Transform.QUAD, q, Image.Resampling.BICUBIC
        )
        raw = crop.copy()
        valid = [
            (x, y, raw.getpixel((x, y)))
            for y in range(raw.height)
            for x in range(raw.width)
            if raw.getpixel((x, y))[3] >= 230
        ]
        for y in range(crop.height):
            for x in range(crop.width):
                rgb = raw.getpixel((x, y))
                if rgb[3] < 230:
                    rgb = min(valid, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[2]
                crop.putpixel(
                    (x, y), tuple(min(255, round(v / shade)) for v in rgb[:3]) + (255,)
                )
        images[P + "grille_" + f] = crop
    # Each finish sample stays inside the corresponding cabinet or stand surface.
    sample = canvases[NAMES[0]].crop((73, 100, 75, 108))
    assert sample.getchannel("A").getextrema()[0] > 220
    sample.putdata(
        [tuple(round(v / 0.755) for v in c[:3]) + (255,) for c in sample.getdata()]
    )
    images[P + "shell"] = sample.resize((16, 48))

    def sampled(key, coords, shade):
        source = canvases[NAMES[0]]
        colors = [
            source.getpixel((x, y))
            for x, y in coords
            if source.getpixel((x, y))[3] >= 220
        ]
        assert colors, key
        rgb = tuple(
            min(255, round(sorted(p[j] for p in colors)[len(colors) // 2] / shade))
            for j in range(3)
        )
        color(images, key, rgb)

    sampled("pole", [(x, y) for x in range(61, 64) for y in range(145, 159)], 0.80)
    sampled(
        "metal",
        [
            (x, y)
            for y in range(198, 216)
            for x in range(
                round(62 - 0.647 * (y - 187)) - 1, round(62 - 0.647 * (y - 187)) + 2
            )
        ],
        0.80,
    )
    sampled("clamp", [(x, y) for x in range(59, 67) for y in range(161, 168)], 0.85)
    sampled("foot", [(x, y) for x in range(38, 42) for y in range(219, 223)], 0.85)
    color(images, "handle", (12, 12, 11))
    color(images, "grip", (23, 23, 21))
    color(images, "top", (29, 29, 26))
    color(images, "back", (21, 21, 19))


def rod(m, a, b, r, k, n=10):
    part = Mesh()
    part.segment(a, b, r, k, n)
    part.smooth([k])
    m.add(part)


def cylinder(m, x, y, z, r, h, k, n=10):
    part = Mesh()
    part.frustum(x, y, z, r, r, h, k, n)
    part.smooth([k])
    m.add(part)


def case(images, f):
    m = Mesh()
    ring = []
    bevel = 0.01

    def add(x, y):
        if not ring or math.dist((x, y), ring[-1]) > 1e-9:
            ring.append((x, y))

    add(X0 + bevel, Y0)
    add(X1 - bevel, Y0)
    add(X1, Y0 + bevel)
    for y in (
        HANDLE_Y[0],
        HANDLE_Y[0] + 0.007,
        HANDLE_Y[1] - 0.007,
        HANDLE_Y[1],
        Y1 - bevel,
    ):
        add(X1, y)
    add(X1 - bevel, Y1)
    for j in range(1, 13):
        add(X1 - bevel + (X0 - X1 + 2 * bevel) * j / 12, Y1)
    add(X0, Y1 - bevel)
    for y in (
        HANDLE_Y[1],
        HANDLE_Y[1] - 0.007,
        HANDLE_Y[0] + 0.007,
        HANDLE_Y[0],
        Y0 + bevel,
    ):
        add(X0, y)
    zs = sorted(
        set(
            [ZL + (ZH - ZL) * j / 16 for j in range(17)]
            + [HANDLE_Z[0], HANDLE_Z[0] + 0.007, HANDLE_Z[1] - 0.007, HANDLE_Z[1]]
        )
    )
    count = len(ring)

    def point(i, z):
        x, y = ring[i % count]
        if abs(y - Y1) < 1e-8:
            y += (
                0.006
                * math.sin(math.pi * (x - X0) / (X1 - X0))
                * math.sin(math.pi * (z - ZL) / (ZH - ZL))
            )
        return (x, y, z)

    def uv(ps, key):
        if "grille_" in key:
            return [
                ((x - X0) / (X1 - X0), max(0, min(1, (ZH - z) / (ZH - ZL))))
                for x, y, z in ps
            ]
        if key == P + "shell":
            along_y = max(p[1] for p in ps) - min(p[1] for p in ps) > max(
                p[0] for p in ps
            ) - min(p[0] for p in ps)
            return [
                (
                    (y - Y0) / (Y1 - Y0) if along_y else (x - X0) / (X1 - X0),
                    max(0, min(1, (ZT - z) / (ZT - Z0))),
                )
                for x, y, z in ps
            ]
        return [(0, 0), (1, 0), (1, 1), (0, 1)]

    patches = {}
    for i in range(count):
        q = (i + 1) % count
        a, b = ring[i], ring[q]
        side = (
            1
            if abs(a[0] - X1) < 1e-8 and abs(b[0] - X1) < 1e-8
            else -1 if abs(a[0] - X0) < 1e-8 and abs(b[0] - X0) < 1e-8 else 0
        )
        front = min(a[1], b[1]) >= Y1 - bevel - 1e-8
        for j, (za, zb) in enumerate(zip(zs, zs[1:])):
            outer = [point(i, za), point(q, za), point(q, zb), point(i, zb)]
            inside = (
                side
                and min(a[1], b[1]) >= HANDLE_Y[0] - 1e-8
                and max(a[1], b[1]) <= HANDLE_Y[1] + 1e-8
                and za >= HANDLE_Z[0] - 1e-8
                and zb <= HANDLE_Z[1] + 1e-8
            )
            ps = []
            for x, y, z in outer:
                t = (
                    max(
                        0,
                        min(
                            1,
                            (y - HANDLE_Y[0]) / 0.007,
                            (HANDLE_Y[1] - y) / 0.007,
                            (z - HANDLE_Z[0]) / 0.007,
                            (HANDLE_Z[1] - z) / 0.007,
                        ),
                    )
                    if inside
                    else 0
                )
                ps.append((x - side * 0.018 * t, y, z))
            key = (
                P + "handle" if inside else P + "grille_" + f if front else P + "shell"
            )
            patches[i, j] = (ps, outer, bool(inside), key)
    for (i, j), (ps, outer, inside, key) in patches.items():
        m.face(ps, key, uv(ps, key))
        if inside:
            neighbors = (
                (i, j - 1),
                ((i + 1) % count, j),
                (i, j + 1),
                ((i - 1) % count, j),
            )
            for a, neighbor in enumerate(neighbors):
                if neighbor in patches and patches[neighbor][2]:
                    continue
                b = (a + 1) % 4
                if math.dist(ps[a], outer[a]) + math.dist(ps[b], outer[b]) < 1e-8:
                    continue
                m.face(
                    [ps[a], outer[a], outer[b], ps[b]],
                    P + "handle",
                    [(0, 0), (1, 0), (1, 1), (0, 1)],
                )
    # Closed small bevels join the cabinet sides to its top and mounting underside.
    for low, high, shrink_low, shrink_high in ((Z0, ZL, 0.004, 0), (ZH, ZT, 0, 0.004)):
        rows = []
        for z, shrink in ((low, shrink_low), (high, shrink_high)):
            rows.append(
                [
                    (
                        CX + (x - CX) * (1 - 2 * shrink / (X1 - X0)),
                        CY + (y - CY) * (1 - 2 * shrink / (Y1 - Y0)),
                        z,
                    )
                    for x, y in ring
                ]
            )
        for i in range(count):
            q = (i + 1) % count
            ps = [rows[0][i], rows[0][q], rows[1][q], rows[1][i]]
            front = min(ring[i][1], ring[q][1]) >= Y1 - bevel - 1e-8
            key = P + "grille_" + f if front else P + "shell"
            m.face(ps, key, uv(ps, key))
        cap = rows[0] if low == Z0 else rows[1]
        z = low if low == Z0 else high
        center = (CX, CY, z)
        for i in range(count):
            q = (i + 1) % count
            ps = [center, cap[q], cap[i]] if low == Z0 else [center, cap[i], cap[q]]
            m.face(
                ps, P + "back" if low == Z0 else P + "top", [(0.5, 0.5), (0, 0), (1, 1)]
            )
    m.smooth([P + "grille_" + f])
    return m


def whole(images, art, f):
    materials(images, art)
    m = case(images, f)
    for side in (-1, 1):
        x = X0 + 0.009 if side < 0 else X1 - 0.009
        ymid = sum(HANDLE_Y) / 2 + 0.015
        m.box(
            x - 0.006,
            x + 0.006,
            ymid - 0.009,
            ymid + 0.009,
            HANDLE_Z[0] - 0.002,
            HANDLE_Z[1] + 0.002,
            P + "grip",
        )
    # Pole sections and clamps overlap their actual mounting surfaces.
    cylinder(m, PX, PY, 0.09, 0.014, 0.555, P + "pole")
    cylinder(m, PX, PY, 0.61, 0.010, 1.07 - 0.61, P + "pole")
    cylinder(m, PX, PY, 0.589, 0.032, 0.055, P + "clamp")
    rod(
        m,
        (PX - 0.002, PY + 0.018, 0.613),
        (PX - 0.006, PY + 0.045, 0.613),
        0.0125,
        P + "clamp",
        8,
    )
    cylinder(m, PX, PY, 0.304, 0.032, 0.052, P + "clamp")
    cylinder(m, PX, PY, 0.078, 0.023, 0.035, P + "clamp")
    for angle in (100, 220, 340):
        a = math.radians(angle)
        dx = 0.29 * math.cos(a)
        dy = 0.29 * math.sin(a)
        foot = (PX + dx, PY + dy, 0.015)
        rod(m, (PX, PY, 0.33), foot, 0.012, P + "metal", 8)
        rod(
            m,
            (PX, PY, 0.10),
            (PX + dx * 0.55, PY + dy * 0.55, 0.33 + (0.015 - 0.33) * 0.55),
            0.0075,
            P + "metal",
            6,
        )
        cylinder(m, foot[0], foot[1], 0, 0.014, 0.019, P + "foot", 8)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert source_art is not None
    assert art_hash(values, image) == SOURCE_HASHES[name], (name, "source drift")
    f = props["Facing"]
    m = whole(images, source_art, f)
    dx, dy = ANCHORS[f]
    return (
        m.transformed(270 if f == "E" else 0, dx=dx, dy=dy),
        "Original compact PA with curved opaque grille/two source marks, real recessed carrying handles and grounded braced telescoping tripod",
    )
