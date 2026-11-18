"""Closed source-proportioned military crate with finite lid boards and latches."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd5_{n}" for n in (92, 93, 94, 95))
PREFIX = "police_station_crate1_"
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
FACING_OFFSETS = {
    "S": (-0.015625, -0.234375),
    "E": (-0.21875, 0.0),
    "N": (-0.0078125, 0.2265625),
    "W": (0.2265625, -0.0078125),
}


def world(p, facing):
    x, y, z = p
    x *= 0.98
    y *= 0.98
    a = math.radians(ANGLES[facing])
    dx, dy = FACING_OFFSETS[facing]
    return (
        x * math.cos(a) - y * math.sin(a) + dx,
        x * math.sin(a) + y * math.cos(a) + dy,
        z,
    )


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def turned(n, facing):
    a = math.radians(ANGLES[facing])
    return (
        n[0] * math.cos(a) - n[1] * math.sin(a),
        n[0] * math.sin(a) + n[1] * math.cos(a),
        n[2],
    )


def uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return (
        (max(0.5, min(127.5, px)) - 0.5) / 127,
        (max(0.5, min(255.5, py)) - 0.5) / 255,
    )


def prepare(images, art):
    if PREFIX + "paint" in images:
        return
    colors = []
    for name in NAMES:
        for r, g, b, a in art[name][1].getdata():
            if a > 180 and g > r * 1.05 and g > b * 1.12 and 35 < g < 150:
                colors.append((r, g, b))
    if not colors:
        raise ValueError("No observed crate paint samples")
    paint = tuple(round(median(p[i] for p in colors)) for i in range(3))
    for name in NAMES:
        values, im = art[name]
        canvas = Image.new("RGBA", (128, 256), paint + (255,))
        canvas.alpha_composite(im, (values[4], values[5]))
        images[PREFIX + name] = canvas
    for key, c in [
        ("paint", paint),
        ("edge", tuple(round(v * 0.82) for v in paint)),
        ("metal", (48, 51, 34)),
        ("clasp", (22, 25, 16)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (4, 4), c + (255,))


def geometry():
    m = Mesh()
    outline = [
        (-0.485, -0.275),
        (0.485, -0.275),
        (0.5, -0.260),
        (0.5, 0.260),
        (0.485, 0.275),
        (-0.485, 0.275),
        (-0.5, 0.260),
        (-0.5, -0.260),
    ]
    low = [(x, y, 0.0) for x, y in outline]
    high = [(x, y, 0.315) for x, y in outline]
    m.face(low[::-1], "paint")
    m.face(high, "paint")
    for i in range(8):
        j = (i + 1) % 8
        m.face([low[i], low[j], high[j], high[i]], "paint")
    for lo, hi in [(-0.5, -0.168), (-0.166, 0.166), (0.168, 0.5)]:
        m.box(lo, hi, -0.275, 0.275, 0.315, 0.350, "paint")
    for x in (-1, 1):
        for y in (-1, 1):
            xa, xb = (-0.5, -0.480) if x < 0 else (0.480, 0.5)
            ya, yb = (-0.275, -0.255) if y < 0 else (0.255, 0.275)
            m.box(xa, xb, ya, yb, 0.0, 0.315, "edge")
    for sign in (-1, 1):
        for cx in (-0.17, 0.17):
            ya, yb = sorted((sign * 0.274, sign * 0.286))
            m.box(cx - 0.0105, cx + 0.0105, ya, yb, 0.10, 0.335, "metal")
            ya, yb = sorted((sign * 0.282, sign * 0.298))
            m.box(cx - 0.034, cx + 0.034, ya, yb, 0.040, 0.150, "clasp")
        xa, xb = sorted((sign * 0.499, sign * 0.511))
        m.box(xa, xb, -0.0105, 0.0105, 0.10, 0.335, "metal")
        xa, xb = sorted((sign * 0.507, sign * 0.523))
        m.box(xa, xb, -0.034, 0.034, 0.040, 0.150, "clasp")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or not set(NAMES) <= set(source_art):
        raise ValueError("All four original crate views required")
    if (
        props.get("CustomName") != "Crate1"
        or props.get("GroupName") != "Police station"
    ):
        raise ValueError("Unexpected crate identity")
    facing = props["Facing"]
    prepare(images, source_art)
    m = geometry()
    out = Mesh()
    byface = dict(zip(("S", "E", "N", "W"), NAMES))
    for ps, key, _ in m.faces:
        n = normal(ps)
        choices = []
        if key in ("paint", "edge"):
            for other in ANGLES:
                nn = turned(n, other)
                score = nn[0] * 0.6123724357 + nn[1] * 0.6123724357 + nn[2] * 0.5
                if score > 1e-9:
                    choices.append((other == facing, score, other))
        if choices:
            other = max(choices)[2]
            material = PREFIX + byface[other]
            coords = [uv(world(p, other)) for p in ps]
        else:
            material = PREFIX + key
            coords = [(0.5, 0.5)] * len(ps)
        out.face([world(p, facing) for p in ps], material, coords)
    return (
        out,
        "Closed low green crate with source-proportioned opaque walls, three finite lid boards, reinforced corners and six supported strap-and-clasp fittings; four observed facing finishes retained.",
    )
