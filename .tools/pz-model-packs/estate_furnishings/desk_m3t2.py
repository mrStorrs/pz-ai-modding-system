"""Sectioned source-faithful Ro-Miku M3-T2 electronics desk."""

import itertools
import math
from collections import Counter

from model_geometry import Mesh
from PIL import Image
from raccoon_reception_room_sundries import tube

OWNER = "Estate 39"
PREFIX = "estate_desk_m3t2_"
NAMES = {f"robin_furniture02_{i}" for i in range(16, 22)}
ROLE = {
    "robin_furniture02_16": "speaker",
    "robin_furniture02_17": "bench",
    "robin_furniture02_18": "console",
    "robin_furniture02_19": "console",
    "robin_furniture02_20": "bench",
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
    ix, iy = math.floor(x), math.floor(y)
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
        self.support = False
        self.source = source
        self.values = values
        self.mesh = Mesh()
        self.images = images
        self.materials = {}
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
        if self.role == "speaker":
            # The two source labels have opposite isometric slopes.
            label = Image.new("RGBA", (36, 12))
            for y in range(label.height):
                for x in range(label.width):
                    column = 82 - x if self.facing == "E" else 21 + x
                    top = 96 - column / 2 if self.facing == "E" else 43 + column / 2
                    label.putpixel(
                        (x, y), source.getpixel((column, round(top + y - 2)))
                    )
            self.mat("model_label", label)
        if self.role == "bench":
            for label, start, end in (
                ("benchtop", 63.5, 70.5),
                ("benchside", 73.5, 84.5),
            ):
                field = Image.new("RGBA", (32, 16))
                for row in range(16):
                    for col in range(32):
                        x = 10 + round(col * 23 / 31)
                        y = round(x * 0.5 + start + (end - start) * row / 15)
                        source_x = source.width - 1 - x if self.facing == "E" else x
                        field.putpixel((col, row), source.getpixel((source_x, y)))
                self.mat(label, field)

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

    def add(self, part):
        below = (
            max(z for points, _, _ in part.faces for _, _, z in points)
            <= TABLE_BOTTOM + 0.009
        )
        supported = self.support and below
        label = any(
            mat == self.materials.get("model_label") for _, mat, _ in part.faces
        )
        for i, (points, material, uv) in enumerate(part.faces):
            fitted = []
            for x, y, z in points:
                long, depth = (y, x) if self.facing == "E" else (x, y)
                if supported and self.role == "speaker" and not label:
                    long = 0.46 + (long - 0.46) * 0.65
                elif supported and self.role == "bench":
                    depth += 0.035
                    z *= 1.10
                long = (long + self.index - 1) * 0.98 + 1.13 - self.index
                depth *= 0.85
                fitted.append(
                    (depth, long, z) if self.facing == "E" else (long, depth, z)
                )
            part.faces[i] = (fitted, material, uv)
        signed = volume(part)
        if abs(signed) < 1e-10:
            raise ValueError("degenerate object part")
        if edge_errors(part):
            raise ValueError("open or inconsistently wound object part")
        if signed < 0:
            part.faces = [
                (list(reversed(points)), material, list(reversed(uv)))
                for points, material, uv in part.faces
            ]
        self.mesh.add(part)

    def box(
        self,
        bounds,
        material,
        face_materials=None,
        shared_long=False,
    ):
        x0, x1, y0, y1, z0, z1 = bounds
        if shared_long:
            y0 += 0.0001 * self.has_minus
            y1 -= 0.0001 * self.has_plus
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
            uv = self.uv_for_face(i)
            world_points = [
                (p[1], p[0], p[2]) if self.facing == "S" else p for p in points
            ]
            if self.facing == "S":
                world_points.reverse()
                uv = tuple(reversed(uv))
            part.face(world_points, self.materials[face_materials.get(i, material)], uv)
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
    # Independently movable sections need solid cut ends and clearance at the join.
    b.box(
        (-0.34, 0.34, -0.5, 0.5, TABLE_BOTTOM, TABLE_Z),
        "top",
        {1: "topart"},
        shared_long=True,
    )
    b.box(
        (BACK_X - 0.025, BACK_X + 0.015, -0.5, 0.5, TABLE_Z - 0.002, TABLE_Z + 0.285),
        "back",
        {5: "backart"},
        shared_long=True,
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
        shared_long=True,
    )
    b.box(
        (FRONT_X - 0.040, FRONT_X + 0.012, -0.5, 0.5, 0.690, TABLE_BOTTOM + 0.002),
        "black",
        {5: "fasciaart"},
        shared_long=True,
    )
    b.box((0.325, 0.338, -0.5, 0.5, 0.675, 0.700), "teal_dark", shared_long=True)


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
                (center_x + width * 0.48, center_y - length * 0.25, z + 0.015),
                (center_x + width * 0.72, center_y - length * 0.70, z + 0.015),
                (center_x + width * 0.42, center_y - length * 1.35, z + 0.015),
                (center_x + width * 0.68, center_y - length * 1.85, z + 0.015),
            ],
            0.012,
        )


