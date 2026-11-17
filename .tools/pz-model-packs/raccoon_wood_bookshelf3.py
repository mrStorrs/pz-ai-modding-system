"""Empty ivory bookcase with a curved crown, scalloped trim and cabriole feet."""

import math
from PIL import ImageEnhance, Image
from model_geometry import Mesh
from raccoon_bedroom import planar_uv
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_" + str(i) for i in range(8, 12)}
PREFIX = "wood_bookshelf3_"


def band(m, xs, tops, bottoms, y0, y1, key):
    for i in range(len(xs) - 1):
        x0, x1 = xs[i : i + 2]
        a, b = tops[i : i + 2]
        c, d = bottoms[i : i + 2]
        m.face([(x0, y1, c), (x0, y1, a), (x1, y1, b), (x1, y1, d)], key)
        m.face([(x0, y0, c), (x1, y0, d), (x1, y0, b), (x0, y0, a)], key)
        m.face([(x0, y0, a), (x1, y0, b), (x1, y1, b), (x0, y1, a)], key)
        m.face([(x0, y0, c), (x0, y1, c), (x1, y1, d), (x1, y0, d)], key)
    m.face(
        [
            (xs[0], y0, bottoms[0]),
            (xs[0], y0, tops[0]),
            (xs[0], y1, tops[0]),
            (xs[0], y1, bottoms[0]),
        ],
        key,
    )
    m.face(
        [
            (xs[-1], y0, bottoms[-1]),
            (xs[-1], y1, bottoms[-1]),
            (xs[-1], y1, tops[-1]),
            (xs[-1], y0, tops[-1]),
        ],
        key,
    )


