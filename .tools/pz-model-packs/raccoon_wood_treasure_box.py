"""Open satin-lined wooden chest with a thick vaulted lid and brass fittings."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

NAMES = ("shisan_furniture_2_118", "shisan_furniture_2_119")
P = "wood_treasure_box_"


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
    if P + "silk" in images:
        return
    v, im = art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    images[P + "silk"] = quad(
        c, [(57, 148), (45, 181), (97, 206), (109, 174)], (224, 144)
    )
    images[P + "cushion"] = quad(
        c, [(43, 187), (16, 199), (66, 223), (94, 210)], (224, 128)
    )
    images[P + "wood"] = quad(c, [(75, 228), (75, 242), (95, 232), (95, 217)], (96, 64))
    images[P + "brass"] = (
        ImageEnhance.Brightness(c.crop((66, 230, 68, 239)))
        .enhance(1.5)
        .resize((16, 32))
    )
    for key in ("silk", "cushion", "wood", "brass"):
        patch = images[P + key]
        if key == "cushion":
            patch = patch.crop((3, 3, patch.width - 3, patch.height - 3)).resize(
                patch.size
            )
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Chest finish crosses transparent source margin: " + key)
        patch.putalpha(255)
        images[P + key] = patch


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


def front(m, x0, x1, y, z0, z1, k):
    m.face(
        [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
        k,
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )


def lid_transform(m):
    a = math.radians(115)
    c, s = math.cos(a), math.sin(a)
    out = Mesh()
    for ps, k, uv in m.faces:
        out.face(
            [
                (x, -0.12 + (y + 0.26) * c - z * s, 0.34 + (y + 0.26) * s + z * c)
                for x, y, z in ps
            ],
            k,
            uv,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Chest requires original source art")
    textures(images, source_art)
    wood = P + "wood"
    gold = P + "brass"
    silk = P + "silk"
    dark = mat(images, "seam", (47, 24, 11))
    white = mat(images, "lining", (209, 212, 210))
    m = Mesh()
    # Four walls leave an actual shallow lined opening above the padded floor.
    box(m, -0.47, 0.47, -0.12, 0.40, 0, 0.055, wood)
    box(m, -0.47, -0.435, -0.12, 0.40, 0.055, 0.34, wood)
    box(m, 0.435, 0.47, -0.12, 0.40, 0.055, 0.34, wood)
    box(m, -0.435, 0.435, -0.12, -0.085, 0.055, 0.34, wood)
    box(m, -0.435, 0.435, 0.365, 0.40, 0.055, 0.34, wood)
    box(m, -0.433, 0.433, -0.083, 0.363, 0.055, 0.285, white)
    m.face(
        [
            (-0.433, -0.083, 0.286),
            (0.433, -0.083, 0.286),
            (0.433, 0.363, 0.286),
            (-0.433, 0.363, 0.286),
        ],
        P + "cushion",
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Brass edging follows the box corners and lower perimeter.
    for x in (-0.465, 0.465):
        box(m, x - 0.009, x + 0.009, -0.125, 0.405, 0, 0.041, gold)
    for y in (-0.12, 0.40):
        box(m, -0.47, 0.47, y - 0.009, y + 0.009, 0, 0.041, gold)
    for x in (-0.455, 0.455):
        for y in (-0.121, 0.401):
            box(m, x - 0.018, x + 0.018, y - 0.008, y + 0.008, 0.035, 0.342, gold)
    for x in (-0.27, 0.27):
        box(m, x - 0.010, x + 0.010, 0.399, 0.410, 0.035, 0.333, gold)
    # Front drop handle is a genuine open U with separate hinge bosses.
    for x in (-0.075, 0.075):
        box(m, x - 0.014, x + 0.014, 0.399, 0.427, 0.24, 0.28, gold)
        m.segment((x, 0.434, 0.255), (x, 0.445, 0.178), 0.009, gold, 8)
    m.segment((-0.075, 0.445, 0.178), (0.075, 0.445, 0.178), 0.009, gold, 8)
    box(m, -0.024, 0.024, 0.399, 0.417, 0.295, 0.34, gold)
    # Closed D-section lid: planar inner lining, vaulted wood exterior and end caps.
    lid = Mesh()
    profile = [(-0.26, 0), (0.26, 0)] + [
        (0.26 * math.cos(t * math.pi / 12), 0.025 + 0.15 * math.sin(t * math.pi / 12))
        for t in range(13)
    ]
    for x, ring in ((-0.47, profile[::-1]), (0.47, profile)):
        lid.face(
            [(x, y, z) for y, z in ring],
            wood,
            [(y / 0.52 + 0.5, 1 - z / 0.18) for y, z in ring],
        )
    for i, (y, z) in enumerate(profile):
        yy, zz = profile[(i + 1) % len(profile)]
        lid.face(
            [(-0.47, y, z), (-0.47, yy, zz), (0.47, yy, zz), (0.47, y, z)],
            wood,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )
    # White satin lies on the inner face; it does not replace lid thickness.
    lid.face(
        [
            (-0.435, -0.235, -0.001),
            (-0.435, 0.235, -0.001),
            (0.435, 0.235, -0.001),
            (0.435, -0.235, -0.001),
        ],
        silk,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    for y in (-0.255, 0.255):
        box(lid, -0.47, 0.47, y - 0.009, y + 0.009, -0.004, 0.025, gold)
    for x in (-0.46, 0.46):
        box(lid, x - 0.009, x + 0.009, -0.26, 0.26, -0.004, 0.024, gold)
        for t in range(12):
            a = t * math.pi / 12
            b = (t + 1) * math.pi / 12
            lid.face(
                [
                    (x - 0.01, 0.26 * math.cos(a), 0.026 + 0.15 * math.sin(a)),
                    (x + 0.01, 0.26 * math.cos(a), 0.026 + 0.15 * math.sin(a)),
                    (x + 0.01, 0.26 * math.cos(b), 0.026 + 0.15 * math.sin(b)),
                    (x - 0.01, 0.26 * math.cos(b), 0.026 + 0.15 * math.sin(b)),
                ][::-1],
                gold,
                [(0, 0), (1, 0), (1, 1), (0, 1)][::-1],
            )
    # Lock plate and open clasp loop remain visible on the open inner lid.
    box(lid, -0.028, 0.028, 0.218, 0.261, -0.012, 0.010, gold)
    for x in (-0.018, 0.018):
        box(lid, x - 0.004, x + 0.004, 0.17, 0.23, -0.018, -0.010, gold)
    box(lid, -0.022, 0.022, 0.166, 0.174, -0.018, -0.010, gold)
    m.add(lid_transform(lid))
    for x in (-0.33, 0.33):
        box(m, x - 0.03, x + 0.03, -0.136, -0.10, 0.314, 0.35, gold)
        m.segment((x - 0.033, -0.122, 0.34), (x + 0.033, -0.122, 0.34), 0.012, gold, 8)
    if props.get("Facing") == "E":
        m = m.transformed(270)
    return (
        m,
        "Open satin-lined dark wooden chest with vaulted hinged lid, brass strips, clasp and drop handle",
    )