def add_speaker(b):
    # Floor-standing speaker enclosure is the desk's grounded end support.
    b.box((-0.32, 0.31, -0.46, 0.46, 0.0, TABLE_BOTTOM + 0.008), "case")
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
    woofer = Mesh()
    profile = [
        (0.313, 0.198),
        (0.329, 0.198),
        (0.345, 0.18),
        (0.331, 0.164),
        (0.319, 0.142),
        (0.318, 0.063),
        (0.337, 0.045),
        (0.342, 0.012),
    ]
    rings = []
    for depth, radius in profile:
        pts = [
            (
                depth,
                radius * math.cos(i * TAU / 24),
                0.375 + radius * math.sin(i * TAU / 24),
            )
            for i in range(24)
        ]
        rings.append([(y, x, z) if b.facing == "S" else (x, y, z) for x, y, z in pts])
    woofer.face(rings[0][::-1], b.materials["black"])
    for a, bb, mat in zip(
        rings,
        rings[1:],
        ("black", "front", "shadow", "cone", "speaker", "shadow", "cone"),
    ):
        for i in range(24):
            j = (i + 1) % 24
            woofer.face([a[i], a[j], bb[j], bb[i]], b.materials[mat])
    woofer.face(rings[-1], b.materials["cone"])
    b.add(woofer)
    b.box(
        (FRONT_X + 0.011, FRONT_X + 0.015, -0.075, 0.478, 0.687, TABLE_BOTTOM + 0.003),
        "black",
        {5: "model_label"},
    )
    # Small source-seen equalizer bars sit on the cabinet's real side face.
    columns = (-0.18, -0.05, 0.08, 0.21)
    heights = (3, 5, 6, 3)
    for col, (center, rows) in enumerate(zip(columns, heights)):
        for row in range(rows):
            z = 0.05 + row * 0.065
            material = "magenta" if col in (0, 3) and row in (0, rows - 1) else "teal"
            b.box(
                (center - 0.050, center + 0.050, 0.459, 0.470, z, z + 0.040), material
            )
    # The original source has a small labeled upper fascia and a corded pad.
    add_top_pad(b, 0.055, 0.315, 0.22, 0.15, (3, 2), cable=True)
    b.box((-0.258, -0.249, -0.24, 0.24, 0.26, 0.58), "front")
    for index in range(8):
        y = -0.175 + 0.05 * index
        b.box((-0.261, -0.256, y, y + 0.017, 0.38, 0.54), "shadow")


def add_bench(b):
    for x in (0.13, 0.49):
        for y in (-0.31, 0.31):
            b.box((x - 0.042, x + 0.042, y - 0.04, y + 0.04, 0, 0.19), "black")
    b.box((0.075, 0.545, -0.38, 0.38, 0.14, 0.32), "case", {5: "benchside"})
    cushion = Mesh()
    rings = []
    for z, inset in ((0.315, 0.014), (0.335, 0), (0.47, 0), (0.505, 0.029)):
        x0, x1 = 0.06 + inset, 0.56 - inset
        y0, y1 = -0.395 + inset, 0.395 - inset
        bevel = 0.045
        outline = [
            (x0 + bevel, y0),
            (x1 - bevel, y0),
            (x1, y0 + bevel),
            (x1, y1 - bevel),
            (x1 - bevel, y1),
            (x0 + bevel, y1),
            (x0, y1 - bevel),
            (x0, y0 + bevel),
        ]
        rings.append([(y, x, z) if b.facing == "S" else (x, y, z) for x, y in outline])

    def cap(points, key):
        uv = [
            (
                ((p[1] if b.facing == "S" else p[0]) - 0.06) / 0.5,
                ((p[0] if b.facing == "S" else p[1]) + 0.395) / 0.79,
            )
            for p in points
        ]
        cushion.face(points, b.materials[key], uv)

    cap(rings[0][::-1], "case")
    cap(rings[-1], "benchtop")
    for lower, upper in itertools.pairwise(rings):
        for i in range(8):
            j = (i + 1) % 8
            points = [lower[i], lower[j], upper[j], upper[i]]
            uv = [(u, (0.505 - pt[2]) / 0.19) for u, pt in zip((0, 1, 1, 0), points)]
            cushion.face(points, b.materials["benchside"], uv)
    b.add(cushion)


def add_console(b):
    # The controls face inward from the short end of the desk.
    b.box((-0.33, 0.33, -0.492, -0.41, 0, TABLE_BOTTOM + 0.004), "case")
    b.box((-0.32, 0.315, -0.409, -0.402, 0.055, 0.635), "black")
    for cross in (-0.32, 0.29):
        b.box((cross, cross + 0.023, -0.405, -0.389, 0.04, 0.66), "teal_dark")
    for z in (0.04, 0.638):
        b.box((-0.30, 0.30, -0.405, -0.389, z, z + 0.022), "teal_dark")
    for cross in (-0.20, -0.11):
        b.box((cross, cross + 0.062, -0.40, -0.38, 0.23, 0.33), "metal")
        b.box((cross + 0.014, cross + 0.05, -0.382, -0.372, 0.24, 0.315), "shadow")
    for col in range(3):
        for row in range(3):
            x = 0.055 + col * 0.060
            z = 0.14 + row * 0.065
            b.box((x, x + 0.023, -0.40, -0.378, z, z + 0.044), "magenta")
    # The front trim runs down the full end support and along the fascia.
    b.box((0.325, 0.338, -0.48, -0.451, 0.018, 0.706), "teal")
    for center_y in (0.06, 0.16, 0.26):
        b.box(
            (0.306, 0.351, center_y - 0.012, center_y + 0.012, 0.71, 0.755), "magenta"
        )
    # Physical upper pad with the source's cyan/magenta controls.
    add_top_pad(b, -0.19, -0.27, 0.17, 0.18, (4, 3), cable=False)


def build(name, props, values, image, images):
    b = Builder(name, props, values, image, images)
    add_long_surfaces(b)
    b.support = True
    if b.role == "speaker":
        add_speaker(b)
    elif b.role == "bench":
        add_bench(b)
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
        "bench": "Upholstered bench with a chamfered cushion and four feet beneath the desk, continuous tabletop and backed ribbed rear partition.",
        "console": "End control enclosure joined to the tabletop, with framed physical controls and source-positioned top pad.",
    }[builder.role]
    return builder.mesh, description
