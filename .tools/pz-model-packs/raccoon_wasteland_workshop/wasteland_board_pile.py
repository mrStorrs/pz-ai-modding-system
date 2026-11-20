"""Finite weathered lumber pile for the two original source facings."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_wasteland_120", "shisan_wasteland_121"}
PREFIX = "wasteland_board_pile_"


def _mat(images, key, source, rect, size):
    name = PREFIX + key
    if name not in images:
        crop = source.crop(rect).convert("RGBA")
        if crop.getchannel("A").getextrema()[0] < 240:
            raise ValueError(f"source {key} crop includes transparent pixels")
        crop.putalpha(255)
        images[name] = crop.resize(size, Image.Resampling.BICUBIC)
    return name


def _box(mesh, bounds, material, top, side):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        ([a, d, c, b], side),
        ([e, f, g, h], top),
        ([a, b, f, e], side),
        ([d, h, g, c], side),
        ([a, e, h, d], side),
        ([b, c, g, f], side),
    )
    for points, key in faces:
        if key == top:
            uv = [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points]
        else:
            ranges = [
                max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)
            ]
            axes = sorted(range(3), key=lambda i: ranges[i], reverse=True)[:2]
            lo = [min(p[i] for p in points) for i in range(3)]
            uv = [
                (
                    (p[axes[0]] - lo[axes[0]]) / max(ranges[axes[0]], 1e-8),
                    (p[axes[1]] - lo[axes[1]]) / max(ranges[axes[1]], 1e-8),
                )
                for p in points
            ]
        mesh.face(points, key, uv)


def _fit(mesh, values, image):
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    bounds = alpha.getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(faces):
        pts = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, _, _ in faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in pts),
            min(p[1] for p in pts),
            max(p[0] for p in pts),
            max(p[1] for p in pts),
        )

    m = Mesh()
    m.faces = list(mesh.faces)
    a, b, c, d = projected(m.faces)
    xy = (x1 - x0) / (c - a)
    m.faces = [([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in m.faces]
    original = m.faces
    lo, hi = 0.55, 1.45
    for _ in range(48):
        factor = (lo + hi) / 2
        trial = [
            ([(x, y, z * factor) for x, y, z in ps], k, u) for ps, k, u in original
        ]
        aa, bb, cc, dd = projected(trial)
        if dd - bb < y1 - y0:
            lo = factor
        else:
            hi = factor
    aa, bb, cc, dd = projected(trial)
    sx = ((x0 + x1 - aa - cc) / 2) / 64
    sy = ((y0 + y1 - bb - dd) / 2) / 32
    dx, dy = (sx + sy) / 2, (sy - sx) / 2
    m.faces = [([(x + dx, y + dy, z) for x, y, z in ps], k, u) for ps, k, u in trial]
    return m


def _canonical(images, source):
    top = _mat(images, "topgrain", source, (30, 24, 62, 30), (64, 32))
    side = _mat(images, "edges", source, (38, 42, 66, 47), (32, 16))
    dark = _mat(images, "runner", source, (27, 67, 52, 72), (32, 16))
    m = Mesh()
    # Three bottom runners support the lowest course; each course has individually
    # closed planks with narrow seams and slight length variation.
    for x in (-0.48, 0.0, 0.48):
        _box(m, (x - 0.052, x + 0.052, -0.357, 0.361, 0.0, 0.075), dark, side, dark)
    widths = (0.090, 0.088, 0.092, 0.089, 0.091, 0.087, 0.090, 0.088)
    for layer in range(9):
        z = 0.075 + layer * 0.059
        y = -0.357
        for index, w in enumerate(widths):
            # Minute offsets are visible in the staggered, weathered pile ends.
            shift = (((layer * 3 + index * 2) % 5) - 2) * 0.012
            x0 = -0.65 + shift
            x1 = 0.65 + (((layer + index * 3) % 5 - 2) * 0.011)
            _box(m, (x0, x1, y, y + w - 0.003, z - 0.009, z + 0.059), top, top, side)
            y += w
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original board-pile facings are required")
    _, base_image = source_art["shisan_wasteland_120"]
    mesh = _canonical(images, base_image)
    # The independent east-facing sprite observes the same pile after a quarter turn.
    if name.endswith("121"):
        mesh = mesh.transformed(90)
    mesh = _fit(mesh, values, image)
    return (
        mesh,
        "Nine courses of individually closed weathered boards on three grounded support runners; source-fitted independently to south and east views",
    )
