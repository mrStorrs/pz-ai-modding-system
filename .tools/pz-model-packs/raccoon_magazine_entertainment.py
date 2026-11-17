"""Empty six-pocket stepped metal magazine display with an open support frame."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {f"shisan_furniture_2_{i}" for i in range(48, 52)}


def plate(mesh, x0, x1, a, b, thickness, key):
    ay, az = a
    by, bz = b
    length = math.hypot(by - ay, bz - az)
    dy = -(bz - az) / length * thickness / 2
    dz = (by - ay) / length * thickness / 2
    ring = [
        (ay - dy, az - dz),
        (by - dy, bz - dz),
        (by + dy, bz + dz),
        (ay + dy, az + dz),
    ]
    # Positive YZ winding gives the positive-X end cap its outward normal.
    mesh.face([(x0, y, z) for y, z in ring[::-1]], key)
    mesh.face([(x1, y, z) for y, z in ring], key)
    for i, (y, z) in enumerate(ring):
        yy, zz = ring[(i + 1) % 4]
        mesh.face([(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)], key)


def sampled(images, source_art):
    key = "raccoon_magazine_entertainment_source_grey"
    if key in images:
        return key
    if source_art and "shisan_furniture_2_48" in source_art:
        v, im = source_art["shisan_furniture_2_48"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        # Interior of the unoccupied top tray excludes edge fittings.
        patch = canvas.crop((71, 96, 87, 104))
        patch.putalpha(255)
        images[key] = patch.resize((64, 32))
    else:
        images[key] = Image.new("RGBA", (16, 16), (126, 127, 119, 255))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    grey = sampled(images, source_art)
    steel = material(images, "raccoon_magazine_entertainment_steel", (150, 153, 146))
    side = material(images, "raccoon_magazine_entertainment_side", (103, 105, 95))
    plinth = material(images, "raccoon_magazine_entertainment_plinth", (160, 169, 180))
    foot = material(images, "raccoon_magazine_entertainment_feet", (63, 64, 56))
    slot = "raccoon_magazine_entertainment_perforated_upright"
    if slot not in images:
        tex = Image.new("RGBA", (16, 128), (147, 150, 142, 255))
        draw = ImageDraw.Draw(tex)
        for zz in range(1, 128, 3):
            draw.rectangle((6, zz, 9, zz), fill=(65, 67, 61, 255))
        images[slot] = tex
    tan = material(
        images, "raccoon_magazine_entertainment_rear_tarnish", (117, 111, 77)
    )
    x0, x1 = -0.45, 0.55
    back = -0.325
    front = 0.19
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (back + 0.04, front - 0.04):
            m.box(x - 0.025, x + 0.025, y - 0.024, y + 0.024, 0, 0.045, foot)
    m.box(x0, x1, back, front, 0.035, 0.21, side)
    m.box(x0 - 0.012, x1 + 0.012, back - 0.012, front + 0.012, 0.21, 0.233, plinth)
    for x in (x0 + 0.012, x1 - 0.012):
        m.box(x - 0.014, x + 0.014, back - 0.012, back + 0.016, 0.233, 1.63, slot)
        m.ellipsoid(x, back + 0.001, 1.633, 0.019, 0.019, 0.014, steel, 8, 4)
    m.box(x0 + 0.02, x1 - 0.02, back - 0.01, back + 0.012, 0.233, 0.43, grey)
    for z in (0.255, 0.94, 1.58):
        m.box(x0 + 0.02, x1 - 0.02, back - 0.010, back + 0.014, z, z + 0.035, steel)
    # Each pocket has a sloping solid back, bottom and raised retaining lip.
    for bank in (0.96, 1.61):
        for tier in range(3):
            yy = back + 0.025 + tier * 0.095
            upper = bank - tier * 0.13
            lower = upper - 0.27
            a = (yy, upper)
            b = (yy + 0.095, lower)
            c = (yy + 0.19, lower)
            plate(m, x0 + 0.026, x1 - 0.026, a, b, 0.014, grey)
            plate(m, x0 + 0.026, x1 - 0.026, b, c, 0.014, grey)
            plate(
                m, x0 + 0.020, x1 - 0.020, c, (c[0] + 0.008, c[1] + 0.052), 0.014, steel
            )
            for x in (x0 + 0.024, x1 - 0.024):
                m.box(
                    x - 0.007,
                    x + 0.007,
                    back - 0.012,
                    c[0],
                    lower - 0.008,
                    lower + 0.006,
                    side,
                )
            # Side cheeks make the physical pocket end and connect it to the frame.
            for xa, xb in ((x0 + 0.018, x0 + 0.029), (x1 - 0.029, x1 - 0.018)):
                ps = [(xa, a[0], a[1]), (xa, b[0], b[1]), (xa, c[0], c[1])]
                m.face(ps[::-1], side)
                m.face([(xb, y, z) for x, y, z in ps], side)
                for p, q in zip(ps, ps[1:] + ps[:1]):
                    m.face([p, q, (xb, q[1], q[2]), (xb, p[1], p[2])], side)
    # Source N rear has olive discoloration on the back of the first pockets.
    if props.get("Facing") == "N":
        for z in (0.96, 1.61):
            plate(
                m,
                x0 + 0.09,
                x1 - 0.08,
                (back + 0.017, z - 0.04),
                (back + 0.083, z - 0.24),
                0.004,
                tan,
            )
    for key in (grey, steel, side, plinth, foot, slot, tan):
        if any(mat == key for ps, mat, uv in m.faces):
            planar_uv(m, key, 0.2)
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        m.transformed(rotation),
        "Empty entertainment magazine rack, six inclined metal pockets, open frame and plinth",
    )
