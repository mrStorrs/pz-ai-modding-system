"""Source-fitted freestanding barbed-wire mesh pillar."""

import math
from statistics import median

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_wasteland_103"
VALUES = (795, 0, 77, 216, 25, 13, 128, 256)
PREFIX = "wasteland_barbed_pillar_"
K = 78.383666


def source_uv(p, values, size):
    x, y, z = p
    return (
        max(0.0, min(1.0, (64 + 64 * (x - y) - values[4]) / size[0])),
        max(0.0, min(1.0, (224 + 32 * (x + y) - K * z - values[5]) / size[1])),
    )


def color(image, region, test):
    x0, y0, x1, y1 = region
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 140 and test(image.getpixel((x, y))[:3])
    ]
    if not pixels:
        pixels = [p[:3] for p in image.getdata() if p[3] > 140]
    return tuple(round(median(p[i] for p in pixels)) for i in range(3))


def rod(mesh, a, b, r, mat, sides=6):
    mesh.segment(a, b, r, mat, sides=sides)


def square_foot(mesh, values, size, topmat, side, bottom):
    mid = 0.24
    high = 0.675
    lowr = 0.362
    midr = 0.361
    topr = 0.207
    lowv = [(-lowr, -lowr, 0), (lowr, -lowr, 0), (lowr, lowr, 0), (-lowr, lowr, 0)]
    midv = [
        (-midr, -midr, mid),
        (midr, -midr, mid),
        (midr, midr, mid),
        (-midr, midr, mid),
    ]
    topv = [
        (-topr, -topr, high),
        (topr, -topr, high),
        (topr, topr, high),
        (-topr, topr, high),
    ]
    mesh.face(lowv[::-1], bottom)
    uv = [source_uv(p, values, size) for p in topv]
    mesh.face(topv, topmat, uv)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lowv[i], lowv[j], midv[j], midv[i]], side)
        mesh.face([midv[i], midv[j], topv[j], topv[i]], side)


def panel(mesh, axis, coordinate, lo, hi, z0, z1, material):
    # Diagonal individual rods leave the source's visible cells genuinely open.
    pitch = 0.125
    span = hi - lo
    for slope in (-1, 1):
        offset = -span + (0.006 if slope < 0 else 0)
        while offset <= z1 - z0 + span:
            hits = []
            for u in (lo, hi):
                z = z0 + 0.025 + offset + slope * (u - lo)
                if z0 + 0.015 <= z <= z1 - 0.015:
                    hits.append((u, z))
            for z in (z0 + 0.015, z1 - 0.015):
                u = lo + (z - z0 - 0.025 - offset) / slope
                if lo <= u <= hi:
                    hits.append((u, z))
            unique = []
            for p in hits:
                if not any(math.dist(p, q) < 1e-6 for q in unique):
                    unique.append(p)
            if len(unique) >= 2:
                a, b = unique[:2]
                if axis == "y":
                    p0 = (a[0], coordinate, a[1])
                    p1 = (b[0], coordinate, b[1])
                else:
                    p0 = (coordinate, a[0], a[1])
                    p1 = (coordinate, b[0], b[1])
                rod(mesh, p0, p1, 0.0065, material, 5)
            offset += pitch


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES or props.get("CustomName") != "Barbed Pillar":
        raise ValueError("Audited pillar identity/properties changed")
    if source_art is None or source_art.get(NAME, (None,))[0] != values:
        raise ValueError("Exact source art required")
    src = source_art[NAME][1].convert("RGBA")
    mats = {k: PREFIX + k for k in ("rust", "wire", "barb", "stone", "stone_top")}
    if mats["rust"] not in images:
        rust = color(
            src,
            (0, 0, *src.size),
            lambda c: c[0] > c[1] * 1.12 and c[0] > c[2] * 1.08 and c[0] < 160,
        )
        wire = color(
            src, (0, 0, *src.size), lambda c: abs(c[0] - c[1]) < 22 and c[0] < 120
        )
        stone = color(
            src,
            (0, src.height * 3 // 4, src.width, src.height),
            lambda c: c[0] > c[1] * 0.72 and c[1] > c[2] * 0.68,
        )
        for k, c in (
            ("rust", rust),
            ("wire", wire),
            ("barb", tuple(int(v * 0.72) for v in wire)),
            ("stone", tuple(round(v * 0.68 + 25) for v in stone)),
        ):
            images[mats[k]] = Image.new("RGBA", (8, 8), c + (255,))
        top = Image.new("RGBA", src.size, stone + (255,))
        top.alpha_composite(src)
        top.putalpha(Image.new("L", src.size, 255))
        images[mats["stone_top"]] = top
    m = Mesh()
    square_foot(m, values, src.size, mats["stone_top"], mats["stone"], mats["stone"])
    d = 0.157
    lo = -d + 0.018
    hi = d - 0.018
    z0 = 0.665
    z1 = 1.81
    # Central pole and four corner uprights carry the four mesh panels.
    m.frustum(0, 0, 0.36, 0.042, 0.035, 2.18, mats["rust"], sides=8)
    for x in (-d, d):
        for y in (-d, d):
            m.frustum(x, y, 0.595, 0.019, 0.014, z1 - 0.595, mats["rust"], sides=6)
    for z in (z0, z1):
        for y in (-d, d):
            rod(m, (-d - 0.006, y, z), (d + 0.008, y, z), 0.024, mats["rust"], 6)
        for x in (-d, d):
            rod(m, (x, -d - 0.009, z), (x, d + 0.003, z), 0.024, mats["rust"], 6)
    for y in (-d, d):
        panel(m, "y", y, lo, hi, z0, z1, mats["wire"])
    for x in (-d, d):
        panel(m, "x", x, lo, hi, z0, z1, mats["wire"])
    # Closed meridian rings form the top cage and seat into the center mast.
    center_z = 2.34
    for index, angle in enumerate((0, math.pi / 4, math.pi / 2, 3 * math.pi / 4)):
        radius = 0.35 + index * 0.003
        ring = Mesh()
        ring.torus(0, 0, 0, radius, 0.008, mats["wire"], sides=24, rings=6)
        ca, sa = math.cos(angle), math.sin(angle)
        for points, material, uv in ring.faces:
            m.face(
                [
                    (x * ca - z * sa, x * sa + z * ca, center_z - y)
                    for x, y, z in points
                ],
                material,
                uv,
            )
        for j in (1, 4, 7, 10, 13, 16, 19, 22):
            t = j * math.tau / 24
            x, y, z = (
                radius * math.cos(t) * ca,
                radius * math.cos(t) * sa,
                center_z - radius * math.sin(t),
            )
            side = 1 if j % 2 else -1
            rod(
                m,
                (x, y, z),
                (x + ca * 0.041 * side, y + sa * 0.041 * side, z + 0.036),
                0.007,
                mats["barb"],
                5,
            )
    for dz in (-0.15, 0.15):
        radius = math.sqrt(0.353**2 - dz**2)
        m.torus(0, 0, center_z + dz, radius, 0.013, mats["wire"], sides=24, rings=6)
    for angle in (0, math.pi / 2):
        x, y = 0.338 * math.cos(angle), 0.338 * math.sin(angle)
        rod(m, (0, 0, center_z - 0.15), (x, y, center_z - 0.15), 0.013, mats["rust"], 5)
    return (
        m,
        "square stone plinth supporting a four-sided open chain-link pillar, central rusted mast, and crossed spatial barbed-wire loops",
    )
