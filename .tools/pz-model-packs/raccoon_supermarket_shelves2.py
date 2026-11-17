"""Empty black BULK FOODS rack with genuine shallow metal shelves."""

from PIL import Image
from model_geometry import Mesh

NAMES = tuple("shisan_furniture_2_" + str(i) for i in (16, 17, 20, 21))
P = "supermarket_shelves2_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def quad(c, ps, size):
    return c.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in ps for v in p),
        Image.Resampling.BICUBIC,
    )


def textures(images, art):
    if P + "back" in images:
        return
    canvases = {}
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases[n] = c
    c = canvases[NAMES[0]]
    points = [(69, 149), (69, 244), (115, 221), (115, 126)]
    cx = sum(x for x, y in points) / 4
    cy = sum(y for x, y in points) / 4
    patch = quad(
        c, [(cx + (x - cx) * 0.92, cy + (y - cy) * 0.92) for x, y in points], (160, 256)
    )
    if patch.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Rack backing crop crosses transparent margin")
    patch.putalpha(255)
    images[P + "back"] = patch
    c = canvases[NAMES[1]]
    images[P + "label"] = quad(
        c, [(14, 150), (14, 195), (19, 198), (19, 153)], (24, 144)
    )
    images[P + "shelf"] = quad(
        c, [(30, 137), (37, 148), (70, 131), (63, 120)], (160, 64)
    )
    images[P + "steel"] = c.crop((37, 139, 45, 143)).resize((32, 16))


def box(m, x0, x1, y0, y1, z0, z1, material):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, material)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        a, b = [j for j in range(3) if ranges[j] > 1e-8]
        m.faces[i] = (
            ps,
            k,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def extrude(m, x0, x1, ring, material):
    # yz ring is counterclockwise when viewed from the positive x side.
    for x, ps in ((x0, ring[::-1]), (x1, ring)):
        m.face(
            [(x, y, z) for y, z in ps],
            material,
            [(y + 0.5, 1 - z / 1.3) for y, z in ps],
        )
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face(
            [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
            material,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def whole(images, art):
    textures(images, art)
    black = mat(images, "black", (22, 22, 24))
    lip = mat(images, "blue_lip", (70, 83, 108))
    steel = P + "steel"
    surface = P + "shelf"
    back = P + "back"
    m = Mesh()
    box(m, -0.42, 0.42, -0.49, -0.46, 0.03, 1.30, back)
    ring = [
        (-0.46, 0),
        (0.0, 0),
        (0.0, 0.97),
        (-0.025, 1.10),
        (-0.08, 1.21),
        (-0.16, 1.28),
        (-0.27, 1.30),
        (-0.46, 1.30),
    ]
    for x0, x1 in ((-0.445, -0.415), (0.415, 0.445)):
        extrude(m, x0, x1, ring, black)
    for x in (-0.42, 0.42):
        box(m, x - 0.009, x + 0.009, -0.495, -0.46, 0.02, 1.305, steel)
    # Five shallow trays slope toward the shopper and retain solid undersides.
    for frontz in (0.15, 0.37, 0.59, 0.81, 1.03):
        yz = [
            (-0.46, frontz + 0.065),
            (-0.015, frontz),
            (-0.015, frontz + 0.022),
            (-0.46, frontz + 0.087),
        ]
        extrude(
            m,
            -0.413,
            0.413,
            yz,
            surface if frontz == 1.03 else mat(images, "shadowed_tray", (30, 33, 37)),
        )
        box(m, -0.424, 0.424, -0.02, 0.015, frontz - 0.002, frontz + 0.027, lip)
        box(m, -0.424, 0.424, 0.015, 0.023, frontz - 0.002, frontz + 0.007, steel)
        for x in (-0.396, 0.396):
            box(
                m,
                x - 0.008,
                x + 0.008,
                -0.46,
                -0.025,
                frontz + 0.022,
                frontz + 0.053,
                black,
            )
    # Vertical side lettering uses its own thin art, clear of tray geometry.
    for x, flip in ((-0.446, False), (0.446, True)):
        ps = [(x, -0.36, 0.36), (x, -0.27, 0.36), (x, -0.27, 1.02), (x, -0.36, 1.02)]
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if not flip:
            ps = ps[::-1]
            uv = uv[::-1]
        m.face(ps, P + "label", uv)
    for x in (-0.36, 0.36):
        box(m, x - 0.023, x + 0.023, -0.10, -0.04, 0, 0.105, steel)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        whole(images, source_art).transformed(rotation),
        "Empty black BULK FOODS rack with curved cheeks, weathered back and five sloping metal shelves",
    )
