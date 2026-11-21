"""Source-projected finite recycling bin with an open cavity and steel frame."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_furniture03_12_"
NAMES = {
    "robin_furniture03_12": "N",
    "robin_furniture03_13": "W",
    "robin_furniture03_14": "S",
    "robin_furniture03_15": "E",
}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
IMAGE_ALIGNMENT = {"N": (-2, 0), "W": (0, 1), "S": (0, 0), "E": (-1, 0)}
SOURCE_HASHES = {
    "robin_furniture03_12": "239836bdbb8a7d5f8692aebd0790ad4ef73ba7ee5de94e0872a0ecc86830edf2",
    "robin_furniture03_13": "38fcc4079ad9691b1423b6f9914bab2003a8b2e7302ef8545f1806b99d2aa9e1",
    "robin_furniture03_14": "ae303f65d7a3626c5e1833a1b7402a565efe407f82e4cdb14d21a80b9f762b97",
    "robin_furniture03_15": "780507e527780ae25b1d434f321e537b77c6bce975bd5c21953f4366dd4b4735",
}
CAMERA_SLOPE = 78.383666
HALF = 0.25
LIGHTING_COMPENSATION = 1.35


def _volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def _topology(mesh):
    edges = {}
    key = lambda point: tuple(round(value, 7) for value in point)
    for points, _, _ in mesh.faces:
        for index, point in enumerate(points):
            a, b = key(point), key(points[(index + 1) % len(points)])
            edges[a, b] = edges.get((a, b), 0) + 1
    return sum(count != edges.get((b, a), 0) for (a, b), count in edges.items())


def _canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _median(source, predicate, fallback):
    colors = [
        pixel[:3]
        for pixel in source.getdata()
        if pixel[3] >= 128 and predicate(pixel[:3])
    ]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


class Builder:
    def __init__(self, name, values, image, images):
        self.name = name
        self.facing = NAMES[name]
        self.source = _canvas(values, image)
        self.colors = {
            "metal": _median(
                self.source,
                lambda color: max(color) - min(color) < 24 and 58 <= color[0] <= 150,
                (107, 108, 105),
            ),
            "lip": _median(
                self.source,
                lambda color: max(color) - min(color) < 28 and color[0] >= 160,
                (193, 192, 185),
            ),
            "outside": _median(
                self.source,
                lambda c: (
                    100 < c[1] < 174 and c[1] > c[0] * 1.18 and c[2] > c[0] * 1.14
                ),
                (58, 127, 124),
            ),
            "inside": _median(
                self.source,
                lambda color: (
                    color[1] > color[0] * 1.18
                    and color[2] > color[0] * 1.14
                    and color[1] < 112
                ),
                (30, 82, 78),
            ),
        }
        self.colors = {
            key: tuple(
                min(255, round(channel * LIGHTING_COMPENSATION)) for channel in color
            )
            for key, color in self.colors.items()
        }
        self.keys = {}
        for key, color in self.colors.items():
            self._image(images, key, Image.new("RGBA", (16, 16), color + (255,)))
        plastic = Image.new("RGBA", self.source.size)
        fallback = self.colors["inside"]
        plastic.putdata(
            [
                tuple(
                    min(255, round(channel * LIGHTING_COMPENSATION))
                    for channel in pixel[:3]
                )
                + (255,)
                if pixel[3] >= 128
                else fallback + (255,)
                for pixel in self.source.getdata()
            ]
        )
        self._image(images, "plastic", plastic)
        self.mesh = Mesh()
        self.rotation = ROTATION[self.facing]

    def _image(self, images, key, image):
        name = PREFIX + self.name + "_" + key
        images.setdefault(name, image)
        self.keys[key] = name

    def world(self, point):
        x, y, z = point
        x += 0.14
        y -= 0.14
        angle = math.radians(self.rotation)
        x, y = (
            x * math.cos(angle) - y * math.sin(angle),
            x * math.sin(angle) + y * math.cos(angle),
        )
        dx, dy = self.alignment_world()
        return x + dx, y + dy, z

    def alignment_world(self):
        screen_x, screen_y = IMAGE_ALIGNMENT[self.facing]
        dx = (screen_x / 64 + screen_y / 32) / 2
        dy = (screen_y / 32 - screen_x / 64) / 2
        return dx, dy

    def source_uv(self, point):
        x, y, z = self.world(point)
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - CAMERA_SLOPE * z
        if not (-0.01 <= sx <= 128.01 and -0.01 <= sy <= 256.01):
            raise ValueError(
                f"projected UV out of source bounds: {self.name} {sx:.3f} {sy:.3f}"
            )
        return ((sx - 0.5) / 127, (sy - 0.5) / 255)

    def face(self, points, material, projected=False):
        world_points = [self.world(point) for point in points]
        uv = [self.source_uv(point) for point in points] if projected else None
        self.mesh.face(world_points, self.keys[material], uv)

    def box(self, bounds, material):
        x0, x1, y0, y1, z0, z1 = bounds
        local = Mesh()
        local.box(x0, x1, y0, y1, z0, z1, self.keys[material])
        dx, dy = self.alignment_world()
        transformed = (
            local.transformed(dx=0.14, dy=-0.14)
            .transformed(self.rotation)
            .transformed(dx=dx, dy=dy)
        )
        if _volume(transformed) <= 1e-10 or _topology(transformed):
            raise ValueError(f"invalid closed {material} support member")
        self.mesh.add(transformed)

    def ring(self, outer, inner, z0, z1, material):
        overlap = 0.004
        for y0, y1 in ((-outer, -inner), (inner, outer)):
            self.box((-outer, outer, y0, y1, z0, z1), material)
        for x0, x1 in ((-outer, -inner), (inner, outer)):
            self.box((x0, x1, -inner - overlap, inner + overlap, z0, z1), material)

    def shell(self):
        profiles = [
            (0.19, 0.205, 0.205, 0.005),
            (0.26, 0.202, 0.202, 0.018),
            (0.48, 0.218, 0.218, 0.030),
            (0.68, 0.211, 0.211, 0.018),
            (0.75, 0.200, 0.200, 0.006),
        ]
        inner_wall = 0.018

        def loop(half_x, half_y, bulge, z):
            points = []
            sides = (
                ((-half_x, -half_y), (half_x, -half_y), (0, -1)),
                ((half_x, -half_y), (half_x, half_y), (1, 0)),
                ((half_x, half_y), (-half_x, half_y), (0, 1)),
                ((-half_x, half_y), (-half_x, -half_y), (-1, 0)),
            )
            for start, end, normal in sides:
                for index in range(8):
                    t = index / 8
                    x = (
                        start[0]
                        + (end[0] - start[0]) * t
                        + normal[0] * bulge * math.sin(math.pi * t)
                    )
                    y = (
                        start[1]
                        + (end[1] - start[1]) * t
                        + normal[1] * bulge * math.sin(math.pi * t)
                    )
                    points.append((x, y, z))
            return points

        outer = [loop(hx, hy, bulge, z) for z, hx, hy, bulge in profiles]
        inner = [
            loop(
                max(0.01, hx - inner_wall),
                max(0.01, hy - inner_wall),
                max(0, bulge - 0.012),
                z + (0.025 if i == 0 else 0),
            )
            for i, (z, hx, hy, bulge) in enumerate(profiles)
        ]
        part = Mesh()
        for low, high in zip(outer, outer[1:]):
            for index in range(len(low)):
                nxt = (index + 1) % len(low)
                points = (low[index], low[nxt], high[nxt], high[index])
                world = [self.world(point) for point in points]
                a, b, c = world[:3]
                nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
                ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
                if nx + ny > 0:
                    part.face(
                        world, self.keys["plastic"], [self.source_uv(p) for p in points]
                    )
                else:
                    part.face(world, self.keys["outside"])
        for low, high in zip(inner, inner[1:]):
            for index in range(len(low)):
                nxt = (index + 1) % len(low)
                points = (low[nxt], low[index], high[index], high[nxt])
                part.face([self.world(point) for point in points], self.keys["inside"])
        for index in range(len(outer[-1])):
            nxt = (index + 1) % len(outer[-1])
            top = (outer[-1][index], outer[-1][nxt], inner[-1][nxt], inner[-1][index])
            part.face(
                [self.world(point) for point in top],
                self.keys["plastic"],
                [self.source_uv(point) for point in top],
            )
        outer_center = (0, 0, profiles[0][0])
        inner_center = (0, 0, inner[0][0][2])
        for index in range(len(outer[0])):
            nxt = (index + 1) % len(outer[0])
            part.face(
                [
                    self.world(outer_center),
                    self.world(outer[0][nxt]),
                    self.world(outer[0][index]),
                ],
                self.keys["inside"],
            )
            part.face(
                [
                    self.world(inner_center),
                    self.world(inner[0][index]),
                    self.world(inner[0][nxt]),
                ],
                self.keys["inside"],
            )
        if _volume(part) <= 1e-10 or _topology(part):
            raise ValueError(
                f"invalid open-top container shell: volume={_volume(part)} edges={_topology(part)}"
            )
        part.smooth((self.keys["plastic"],))
        self.mesh.add(part)

    def build(self):
        self.shell()
        self.ring(0.25, 0.20, 0.17, 0.21, "metal")
        self.ring(0.247, 0.222, 0.081, 0.112, "metal")
        self.ring(0.25, 0.19, 0.74, 0.82, "metal")
        self.ring(0.205, 0.168, 0.775, 0.80, "lip")
        post = 0.012
        for x in (-0.235, 0.235):
            for y in (-0.235, 0.235):
                self.box((x - post, x + post, y - post, y + post, 0, 0.84), "metal")
        if self.mesh.triangles() > 5000:
            raise ValueError("triangle budget exceeded")
        return self.mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("Facing") != NAMES[name]
        or props.get("CustomName") != "Bin"
        or props.get("GroupName") != "Ro-Miku MGB"
    ):
        raise ValueError("source bin metadata changed: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas scale")
    if source_art is None or not NAMES.keys() <= source_art.keys():
        raise ValueError("all four original bin facings are required")
    canvas = _canvas(values, image)
    if hashlib.sha256(canvas.tobytes()).hexdigest() != SOURCE_HASHES[name]:
        raise ValueError("source image changed: " + name)
    builder = Builder(name, values, image, images)
    mesh = builder.build()
    return (
        mesh,
        "Open-top aqua recycling bin with source-projected finite plastic walls, four steel corner posts, upper rim, inner lip and supported lower frame",
    )
