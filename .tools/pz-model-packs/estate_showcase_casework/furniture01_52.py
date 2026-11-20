"""Finite corner shelving unit fitted to the Estate 39 source sprite."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_furniture01_52"
PREFIX = "estate_furniture01_52_"
CAMERA_SLOPE = 78.383666
PLAN_MIN = -0.41
PLAN_MAX = 0.51
ARM_WIDTH = 0.42
WORLD_SHIFT_X = 0.057
WORLD_SHIFT_Y = 0.073
SHELVES = (0.095, 0.715, 1.335)
TOP = 2.07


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


def _edge_errors(mesh):
    edges = {}
    key = lambda point: tuple(round(value, 7) for value in point)
    for points, _, _ in mesh.faces:
        for index, point in enumerate(points):
            a, b = key(point), key(points[(index + 1) % len(points)])
            edges[a, b] = edges.get((a, b), 0) + 1
    return sum(count != edges.get((b, a), 0) for (a, b), count in edges.items())


def _validate_component(mesh, label):
    volume = _volume(mesh)
    edges = _edge_errors(mesh)
    if volume <= 1e-10 or edges:
        raise ValueError(
            f"invalid closed {label}: volume={volume} directed-edge-errors={edges}"
        )


def _median(image, predicate, fallback):
    pixels = [
        pixel[:3]
        for pixel in image.getdata()
        if pixel[3] >= 128 and predicate(pixel[:3])
    ]
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


class Builder:
    def __init__(self, values, image, images):
        self.canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        self.canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        self.colors = {
            "wood": _median(
                self.canvas,
                lambda color: (
                    color[0] > color[1] * 1.28
                    and color[0] > color[2] * 1.35
                    and color[0] < 115
                ),
                (79, 40, 18),
            ),
            "panel": _median(
                self.canvas,
                lambda color: (
                    color[0] > 95
                    and color[0] > color[1] * 1.18
                    and color[1] > color[2] * 1.25
                ),
                (119, 82, 42),
            ),
            "shadow": _median(
                self.canvas,
                lambda color: (
                    color[0] < 70
                    and color[0] > color[1] * 1.1
                    and color[0] > color[2] * 1.2
                ),
                (50, 26, 11),
            ),
        }
        self.keys = {}
        for key, color in self.colors.items():
            self._image(images, key, Image.new("RGBA", (16, 16), color + (255,)))
        projected = Image.new("RGBA", self.canvas.size)
        fallback = self.colors["shadow"] + (255,)
        projected.putdata(
            [
                pixel[:3] + (255,) if pixel[3] >= 128 else fallback
                for pixel in self.canvas.getdata()
            ]
        )
        self._image(images, "projected", projected)
        self.mesh = Mesh()

    def _image(self, images, key, image):
        name = PREFIX + key
        images.setdefault(name, image)
        self.keys[key] = name

    def world(self, point):
        x, y, z = point
        return x + WORLD_SHIFT_X, y + WORLD_SHIFT_Y, z

    def source_uv(self, point):
        x, y, z = self.world(point)
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - CAMERA_SLOPE * z
        if not (-8 <= sx <= 136 and -8 <= sy <= 264):
            raise ValueError(f"projected UV outside source canvas: ({sx:.3f},{sy:.3f})")
        sx = min(127.5, max(0.5, sx))
        sy = min(255.5, max(0.5, sy))
        return ((sx - 0.5) / 127, (sy - 0.5) / 255)

    def face(self, points, material, projected=False):
        world_points = [self.world(point) for point in points]
        uv = [self.source_uv(point) for point in points] if projected else None
        self.mesh.face(world_points, self.keys[material], uv)

    def box(self, bounds, material, projected_normals=()):
        x0, x1, y0, y1, z0, z1 = bounds
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        faces = [
            ((a, d, c, b), (0, 0, -1)),
            ((e, f, g, h), (0, 0, 1)),
            ((a, b, f, e), (0, -1, 0)),
            ((d, h, g, c), (0, 1, 0)),
            ((a, e, h, d), (-1, 0, 0)),
            ((b, c, g, f), (1, 0, 0)),
        ]
        component = Mesh()
        for points, normal in faces:
            world_points = [self.world(point) for point in points]
            projected = normal in projected_normals
            uv = [self.source_uv(point) for point in points] if projected else None
            component.face(
                world_points,
                self.keys["projected"] if projected else self.keys[material],
                uv,
            )
        _validate_component(component, material + " box")
        self.mesh.add(component)

    def shelf(self, z0):
        z1 = z0 + 0.055
        h, q, w = PLAN_MIN, PLAN_MAX, ARM_WIDTH
        inner = h + w
        outline = [
            (h, h, z0),
            (inner, h, z0),
            (q, h, z0),
            (q, inner, z0),
            (inner, inner, z0),
            (inner, q, z0),
            (h, q, z0),
            (h, inner, z0),
        ]
        upper_left_near = [
            (h, h, z1),
            (inner, h, z1),
            (inner, inner, z1),
            (h, inner, z1),
        ]
        upper_left_far = [
            (h, inner, z1),
            (inner, inner, z1),
            (inner, q, z1),
            (h, q, z1),
        ]
        upper_right = [(inner, h, z1), (q, h, z1), (q, inner, z1), (inner, inner, z1)]
        lower_left_near = [
            (h, inner, z0),
            (inner, inner, z0),
            (inner, h, z0),
            (h, h, z0),
        ]
        lower_left_far = [
            (h, q, z0),
            (inner, q, z0),
            (inner, inner, z0),
            (h, inner, z0),
        ]
        lower_right = [(inner, inner, z0), (q, inner, z0), (q, h, z0), (inner, h, z0)]
        component = Mesh()
        for points in (upper_left_near, upper_left_far, upper_right):
            world_points = [self.world(point) for point in points]
            component.face(
                world_points,
                self.keys["projected"],
                [self.source_uv(point) for point in points],
            )
        for points in (lower_left_near, lower_left_far, lower_right):
            component.face([self.world(point) for point in points], self.keys["shadow"])
        for index, point in enumerate(outline):
            next_point = outline[(index + 1) % len(outline)]
            edge = [
                point,
                next_point,
                (next_point[0], next_point[1], z1),
                (point[0], point[1], z1),
            ]
            component.face(
                [self.world(value) for value in edge],
                self.keys["projected"],
                [self.source_uv(value) for value in edge],
            )
        _validate_component(component, "L-shaped shelf")
        self.mesh.add(component)

    def build(self):
        h, q, post = PLAN_MIN, PLAN_MAX, 0.035
        levels = list(SHELVES)
        for z in levels:
            self.shelf(z)

        self.box(
            (h - post / 2, h + post / 2, h - post / 2, h + post / 2, 0, TOP),
            "wood",
            ((1, 0, 0), (0, 1, 0)),
        )
        self.box(
            (h - post / 2, h + post / 2, q - post / 2, q + post / 2, 0, TOP),
            "wood",
            ((1, 0, 0), (0, 1, 0)),
        )
        self.box(
            (q - post / 2, q + post / 2, h - post / 2, h + post / 2, 0, TOP),
            "wood",
            ((1, 0, 0), (0, 1, 0)),
        )

        rail = 0.045
        self.box(
            (h - 0.01, h + 0.04, h - 0.01, q + 0.01, TOP - rail, TOP),
            "wood",
            ((0, 1, 0), (0, 0, 1)),
        )
        self.box(
            (
                h - 0.008,
                q + 0.009,
                h - 0.013,
                h + 0.040,
                TOP - rail - 0.002,
                TOP - 0.001,
            ),
            "wood",
            ((1, 0, 0), (0, 0, 1)),
        )

        panel_ranges = [
            (levels[0] + 0.055 - 0.01, levels[1] + 0.01),
            (levels[1] + 0.055 - 0.01, levels[2] + 0.01),
            (levels[2] + 0.055 - 0.01, TOP - rail + 0.01),
        ]
        thickness = 0.026
        post_clear = post * 0.72
        for z0, z1 in panel_ranges:
            self.box(
                (h, h + thickness, h + post_clear, q - post_clear, z0, z1),
                "panel",
                ((1, 0, 0),),
            )
            self.box(
                (h + post_clear, q - post_clear, h, h + thickness, z0, z1),
                "panel",
                ((0, 1, 0),),
            )

        if self.mesh.triangles() > 5000:
            raise ValueError("shelf exceeds per-sprite triangle budget")
        return self.mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("GroupName") != "Ro-PZ RF-BS01" or props.get("Facing") != "S":
        raise ValueError("source metadata no longer matches the assigned shelf")
    return (
        Builder(values, image, images).build(),
        "Three-tier L-shaped corner shelf with finite decks, two panelled back walls and three grounded wood posts",
    )
