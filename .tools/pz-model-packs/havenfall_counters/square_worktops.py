"""Finite source-matched models for the HavenFall ESHF messy07 counter views."""

import math
from PIL import Image, ImageOps
from model_geometry import Mesh

NAMES = tuple(f"HavenFall-conuters-01_{i}" for i in (72, 73, 74, 75))
TURN = {"S": 0, "E": -90, "N": 180, "W": 90}
CAMERA = (0.519615, 0.69282, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
K = 78.383666


def _transform(p, turn):
    a = math.radians(turn)
    x, y, z = p
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-10:
        raise ValueError("degenerate face")
    return tuple(q / length for q in n)


def _source_material(name, values, image, images):
    suffix = name.rsplit("_", 1)[1]
    key = f"hf_messy07_{suffix}_source"
    if key not in images:
        full = Image.new("RGBA", (values[6], values[7]), (54, 42, 31, 255))
        full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        images[key] = full
    materials = {}
    for level in (0.755, 0.79, 1.0):
        mat = f"{key}_{int(level * 1000)}"
        if mat not in images:
            src = images[key]
            out = Image.new("RGBA", src.size)
            pix, dest = src.load(), out.load()
            for y in range(src.height):
                for x in range(src.width):
                    r, g, b, _ = pix[x, y]
                    dest[x, y] = (
                        min(255, round(r / level)),
                        min(255, round(g / level)),
                        min(255, round(b / level)),
                        255,
                    )
            images[mat] = out
        materials[level] = mat
    return materials


def _top_material(name, values, image, images):
    key = f"hf_messy07_{name.rsplit('_', 1)[1]}_wood"
    if key not in images:
        # Hidden faces use the sampled wood's average finish without repeating
        # a source-facing knot or foreground mark across an entire side.
        sx, sy = {"72": (22, 78), "73": (85, 78), "74": (85, 76), "75": (22, 78)}[
            name.rsplit("_", 1)[1]
        ]
        raw = image.convert("RGBA").crop(
            (sx, sy, min(image.width, sx + 12), min(image.height, sy + 12))
        )
        opaque = Image.new("RGBA", raw.size, (45, 34, 25, 255))
        opaque.alpha_composite(raw)
        avg = ImageOps.fit(
            opaque.convert("RGB"), (1, 1), method=Image.Resampling.BICUBIC
        ).getpixel((0, 0))
        images[key] = Image.new("RGBA", (8, 8), tuple(avg) + (255,))
    return key


def _top_projection(name, values, image, images):
    key = f"hf_messy07_{name.rsplit('_', 1)[1]}_top_projection"
    if key not in images:
        full = Image.new("RGBA", (values[6], values[7]), (54, 42, 31, 255))
        full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        images[key] = full
    return key


def _src_uv(p):
    x, y, z = p
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - K * z) / 255
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def _face(mesh, local_points, turn, mats, topwood, mode="source"):
    pts = [_transform(p, turn) for p in local_points]
    n = _normal(pts)
    camera_dot = sum(n[i] * CAMERA[i] for i in range(3))
    if mode == "fixed":
        mat = topwood
        axes = (0, 1) if abs(n[2]) > 0.5 else ((0, 2) if abs(n[1]) > 0.5 else (1, 2))
        lo = [min(p[i] for p in pts) for i in axes]
        hi = [max(p[i] for p in pts) for i in axes]
        uv = [
            tuple(
                0.5 if hi[j] == lo[j] else (p[axes[j]] - lo[j]) / (hi[j] - lo[j])
                for j in range(2)
            )
            for p in pts
        ]
    elif mode == "top":
        mat = topwood
        uv = [_src_uv(p) for p in pts]
    elif camera_dot > 0.02:
        shade = 0.65 + 0.35 * max(0.0, sum(n[i] * LIGHT[i] for i in range(3)))
        level = min(mats, key=lambda value: abs(value - shade))
        mat = mats[level]
        uv = [_src_uv(p) for p in pts]
    else:
        mat = topwood
        # Hidden and upward-facing surfaces use object-space wood coordinates.
        axes = (0, 1) if abs(n[2]) > 0.5 else ((0, 2) if abs(n[1]) > 0.5 else (1, 2))
        lo = [min(p[i] for p in pts) for i in axes]
        hi = [max(p[i] for p in pts) for i in axes]
        uv = [
            tuple(
                0.5 if hi[j] == lo[j] else (p[axes[j]] - lo[j]) / (hi[j] - lo[j])
                for j in range(2)
            )
            for p in pts
        ]
    mesh.face(pts, mat, uv)


