"""Posed Cathaya skeleton display with thin closed bones and an open ribcage."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = ("cathaya_furniture_03_2", "cathaya_furniture_03_3")
PREFIX = "cathaya_display_bones_"


def p(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + 78.383666 * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def bone(m, a, b, r, key="ivory", sides=7):
    m.segment(a, b, r, PREFIX + key, sides)


def node(m, center, radii, key="ivory", sides=9, rings=4):
    m.ellipsoid(*center, *radii, PREFIX + key, sides, rings)


def rib(m, center, radius_x, radius_y, tilt):
    ring = Mesh()
    ring.torus(0, 0, 0, 1, 0.061, PREFIX + "rib", 18, 5)
    x, y, z = center
    for ps, key, uv in ring.faces:
        m.face(
            [
                (x + xx * radius_x, y + yy * radius_y, z + zz * 0.118 + yy * tilt)
                for xx, yy, zz in ps
            ],
            key,
            uv,
        )


def foot(m, ankle, toe, side):
    x, y, z = toe
    m.box(x - 0.032, x + 0.035, y - 0.021, y + 0.033, 0, 0.027, PREFIX + "bone_dark")
    heel = (x + 0.032, y - 0.049, 0.047)
    bone(m, ankle, heel, 0.025)
    bone(m, heel, (x, y, 0.024), 0.026)
    for i in range(4):
        start = (x + (0.018 - i * 0.015) * side, y + 0.009, 0.020)
        tip = (start[0] - 0.021, start[1] + 0.032 + 0.010 * (3 - i), 0.013)
        bone(m, start, tip, 0.009, "rib", 6)


def skeleton():
    m = Mesh()
    head = p(68.2, 86.0, 1.784)
    jaw = p(67.1, 99.8, 1.605)
    neck = p(67.3, 103.5, 1.565)
    node(m, head, (0.103, 0.095, 0.115), sides=12, rings=5)
    node(m, jaw, (0.064, 0.078, 0.063), sides=10)
    bone(m, head, jaw, 0.051, "ivory", 8)
    bone(m, jaw, neck, 0.031, "bone_dark")
    for u, v in ((63.8, 90.1), (71.4, 93.1)):
        node(m, p(u, v, 1.690), (0.028, 0.015, 0.023), "bone_dark", 7, 4)
    pel = p(70.5, 146.0, 1.085)
    rib_levels = (
        (69.3, 108.6, 1.524, 0.109, 0.071),
        (69.5, 114.1, 1.462, 0.135, 0.086),
        (69.4, 120.3, 1.400, 0.151, 0.102),
        (69.7, 126.0, 1.337, 0.146, 0.104),
        (70.1, 131.2, 1.284, 0.136, 0.102),
        (70.8, 135.1, 1.242, 0.122, 0.087),
    )
    spine = []
    for u, v, z, rx, ry in rib_levels:
        center = p(u + 2.9, v - 1.9, z)
        rx += 0.019
        ry += 0.009
        rib(m, center, rx, ry, -0.023)
        x, y, _ = center
        spine.append((x, y - ry, z + 0.023))
    bone(m, neck, spine[0], 0.035, "bone_dark")
    for a, b in zip(spine, spine[1:] + [pel]):
        bone(m, a, b, 0.030, "bone_dark")
    for point in spine:
        node(m, point, (0.038, 0.026, 0.034), sides=8)
    for i, (u, v, z, rx, ry) in enumerate(rib_levels[:-1]):
        x, y, _ = p(u + 2.9, v - 1.9, z)
        u1, v1, z1, _, ry1 = rib_levels[i + 1]
        xx, yy, _ = p(u1 + 2.9, v1 - 1.9, z1)
        bone(
            m,
            (x, y + ry + 0.009, z - 0.022),
            (xx, yy + ry1 + 0.009, z1 - 0.022),
            0.013,
            "rib",
            6,
        )
    hips = (p(63.8, 149.2, 1.055), p(84.3, 153.5, 1.069))
    node(m, pel, (0.056, 0.062, 0.075), "bone_dark", 10)
    for i, (h, k, a, t) in enumerate(
        zip(
            hips,
            (p(54, 186.3, 0.601), p(79.7, 191.0, 0.594)),
            (p(58.3, 213.0, 0.171), p(91, 220.3, 0.126)),
            (p(48.4, 225.7, 0.014), p(86.0, 231.5, 0.014)),
        )
    ):
        bone(m, pel, h, 0.036)
        x, y, z = h
        node(m, (x, y, z + 0.073), (0.051, 0.053, 0.076), sides=10)
        bone(m, h, k, 0.025)
        node(m, k, (0.040, 0.040, 0.047))
        for offset, radius in ((-0.008, 0.017), (0.020, 0.009)):
            bone(m, (k[0] + offset, k[1], k[2]), (a[0] + offset, a[1], a[2]), radius)
        node(m, a, (0.031, 0.026, 0.038), sides=8)
        foot(m, a, t, 1 if i == 0 else -1)
    shoulders = (p(54.1, 100.7, 1.522), p(84.8, 104.7, 1.503))
    center = p(69.0, 102.2, 1.532)
    bone(m, spine[0], center, 0.032)
    for i, (shoulder, elbow, wrist, end) in enumerate(
        (
            (
                shoulders[0],
                p(36.9, 122.2, 1.296),
                p(22.1, 140.7, 1.060),
                p(14.5, 154.7, 0.944),
            ),
            (
                shoulders[1],
                p(103.7, 132.0, 1.241),
                p(111.8, 156.0, 0.983),
                p(118.0, 174.8, 0.816),
            ),
        )
    ):
        bone(m, center, shoulder, 0.028, "rib")
        node(m, shoulder, (0.042, 0.038, 0.041), sides=8)
        bone(m, shoulder, elbow, 0.022)
        node(m, elbow, (0.033, 0.030, 0.038))
        for offset, radius in ((-0.006, 0.014), (0.018, 0.009)):
            bone(
                m,
                (elbow[0] + offset, elbow[1], elbow[2]),
                (wrist[0] + offset, wrist[1], wrist[2]),
                radius,
            )
        node(m, wrist, (0.026, 0.024, 0.034), sides=8)
        bone(m, wrist, tuple(0.42 * a + 0.58 * b for a, b in zip(wrist, end)), 0.018)
        for k in range(4):
            z_shift = (k - 1.5) * 0.005
            start = tuple(0.50 * a + 0.50 * b for a, b in zip(wrist, end))
            tip = (end[0] + z_shift, end[1] + 0.004 * k, end[2] + 0.011 * abs(k - 1.5))
            bone(m, (start[0] + z_shift, start[1], start[2]), tip, 0.0065, "rib", 6)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    m = skeleton()
    if props["Facing"] == "E":
        m.faces = [
            ([(y + 0.017, x - 0.012, z) for x, y, z in ps[::-1]], key, uv[::-1])
            for ps, key, uv in m.faces
        ]
    for label, rgb in (
        ("ivory", (143, 128, 91)),
        ("rib", (154, 138, 100)),
        ("bone_dark", (100, 84, 59)),
    ):
        images[PREFIX + label] = Image.new("RGBA", (1, 1), (*rgb, 255))
    paint_observed_faces(m, name, values, image, images)
    return (
        m,
        "Pose-matched skeletal display with shaped skull and jaw, open ribs, separate limbs, hands and grounded feet",
    )
