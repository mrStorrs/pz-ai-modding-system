"""Twin sliding-glass wardrobe with a short shelf and garment rail."""

from PIL import Image
from model_geometry import Mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in (
        "robin_furniture01_16",
        "robin_furniture01_18",
    ):
        return None
    mirror = name.endswith("_18")
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    if mirror:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )

    def finish(label, bounds):
        key = f"{name}_{label}"
        images[key] = src.crop(bounds).convert("RGB").convert("RGBA")
        return key

    black = finish("case", (14, 182, 25, 205))
    frame = finish("teal", (44, 117, 46, 131))
    inner = finish("inner", (84, 169, 91, 177))
    steel = finish("pull", (74, 157, 76, 166))
    mesh = Mesh()
    x = 0.15625
    y = 0.484375
    x0 = x - 0.5625
    y0 = y - 0.9375
    h = 1.785
    t = 0.032
    box = mesh.box
    box(x0, x, y0, y, 0, 0.065, black)
    box(x0, x, y0, y, h - 0.035, h, frame)

    def texture_face(offset, label, corners):
        key = f"{name}_{label}"
        images[key] = src.transform(
            (64, 160 if label == "side" else 64),
            Image.Transform.QUAD,
            corners,
            Image.Resampling.NEAREST,
        )
        patch = images[key]
        for row in range(patch.height):
            for col in range(patch.width):
                if patch.getpixel((col, row))[3] < 255:
                    px = max(3, min(patch.width - 4, col))
                    py = max(4, min(patch.height - 5, row))
                    patch.putpixel((col, row), (*patch.getpixel((px, py))[:3], 255))
        pts, _, _ = mesh.faces[offset]
        mesh.faces[offset] = (pts, key, [(0, 0), (1, 0), (1, 1), (0, 1)])

    texture_face(-5, "top", (64, 59, 8, 87, 43, 104, 101, 76))
    box(x0, x0 + t, y0 + t, y - t, 0.065, h - 0.035, black)
    box(x0 + t, x0 + t + 0.004, y0 + t, y - t, 0.066, h - 0.036, inner)
    box(x0, x, y0, y0 + t, 0.065, h - 0.035, black)
    box(x0, x, y - t, y, 0.065, h - 0.035, black)
    # Face order is back-bottom, back-top, front-top, front-bottom here.
    texture_face(-3, "side", (7, 222, 42, 239, 42, 105, 7, 89))
    for lo in (y0 + 0.002, y - 0.034):
        box(x, x + 0.007, lo, lo + 0.032, 0.058, h - 0.033, frame)
    for q in (0.05, 0.18, 0.31):
        box(x0 + q, x0 + q + 0.093, y, y + 0.002, 0.045, 0.074, frame)
    mid = (y + y0) / 2
    box(x0 + t, x - 0.069, y0 + t, mid - 0.078, 0.933, 0.958, inner)
    box(x0 + 0.14, x - 0.095, y0 + t, y0 + t + 0.028, 0.875, 0.933, steel)
    mesh.segment(
        (x0 + 0.26, mid + 0.009, 1.53), (x0 + 0.26, y - t, 1.53), 0.012, steel, 8
    )
    box(x0 + 0.22, x0 + 0.30, mid - 0.02, mid + 0.019, 1.52, h - 0.035, black)
    glass = f"{name}_pane"
    images[glass] = Image.new("RGBA", (2, 2), (81, 112, 111, 10))
    for lo, hi, shift in ((y0 + 0.021, mid, 0), (mid, y - 0.021, 0.013)):
        front = x + shift
        for yl, yh in ((lo, lo + 0.018), (hi - 0.018, hi)):
            box(front - 0.022, front, yl, yh, 0.074, h - 0.045, black)
        for z in (0.075, h - 0.063):
            box(front - 0.022, front, lo + 0.018, hi - 0.018, z, z + 0.018, black)
        box(
            front - 0.015,
            front - 0.011,
            lo + 0.018,
            hi - 0.018,
            0.093,
            h - 0.063,
            glass,
        )
        for z in (0.050, h - 0.038):
            box(front, front + 0.008, lo, hi, z, z + 0.017, frame)
        yp = hi - 0.040 if lo < mid else lo + 0.040
        for z in (0.831, 1.007):
            box(
                front - 0.014,
                front + 0.027,
                yp - 0.010,
                yp + 0.010,
                z,
                z + 0.013,
                steel,
            )
        box(front + 0.027, front + 0.045, yp - 0.010, yp + 0.010, 0.831, 1.020, frame)
    if mirror:
        reflected = Mesh()
        for points, key, uv in mesh.faces:
            reflected.face(
                [(b - 1.5 / 64, a + 1.5 / 64, z) for a, b, z in points[::-1]],
                key,
                uv[::-1],
            )
        mesh = reflected
    return (
        mesh,
        "Teal crowned wardrobe with two framed sliding panes, source emblem, a garment rail and a short shelf.",
    )
