"""Sectioned source-faithful Ro-Miku M3-T2 electronics desk."""

import math
from collections import Counter

from PIL import Image
from model_geometry import Mesh
from raccoon_reception_room_sundries import tube

OWNER = "Estate 39"
PREFIX = "estate_desk_m3t2_"
NAMES = {f"robin_furniture02_{i}" for i in range(16, 22)}
ROLE = {
    "robin_furniture02_16": "speaker",
    "robin_furniture02_17": "drawers",
    "robin_furniture02_18": "console",
    "robin_furniture02_19": "console",
    "robin_furniture02_20": "drawers",
    "robin_furniture02_21": "speaker",
}
FACING = {f"robin_furniture02_{i}": "E" if i <= 18 else "S" for i in range(16, 22)}
GRID = {
    f"robin_furniture02_{i}": (0, 2 if i == 16 else 1 if i == 17 else 0)
    for i in (16, 17, 18)
}
GRID.update(
    {
        f"robin_furniture02_{i}": (0 if i == 19 else 1 if i == 20 else 2, 0)
        for i in (19, 20, 21)
    }
)
TAU = math.tau
CAMERA_SLOPE = 78.383666
TABLE_Z = 34 * 2.4494896 / 96
TABLE_BOTTOM = TABLE_Z - 0.055
BACK_X = -0.325
FRONT_X = 0.325
TABLE_HALF_WIDTH = 0.34


def volume(mesh):
    result = 0.0
    for points, _, _ in mesh.faces:
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            result += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return result


def edge_errors(mesh):
    edges = Counter()
    key = lambda point: tuple(round(value, 7) for value in point)
    for points, _, _ in mesh.faces:
        for i, point in enumerate(points):
            edges[key(point), key(points[(i + 1) % len(points)])] += 1
    return sum(count != edges[b, a] for (a, b), count in edges.items())


def sample_rgb(source, x, y, fallback, accept=None, gain=1.0):
    ix, iy = int(math.floor(x)), int(math.floor(y))
    if not (0 <= ix < source.width and 0 <= iy < source.height):
        return fallback
    pixel = source.getpixel((ix, iy))
    if pixel[3] < 128 or (accept is not None and not accept(pixel)):
        return fallback
    return tuple(max(0, min(255, round(channel * gain))) for channel in pixel[:3])


def projected_field(
    source, values, facing, plane, size, fallback, accept=None, gain=1.0
):
    image = Image.new("RGBA", size, tuple(fallback) + (255,))
    for py in range(size[1]):
        for px in range(size[0]):
            u = (px + 0.5) / size[0]
            v = (py + 0.5) / size[1]
            if plane == "top":
                cross = -TABLE_HALF_WIDTH + v * TABLE_HALF_WIDTH * 2
                long = -0.5 + u
                x, y = (cross, long) if facing == "E" else (long, cross)
                z = TABLE_Z
            elif plane == "fascia":
                long = -0.5 + u
                z = 0.69 + (1 - v) * 0.12
                x, y = (
                    (FRONT_X + 0.012, long)
                    if facing == "E"
                    else (long, FRONT_X + 0.012)
                )
            elif plane == "back":
                long = -0.5 + u
                z = TABLE_Z + (1 - v) * 0.285
                x, y = (
                    (BACK_X + 0.015, long) if facing == "E" else (long, BACK_X + 0.015)
                )
            elif plane == "speaker":
                long = -0.31 + u * 0.62
                z = 0.10 + (1 - v) * 0.56
                x, y = (0.305, long) if facing == "E" else (long, 0.305)
            elif plane == "equalizer":
                cross = -0.22 + u * 0.44
                z = 0.12 + (1 - v) * 0.54
                x, y = (cross, 0.435) if facing == "E" else (0.435, cross)
            elif plane == "control":
                long = -0.16 + u * 0.53
                z = 0.29 + (1 - v) * 0.33
                x, y = (0.31, long) if facing == "E" else (long, 0.31)
            elif plane == "drawer":
                long = -0.25 + u * 0.50
                z = 0.20 + (1 - v) * 0.49
                x, y = (0.297, long) if facing == "E" else (long, 0.297)
            else:
                raise ValueError(plane)
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - CAMERA_SLOPE * z
            r, g, b = sample_rgb(
                source,
                sx - values[4] - 0.5,
                sy - values[5] - 0.5,
                fallback,
                accept,
                gain,
            )
            image.putpixel((px, py), (r, g, b, 255))
    return image