def _box(mesh, b, turn, mats, topwood, mode="source"):
    x0, x1, y0, y1, z0, z1 = b
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, turn, mats, topwood, mode)


def _cylinder(mesh, center, radius, z0, z1, turn, material, sides=12, topmat=None):
    x, y = center
    lo = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    hi = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    _face(mesh, lo[::-1], turn, {}, material, "fixed")
    _face(mesh, hi, turn, {}, topmat or material, "fixed")
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [lo[i], lo[j], hi[j], hi[i]], turn, {}, material, "fixed")


def _fixed_face(mesh, points, turn, material, uv=None):
    pts = [_transform(p, turn) for p in points]
    mesh.face(pts, material, uv)


def _counter(
    mesh, turn, mats, topwood, top_projection, hole=None, basin=None, cavity=None
):
    h = 0.46
    zb = 0.657
    zt = 0.713
    if hole:
        cx, cy, rx, ry = hole
        x0, x1 = cx - rx, cx + rx
        y0, y1 = cy - ry, cy + ry
        cuts = ((x0, x1), (y0, y1))
    else:
        x0 = x1 = y0 = y1 = None
        cuts = ((), ())
    perimeter = []
    edges = (
        ((-h, -h), (h, -h), cuts[0]),
        ((h, -h), (h, h), cuts[1]),
        ((h, h), (-h, h), cuts[0][::-1]),
        ((-h, h), (-h, -h), cuts[1][::-1]),
    )
    for (ax, ay), (bx, by), breaks in edges:
        values = [
            v
            for v in breaks
            if min(ax, bx) < v < max(ax, bx) or min(ay, by) < v < max(ay, by)
        ]
        if ax != bx:
            values = sorted(values, reverse=bx < ax)
            ordered = [ax] + values
            denom = bx - ax
            perimeter.extend((v, ay) for v in ordered)
        else:
            values = sorted(values, reverse=by < ay)
            ordered = [ay] + values
            perimeter.extend((ax, v) for v in ordered)
    bottom = [(x, y, 0) for x, y in perimeter]
    bodytop = [(x, y, zb) for x, y in perimeter]
    captop = [(x, y, zt) for x, y in perimeter]
    center = (0, 0, 0)
    for i in range(len(bottom)):
        j = (i + 1) % len(bottom)
        _face(mesh, [center, bottom[j], bottom[i]], turn, mats, topwood, "fixed")
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        _face(mesh, [bottom[i], bottom[j], bodytop[j], bodytop[i]], turn, mats, topwood)
        _face(mesh, [bodytop[i], bodytop[j], captop[j], captop[i]], turn, mats, topwood)
    if hole:
        xs = (-h, x0, x1, h)
        for ax, bx in zip(xs, xs[1:]):
            _face(
                mesh,
                [(ax, -h, zt), (bx, -h, zt), (bx, y0, zt), (ax, y0, zt)],
                turn,
                mats,
                top_projection,
                "top",
            )
            _face(
                mesh,
                [(ax, y1, zt), (bx, y1, zt), (bx, h, zt), (ax, h, zt)],
                turn,
                mats,
                top_projection,
                "top",
            )
        for ax, bx in ((-h, x0), (x1, h)):
            _face(
                mesh,
                [(ax, y0, zt), (bx, y0, zt), (bx, y1, zt), (ax, y1, zt)],
                turn,
                mats,
                top_projection,
                "top",
            )
        upper = [(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)]
        lower = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)]
        for i in range(4):
            j = (i + 1) % 4
            _fixed_face(mesh, [upper[i], upper[j], lower[j], lower[i]], turn, cavity)
        _fixed_face(mesh, lower, turn, basin)
    else:
        _face(mesh, captop, turn, mats, top_projection, "top")


def _ellipsoid_source(mesh, center, radii, turn, mats, fallback, sides=14, rings=6):
    x, y, z = center
    rx, ry, rz = radii
    rows = [
        [
            (
                x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                z + rz * math.sin(phi),
            )
            for i in range(sides)
        ]
        for phi in (-math.pi / 2 + math.pi * j / rings for j in range(1, rings))
    ]
    bottom = (x, y, z - rz)
    top = (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [bottom, rows[0][j], rows[0][i]], turn, mats, fallback)
        _face(mesh, [rows[-1][i], rows[-1][j], top], turn, mats, fallback)
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [low[i], low[j], high[j], high[i]], turn, mats, fallback)


