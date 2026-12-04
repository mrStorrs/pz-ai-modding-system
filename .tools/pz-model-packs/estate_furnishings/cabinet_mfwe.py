"""MF-WE cabinet with four labelled drawers and eight supported pulls."""

import math
from PIL import Image
from model_geometry import Mesh
from estate_straight_bookcases import opaque_nearest_fill

K = 78.383666


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in (
        "robin_furniture01_40",
        "robin_furniture01_41",
    ):
        return None
    mirror = name.endswith("_41")
    if (
        props.get("GroupName") != "Ro-Miku MF-WE"
        or props.get("Facing") != ("S" if mirror else "E")
        or props.get("Surface") != "53"
    ):
        raise ValueError(name)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    if mirror:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    src = opaque_nearest_fill(src)

    def swatch(label, coords):
        key = f"{name}_{label}"
        images[key] = src.crop(coords)
        return key

    case = swatch("dark_wood", (14, 147, 35, 185))
    dark = swatch("inside", (39, 148, 43, 177))
    ash = swatch("ash", (57, 108, 68, 114))
    face = swatch("drawer_edge", (52, 149, 57, 152))
    knob = swatch("knobs", (88, 134, 91, 137))
    mesh = Mesh()

    def uv(p):
        x, y, z = p
        return (63.5 + 64 * (x - y)) / 127, (223.5 + 32 * (x + y) - K * z) / 255

    paint = name + "_original"
    images[paint] = src

    def box(bounds, key, observed=(), texture=paint):
        mesh.box(*bounds, key)
        for idx in range(-6, 0):
            pts, _, _ = mesh.faces[idx]
            if idx in observed:
                mesh.faces[idx] = (pts, texture, [uv(p) for p in pts])
            else:
                mesh.faces[idx] = (pts, key, [(0, 1), (0, 0), (1, 0), (1, 1)])

    x = 0.1328
    x0 = x - 0.557
    y = 0.461
    y0 = y - 0.938
    t = 0.067
    top = 106 / K
    for lo, hi in ((y0, y0 + t), (y - t, y)):
        box((x0, x, lo, hi, 0, top), case, (-5, -3, -1))
    box((x0, x0 + 0.035, y0 + t, y - t, 0, top), case)
    box((x0 + 0.035, x - 0.016, y0 + t, y - t, top - 0.154, top), ash, (-5, -1))
    box((x0 + 0.035, x - 0.047, y0 + t, y - t, 0, 0.115), dark)
    front = x - 0.013
    l = y0 + t + 0.005
    r = y - t - 0.005
    finished = src.copy()
    rows = [(0.117, 0.353), (0.391, 0.629), (0.666, 0.906), (0.943, 1.184)]
    for z0, z1 in rows:
        # Separate dark wood runners support the closed drawer boxes between the side sheets.
        box((x0 + 0.035, front - 0.024, y0 + t, y - t, z0 - 0.024, z0), dark)
        box((x0 + 0.046, front - 0.025, l, r, z0, z1), case)
        for s in (62, 89):
            cy = front - (s - 64) / 64
            z = (z0 + z1) * 0.5
            py = 224 + 32 * (front + cy) - K * z
            for sy in range(round(py) - 5, round(py) + 5):
                for sx in range(s - 4, s + 4):
                    donor_x = 53 + (sx % 3)
                    donor_y = round(sy + (sx - donor_x) / 2)
                    finished.putpixel((sx, sy), src.getpixel((donor_x, donor_y)))
        box((front - 0.025, front, l, r, z0, z1), face, (-1,), name + "_clean_drawers")
        for s in (62, 89):
            cy = front - (s - 64) / 64
            z = (z0 + z1) * 0.5
            mesh.segment((front, cy, z), (front + 0.025, cy, z), 0.014, knob, 8)
            mesh.segment(
                (front + 0.025, cy, z), (front + 0.041, cy, z), 0.023, knob, 10
            )
    images[name + "_clean_drawers"] = finished
    if mirror:
        reflected = Mesh()
        for pts, key, tex in mesh.faces:
            reflected.face(
                [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in pts[::-1]],
                key,
                tex[::-1],
            )
        mesh = reflected
    return (
        mesh,
        "Dark timber cabinet with a grained ash top, four individually labelled pale drawer fronts and two pulls on each drawer.",
    )
