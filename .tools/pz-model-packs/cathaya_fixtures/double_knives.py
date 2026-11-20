"""Finite wall-mounted crossed-sword display matched to both Cathaya facings."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_36", "cathaya_furniture_01_37"}
FACING = {"cathaya_furniture_01_36": "S", "cathaya_furniture_01_37": "E"}
K = 78.383666
FRONT = -0.46875
BACK = -0.5
PREFIX = "cathaya_double_knives_"


def _canvas(values, image):
    result = Image.new("RGBA", tuple(values[-2:]))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _point(u, v, facing, depth):
    if facing == "S":
        x, y = (u - 64) / 64 + depth, depth
    else:
        x, y = depth, depth - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(point, size, facing):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return ((u - 0.5) / (size[0] - 1), (v - 0.5) / (size[1] - 1))


def _metal_finish(source, key, images):
    if key in images:
        return
    visible = [p[:3] for p in source.getdata() if p[3] >= 96]
    if not visible:
        raise ValueError("Crossed-sword artwork has no visible pixels")
    channels = [sorted(p[i] for p in visible) for i in range(3)]
    rgb = tuple(ch[len(ch) // 2] for ch in channels)
    images[key] = Image.new(
        "RGBA", (4, 4), tuple(round(c * 0.68) for c in rgb) + (255,)
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = FACING[name]
    if props.get("Facing") != facing:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')!r}")
    source = _canvas(values, image)
    if source.size != (128, 256):
        raise ValueError(f"Unexpected source canvas size: {source.size}")
    suffix = name.rsplit("_", 1)[1]
    print_key = PREFIX + "source_" + suffix
    edge_key = PREFIX + "edge_" + suffix
    back_key = PREFIX + "back_" + suffix
    images.setdefault(print_key, source)
    _metal_finish(source, edge_key, images)
    _metal_finish(source, back_key, images)
    mask = source.getchannel("A").point(lambda a: 255 if a >= 8 else 0)
    occupied = set()
    cell = 2
    for cy in range(0, source.height, cell):
        for cx in range(0, source.width, cell):
            if any(
                mask.getpixel((x, y))
                for y in range(cy, min(cy + cell, source.height))
                for x in range(cx, min(cx + cell, source.width))
            ):
                occupied.add((cx, cy))
    if not occupied:
        raise ValueError("Crossed-sword source mask is empty")

    def coverage(cx, cy):
        return sum(
            mask.getpixel((x, y))
            for y in range(cy, min(cy + cell, source.height))
            for x in range(cx, min(cx + cell, source.width))
        )

    for cx, cy in tuple(occupied):
        for dx, dy in ((cell, cell), (cell, -cell), (-cell, cell), (-cell, -cell)):
            diagonal = (cx + dx, cy + dy)
            if diagonal not in occupied:
                continue
            orth_a, orth_b = (cx + dx, cy), (cx, cy + dy)
            if orth_a not in occupied and orth_b not in occupied:
                candidate = max((orth_a, orth_b), key=lambda p: coverage(*p))
                if (
                    0 <= candidate[0] < source.width
                    and 0 <= candidate[1] < source.height
                ):
                    occupied.add(candidate)
    m = Mesh()

    def corners(cx, cy, depth):
        x1, y1 = min(cx + cell, source.width), min(cy + cell, source.height)
        screen = [(cx, cy), (x1, cy), (x1, y1), (cx, y1)]
        points = [_point(u, v, facing, depth) for u, v in screen]
        return points

    def face(points, material, uv):
        m.face(points, material, uv)

    for cx, cy in occupied:
        f = corners(cx, cy, FRONT)
        b = corners(cx, cy, BACK)
        fuv = [_uv(p, source.size, facing) for p in f]
        buv = [(0.5, 0.5)] * 4
        face(f, print_key, fuv)
        face(list(reversed(b)), back_key, list(reversed(buv)))
        boundaries = []
        if (cx, cy - cell) not in occupied:
            boundaries.append((0, 1))
        if (cx + cell, cy) not in occupied:
            boundaries.append((1, 2))
        if (cx, cy + cell) not in occupied:
            boundaries.append((2, 3))
        if (cx - cell, cy) not in occupied:
            boundaries.append((3, 0))
        for a, bidx in boundaries:
            side = [f[bidx], f[a], b[a], b[bidx]]
            face(side, edge_key, [(0.5, 0.5)] * 4)
    return m, (
        f"Source-contoured, shallow closed crossed-sword display with face winding toward room; "
        "2-pixel silhouette cells retain the handle openings visible in source art"
    )