def _lumpy_shell(mesh, center, radii, turn, mats, fallback, sides=16, rings=8):
    x, y, z = center
    rx, ry, rz = radii

    def point(phi, theta):
        modulation = (
            1
            + 0.095 * math.sin(3 * theta + 0.65) * math.cos(phi) ** 2
            + 0.045 * math.sin(2 * theta - phi)
            + 0.035 * math.sin(theta + 3 * phi)
        )
        c = math.cos(phi)
        return (
            x + rx * c * math.cos(theta) * modulation,
            y + ry * c * math.sin(theta) * modulation,
            z + rz * math.sin(phi) * modulation,
        )

    rows = [
        [
            point(-math.pi / 2 + math.pi * j / rings, i * math.tau / sides)
            for i in range(sides)
        ]
        for j in range(1, rings)
    ]
    bottom = (x, y, z - rz)
    top = (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [bottom, rows[0][j], rows[0][i]], turn, mats, fallback)
        _face(mesh, [rows[-1][i], rows[-1][j], top], turn, mats, fallback)
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [low[i], low[j], high[j], high[i]], turn, mats, fallback)


def _messy_pile(mesh, turn, mats, fallback):
    # The S artwork shows a broad irregular mass draped over the worktop edge.
    _lumpy_shell(
        mesh, (0.42, 0.02, 0.46), (0.06, 0.35, 0.30), turn, mats, fallback, 18, 9
    )
    _ellipsoid_source(
        mesh, (0.45, -0.15, 0.25), (0.045, 0.17, 0.11), turn, mats, fallback, 12, 5
    )


def _bottle(mesh, center, radius, height, turn, mats, fallback):
    x, y = center
    z0 = 0.712
    profile = (
        (radius * 0.86, z0),
        (radius, z0 + height * 0.62),
        (radius * 0.54, z0 + height * 0.82),
        (radius * 0.48, z0 + height * 0.94),
        (radius * 0.62, z0 + height * 0.94),
        (radius * 0.62, z0 + height),
    )
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 10),
                y + r * math.sin(i * math.tau / 10),
                z,
            )
            for i in range(10)
        ]
        for r, z in profile
    ]
    _face(mesh, rings[0][::-1], turn, mats, fallback, "fixed")
    for low, high in zip(rings, rings[1:]):
        for i in range(10):
            j = (i + 1) % 10
            _face(mesh, [low[i], low[j], high[j], high[i]], turn, mats, fallback)
    _face(mesh, rings[-1], turn, mats, fallback)


def _top_items(mesh, name, turn, wood, images, mats, image):
    n = name.rsplit("_", 1)[1]
    if n in ("72", "73"):
        return
    key = f"hf_messy07_{n}_detail"
    if key not in images:
        box = (20, 0, 80, 55) if n == "74" else (40, 10, 100, 70)
        pixels = [
            p[:3] for p in image.convert("RGBA").crop(box).getdata() if p[3] >= 128
        ]
        avg = tuple(round(sum(p[c] for p in pixels) / len(pixels)) for c in range(3))
        images[key] = Image.new("RGBA", (8, 8), avg + (255,))
    if n == "74":
        # The east-facing art shows a taller cluster along the back of the worktop.
        for (x, y), r, h in (
            ((-0.28, -0.06), 0.06, 0.30),
            ((-0.15, -0.12), 0.07, 0.22),
            ((-0.04, -0.18), 0.05, 0.16),
        ):
            _bottle(mesh, (x, y), r, h + 0.018, turn, mats, key)
    else:
        _messy_pile(mesh, turn, mats, key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    turn = TURN[facing]
    mats = _source_material(name, values, image, images)
    topwood = _top_material(name, values, image, images)
    top_projection = _top_projection(name, values, image, images)
    mesh = Mesh()
    # The measured canvas support is a square, low cabinet: its 0.92-unit
    # footprint spans about 118 source pixels, and its Surface=27 cap sits
    # 0.689 world units above the grounded base.
    hole = {"72": (-0.10, 0.10, 0.19, 0.125), "73": (0.10, 0.10, 0.19, 0.125)}.get(
        name.rsplit("_", 1)[1]
    )
    cavity_mat = f"hf_messy07_{name.rsplit('_', 1)[1]}_cavity"
    basin_mat = f"hf_messy07_{name.rsplit('_', 1)[1]}_basin"
    if cavity_mat not in images:
        images[cavity_mat] = Image.new("RGBA", (8, 8), (40, 34, 28, 255))
    if basin_mat not in images:
        images[basin_mat] = Image.new("RGBA", (8, 8), (53, 57, 48, 255))
    _counter(mesh, turn, mats, topwood, top_projection, hole, basin_mat, cavity_mat)
    _top_items(mesh, name, turn, topwood, images, mats, image)
    return (
        mesh,
        "grounded square wood counter with full-height closed carcass, thick worktop, and facing-specific finite messy top contents",
    )
