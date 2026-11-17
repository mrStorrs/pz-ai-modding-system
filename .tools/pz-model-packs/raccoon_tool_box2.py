"""Closed rolling red tool chest with individual drawers and real caster hardware."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_4_25", "shisan_furniture_4_26"}
PREFIX = "tool_box2_"


def cylinder_y(m, x, y, z, r, depth, key, sides=12):
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                yy,
                z + r * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        for yy in (y, y + depth)
    ]
    m.face(rows[0], key, [(0.5, 0.5)] * sides)
    m.face(rows[1][::-1], key, [(0.5, 0.5)] * sides)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([rows[0][i], rows[1][i], rows[1][j], rows[0][j]], key, [(0.5, 0.5)] * 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    paint = PREFIX + "source_red"
    top = PREFIX + "source_top"
    if paint not in images:
        art = source_art.get("shisan_furniture_4_25") if source_art else None
        source = art[1] if art else image
        crops = (
            ((55, 47, 68, 72), (23, 11, 39, 19))
            if art or name.endswith("_25")
            else ((6, 48, 18, 73), (29, 10, 43, 18))
        )
        for key, bounds in zip((paint, top), crops):
            patch = source.crop(bounds).convert("RGBA")
            if min(patch.getchannel("A").getdata()) < 240:
                raise ValueError("Red finish crop crosses transparent source margin")
            images[key] = patch.resize((64, 64))
        if art or name.endswith("_25"):
            source_values = art[0] if art else values
            canvas = Image.new("RGBA", (128, 256))
            canvas.paste(source, (source_values[4], source_values[5]))
            finish = Image.new("RGBA", (96, 64))
            for v in range(64):
                for u in range(96):
                    x = -0.28 + 0.60 * u / 95
                    y = -0.28 + 0.32 * v / 63
                    px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * 0.82
                    color = canvas.getpixel((round(px), round(py)))
                    if color[3] < 240:
                        raise ValueError("Top finish intersects transparent margin")
                    finish.putpixel((u, v), color)
            images[top] = finish
    sidewear = PREFIX + "side_wear"
    if sidewear not in images:
        source = source_art["shisan_furniture_4_25"][1] if source_art else image
        patch = source.transform(
            (64, 128),
            Image.Transform.QUAD,
            (49, 46, 49, 86, 74, 74, 74, 34),
            Image.Resampling.BICUBIC,
        )
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Tool chest side finish crosses source alpha")
        patch.putalpha(255)
        images[sidewear] = patch
    trim = material(images, PREFIX + "silver", (151, 153, 143))
    dark = material(images, PREFIX + "drawer_gaps", (40, 29, 26))
    rubber = material(images, PREFIX + "caster_rubber", (34, 33, 28))
    wheelmetal = material(images, PREFIX + "caster_steel", (114, 114, 99))
    m = Mesh()
    # Solid closed carcass, with separated drawer fronts and a narrow top fascia.
    m.box(-0.36, 0.36, -0.22, 0.22, 0.135, 0.795, paint)
    side = 1 if props["Facing"] == "S" else -1
    for i, (ps, k, u) in enumerate(m.faces):
        if all(abs(x - side * 0.36) < 1e-8 for x, y, z in ps):
            m.faces[i] = (
                ps,
                sidewear,
                [(1 - (y + 0.22) / 0.44, 1 - (z - 0.135) / 0.66) for x, y, z in ps],
            )
    m.box(-0.365, 0.365, -0.225, 0.225, 0.795, 0.82, top)
    m.box(-0.341, 0.341, 0.22, 0.225, 0.175, 0.748, dark)
    drawers = (
        (0.18, 0.365),
        (0.375, 0.459),
        (0.469, 0.553),
        (0.563, 0.647),
        (0.657, 0.741),
    )
    for z0, z1 in drawers:
        m.box(-0.331, 0.331, 0.225, 0.238, z0, z1, paint)
        m.box(-0.298, 0.298, 0.238, 0.252, z1 - 0.028, z1 - 0.015, trim)
    m.box(-0.334, 0.334, 0.222, 0.238, 0.751, 0.789, paint)
    cylinder_y(m, 0, 0.238, 0.772, 0.009, 0.004, dark, 8)
    # The side push handle changes handedness to retain the source-facing detail.
    side = 1 if props["Facing"] == "S" else -1
    for y in (-0.151, 0.151):
        m.segment((side * 0.36, y, 0.719), (side * 0.411, y, 0.719), 0.013, trim, 8)
        m.segment((side * 0.361, y, 0.719), (side * 0.376, y, 0.719), 0.022, dark, 8)
    m.segment(
        (side * 0.411, -0.151, 0.719), (side * 0.411, 0.151, 0.719), 0.014, trim, 10
    )
    # Four caster wheels have tread, visible hub and a real fork reaching the chassis.
    for index, (x, y) in enumerate(
        ((-0.29, -0.158), (0.29, -0.158), (-0.29, 0.158), (0.29, 0.158))
    ):
        caster = Mesh()
        cylinder_y(caster, 0, -0.013, 0.045, 0.045, 0.026, rubber, 12)
        cylinder_y(caster, 0, -0.015, 0.045, 0.018, 0.030, wheelmetal, 10)
        for yy in (-0.024, 0.013):
            caster.box(-0.019, 0.019, yy, yy + 0.011, 0.045, 0.122, wheelmetal)
        caster.box(-0.025, 0.025, -0.026, 0.026, 0.115, 0.131, wheelmetal)
        caster.frustum(0, 0, 0.129, 0.018, 0.018, 0.011, wheelmetal, 8)
        m.add(caster.transformed((-18, 14, 22, -12)[index], dx=x, dy=y))
    planar_uv(m, paint, 0.1)
    planar_uv(m, top, 0.1)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key not in (paint, top, sidewear):
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    facing = props["Facing"]
    rotation = 0 if facing == "S" else 270
    dx, dy = (0.02, -0.12) if facing == "S" else (-0.18, 0.02)
    m = m.transformed(rotation, dx=dx, dy=dy)
    left, _, right, _ = image.getbbox()
    xs = [64 * (x - y) + 64 for ps, k, u in m.faces for x, y, z in ps]
    delta = values[4] + (left + right - 1) / 2 - (min(xs) + max(xs)) / 2
    m = m.transformed(dx=delta / 128, dy=-delta / 128)
    return (
        m,
        "Weathered red five-drawer mobile tool chest, silver pulls, side push handle and four forked casters",
    )
