"""Worn red rolling tool chest with two real extended empty drawer trays."""

from PIL import Image
from model_geometry import Mesh

NAMES = tuple("shisan_furniture_4_" + str(i) for i in (8, 9, 10, 11))
P = "metal_tool_box1_"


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
    if P + "red" in images:
        return
    v, im = art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, ps, size in [
        ("red", [(84, 168), (84, 219), (111, 205), (111, 153)], (96, 192)),
        ("top", [(75, 119), (39, 138), (78, 160), (112, 140)], (128, 128)),
    ]:
        crop = quad(c, ps, size)
        assert crop.getchannel("A").getextrema()[0] > 200, (k, "paint fringe")
        crop.putalpha(255)
        images[P + k] = crop


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        a, b = [j for j in range(3) if ranges[j] > 1e-8]
        m.faces[i] = (
            ps,
            ma,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def handle(m, x0, x1, y, z, metal):
    for x in (x0, x1):
        box(m, x - 0.012, x + 0.012, y, y + 0.025, z - 0.008, z + 0.008, metal)
    box(m, x0 - 0.012, x1 + 0.012, y + 0.018, y + 0.037, z - 0.009, z + 0.009, metal)


def wheel(m, x, y, metal, rubber):
    box(m, x - 0.018, x + 0.018, y - 0.025, y + 0.025, 0.075, 0.12, metal)
    w = Mesh()
    w.frustum(0, 0, -0.018, 0.043, 0.043, 0.036, rubber, 10)
    w.frustum(0, 0, -0.020, 0.018, 0.018, 0.040, metal, 8)
    for ps, k, uv in w.faces:
        m.face([(a + x, c + y, b + 0.043) for a, b, c in ps[::-1]], k, uv[::-1])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    textures(images, source_art)
    red = P + "red"
    top = P + "top"
    metal = mat(images, "silver", (172, 179, 173))
    dark = mat(images, "drawer_inside", (32, 27, 26))
    rubber = mat(images, "rubber", (35, 37, 34))
    m = Mesh()
    # Closed carcass surrounds the two open drawer bays.
    box(m, -0.325, -0.295, -0.295, 0.295, 0.10, 1.03, red)
    box(m, 0.295, 0.325, -0.295, 0.295, 0.10, 1.03, red)
    box(m, -0.295, 0.295, -0.295, -0.265, 0.10, 1.03, red)
    box(m, -0.295, 0.295, -0.265, 0.295, 0.10, 0.14, red)
    box(m, -0.325, 0.325, -0.295, 0.295, 1.00, 1.03, top)
    # Closed slim upper drawers and deeper lower drawers retain their seams.
    for z0, z1 in ((0.90, 0.985), (0.825, 0.895), (0.14, 0.30), (0.305, 0.46)):
        box(m, -0.287, 0.287, -0.26, 0.294, z0, z1, dark)
        box(m, -0.282, 0.282, 0.295, 0.310, z0 + 0.006, z1 - 0.006, red)
        handle(m, -0.26, 0.26, 0.311, z1 - 0.020, metal)
    # Empty tray drawers, exposed interiors and red finite walls.
    for z, front in ((0.67, 0.43), (0.475, 0.56)):
        back = front - 0.49
        box(m, -0.282, 0.282, back, front, z, z + 0.018, red)
        box(m, -0.263, 0.263, back + 0.017, front - 0.017, z + 0.018, z + 0.022, dark)
        box(m, -0.282, -0.264, back, front, z + 0.018, z + 0.13, red)
        box(m, 0.264, 0.282, back, front, z + 0.018, z + 0.13, red)
        box(m, -0.264, 0.264, back, back + 0.018, z + 0.018, z + 0.13, red)
        box(m, -0.282, 0.282, front - 0.018, front, z + 0.018, z + 0.13, red)
        handle(m, -0.268, 0.268, front, z + 0.122, metal)
        # Slides run back into the actual open cabinet recess.
        for x in (-0.29, 0.29):
            box(
                m,
                x - 0.006,
                x + 0.006,
                -0.23,
                front - 0.03,
                z + 0.045,
                z + 0.058,
                metal,
            )
    # Frame rails split the bays without covering their dark recess.
    for z in (0.465, 0.655, 0.812):
        box(m, -0.295, 0.295, -0.265, 0.293, z, z + 0.012, red)
    # Side push bar has a real gap between its grip and side sheet.
    for y in (-0.245, 0.245):
        box(m, -0.367, -0.324, y - 0.014, y + 0.014, 0.995, 1.05, metal)
    m.segment((-0.374, -0.26, 1.055), (-0.374, 0.26, 1.055), 0.016, rubber, 8)
    for x in (-0.255, 0.255):
        for y in (-0.225, 0.225):
            wheel(m, x, y, metal, rubber)
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    m = m.transformed(dz=-floor)
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    m = m.transformed(dx=0.07, dy=-0.10).transformed(rotation)
    # Source facings carry different anchors and drawn proportions; exclude the ground shadow.
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 4
    points = [p for ps, k, u in m.faces for p in ps]
    px = [64 * (x - y) + 64 for x, y, z in points]
    radial = (right - left) / (max(px) - min(px))
    lo, hi = 0.7, 1.5
    for _ in range(24):
        vertical = (lo + hi) / 2
        ys = [
            224 + 32 * (x + y) * radial - 78.383666 * z * vertical for x, y, z in points
        ]
        if max(ys) - min(ys) < bottom - top:
            lo = vertical
        else:
            hi = vertical
    vertical = (lo + hi) / 2
    m.faces = [
        ([(x * radial, y * radial, z * vertical) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    ys = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
    difference = ((left + right) - (min(xs) + max(xs))) / 128
    total = (bottom - max(ys)) / 32
    m = m.transformed(dx=(total + difference) / 2, dy=(total - difference) / 2)
    return (
        m,
        "Worn red rolling tool cabinet with two extended empty drawers, closed drawer pulls, side push bar and casters",
    )
