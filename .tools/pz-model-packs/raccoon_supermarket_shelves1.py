"""Three-bay empty supermarket shelf run, constructed whole then partitioned."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_furniture_2_" + str(i) for i in (0, 1, 2, 8, 9, 10)}


def opaque_quad(canvas, size, points, shrink):
    cx = sum(points[::2]) / 4
    cy = sum(points[1::2]) / 4
    points = tuple(
        (cx if i % 2 == 0 else cy) + (v - (cx if i % 2 == 0 else cy)) * shrink
        for i, v in enumerate(points)
    )
    patch = canvas.transform(
        size, Image.Transform.QUAD, points, Image.Resampling.BICUBIC
    )
    if patch.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Shelf finish crossed transparent source margin")
    patch.putalpha(255)
    return patch


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Shelf run requires all original bay references")
    facing = props["Facing"]
    pre = "supermarket_shelves1_"
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, key):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for j in range(start, len(m.faces)):
            ps, mat, _ = m.faces[j]
            spans = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if spans[a] > 1e-8]
            low = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                mat,
                [
                    ((p[aa] - low[aa]) / spans[aa], 1 - (p[bb] - low[bb]) / spans[bb])
                    for p in ps
                ],
            )

    for bay in range(3):
        n = "shisan_furniture_2_" + str(bay if facing == "S" else 10 - bay)
        v, im = source_art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        if facing == "E":
            c = c.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        # Clear shelf and cap interiors exclude transparent margins and supports.
        key = pre + facing + str(bay)
        if key + "_shelf" not in images:
            tex = opaque_quad(c, (128, 48), (9, 145, 70, 175, 85, 166, 24, 136), 0.90)
            images[key + "_shelf"] = tex
            cap = opaque_quad(c, (128, 32), (25, 115, 86, 145, 97, 139, 36, 109), 0.94)
            images[key + "_cap"] = cap
            back = opaque_quad(c, (128, 32), (25, 119, 25, 130, 85, 160, 85, 149), 0.98)
            tiled = Image.new("RGBA", (128, 256))
            strip = back.resize((128, 16))
            for yy in range(0, 256, 16):
                tiled.paste(strip, (0, yy))
            images[key + "_back"] = tiled
            images[key + "_edge"] = Image.new("RGBA", (8, 8), (82, 93, 108, 255))
            images[key + "_support"] = Image.new("RGBA", (8, 8), (48, 50, 47, 255))
        x0 = bay - 0.54 if bay == 0 else bay - 0.5
        x1 = bay + 0.52 if bay == 2 else bay + 0.5
        # Continuous backbone and cap are divided at bay boundaries before export.
        box(x0, x1, -0.105, 0.105, 0.025, 1.215, key + "_back")
        box(x0, x1, -0.11, 0.12, 1.215, 1.245, key + "_cap")
        for z in (0.13, 0.345, 0.56, 0.775, 0.99):
            box(x0, x1, 0.105, 0.405, z, z + 0.018, key + "_shelf")
            box(x0, x1, 0.405, 0.421, z - 0.009, z + 0.012, key + "_edge")
        for x in (bay - 0.46, bay + 0.43):
            box(x - 0.018, x + 0.018, 0.095, 0.40, 0, 0.13, key + "_support")
    # Remove internal end caps where continuous panels meet adjoining bays.
    m.faces = [
        (ps, ma, uv)
        for ps, ma, uv in m.faces
        if not any(all(abs(p[0] - cut) < 1e-8 for p in ps) for cut in (0.5, 1.5))
    ]
    if facing == "E":
        m.faces = [
            ([(y, x, z) for x, y, z in ps][::-1], ma, uv[::-1])
            for ps, ma, uv in m.faces
        ]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0), (2, 0)) if facing == "S" else ((0, 0), (0, 1), (0, 2))
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Three-bay worn metal supermarket shelving, five open shelves per bay",
    )
