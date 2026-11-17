"""Empty pale-wood two-cell table with four tapered splayed legs."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import partition

NAMES = {"shisan_kfc_" + str(i) for i in range(24, 28)}
PREFIX = "kfc_table1_"
GROUPS = {"S": (24, 25), "E": (26, 27)}
POSITIONS = {24: (0, 0), 25: (1, 0), 26: (0, 1), 27: (0, 0)}
HEIGHT = 0.80


def bounds(facing):
    p0, p1, q0, q1 = (
        (103.5, 157.5, 175.5, 281.5) if facing == "S" else (110, 216, 167.5, 221.5)
    )
    offset = HEIGHT * 78.383666
    return (
        (q0 - 256 + offset) / 64,
        (q1 - 256 + offset) / 64,
        (p0 - 192 + offset) / 64,
        (p1 - 192 + offset) / 64,
    )


def finish(facing, images, source_art):
    key = PREFIX + "source_top_" + facing
    if key in images:
        return key
    names = ["shisan_kfc_" + str(i) for i in GROUPS[facing]]
    if source_art is None or not all(n in source_art for n in names):
        raise ValueError("Complete source_art for both KFC table cells is required")
    source = Image.new("RGBA", (420, 400))
    sxoff = 140
    for n in names:
        v, im = source_art[n]
        gx, gy = POSITIONS[int(n.rsplit("_", 1)[1])]
        source.alpha_composite(
            im, (sxoff + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
        )
    x0, x1, y0, y1 = bounds(facing)
    texture = Image.new("RGBA", (128, 80), (221, 191, 143, 255))
    for v in range(80):
        y = y0 + (y1 - y0) * v / 79
        for u in range(128):
            x = x0 + (x1 - x0) * u / 127
            px, py = round(64 * (x - y) + 64 + sxoff), round(
                224 + 32 * (x + y) - 78.383666 * HEIGHT
            )
            color = source.getpixel((px, py))
            if color[3] > 0:
                a = color[3] / 255
                texture.putpixel(
                    (u, v),
                    tuple(
                        round(color[j] * a + (221, 191, 143)[j] * (1 - a))
                        for j in range(3)
                    )
                    + (255,),
                )
    images[key] = texture
    return key


def leg(m, top, bottom, r0, r1, key):
    bx, by = bottom
    tx, ty = top
    lower = [
        (bx - r0, by - r0, 0),
        (bx + r0, by - r0, 0),
        (bx + r0, by + r0, 0),
        (bx - r0, by + r0, 0),
    ]
    upper = [
        (tx - r1, ty - r1, HEIGHT - 0.015),
        (tx + r1, ty - r1, HEIGHT - 0.015),
        (tx + r1, ty + r1, HEIGHT - 0.015),
        (tx - r1, ty + r1, HEIGHT - 0.015),
    ]
    m.face(lower[::-1], key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.face(upper, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [lower[i], lower[j], upper[j], upper[i]],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("All original KFC table facings required")
    facing = props["Facing"]
    top = finish(facing, images, source_art)
    edge = material(images, PREFIX + "cut_edge", (192, 159, 108))
    legs = PREFIX + "source_leg_wood"
    if legs not in images:
        patch = source_art["shisan_kfc_24"][1].crop((20, 68, 23, 73)).convert("RGBA")
        if min(patch.getchannel("A").getdata()) < 240:
            raise ValueError("Leg finish crop crosses transparent margin")
        patch.putalpha(255)
        images[legs] = patch
    m = Mesh()
    x0, x1, y0, y1 = bounds(facing)
    m.box(x0, x1, y0, y1, HEIGHT - 0.015, HEIGHT, edge)
    ps, _, uv = m.faces[-5]
    m.faces[-5] = (ps, top, [(0, 0), (1, 0), (1, 1), (0, 1)])
    support = Mesh()
    sx0, sx1, sy0, sy1 = bounds("S")
    for x, sx in ((sx0 + 0.20, -1), (sx1 - 0.20, 1)):
        for y, sy in ((sy0 + 0.14, -1), (sy1 - 0.14, 1)):
            leg(support, (x, y), (x + sx * 0.15, y + sy * 0.15), 0.019, 0.028, legs)
    if facing == "E":
        support = support.transformed(90, dx=x0 + sy1, dy=y0 - sx0)
    m.add(support)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key == edge:
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Empty pale laminated-wood dining table, thin continuous rectangular top and four tapered splayed square legs",
    )