def foot(m, cx, cy, sx, sy, key):
    rows = []
    for z, r, dx, dy in (
        (0, 0.018, 0.026, 0.012),
        (0.035, 0.026, 0.033, 0.018),
        (0.085, 0.020, 0.017, 0.008),
        (0.145, 0.028, -0.006, -0.002),
        (0.205, 0.040, 0, 0),
    ):
        rows.append(
            [
                (
                    cx + sx * dx + r * math.cos(i * math.tau / 8),
                    cy + sy * dy + r * math.sin(i * math.tau / 8),
                    z,
                )
                for i in range(8)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j], b[i]], key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError(
            "Bookcase requires original ivory and recessed interior samples"
        )
    wood = PREFIX + "source_ivory_grain"
    if wood not in images:
        if source_art and "shisan_furniture_5_10" in source_art:
            reference = source_art["shisan_furniture_5_10"][1]
            crop = (15, 55, 35, 145)
        else:
            reference = image
            crop = {
                8: (58, 60, 75, 140),
                9: (8, 60, 23, 140),
                10: (15, 55, 35, 145),
                11: (48, 60, 68, 145),
            }[int(name.rsplit("_", 1)[1])]
        patch = reference.crop(crop).convert("RGBA")
        if min(patch.getchannel("A").getdata()) < 240:
            raise ValueError("Ivory grain crop crosses transparent margin")
        patch.putalpha(255)
        images[wood] = ImageEnhance.Brightness(patch).enhance(1.32)
    interior = PREFIX + "source_inner_back"
    if interior not in images:
        if source_art and "shisan_furniture_5_8" in source_art:
            inner = (
                source_art["shisan_furniture_5_8"][1]
                .crop((15, 35, 25, 43))
                .convert("RGBA")
            )
        elif name.endswith("_8"):
            inner = image.crop((15, 35, 25, 43)).convert("RGBA")
        else:
            inner = images[wood].copy()
            inner = ImageEnhance.Brightness(inner).enhance(0.42)
        if min(inner.getchannel("A").getdata()) < 240:
            raise ValueError("Inner back crop crosses transparent margin")
        images[interior] = ImageEnhance.Brightness(inner).enhance(1.18)
    shelf = PREFIX + "source_shelf_shade"
    if shelf not in images:
        light = images[wood].resize((32, 64))
        dark = images[interior].resize((32, 64))
        shade = Image.new("RGBA", (32, 64))
        for y in range(64):
            blend = max(0, min(1, (y / 63 - 0.35) / 0.65))
            for x in range(32):
                a = dark.getpixel((x, y))
                b = light.getpixel((x, y))
                shade.putpixel(
                    (x, y),
                    tuple(round(a[i] * (1 - blend) + b[i] * blend) for i in range(3))
                    + (255,),
                )
        images[shelf] = shade
    m = Mesh()
    # Empty open cabinet with finite back/side panels and five supporting decks.
    back_x = [-0.425 + i * 0.85 / 16 for i in range(17)]
    back_top = [1.822 + 0.072 * math.exp(-((x / 0.185) ** 2)) for x in back_x]
    band(m, back_x, back_top, [0.19] * len(back_x), -0.2275, -0.203, wood)
    for i in range(0, 16 * 4, 4):
        ps, _, uv = m.faces[i]
        m.faces[i] = (ps, interior, uv)
    for x0, x1 in ((-0.425, -0.389), (0.389, 0.425)):
        m.box(x0, x1, -0.203, 0.2275, 0.19, 1.842, wood)
    levels = (0.20, 0.52, 0.84, 1.16, 1.48)
    for z in levels:
        start = len(m.faces)
        m.box(-0.389, 0.389, -0.203, 0.2275, z, z + 0.025, wood)
        for i in range(start, len(m.faces)):
            ps, key, uv = m.faces[i]
            if all(abs(p[2] - (z + 0.025)) < 1e-9 for p in ps):
                m.faces[i] = (
                    ps,
                    shelf,
                    [((x + 0.389) / 0.778, (y + 0.203) / 0.4305) for x, y, zz in ps],
                )
        xs = [-0.389 + i * 0.778 / 12 for i in range(13)]
        # Deeper ends form small ornamental scallops while the middle stays thin.
        bottoms = [
            z
            - 0.018
            - 0.052 * (abs(x) / 0.389) ** 7
            - 0.009 * math.cos(x / 0.389 * math.pi * 5) ** 2 * (abs(x) / 0.389) ** 3
            for x in xs
        ]
        band(m, xs, [z + 0.016] * len(xs), bottoms, 0.2275, 0.243, wood)
    xs = [-0.455 + i * 0.91 / 16 for i in range(17)]
    tops = [1.85 + 0.072 * math.exp(-((x / 0.185) ** 2)) for x in xs]
    band(m, xs, tops, [z - 0.028 for z in tops], -0.251, 0.251, wood)
    # The upper valance follows the crown's arched profile below the roof.
    inner = [-0.389 + i * 0.778 / 16 for i in range(17)]
    upper = [1.825 + 0.072 * math.exp(-((x / 0.185) ** 2)) for x in inner]
    lower = [z - 0.035 - 0.045 * (abs(x) / 0.389) ** 5 for x, z in zip(inner, upper)]
    band(m, inner, upper, lower, 0.2275, 0.242, wood)
    for x in (-0.455, 0.433):
        m.box(x, x + 0.022, -0.251, 0.251, 1.842, 1.910, wood)
    # Curved legs visibly support the cabinet; no floating decorative feet.
    for x in (-0.355, 0.355):
        for y in (-0.165, 0.165):
            foot(m, x, y, 1 if x > 0 else -1, 1 if y > 0 else -1, wood)
    for x in [i * 0.056 - 0.28 for i in range(11)]:
        m.ellipsoid(x, 0.239, 0.180, 0.018, 0.012, 0.012, wood, 6, 4)
    planar_uv(m, wood, 0.1)
    planar_uv(m, interior, 0.1)
    rotations = {"S": 0, "E": 270, "N": 180, "W": 90}
    offsets = {
        "S": (0.075, -0.2025),
        "E": (-0.2025, 0.075),
        "N": (-0.075, 0.2025),
        "W": (0.2025, -0.075),
    }
    facing = props["Facing"]
    dx, dy = offsets[facing]
    m.faces = [
        ([(x, y * 0.66, z) for x, y, z in ps], key, uv) for ps, key, uv in m.faces
    ]
    return (
        fit_reference(m.transformed(rotations[facing], dx=dx, dy=dy), values, image),
        "Empty ivory five-bay bookcase, curved crown, scalloped shelf trim, carved lower beads and cabriole feet",
    )
