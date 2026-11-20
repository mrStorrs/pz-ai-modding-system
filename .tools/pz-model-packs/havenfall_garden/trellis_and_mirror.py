"""Two-cell garden rack and dressed floral mirror."""

from math import cos, pi, sin

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_garden_display_"
colors = {
    "tan": (152, 116, 76),
    "wood": (122, 88, 54),
    "pale": (171, 141, 99),
    "frame": (108, 100, 67),
    "reflect": (126, 121, 77),
    "metal": (177, 156, 105),
    "cloth": (217, 221, 211),
    "shade": (168, 177, 164),
    "green": (62, 89, 46),
    "yellow": (193, 136, 53),
    "cream": (218, 204, 160),
    "rose": (162, 91, 54),
}


def woodrack():
    m = Mesh()
    lo, hi = -0.280, 1.048
    for i in range(13):
        left = lo + (hi - lo) * i / 13
        right = lo + (hi - lo) * (i + 1) / 13
        m.box(left + 0.002, right - 0.002, -0.370, 0.132, 0.049, 0.111, PREFIX + "pale")
    for y in (-0.371, 0.106):
        m.box(lo - 0.032, hi + 0.030, y, y + 0.037, 0.013, 0.127, PREFIX + "wood")
    for x in (lo, hi):
        m.box(x - 0.027, x + 0.028, -0.391, -0.335, 0, 1.337, PREFIX + "tan")
        m.box(x - 0.042, x + 0.041, 0.099, 0.166, 0, 0.070, PREFIX + "wood")
        m.segment((x, 0.136, 0.041), (x, -0.354, 1.318), 0.032, PREFIX + "tan", 6)
        m.segment((x, -0.361, 1.318), (x, -0.037, 1.321), 0.015, PREFIX + "pale", 6)
        m.segment((x, -0.352, 0.103), (x, 0.098, 0.102), 0.025, PREFIX + "wood", 6)
    for y, z, w in (
        (-0.358, 0.110, 0.015),
        (-0.358, 1.312, 0.020),
        (-0.040, 1.319, 0.017),
    ):
        m.segment((lo - 0.033, y, z), (hi + 0.034, y, z), w, PREFIX + "pale", 6)
    for x in (lo + 0.277, lo + 0.555, lo + 0.825, lo + 1.101):
        m.segment((x, -0.357, 1.313), (x, -0.037, 1.324), 0.012, PREFIX + "pale", 6)
    for i in range(7):
        at = 0.191 + i * 0.151
        m.segment(
            (lo - 0.010, -0.349, at),
            (hi + 0.013, -0.349, at + 0.006),
            0.0125,
            PREFIX + "wood",
            6,
        )
    for x in (lo + 0.36, lo + 0.668, lo + 0.974):
        m.segment((x, -0.350, 0.109), (x, -0.350, 1.318), 0.0115, PREFIX + "tan", 6)
    return m


def drape(mesh):
    def loop(height, rx, ry, wave):
        return [
            (
                0.565 + rx * cos(a) * (1 + wave * sin(9 * a)),
                0.089 + ry * sin(a) * (1 + wave * cos(9 * a)),
                height + (0.046 * sin(9 * a) if height > 0.05 else 0),
            )
            for i in range(40)
            for a in [2 * pi * i / 40]
        ]

    rings = [
        loop(*row)
        for row in (
            (0, 0.795, 0.404, 0.13),
            (0.042, 0.839, 0.441, 0.135),
            (0.191, 0.698, 0.365, 0.115),
            (0.347, 0.522, 0.269, 0.109),
            (0.574, 0.384, 0.227, 0.091),
            (0.690, 0.325, 0.187, 0.08),
            (0.741, 0.296, 0.163, 0.07),
        )
    ]
    for i in range(len(rings[0])):
        j = (i + 1) % len(rings[0])
        mesh.face([(0.565, 0.089, 0), rings[0][j], rings[0][i]], PREFIX + "shade")
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            k = "shade" if (i % 8 in (0, 5) and index in (2, 3, 4)) else "cloth"
            mesh.face([a[i], a[j], b[j], b[i]], PREFIX + k)
    for i in range(len(rings[-1])):
        j = (i + 1) % len(rings[-1])
        mesh.face([(0.565, 0.089, 0.741), rings[-1][i], rings[-1][j]], PREFIX + "cloth")


