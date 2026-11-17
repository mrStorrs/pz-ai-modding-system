"""Empty ivory medical cupboard with glass upper doors/shelves and source cross decals."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_3_30", "shisan_furniture_3_31"}


def mat(images, name, rgb, alpha=255):
    key = "medicine_cabinet_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def box(m, *args):
    i = len(m.faces)
    m.box(*args)
    for j in range(i, len(m.faces)):
        p, k, u = m.faces[j]
        m.faces[j] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    if "medicine_cabinet_paint" in images:
        return
    canvases = {}
    for i in (30, 31):
        v, im = art[f"shisan_furniture_3_{i}"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        canvases[i] = c
    paint = Image.new("RGBA", (40, 64))
    c = canvases[30]
    for j in range(64):
        for i in range(40):
            x = 0.45
            y = -0.43 + 0.38 * i / 39
            z = 0.65 - 0.44 * j / 63
            p = c.getpixel(
                (round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z))
            )
            if p[3] < 200:
                raise ValueError("Medicine cabinet solid paint includes source margin")
            paint.putpixel(
                (i, j), tuple(min(255, round(q * 1.15 + 18)) for q in p[:3]) + (255,)
            )
    images["medicine_cabinet_paint"] = paint
    for source, side in ((30, "right"), (31, "left")):
        decal = Image.new("RGBA", (64, 80))
        c = canvases[source]
        for j in range(80):
            for i in range(64):
                y = -0.43 + 0.39 * i / 63
                z = 1.52 - 0.48 * j / 79
                if source == 30:
                    x = 0.45
                    xx, yy = x, y
                else:
                    xx, yy = y, 0.53
                p = c.getpixel(
                    (
                        round(64 * (xx - yy) + 64),
                        round(224 + 32 * (xx + yy) - 78.383666 * z),
                    )
                )
                r, g, b, a = p
                if r > g * 1.17 and r > b * 1.15 and r > 70:
                    decal.putpixel((i, j), (r, g, b, a))
        images["medicine_cabinet_cross_" + side] = decal


def handle(m, x, z, c, y=0.135, mount=0.116):
    for zz in (z - 0.043, z + 0.043):
        box(m, x - 0.009, x + 0.009, mount, y, zz - 0.008, zz + 0.008, c)
    box(m, x - 0.009, x + 0.009, y - 0.004, y + 0.012, z - 0.051, z + 0.051, c)


def whole(images, art):
    textures(images, art)
    m = Mesh()
    paint = "medicine_cabinet_paint"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "white": (185, 190, 186),
            "edge": (177, 183, 174),
            "inside": (142, 173, 173),
            "plinth": (30, 33, 31),
            "upper_handle": (73, 80, 72),
            "lower_handle": (133, 144, 137),
            "seam": (104, 112, 104),
            "glass_edge": (64, 125, 137),
        }.items()
    }
    glass = mat(images, "door_glass", (123, 191, 199), 65)
    shelf = mat(images, "shelf_glass", (103, 170, 181), 110)
    box(m, -0.53, 0.45, -0.54, 0.11, 0, 0.060, c["plinth"])
    box(m, -0.53, 0.45, -0.54, 0.11, 0.06, 0.090, paint)
    # The plinth and cabinet floor share one concealed join, with no doubled faces.
    del m.faces[6]
    del m.faces[1]
    box(m, -0.53, -0.502, -0.54, 0.11, 0.09, 1.895, paint)
    box(m, 0.422, 0.45, -0.54, 0.11, 0.09, 1.895, paint)
    box(m, -0.502, 0.422, -0.54, -0.512, 0.09, 1.895, paint)
    box(m, -0.502, 0.422, -0.511, -0.505, 0.78, 1.875, c["inside"])
    box(m, -0.534, 0.454, -0.544, 0.114, 1.895, 1.925, c["white"])
    # Empty lower cupboard is enclosed by two individual closed metal doors.
    box(m, -0.502, 0.422, -0.512, 0.11, 0.748, 0.780, c["white"])
    box(m, -0.502, -0.043, 0.090, 0.116, 0.093, 0.746, paint)
    box(m, -0.037, 0.422, 0.090, 0.116, 0.093, 0.746, paint)
    box(m, -0.043, -0.037, 0.090, 0.110, 0.093, 0.746, c["seam"])
    for x in (-0.088, 0.007):
        handle(m, x, 0.36, c["lower_handle"])
    # Upper floor and two finite glass shelves remain empty.
    box(m, -0.50, 0.42, -0.505, 0.075, 0.780, 0.794, shelf)
    for z in (1.12, 1.48):
        box(m, -0.500, 0.420, -0.505, 0.078, z, z + 0.014, shelf)
        box(m, -0.500, 0.420, 0.074, 0.081, z, z + 0.014, c["glass_edge"])
        for x in (-0.500, 0.420):
            box(m, x - 0.006, x + 0.006, -0.40, -0.36, z - 0.012, z, c["edge"])
    # Door glazing attaches to the carcass side, top and sill; center seam is slight.
    box(m, -0.501, -0.044, 0.087, 0.093, 0.795, 1.895, glass)
    box(m, -0.036, 0.421, 0.087, 0.093, 0.795, 1.895, glass)
    for x in (-0.502, 0.422):
        box(m, x - 0.006, x + 0.006, 0.087, 0.113, 0.78, 1.895, c["edge"])
    box(m, -0.506, 0.426, 0.087, 0.114, 0.777, 0.790, c["white"])
    handle(m, -0.090, 1.205, c["upper_handle"], 0.145, 0.092)
    handle(m, 0.010, 1.205, c["upper_handle"], 0.145, 0.092)
    # Original faded symbols retain their irregular source cutouts as thin art.
    for x, side, reverse in ((0.4505, "right", False), (-0.5305, "left", True)):
        ps = [(x, -0.43, 1.04), (x, -0.04, 1.04), (x, -0.04, 1.52), (x, -0.43, 1.52)]
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if reverse:
            ps.reverse()
            uv.reverse()
        m.face(ps, "medicine_cabinet_cross_" + side, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Medical cabinet requires original paint/cross art")
    return (
        whole(images, source_art).transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Empty ivory medical cupboard with two glass shelves, glazed upper doors, lower metal doors, pull handles and faded source medical crosses",
    )