def top_accept(pixel):
    r, g, b = pixel[:3]
    return r >= 150 and g >= 145 and b >= 130 and max(r, g, b) - min(r, g, b) <= 75


class Builder:
    def __init__(self, name, props, values, source, images):
        self.name = name
        self.facing = FACING[name]
        self.role = ROLE[name]
        gx, gy = GRID[name]
        self.index = gy if self.facing == "E" else gx
        self.has_minus = self.index > 0
        self.has_plus = self.index < 2
        self.source = source
        self.values = values
        self.mesh = Mesh()
        self.images = images
        self.materials = {}
        self.owned_parts = 0
        self.shared_parts = 0
        pixels = [pixel for pixel in source.getdata() if pixel[3] >= 128]

        def median(select, fallback):
            samples = [pixel[:3] for pixel in pixels if select(pixel)]
            if not samples:
                return fallback
            return tuple(
                sorted(channel)[len(samples) // 2] for channel in zip(*samples)
            )

        dark = median(lambda p: max(p[:3]) < 75, (31, 31, 32))
        teal = median(
            lambda p: p[1] > p[0] * 1.25 and p[2] > p[0] * 1.20 and 25 < p[0] < 110,
            (34, 145, 140),
        )
        magenta = median(
            lambda p: p[0] > p[1] * 1.45 and p[2] > p[1] * 1.35 and p[0] > 90,
            (177, 28, 130),
        )
        cream = median(
            lambda p: (
                p[0] > 130
                and p[1] > 120
                and p[2] > 105
                and max(p[:3]) - min(p[:3]) < 65
            ),
            (188, 180, 164),
        )
        palette = {
            "top": (203, 198, 185),
            "back": (188, 180, 164),
            "cap": (92, 83, 75),
            "cream": cream,
            "rib": tuple(min(255, channel + 4) for channel in cream),
            "rib_shadow": tuple(max(0, channel - 6) for channel in cream),
            "black": dark,
            "case": tuple(min(255, channel + 6) for channel in dark),
            "front": tuple(min(255, channel + 10) for channel in dark),
            "drawer": tuple(min(255, channel + 24) for channel in dark),
            "teal": teal,
            "teal_dark": tuple(max(0, channel - 25) for channel in teal),
            "magenta": (
                magenta
                if self.role != "speaker"
                else median(
                    lambda p: p[0] > p[1] * 1.45 and p[2] > 100 and p[0] > 90, magenta
                )
            ),
            "speaker_trim": tuple(round(channel * 0.76) for channel in cream),
            "metal": (148, 148, 145),
            "speaker": dark,
            "cone": tuple(min(255, channel + 12) for channel in dark),
            "button": teal,
            "shadow": tuple(max(0, channel - 10) for channel in dark),
        }
        self.colors = palette
        for label, rgb in palette.items():
            self.mat(label, Image.new("RGBA", (16, 16), rgb + (255,)), shared=True)
        self.mat(
            "topart",
            projected_field(
                source,
                values,
                self.facing,
                "top",
                (128, 128),
                palette["top"],
                top_accept,
                1.04,
            ),
        )
        self.mat(
            "backart",
            projected_field(
                source,
                values,
                self.facing,
                "back",
                (128, 64),
                palette["back"],
                lambda p: top_accept(p),
                1.02,
            ),
        )
        self.mat(
            "fasciaart",
            projected_field(
                source,
                values,
                self.facing,
                "fascia",
                (128, 48),
                palette["black"],
                None,
                1.0,
            ),
        )
        if self.role == "drawers":
            gray_finish = lambda pixel: (
                max(pixel[:3]) - min(pixel[:3]) < 9 and 30 <= pixel[0] <= 95
            )
            self.mat(
                "drawerart",
                projected_field(
                    source,
                    values,
                    self.facing,
                    "drawer",
                    (64, 64),
                    palette["drawer"],
                    gray_finish,
                    1.05,
                ),
            )

    def mat(self, label, image, shared=False):
        key = PREFIX + ("shared_" if shared else self.name + "_") + label
        self.materials[label] = key
        self.images.setdefault(key, image)

    @staticmethod
    def uv_for_face(index):
        return {
            0: ((0, 0), (0, 1), (1, 1), (1, 0)),
            1: ((0, 1), (0, 0), (1, 0), (1, 1)),
            2: ((0, 1), (1, 1), (1, 0), (0, 0)),
            3: ((0, 1), (0, 0), (1, 0), (1, 1)),
            4: ((0, 1), (0, 0), (1, 0), (1, 1)),
            5: ((0, 1), (1, 1), (1, 0), (0, 0)),
        }[index]

    def add(self, part, shared=False):
        signed = volume(part)
        if abs(signed) < 1e-10:
            raise ValueError("degenerate object part")
        if not shared and edge_errors(part):
            raise ValueError("open or inconsistently wound object part")
        if signed < 0:
            part.faces = [
                (list(reversed(points)), material, list(reversed(uv)))
                for points, material, uv in part.faces
            ]
        self.mesh.add(part)
        self.shared_parts += int(shared)
        self.owned_parts += int(not shared)

    def box(
        self,
        bounds,
        material,
        face_materials=None,
        shared_long=False,
        omit_minus=False,
        omit_plus=False,
    ):
        x0, x1, y0, y1, z0, z1 = bounds
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        faces = [
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        ]
        part = Mesh()
        face_materials = face_materials or {}
        for i, points in enumerate(faces):
            if shared_long and ((i == 2 and omit_minus) or (i == 3 and omit_plus)):
                continue
            uv = self.uv_for_face(i)
            world_points = [
                (p[1], p[0], p[2]) if self.facing == "S" else p for p in points
            ]
            if self.facing == "S":
                world_points.reverse()
                uv = tuple(reversed(uv))
            part.face(world_points, self.materials[face_materials.get(i, material)], uv)
        self.add(part, shared_long)

    def cylinder_x(self, x0, x1, y, z, radius, material, sides=16):
        ring0 = [
            (
                x0,
                y + radius * math.cos(i * TAU / sides),
                z + radius * math.sin(i * TAU / sides),
            )
            for i in range(sides)
        ]
        ring1 = [(x1, p[1], p[2]) for p in ring0]
        part = Mesh()
        cap0, cap1 = list(reversed(ring0)), ring1
        for ring in (cap0, cap1):
            points = [(p[1], p[0], p[2]) if self.facing == "S" else p for p in ring]
            if self.facing == "S":
                points.reverse()
            part.face(points, self.materials[material], [(0.5, 0.5)] * len(points))
        for i in range(sides):
            j = (i + 1) % sides
            points = [ring0[i], ring0[j], ring1[j], ring1[i]]
            if self.facing == "S":
                points = [(p[1], p[0], p[2]) for p in reversed(points)]
            part.face(
                points, self.materials[material], ((0, 0), (1, 0), (1, 1), (0, 1))
            )
        self.add(part)

    def cable(self, points, radius=0.006):
        part = Mesh()
        tube(part, points, radius, self.materials["black"], n=6)
        if self.facing == "S":
            part.faces = [
                (
                    [(p[1], p[0], p[2]) for p in reversed(ps)],
                    material,
                    list(reversed(uv)),
                )
                for ps, material, uv in part.faces
            ]
        self.add(part)


def add_long_surfaces(b):
    # These cell segments share seam planes only with their adjacent source
    # cell. Omitting internal end caps keeps the assembled desk manifold.
    common = dict(shared_long=True, omit_minus=b.has_minus, omit_plus=b.has_plus)
    b.box(
        (-0.34, 0.34, -0.5, 0.5, TABLE_BOTTOM, TABLE_Z), "top", {1: "topart"}, **common
    )
    b.box(
        (BACK_X - 0.025, BACK_X + 0.015, -0.5, 0.5, TABLE_Z - 0.002, TABLE_Z + 0.285),
        "back",
        {5: "backart"},
        **common,
    )
    for index in range(12):
        center = -0.5 + (index + 0.5) / 12
        b.box(
            (
                BACK_X + 0.014,
                BACK_X + 0.024,
                center - 0.004,
                center + 0.004,
                TABLE_Z + 0.008,
                TABLE_Z + 0.275,
            ),
            "rib_shadow",
            {5: "rib"},
        )
    b.box(
        (BACK_X - 0.025, BACK_X + 0.018, -0.5, 0.5, TABLE_Z + 0.282, TABLE_Z + 0.293),
        "cap",
        **common,
    )
    b.box(
        (FRONT_X - 0.040, FRONT_X + 0.012, -0.5, 0.5, 0.690, TABLE_BOTTOM + 0.002),
        "black",
        {5: "fasciaart"},
        **common,
    )


def add_top_pad(b, center_x, center_y, width, length, buttons, cable=False):
    z = TABLE_Z - 0.002
    x0, x1 = center_x - width / 2, center_x + width / 2
    y0, y1 = center_y - length / 2, center_y + length / 2
    b.box((x0, x1, y0, y1, z, z + 0.022), "black")
    cols, rows = buttons
    bx = width * 0.66 / cols
    by = length * 0.68 / rows
    for row in range(rows):
        for col in range(cols):
            material = "magenta" if (row + 2 * col) % 5 == 0 else "button"
            cx = x0 + width * 0.17 + (col + 0.5) * width * 0.66 / cols
            cy = y0 + length * 0.16 + (row + 0.5) * length * 0.68 / rows
            b.box(
                (
                    cx - bx * 0.32,
                    cx + bx * 0.32,
                    cy - by * 0.32,
                    cy + by * 0.32,
                    z + 0.021,
                    z + 0.030,
                ),
                material,
            )
    if cable:
        b.cable(
            [
                (center_x + width * 0.48, center_y - length * 0.25, z + 0.003),
                (center_x + width * 0.58, center_y - length * 0.07, z + 0.003),
                (center_x + width * 0.48, center_y + length * 0.12, z + 0.003),
                (center_x + width * 0.30, center_y + length * 0.19, z + 0.003),
            ],
            0.006,
        )


def add_speaker(b):
    # Floor-standing speaker enclosure is the desk's grounded end support.
    b.box((-0.25, 0.31, -0.43, 0.43, 0.0, TABLE_BOTTOM + 0.008), "case")
    b.box((0.307, 0.316, -0.31, 0.31, 0.10, 0.66), "speaker")
    # Magenta four-sided trim is a real frame around the circular speaker.
    x = 0.306
    y0, y1 = -0.255, 0.255
    z0, z1 = 0.105, 0.645
    t = 0.025
    b.box((x, x + 0.012, y0, y0 + t, z0, z1), "magenta")
    b.box((x, x + 0.012, y1 - t, y1, z0, z1), "magenta")
    b.box((x, x + 0.012, y0 + t - 0.004, y1 - t + 0.004, z0 + 0.001, z0 + t), "magenta")
    b.box((x, x + 0.012, y0 + t - 0.004, y1 - t + 0.004, z1 - t, z1 - 0.001), "magenta")
    cream_x0, cream_x1 = x + 0.008, x + 0.024
    b.box(
        (cream_x0, cream_x1, y0 + 0.040, y0 + 0.056, z0 + 0.040, z1 - 0.040),
        "speaker_trim",
    )
    b.box(
        (cream_x0, cream_x1, y1 - 0.056, y1 - 0.040, z0 + 0.040, z1 - 0.040),
        "speaker_trim",
    )
    b.box(
        (cream_x0, cream_x1, y0 + 0.054, y1 - 0.054, z0 + 0.041, z0 + 0.056),
        "speaker_trim",
    )
    b.box(
        (cream_x0, cream_x1, y0 + 0.054, y1 - 0.054, z1 - 0.056, z1 - 0.041),
        "speaker_trim",
    )
    # Two concentric finite drums and a shallow cone/dust-cap read as a real
    # rounded woofer from front, rear and side rather than a flat painted disc.
    b.cylinder_x(x + 0.008, x + 0.034, 0, 0.375, 0.177, "speaker", 20)
    b.cylinder_x(x + 0.027, x + 0.048, 0, 0.375, 0.148, "cone", 20)
    b.cylinder_x(x + 0.045, x + 0.061, 0, 0.375, 0.047, "shadow", 16)
    # Small source-seen equalizer bars sit on the cabinet's real side face.
    columns = (-0.15, -0.05, 0.05, 0.15)
    heights = (3, 5, 6, 3)
    for col, (center, rows) in enumerate(zip(columns, heights)):
        for row in range(rows):
            z = 0.18 + row * 0.052
            material = "magenta" if col in (0, 3) and row in (0, rows - 1) else "teal"
            b.box(
                (center - 0.027, center + 0.027, 0.427, 0.445, z, z + 0.028), material
            )
    # The original source has a small labeled upper fascia and a corded pad.
    add_top_pad(b, 0.055, 0.315, 0.22, 0.15, (3, 2), cable=True)
    b.box((-0.258, -0.249, -0.24, 0.24, 0.26, 0.58), "front")
    for index in range(8):
        y = -0.175 + 0.05 * index
        b.box((-0.261, -0.256, y, y + 0.017, 0.38, 0.54), "shadow")


def add_drawers(b):
    # Compact two-drawer pedestal with four legs reaching the floor.
    b.box((-0.08, 0.28, -0.33, 0.33, 0.14, TABLE_BOTTOM + 0.004), "case")
    for x in (-0.045, 0.245):
        for y in (-0.275, 0.275):
            b.box((x - 0.030, x + 0.030, y - 0.030, y + 0.030, 0, 0.16), "black")
    for z0, z1 in ((0.20, 0.43), (0.46, 0.69)):
        b.box((0.277, 0.297, -0.28, 0.28, z0, z1), "drawer", {5: "drawerart"})
        b.box((0.296, 0.307, -0.14, 0.14, z1 - 0.054, z1 - 0.03), "shadow")


def add_console(b):
    # The under-desk console joins the tabletop and carries a bounded control panel.
    b.box((-0.10, 0.31, -0.18, 0.36, 0.14, TABLE_BOTTOM + 0.006), "case")
    b.box((0.307, 0.316, -0.16, 0.37, 0.29, 0.62), "black")
    x = 0.314
    y0, y1 = -0.16, 0.37
    z0, z1 = 0.29, 0.62
    t = 0.015
    for y in (y0, y1 - t):
        b.box((x, x + 0.012, y, y + t, z0, z1), "teal")
    for z in (z0, z1 - t):
        b.box((x - 0.001, x + 0.011, y0 + t - 0.003, y1 - t + 0.003, z, z + t), "teal")
    # Two raised gauge windows and the actual three-column bank of magenta switches.
    for center_y in (0.08, 0.16):
        b.box(
            (x - 0.001, x + 0.018, center_y - 0.031, center_y + 0.031, 0.405, 0.535),
            "metal",
        )
        b.box(
            (x + 0.016, x + 0.025, center_y - 0.021, center_y + 0.021, 0.416, 0.524),
            "black",
        )
        b.box(
            (x + 0.023, x + 0.028, center_y - 0.013, center_y - 0.009, 0.445, 0.495),
            "metal",
        )
    heights = (
        (0.025, 0.040, 0.030, 0.050),
        (0.035, 0.025, 0.048, 0.032),
        (0.045, 0.030, 0.055, 0.035),
    )
    for column, center_y in enumerate((-0.075, -0.015, 0.045)):
        for row, height in enumerate(heights[column]):
            z = 0.34 + row * 0.047
            b.box(
                (
                    x + 0.001,
                    x + 0.020,
                    center_y - 0.010,
                    center_y + 0.010,
                    z,
                    z + height,
                ),
                "magenta",
            )
    for center_y, center_z in ((0.30, 0.53), (0.30, 0.40), (0.22, 0.57)):
        b.box(
            (
                x + 0.001,
                x + 0.018,
                center_y - 0.009,
                center_y + 0.009,
                center_z - 0.009,
                center_z + 0.009,
            ),
            "cream",
        )
    for center_y in (0.06, 0.16, 0.26):
        b.box(
            (0.306, 0.351, center_y - 0.012, center_y + 0.012, 0.71, 0.755), "magenta"
        )
    # Physical upper pad with the source's cyan/magenta controls.
    add_top_pad(b, -0.19, -0.27, 0.17, 0.18, (4, 3), cable=False)
    b.box((-0.105, -0.099, -0.055, 0.25, 0.44, 0.65), "front")
    for index in range(5):
        z = 0.48 + 0.03 * index
        b.box((-0.109, -0.104, -0.015, 0.21, z, z + 0.012), "shadow")


def build(name, props, values, image, images):
    b = Builder(name, props, values, image, images)
    add_long_surfaces(b)
    if b.role == "speaker":
        add_speaker(b)
    elif b.role == "drawers":
        add_drawers(b)
    elif b.role == "console":
        add_console(b)
    if b.mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {name} / {b.mesh.triangles()}")
    return b


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("SpriteGridPos") is None or props.get("Facing") != FACING[name]:
        raise ValueError("source grid/facing metadata changed for " + name)
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all six M3-T2 source sprites are required")
    builder = build(name, props, values, image, images)
    description = {
        "speaker": "Floor-supported end speaker enclosure with round woofer, side equalizer, source-textured desk surface and physical top pad/cable.",
        "drawers": "Central floor-supported two-drawer pedestal with feet, continuous tabletop and backed ribbed rear partition.",
        "console": "End control enclosure joined to the tabletop, with framed physical controls and source-positioned top pad.",
    }[builder.role]
    return builder.mesh, description
