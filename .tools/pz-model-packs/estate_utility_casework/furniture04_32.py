"""Source-fitted lab bench, steel frame and tabletop equipment."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_furniture04_32_"
FACING = {
    "robin_furniture04_32": "E",
    "robin_furniture04_33": "S",
    "robin_furniture04_34": "W",
    "robin_furniture04_35": "N",
}
ROTATION = {"S": 0, "E": 270, "W": 90, "N": 180}
SOURCE_HASHES = {
    "robin_furniture04_32": "11ecb6bdde29448ad85387a0e275ae463603c5529f976a973d63da4578cc53fb",
    "robin_furniture04_33": "3fd354ec5eef068ac6d0e2cd2546221ac0b5371c15dff82b2fde42dd9d03eeee",
    "robin_furniture04_34": "975c3fe938bd6f95da0b4b2f82f901c5e46e1cf947db4d621e6f2ce0555bbdd1",
    "robin_furniture04_35": "cae7e184147ff78b42831aecefbeea85ccc7dfab9b75a9b8fee8ec04a592758e",
}
SURFACE = 29 / 96 * 2.4494896
CENTER = (0.008, -0.117)
LENGTH = 0.94
WIDTH = 0.56


def _volume(mesh):
    result = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            result += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return result


def _edge_errors(mesh):
    edges = {}
    key = lambda p: tuple(round(v, 7) for v in p)
    for points, _, _ in mesh.faces:
        for i, point in enumerate(points):
            edge = key(point), key(points[(i + 1) % len(points)])
            edges[edge] = edges.get(edge, 0) + 1
    return sum(count != edges.get((b, a), 0) for (a, b), count in edges.items())


def _validate(mesh, label):
    volume = _volume(mesh)
    errors = _edge_errors(mesh)
    if volume <= 1e-10 or errors:
        raise ValueError(
            f"invalid {label}: volume={volume:.8f}, directed-edge-errors={errors}"
        )


def _median(image, predicate, fallback):
    colors = [
        pixel[:3]
        for pixel in image.getdata()
        if pixel[3] >= 128 and predicate(pixel[:3])
    ]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _circle_xy(x, y, z, radius, sides=10):
    return [
        (
            x + radius * math.cos(index * math.tau / sides),
            y + radius * math.sin(index * math.tau / sides),
            z,
        )
        for index in range(sides)
    ]


class Builder:
    def __init__(self, name, values, image, images):
        self.name = name
        self.facing = FACING[name]
        self.angle = ROTATION[self.facing]
        self.cos = math.cos(math.radians(self.angle))
        self.sin = math.sin(math.radians(self.angle))
        self.canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        self.canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        self.colors = {
            "steel": _median(
                self.canvas,
                lambda c: 135 <= c[0] <= 190 and max(c) - min(c) < 28,
                (157, 164, 168),
            ),
            "rim": _median(self.canvas, lambda c: min(c) > 210, (229, 237, 241)),
            "fascia": _median(
                self.canvas,
                lambda c: 70 <= c[0] <= 130 and max(c) - min(c) < 22,
                (101, 102, 101),
            ),
            "teal": _median(
                self.canvas,
                lambda c: c[1] > c[0] * 1.24 and c[2] > c[0] * 1.14 and c[1] > 95,
                (93, 145, 142),
            ),
            "teal_dark": _median(
                self.canvas,
                lambda c: c[1] > c[0] * 1.2 and c[2] > c[0] * 1.12 and 55 < c[1] <= 125,
                (78, 108, 109),
            ),
            "aqua": _median(
                self.canvas,
                lambda c: c[1] > c[0] * 1.5 and c[2] > c[1] * 1.02,
                (85, 155, 164),
            ),
            "white": _median(
                self.canvas,
                lambda c: min(c) > 185 and max(c) - min(c) < 65,
                (229, 233, 237),
            ),
            "amber": _median(
                self.canvas,
                lambda c: c[0] > c[1] * 1.45 and c[1] > c[2] * 1.25 and 55 < c[0] < 180,
                (115, 57, 36),
            ),
            "dark": _median(self.canvas, lambda c: max(c) < 70, (34, 36, 36)),
        }
        self.colors["aqua"] = tuple(
            min(255, round(channel * 1.22)) for channel in self.colors["aqua"]
        )
        self.colors["teal"] = (92, 161, 158)
        self.keys = {}
        for key, color in self.colors.items():
            mat = PREFIX + self.name + "_" + key
            images.setdefault(mat, Image.new("RGBA", (16, 16), color + (255,)))
            self.keys[key] = mat
        self.mesh = Mesh()

    def add_component(self, part, label):
        _validate(part, label)
        transformed = part.transformed(
            degrees=self.angle,
            dx=CENTER[0] * self.cos - CENTER[1] * self.sin,
            dy=CENTER[0] * self.sin + CENTER[1] * self.cos,
        )
        self.mesh.add(transformed)

    def item_xy(self, x, y):
        return (-x, -y) if self.facing in ("E", "N") else (x, y)

    def box(self, bounds, material):
        part = Mesh()
        x0, x1, y0, y1, z0, z1 = bounds
        part.box(x0, x1, y0, y1, z0, z1, self.keys[material])
        self.add_component(part, material + " box")

    def sweep(self, path, radius, material, sides=8):
        centers = [tuple(point) for point in path]
        x_values = [point[0] for point in centers]
        y_values = [point[1] for point in centers]
        if max(x_values) - min(x_values) < 1e-8:
            reference = (1, 0, 0)
        elif max(y_values) - min(y_values) < 1e-8:
            reference = (0, 1, 0)
        else:
            raise ValueError("swept tube path must stay in a vertical plane")
        rings = []
        for index, center in enumerate(centers):
            previous = centers[max(0, index - 1)]
            following = centers[min(len(centers) - 1, index + 1)]
            tangent = [following[axis] - previous[axis] for axis in range(3)]
            size = math.sqrt(sum(value * value for value in tangent))
            tangent = [value / size for value in tangent]
            dot = sum(reference[axis] * tangent[axis] for axis in range(3))
            first = [reference[axis] - dot * tangent[axis] for axis in range(3)]
            first_len = math.sqrt(sum(value * value for value in first))
            first = [value / first_len for value in first]
            second = [
                tangent[1] * first[2] - tangent[2] * first[1],
                tangent[2] * first[0] - tangent[0] * first[2],
                tangent[0] * first[1] - tangent[1] * first[0],
            ]
            rings.append(
                [
                    tuple(
                        center[axis]
                        + radius
                        * (first[axis] * math.cos(turn) + second[axis] * math.sin(turn))
                        for axis in range(3)
                    )
                    for turn in (i * math.tau / sides for i in range(sides))
                ]
            )
        part = Mesh()
        part.face(rings[0][::-1], self.keys[material])
        part.face(rings[-1], self.keys[material])
        for lower, upper in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                part.face((lower[i], lower[j], upper[j], upper[i]), self.keys[material])
        self.add_component(part, material + " swept tube")

    def cylinder(self, x, y, z0, z1, radius, material, sides=10):
        low, high = (
            _circle_xy(x, y, z0, radius, sides),
            _circle_xy(x, y, z1, radius, sides),
        )
        part = Mesh()
        part.face(low[::-1], self.keys[material])
        part.face(high, self.keys[material])
        for i in range(sides):
            j = (i + 1) % sides
            part.face((low[i], low[j], high[j], high[i]), self.keys[material])
        self.add_component(part, material + " cylinder")

    def wheel(self, x, y, center_z, radius=0.022, half_width=0.009, sides=8):
        rings = []
        for y_at in (y - half_width, y + half_width):
            rings.append(
                [
                    (
                        x + radius * math.cos(i * math.tau / sides),
                        y_at,
                        max(0.002, center_z - radius * math.sin(i * math.tau / sides)),
                    )
                    for i in range(sides)
                ]
            )
        part = Mesh()
        part.face(rings[0][::-1], self.keys["dark"])
        part.face(rings[1], self.keys["dark"])
        for i in range(sides):
            j = (i + 1) % sides
            part.face(
                (rings[0][i], rings[0][j], rings[1][j], rings[1][i]), self.keys["dark"]
            )
        self.add_component(part, "caster wheel")

    def bottle(self, x, y, base, material, scale=1.0):
        profile = [
            (0.0, 0.026),
            (0.006, 0.033),
            (0.048, 0.033),
            (0.058, 0.021),
            (0.074, 0.018),
            (0.08, 0.018),
        ]
        rings = [
            _circle_xy(x, y, base + z * scale, radius * scale, 10)
            for z, radius in profile
        ]
        part = Mesh()
        part.face(rings[0][::-1], self.keys[material])
        part.face(rings[-1], self.keys[material])
        for index, (low, high) in enumerate(zip(rings, rings[1:])):
            color = material if index < 3 else "white"
            for i in range(10):
                j = (i + 1) % 10
                part.face((low[i], low[j], high[j], high[i]), self.keys[color])
        self.add_component(part, material + " reagent bottle")

    def flask(self, x, y, base, material):
        self.cylinder(x,y,base,base+.048,.033,"white",12)
        self.cylinder(x,y,base+.048,base+.069,.029,material,12)
        self.cylinder(x,y,base+.069,base+.102,.024,"teal_dark",12)

    def test_tube(self, x, y, base):
        part=Mesh()
        sides=12
        rings=[_circle_xy(x,y,z,r,sides) for z,r in (
            (base,.024),(base+.121,.024),(base+.121,.018),(base+.012,.018))]
        part.face(rings[0][::-1],self.keys["white"])
        part.face(rings[-1],self.keys["fascia"])
        for lower,upper,role in zip(rings,rings[1:],("white","rim","steel")):
            for i in range(sides):
                j=(i+1)%sides
                part.face((lower[i],lower[j],upper[j],upper[i]),self.keys[role])
        self.add_component(part,"open specimen tube")

    def build(self):
        hx, hy = LENGTH / 2, WIDTH / 2
        top = SURFACE
        self.box((-hx, hx, -hy, hy, top - 0.065, top + 0.009), "glass")
        lip_width, lip_top = 0.034, top + 0.033
        self.box(
            (
                -hx + 0.002,
                hx - 0.002,
                -hy - 0.002,
                -hy + lip_width,
                top - 0.003,
                lip_top,
            ),
            "rim",
        )
        self.box(
            (-hx + 0.002, hx - 0.002, hy - lip_width, hy + 0.002, top - 0.003, lip_top),
            "rim",
        )
        self.box(
            (
                -hx,
                -hx + lip_width,
                -hy + lip_width - 0.003,
                hy - lip_width + 0.003,
                top - 0.005,
                lip_top - 0.002,
            ),
            "rim",
        )
        self.box(
            (
                hx - lip_width,
                hx,
                -hy + lip_width - 0.003,
                hy - lip_width + 0.003,
                top - 0.005,
                lip_top - 0.002,
            ),
            "rim",
        )

        apron_low, apron_high = 0.59, top - 0.045
        self.box(
            (-hx + 0.025, hx - 0.025, -hy + 0.015, -hy + 0.05, apron_low, apron_high),
            "fascia",
        )
        self.box(
            (-hx + 0.025, hx - 0.025, hy - 0.05, hy - 0.015, apron_low, apron_high),
            "fascia",
        )
        self.box(
            (-hx + 0.015, -hx + 0.05, -hy + 0.04, hy - 0.04, apron_low, apron_high),
            "fascia",
        )
        self.box(
            (hx - 0.05, hx - 0.015, -hy + 0.04, hy - 0.04, apron_low, apron_high),
            "fascia",
        )

        leg_x, leg_y = hx - 0.035, hy - 0.035
        leg_width = 0.026
        for x in (-leg_x, leg_x):
            for y in (-leg_y, leg_y):
                self.box(
                    (
                        x - leg_width / 2,
                        x + leg_width / 2,
                        y - leg_width / 2,
                        y + leg_width / 2,
                        0.045,
                        apron_low + 0.02,
                    ),
                    "leg",
                )
                self.box(
                    (x - 0.027, x + 0.027, y - 0.027, y + 0.027, 0.026, 0.05), "fascia"
                )
                self.box(
                    (x - 0.021, x + 0.021, y - 0.012, y + 0.012, 0.034, 0.052), "steel"
                )
                self.wheel(x, y, 0.021)
                self.box(
                    (x - 0.008, x + 0.008, y - 0.0085, y + 0.0085, 0, 0.004), "dark"
                )

        brace_mid = 0.153
        for x in (-leg_x, leg_x):
            short_brace = tuple(
                (
                    x,
                    leg_y - 2 * leg_y * step / 10,
                    0.055 + (brace_mid - 0.055) * math.sin(math.pi * step / 10),
                )
                for step in range(11)
            )
            self.sweep(short_brace, 0.019, "leg", sides=6)
        self.sweep(
            ((-leg_x, 0, brace_mid), (leg_x, 0, brace_mid)), 0.020, "leg", sides=6
        )

        base = top + 0.009
        self.box((-0.404, 0.404, -0.207, 0.207, base, base + 0.014), "teal_dark")
        base += 0.014
        self.box((-0.34, 0.34, -0.102, -0.09, base, base + 0.018), "steel")
        self.box((-0.34, 0.34, 0.09, 0.102, base, base + 0.018), "steel")
        for x in (-0.31, 0, 0.31):
            self.box((x - 0.008, x + 0.008, -0.101, 0.101, base, base + 0.019), "aqua")
        for y in (-0.063, 0.063):
            self.sweep(
                ((-0.27, y, base + 0.021), (0.267, y, base + 0.021)),
                0.013,
                "aqua",
                sides=8,
            )
            self.cylinder(0.27, y, base, base + 0.032, 0.012, "white", 8)
        for x in (-0.29, 0.29):
            self.box(
                (x - 0.012, x + 0.012, -0.08, 0.08, base + 0.006, base + 0.022), "steel"
            )

        for y in (-0.065, 0.065):
            x, y = self.item_xy(0.36, y)
            self.bottle(x, y, base, "amber", 0.9)
        for x, y in ((-0.25, 0.153), (-0.15, 0.161)):
            x, y = self.item_xy(x, y)
            self.flask(x, y, base, "aqua")
        for x in (-0.16, -0.076):
            x, y = self.item_xy(x, -.157)
            self.test_tube(x, y, base)

        x0, x1, y0, y1 = 0.06, 0.115, 0.13, 0.17
        if self.facing in ("E", "N"):
            x0, x1, y0, y1 = -x1, -x0, -y1, -y0
        self.box((x0, x1, y0, y1, base, base + 0.013), "rim")
        x0, x1, y0, y1 = 0.07, 0.105, 0.135, 0.165
        if self.facing in ("E", "N"):
            x0, x1, y0, y1 = -x1, -x0, -y1, -y0
        self.box((x0, x1, y0, y1, base + 0.010, base + 0.017), "amber")

        if self.mesh.triangles() > 5000:
            raise ValueError("bench exceeds the per-sprite triangle budget")
        return self.mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    if (
        props.get("GroupName") != "Ro-Miku Lab-MT"
        or props.get("Facing") != FACING[name]
    ):
        raise ValueError("source properties no longer match the assigned lab bench")
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    if hashlib.sha256(canvas.tobytes()).hexdigest() != SOURCE_HASHES[name]:
        raise ValueError(
            "source canvas hash differs from the inspected approved sprite"
        )
    builder = Builder(name, values, image, images)
    _, reference = source_art["robin_furniture04_35"]
    finishes = {
        "glass": ((53,16,59,21),(157,164,168),161),
        "leg": ((53,52,60,79),(80,76,69),255),
        "teal_dark": ((37,28,49,35),(51,126,123),255),
        "fascia": ((12,34,34,48),(79,108,109),255),
    }
    for role,(bounds,tone,alpha) in finishes.items():
        patch=reference.crop(bounds)
        colors=[]
        for color in patch.getdata():
            if color[3]>100 and max(abs(color[i]-tone[i]) for i in range(3))<26:
                colors.append((*color[:3],alpha))
            else:
                colors.append((*tone,alpha))
        patch.putdata(colors)
        key=PREFIX+name+"_"+role
        images[key]=patch
        builder.keys[role]=key
    mesh = builder.build()
    return (
        mesh,
        "Steel lab bench with teal raised-rim worktop, caster feet, curved lower braces, paired reagent bottles, flasks, test tubes and central rack",
    )