def dressed_mirror():
    m = Mesh()
    drape(m)
    center = (0.636, -0.165, 1.623)

    def curve(angle, rx, rz, depth):
        a, b = cos(angle), sin(angle)
        return (
            center[0] + 1.09 * rx * a - 0.123 * b,
            depth + 0.060 * a,
            center[2] + 0.862 * rz * b + 0.044 * a,
        )

    arms = [i * 2 * pi / 48 for i in range(48)]
    front, back, lf, lb = [
        [curve(a, w, h, y) for a in arms]
        for w, h, y in (
            (0.684, 1.055, -0.112),
            (0.684, 1.055, -0.191),
            (0.632, 0.965, -0.102),
            (0.632, 0.965, -0.181),
        )
    ]
    for i in range(len(arms)):
        j = (i + 1) % len(arms)
        for strip, key in (
            ([front[i], front[j], lf[j], lf[i]], "metal"),
            ([back[j], back[i], lb[i], lb[j]], "frame"),
            ([front[j], front[i], back[i], back[j]], "frame"),
            ([lf[i], lf[j], lb[j], lb[i]], "metal"),
        ):
            m.face(strip[::-1], PREFIX + key)
    # The stepped inset is a separate glazed oval seated inside the frame.
    top = [curve(a, 0.649, 0.982, -0.119) for a in arms]
    low = [curve(a, 0.650, 0.984, -0.173) for a in arms]
    m.face(top[::-1], PREFIX + "reflect")
    m.face(low, PREFIX + "shade")
    for i in range(len(top)):
        j = (i + 1) % len(top)
        m.face([top[i], top[j], low[j], low[i]], PREFIX + "frame")
    for x in (0.299, 0.842):
        m.box(x - 0.041, x + 0.037, -0.244, -0.126, 0.077, 0.891, PREFIX + "frame")
        m.segment((x, -0.171, 0.740), (x, 0.142, 0.162), 0.026, PREFIX + "frame", 7)
        m.box(x - 0.106, x + 0.108, -0.109, 0.219, 0.020, 0.080, PREFIX + "frame")
    for i in range(24):
        a = pi + (1.71 * pi - pi) * i / 23
        x, y, z = curve(a, 0.653, 0.976, -0.050)
        m.segment(
            curve(a, 0.649, 0.980, -0.127),
            (x, y + 0.073, z),
            0.029,
            PREFIX + "green",
            6,
        )
        m.ellipsoid(x, y + 0.041, z, 0.072, 0.059, 0.104, PREFIX + "green", 8, 4)
        if i % 3 == 1:
            for j in range(5):
                angle = 2 * pi * j / 5
                m.ellipsoid(
                    x + 0.039 * cos(angle),
                    y + 0.097,
                    z + 0.040 * sin(angle),
                    0.036,
                    0.032,
                    0.040,
                    PREFIX + ("yellow" if i % 2 else "rose"),
                    7,
                    4,
                )
            m.ellipsoid(x, y + 0.087, z, 0.045, 0.040, 0.045, PREFIX + "cream", 8, 4)
    for a in (0.39, 0.57, 0.79, 1.03, 1.31, 1.52, 1.71, 2.02, 2.20, 2.33):
        x, y, z = curve(a, 0.687, 1.054, -0.078)
        m.ellipsoid(x, y, z, 0.090, 0.070, 0.073, PREFIX + "cloth", 8, 4)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    section, tag = name.rsplit("_", 1)
    garden = section == "HavenFall-f_wallvines-02" and 68 <= int(tag) <= 71
    mirror = section == "HavenFall-f_wallvines-03" and 8 <= int(tag) <= 11
    if not (garden or mirror):
        return None
    for label, paint in colors.items():
        images[PREFIX + label] = Image.new("RGBA", (1, 1), (*paint, 255))
    m = woodrack() if garden else dressed_mirror()
    facing = props["Facing"]
    x, y = map(int, props["SpriteGridPos"].split(","))
    if facing == "E":
        m.faces = [
            ([(b, a, c) for a, b, c in reversed(ps)], k, uv[::-1])
            for ps, k, uv in m.faces
        ]
    grid = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    m = partition(m.transformed(dx=-x, dy=-y), {**props, "_GridCells": grid})
    if garden:
        desc = "Two-cell wooden garden-tool rack with spaced backing rails, an open overhead track, inclined legs and a slatted tray"
    else:
        desc = "Two-cell floral display with a thick oval inset, continuous frame, layered blossoms and mounted pleated fabric"
    return m, desc
