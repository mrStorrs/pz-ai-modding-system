"""Grounded posed Halloween mannequin, ghost and top-hatted skeleton."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

from .pose import fit_mesh

OWNER = "PertsPartyTiles"
PREFIX = "perts_halloween_ref_"
K = 78.383666
PALETTE = {
    "bone": (181, 178, 152),
    "bone_dark": (115, 108, 83),
    "shirt": (128, 122, 105),
    "coat": (55, 57, 55),
    "dark": (35, 39, 37),
    "hat": (35, 34, 32),
    "brass": (153, 135, 78),
    "sole": (62, 60, 52),
    "skin": (153, 135, 95),
    "hair": (31, 34, 32),
    "wine": (103, 68, 69),
    "cloth": (74, 71, 66),
    "button": (132, 111, 81),
    "red": (121, 66, 51),
    "brown": (93, 56, 44),
}


def p(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def rod(m, a, b, r, key, s=8, overlap=0.012):
    q = tuple(a0 + (b0 - a0) * (1 + overlap) for a0, b0 in zip(a, b))
    m.segment(a, q, r, PREFIX + key, s)


def sphere(m, center, radii, key, sides=10, rings=4):
    m.ellipsoid(*center, *radii, PREFIX + key, sides, rings)


def footwear(m, ground, angle, kind):
    x, y, z = ground
    shoe = Mesh()
    shoe.box(-0.051, 0.071, -0.058, 0.066, 0, 0.032, PREFIX + "sole")
    sphere(shoe, (0.015, 0.019, 0.045), (0.081, 0.073, 0.046), kind, 10, 4)
    sphere(shoe, (-0.024, -0.018, 0.062), (0.061, 0.054, 0.062), kind, 10, 4)
    m.add(shoe.transformed(angle, x, y))


def mannequin():
    m = Mesh()
    feet = (p(56, 224, 0), p(70, 221, 0))
    ank = (p(57, 218, 0.075), p(70, 217, 0.075))
    knees = (p(57, 188, 0.422), p(68, 189, 0.385))
    hips = (p(62, 166, 0.688), p(68, 166, 0.698))
    for i, (foot, a, b, c) in enumerate(zip(feet, ank, knees, hips)):
        footwear(m, foot, 17 if i == 0 else -18, "red")
        for start, end, r, k in (
            (foot, a, 0.043, "red"),
            (a, b, 0.020, "bone"),
            (b, c, 0.026, "red"),
        ):
            rod(m, start, end, r, k, 9)
        sphere(m, b, (0.038, 0.037, 0.056), "red", 9, 4)
        rod(m, a, p(56 + 12 * i, 198, 0.301), 0.019, "brown", 7)
    waist = p(65, 161, 0.748)
    ribs = p(65, 143, 0.991)
    chest = p(64, 134, 1.069)
    head = p(63, 124, 1.273)
    rod(m, hips[0], waist, 0.052, "brown")
    rod(m, hips[1], waist, 0.048, "red")
    sphere(m, waist, (0.084, 0.060, 0.081), "red", 10, 5)
    rod(m, waist, ribs, 0.047, "red", 9)
    sphere(m, ribs, (0.106, 0.068, 0.152), "red", 12, 5)
    rod(m, ribs, chest, 0.058, "bone_dark", 9)
    rod(m, chest, head, 0.029, "bone", 8)
    sphere(m, head, (0.085, 0.079, 0.079), "bone", 12, 5)
    lower = p(63, 129, 1.220)
    sphere(m, lower, (0.060, 0.065, 0.054), "bone_dark", 10, 4)
    for side in (-1, 1):
        for j in range(4):
            root = p(63 + side * 2.8, 140.3 + j * 3.4, 0.988 - j * 0.023)
            endpoint = p(63 + side * (8.6 - 0.7 * j), 140 + j * 4.3, 0.949 - j * 0.022)
            rod(m, root, endpoint, 0.013, "bone_dark", 7)
    rod(m, ribs, (-0.072, 0.018, 0.902), 0.019, "red", 7)
    for i, (shoulder, elbow, wrist, tip) in enumerate(
        (
            (
                p(57, 141, 1.013),
                p(37.5, 133.7, 1.157),
                p(35.5, 118.4, 1.359),
                p(38, 105.6, 1.523),
            ),
            (
                p(70, 136, 1.084),
                p(77.1, 117.0, 1.324),
                p(72.9, 102.4, 1.57),
                p(69.7, 91.1, 1.704),
            ),
        )
    ):
        rod(m, chest, shoulder, 0.037, "red", 8)
        rod(m, shoulder, elbow, 0.020, "red", 9)
        rod(m, elbow, wrist, 0.015, "bone", 8)
        rod(m, wrist, tip, 0.019, "brown", 7)
        sphere(m, elbow, (0.037, 0.036, 0.043), "bone_dark", 8, 4)
        sphere(m, tip, (0.031, 0.028, 0.051), "red", 8, 4)
    return m


def lloyd():
    m = Mesh()
    feet = (p(31, 222, 0), p(45, 229, 0))
    for i, foot in enumerate(feet):
        footwear(m, foot, 8 if i == 0 else -7, "cloth")
        a = p(31 + 15 * i, 220 + 5 * i, 0.079)
        b = p(31 + 9 * i, 190 + 3 * i, 0.415)
        c = p(34 + 10 * i, 170 + 2 * i, 0.679)
        rod(m, foot, a, 0.063, "dark", 9)
        rod(m, a, b, 0.071, "dark", 10)
        rod(m, b, c, 0.079, "dark", 11)
        sphere(m, b, (0.075, 0.073, 0.080), "dark", 10, 4)
        sphere(m, c, (0.084, 0.072, 0.115), "dark", 10, 4)
    hip = p(39, 170, 0.695)
    torso = p(41, 139, 1.081)
    shoulder = p(40, 122, 1.299)
    neck = p(40, 110, 1.440)
    skull = p(41, 101, 1.545)
    rod(m, hip, torso, 0.145, "wine", 12)
    sphere(m, torso, (0.139, 0.107, 0.262), "wine", 13, 5)
    sphere(m, hip, (0.133, 0.089, 0.118), "wine", 12, 5)
    rod(m, torso, shoulder, 0.129, "wine", 12)
    rod(m, shoulder, neck, 0.062, "shirt", 10)
    rod(m, neck, skull, 0.048, "skin", 9)
    sphere(m, skull, (0.089, 0.077, 0.115), "skin", 12, 6)
    sphere(m, p(41, 96, 1.611), (0.101, 0.079, 0.082), "hair", 13, 5)
    chin = p(42, 108, 1.453)
    sphere(m, chin, (0.056, 0.058, 0.064), "skin", 10, 4)
    for i, (a, b, c) in enumerate(
        (
            (p(26, 124, 1.262), p(24, 147, 0.999), p(23.1, 162, 0.827)),
            (p(57, 131, 1.194), p(61, 151, 0.925), p(58, 171, 0.715)),
        )
    ):
        rod(m, shoulder, a, 0.077, "wine", 10)
        rod(m, a, b, 0.071 if not i else 0.073, "wine", 10)
        rod(m, b, c, 0.055, "wine", 9)
        sphere(m, c, (0.048, 0.045, 0.078), "skin", 9, 4)
    collar = p(39, 116, 1.350)
    rod(m, neck, collar, 0.048, "shirt", 8)
    for i in range(4):
        pt = p(39 + i * 1.7, 127 + i * 8, 1.219 - i * 0.106)
        rod(m, pt, (pt[0] + 0.021, pt[1] + 0.012, pt[2]), 0.010, "button", 6)
    return m


def seated():
    m = Mesh()
    left_foot = p(18.4, 226.4, 0)
    right_foot = p(35, 242.8, 0)
    footwear(m, left_foot, 23, "dark")
    footwear(m, right_foot, 0, "dark")
    chains = (
        (left_foot, p(18.8, 220, 0.089), p(21.7, 190.8, 0.494), p(31, 185.8, 0.662)),
        (
            right_foot,
            p(35.0, 234.9, 0.095),
            p(39.7, 200.0, 0.509),
            p(51.4, 181.7, 0.721),
        ),
    )
    for foot, ankle, knee, hip in chains:
        rod(m, foot, ankle, 0.042, "dark", 9)
        rod(m, ankle, knee, 0.051, "dark", 10)
        rod(m, knee, hip, 0.062, "coat", 10)
        sphere(m, knee, (0.060, 0.052, 0.065), "dark", 9, 4)
        sphere(m, hip, (0.078, 0.070, 0.094), "coat", 10, 4)
    hip = p(43.1, 181.2, 0.724)
    belly = p(45, 163, 1.013)
    chest = p(46, 144.0, 1.211)
    neck = p(44.6, 138.2, 1.300)
    skull = p(45.1, 131.9, 1.405)
    for data in chains:
        rod(m, data[-1], hip, 0.067, "coat", 10)
    rod(m, hip, belly, 0.107, "coat", 12)
    rod(m, belly, chest, 0.115, "coat", 12)
    sphere(m, belly, (0.111, 0.087, 0.202), "coat", 13, 5)
    rod(m, chest, neck, 0.052, "shirt", 9)
    rod(m, neck, skull, 0.041, "bone", 8)
    sphere(m, skull, (0.074, 0.067, 0.096), "bone", 12, 5)
    sphere(m, p(45, 137.0, 1.330), (0.053, 0.052, 0.056), "bone_dark", 10, 4)
    x, y, z = p(44.0, 122.9, 1.51)
    m.frustum(x, y, z - 0.012, 0.172, 0.166, 0.034, PREFIX + "hat", 20)
    m.frustum(x, y, z + 0.007, 0.113, 0.105, 0.267, PREFIX + "hat", 20)
    m.frustum(x, y, z + 0.025, 0.118, 0.115, 0.027, PREFIX + "dark", 18)
    for a, b, c in (
        (p(35.6, 144.0, 1.176), p(26.3, 164.0, 0.914), p(16.2, 185.7, 0.638)),
        (p(58.1, 146.0, 1.198), p(55.2, 171.4, 0.889), p(43.1, 185.4, 0.745)),
    ):
        rod(m, chest, a, 0.074, "coat", 10)
        rod(m, a, b, 0.049, "coat", 9)
        wrist = tuple(0.24 * x + 0.76 * y for x, y in zip(b, c))
        rod(m, b, wrist, 0.043, "coat", 9)
        rod(m, wrist, c, 0.027, "bone", 8)
        sphere(m, c, (0.043, 0.037, 0.052), "bone", 9, 4)
    for i in range(5):
        pt = p(40.5 + i * 0.83, 148 + i * 6, 1.181 - i * 0.075)
        rod(m, pt, (pt[0] + 0.035, pt[1] + 0.021, pt[2]), 0.012, "brass", 7)
    return m


def fit_across(m, offset, slope, scale):
    def pose(x, y, z):
        along = 64 + 64 * (x - y)
        corrected = (offset + slope * z) + (along - 43) * (scale - 1)
        return x + corrected / 128, y - corrected / 128, z

    m.faces = [
        ([pose(x, y, z) for x, y, z in ps], role, uv) for ps, role, uv in m.faces
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("pert_halloween_02_"):
        return None
    n = int(name.rsplit("_", 1)[1])
    if n not in (1, 9, 20, 21):
        return None
    for label, color in PALETTE.items():
        images[PREFIX + label] = Image.new("RGBA", (1, 1), (*color, 255))
    if n in (1, 9):
        m = seated()
        fit_across(m, 17.5, -0.40, 1.061)
        if n == 9:
            m.faces = [
                ([(y - 0.0625, x, z) for x, y, z in reversed(ps)], k, uv[::-1])
                for ps, k, uv in m.faces
            ]
        label = "Supported crouching skeleton prop with a top hat, jacket, bent joints, and distinct bone hands"
    elif n == 20:
        m = lloyd()
        fit_across(m, 24, -4.9, 0.94)
        label = "Standing Lloyd mannequin with a burgundy jacket, separate lapels, trousers, and grounded shoes"
    else:
        m = mannequin()
        label = "Raised-arm Halloween mannequin with modeled head, torso, joints, and grounded feet"
    fit_mesh(m, name)
    paint_observed_faces(m, name, values, image, images)
    return m, label
