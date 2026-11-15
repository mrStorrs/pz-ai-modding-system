"""Solid low-poly furniture for source depth boxes that rely on alpha cutouts."""

import collections, math, re
from PIL import Image
from model_geometry import Mesh
from grid_layout import canonical_grid


def category(props):
    for value in (props.get("CustomName", ""), props.get("GroupName", "")):
        name = re.sub(r"([a-z])([A-Z])", r"\1 \2", value).replace("_", " ").lower()
        for pattern, kind in (
            (r"\b(chair|stool|seat)\d*\b", "chair"),
            (r"\b(table|desk|workbench)\d*\b", "table"),
            (r"\b(couch|sofa|bench)\d*\b", "couch"),
            (r"\b(shelves|shelving|bookshelf|bookcase)\d*\b", "shelves"),
            (r"\bbed\d*\b", "bed"),
        ):
            if re.search(pattern, name):
                return kind
    return None


def sampled_material(image, solid_images, darken=1):
    pixels = [p[:3] for p in image.getdata() if p[3] > 200]
    if not pixels:
        pixels = [p[:3] for p in image.getdata() if p[3] > 0]
    if not pixels:
        raise ValueError("Cannot sample fully transparent source artwork")
    counts = collections.Counter(tuple(c // 24 for c in rgb) for rgb in pixels)
    key = counts.most_common(1)[0][0]
    group = [p for p in pixels if tuple(c // 24 for c in p) == key]
    rgb = tuple(round(sum(p[j] for p in group) / len(group) * darken) for j in range(3))
    name = "solid_" + "".join(f"{c:02x}" for c in rgb)
    solid_images.setdefault(name, Image.new("RGBA", (8, 8), rgb + (255,)))
    return name


def make(data, name, values, image, props, solid_images):
    kind = category(props)
    if kind is None:
        return None
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    angle = math.radians(-degrees)
    c, s = math.cos(angle), math.sin(angle)
    raw = [(data[i], data[i + 2], data[i + 1]) for i in range(0, len(data), 8)]
    vertices = [(x * c - y * s, x * s + y * c, z) for x, y, z in raw]
    x0, x1 = min(x for x, y, z in vertices), max(x for x, y, z in vertices)
    y0, y1 = min(y for x, y, z in vertices), max(y for x, y, z in vertices)
    z0, z1 = min(z for x, y, z in vertices), max(z for x, y, z in vertices)
    if x1 - x0 < 0.08 or y1 - y0 < 0.08 or z1 - z0 < 0.12:
        return None
    width, depth, height = x1 - x0, y1 - y0, z1 - z0
    (gx, gy), cells = canonical_grid(props)
    lo_x, hi_x = min(x for x, y in cells), max(x for x, y in cells)
    lo_y, hi_y = min(y for x, y in cells), max(y for x, y in cells)
    m = Mesh()
    frame = sampled_material(image, solid_images, 0.65)
    body = sampled_material(image, solid_images)
    leg = max(0.025, min(width, depth) * 0.085)

    def legs(top):
        for x, dx in ((x0 + leg, -1), (x1 - leg, 1)):
            for y, dy in ((y0 + leg, -1), (y1 - leg, 1)):
                if (gx + dx, gy) in cells or (gx, gy + dy) in cells:
                    continue
                m.box(
                    x - leg / 2, x + leg / 2, y - leg / 2, y + leg / 2, z0, top, frame
                )

    if kind == "chair":
        seat = z0 + height * 0.53
        legs(seat)
        m.box(x0, x1, y0, y1, seat, seat + 0.05, body)
        m.box(x0, x0 + leg, y0, y0 + leg, seat, z1, frame)
        m.box(x1 - leg, x1, y0, y0 + leg, seat, z1, frame)
        m.box(x0, x1, y0, y0 + leg, z1 - height * 0.20, z1, body)
    elif kind == "bed":
        top = min(z1, z0 + 0.64)
        legs(z0 + (top - z0) * 0.5)
        m.box(x0, x1, y0, y1, z0 + (top - z0) * 0.5, top, body)
        if z1 > top + 0.10 and gy == lo_y:
            m.box(x0, x1, y0, y0 + leg, top, z1, frame)
    elif kind == "table":
        legs(z1 - 0.05)
        m.box(x0, x1, y0, y1, z1 - 0.05, z1, body)
    elif kind == "couch":
        m.box(x0, x1, y0, y1, z0 + height * 0.12, z0 + height * 0.55, body)
        if gy == lo_y:
            m.box(x0, x1, y0, y0 + depth * 0.18, z0 + height * 0.55, z1, body)
        if gx == lo_x:
            m.box(
                x0,
                x0 + width * 0.12,
                y0,
                y1,
                z0 + height * 0.4,
                z0 + height * 0.8,
                body,
            )
        if gx == hi_x:
            m.box(
                x1 - width * 0.12,
                x1,
                y0,
                y1,
                z0 + height * 0.4,
                z0 + height * 0.8,
                body,
            )
    elif kind == "shelves":
        for z in (z0 + 0.025, z0 + height * 0.35, z0 + height * 0.67, z1 - 0.035):
            m.box(x0, x1, y0, y1, z, z + 0.035, body)
        for x in (x0, x1 - 0.035):
            for y in (y0, y1 - 0.035):
                m.box(x, x + 0.035, y, y + 0.035, z0, z1, frame)
        opaque = sum(a > 128 for a in image.getchannel("A").getdata()) / (
            image.width * image.height
        )
        if opaque > 0.6 or "bookshelf" in str(props).lower():
            m.box(x0, x1, y0, y0 + 0.025, z0, z1, body)
            for x in (x0, x1 - 0.025):
                m.box(x, x + 0.025, y0, y1, z0, z1, body)
    m = m.transformed(degrees)
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    faces = []
    for points, material, uv in m.faces:
        p, q, r = points[:3]
        a = [q[i] - p[i] for i in range(3)]
        b = [r[i] - p[i] for i in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        projected = [
            (
                (32 * scale * (x - y) + ow / 2 - ox) / w,
                (oh - 16 * scale + scale * (16 * (x + y) - 39.191833 * z) - oy) / h,
            )
            for x, y, z in points
        ]
        samples = [
            (max(0, min(w - 1, int(u * w))), max(0, min(h - 1, int(v * h))))
            for u, v in projected
        ]
        opaque = sum(image.getpixel(pixel)[3] > 200 for pixel in samples)
        inside = all(0 <= u <= 1 and 0 <= v <= 1 for u, v in projected)
        if (
            inside
            and opaque == len(samples)
            and normal[0] + normal[1] + normal[2] * 0.8164966 > 0
        ):
            faces.append((points, name, projected))
        else:
            faces.append((points, material, uv))
    m.faces = faces
    return m, kind
