"""Source-fitted open steel lockers from Estate 39's Ro-MG GL-DD set."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_drawers_roca_"
NAMES = {
    "robin_furniture01_24": ("E", "shelves"),
    "robin_furniture01_26": ("S", "shelves"),
    "robin_furniture01_28": ("E", "cabinet"),
    "robin_furniture01_30": ("S", "cabinet"),
}
SOURCE_HASHES = {
    "robin_furniture01_24": "42c351e8507167db3c4090a4a6faf77d546b4b1f5d87dc5b1bc9ca8f8edede1f",
    "robin_furniture01_26": "bfe88fb037bda4d6067792d4a457605789dcd5ab48e544b51ffe29ab2adeb028",
    "robin_furniture01_28": "d58ce9b740d39c104703d1507cdfd4e57f2423eddc5dac668447b2edd36d699b",
    "robin_furniture01_30": "7349d81138410bb72e066b9c3bfd3a130d7a715631d55a613e0a9fb24246e7fc",
}
WIDTH, DEPTH, HEIGHT = 0.890, 0.500, 124 / 78.383666
WALL = 0.025
CAMERA_SLOPE = 78.383666
TRANSLATION = {"E": (-0.14, -0.005), "S": (-0.0284375, -0.1165625)}


def _volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def _edge_errors(mesh):
    edges = {}
    key = lambda p: tuple(round(x, 7) for x in p)
    for points, _, _ in mesh.faces:
        for i, p in enumerate(points):
            a, b = key(p), key(points[(i + 1) % len(points)])
            edges[a, b] = edges.get((a, b), 0) + 1
    return sum(count != edges.get((b, a), 0) for (a, b), count in edges.items())


def _rgb(source, x, y, fallback, predicate=None):
    ix, iy = int(math.floor(x)), int(math.floor(y))
    if not (0 <= ix < source.width and 0 <= iy < source.height):
        return fallback
    pixel = source.getpixel((ix, iy))
    if pixel[3] < 128 or (predicate is not None and not predicate(pixel[:3])):
        return fallback
    return pixel[:3]


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _median(source, predicate, fallback):
    colors = [p[:3] for p in source.getdata() if p[3] >= 128 and predicate(p[:3])]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _world(point, facing):
    x, y, z = point
    ox, oy = TRANSLATION[facing]
    if facing == "E":
        return y + ox, x + oy, z
    return x + ox, y + oy, z


def _projected_texture(source, facing, plane, fallback, size):
    out = Image.new("RGBA", size, fallback + (255,))
    for py in range(size[1]):
        for px in range(size[0]):
            u, v = (px + 0.5) / size[0], (py + 0.5) / size[1]
            if plane == "side":
                point = (WIDTH / 2, -DEPTH / 2 + u * DEPTH, (1 - v) * HEIGHT)
            elif plane == "top":
                point = (-WIDTH / 2 + u * WIDTH, DEPTH / 2 - v * DEPTH, HEIGHT)
            else:
                raise ValueError(plane)
            x, y, z = _world(point, facing)
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - CAMERA_SLOPE * z
            color = _rgb(source, sx - 0.5, sy - 0.5, fallback)
            out.putpixel((px, py), color + (255,))
    return out


class Builder:
    def __init__(self, name, props, values, source, images):
        self.name = name
        self.facing, self.style = NAMES[name]
        self.values = values
        self.source = _canvas(values, source)
        self.mesh = Mesh()
        self.colors = {
            "metal": _median(
                self.source,
                lambda c: max(c) - min(c) < 15 and 28 <= c[0] <= 95,
                (66, 64, 63),
            ),
            "edge": _median(
                self.source,
                lambda c: max(c) - min(c) < 18 and c[0] >= 78,
                (105, 103, 101),
            ),
            "interior": _median(
                self.source, lambda c: max(c) - min(c) < 18 and c[0] <= 55, (42, 41, 40)
            ),
            "shelf": _median(
                self.source,
                lambda c: max(c) - min(c) < 18 and 65 <= c[0] <= 130,
                (92, 90, 87),
            ),
            "hardware": _median(
                self.source,
                lambda c: max(c) - min(c) < 18 and c[0] >= 120,
                (151, 148, 142),
            ),
            "black": (25, 25, 25),
        }
        self.keys = {}
        for label, color in self.colors.items():
            self._texture(images, label, Image.new("RGBA", (16, 16), color + (255,)))
        # Weathered exterior steel below the insignia gives the reverse its original finish.
        quad = (11, 176, 11, 214, 36, 227, 36, 189)
        if self.facing == "S":
            quad = tuple(
                127 - value if i % 2 == 0 else value for i, value in enumerate(quad)
            )
        swatch = self.source.transform(
            (32, 48), Image.Transform.QUAD, quad, Image.Resampling.NEAREST
        )
        images[self.keys["metal"]] = swatch.convert("RGB").convert("RGBA")
        self._texture(
            images,
            "sideart",
            _projected_texture(
                self.source, self.facing, "side", self.colors["metal"], (96, 128)
            ),
        )
        self._texture(
            images,
            "topart",
            _projected_texture(
                self.source, self.facing, "top", self.colors["edge"], (96, 96)
            ),
        )

    def _texture(self, images, label, image):
        key = PREFIX + self.name + "_" + label
        images.setdefault(key, image)
        self.keys[label] = key

    def box(self, bounds, material, overrides=None):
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
        uv_top = ((0, 1), (1, 1), (1, 0), (0, 0))
        uv_side = ((0, 1), (1, 1), (1, 0), (0, 0))
        part = Mesh()
        for index, points in enumerate(faces):
            key, uv = (overrides or {}).get(index, (material, None))
            if uv is None and index == 5 and key == "sideart":
                uv = uv_side
            if uv is None and index == 1 and key == "topart":
                uv = uv_top
            if uv is None:
                uv = ((0, 0), (1, 0), (1, 1), (0, 1))
            if self.facing == "E":
                points = [(p[1], p[0], p[2]) for p in reversed(points)]
                uv = tuple(reversed(uv))
            ox, oy = TRANSLATION[self.facing]
            points = [(p[0] + ox, p[1] + oy, p[2]) for p in points]
            part.face(points, self.keys[key], uv)
        if _volume(part) <= 1e-10 or _edge_errors(part):
            raise ValueError("invalid closed locker part")
        self.mesh.add(part)

    def segment(self, start, end, radius, material, sides=8):
        part = Mesh()
        part.segment(
            _world(start, self.facing),
            _world(end, self.facing),
            radius,
            self.keys[material],
            sides,
        )
        if _volume(part) < 0:
            part.faces = [
                (list(reversed(p)), m, list(reversed(uv))) for p, m, uv in part.faces
            ]
        if _volume(part) <= 1e-10 or _edge_errors(part):
            raise ValueError("invalid closed hardware segment")
        self.mesh.add(part)


def _body(b):
    x0, x1 = -WIDTH / 2, WIDTH / 2
    y0, y1 = -DEPTH / 2, DEPTH / 2
    z0, z1 = 0.0, HEIGHT
    t = WALL
    # Each panel is a closed sheet; small overlaps make the wall/cap joints physical.
    b.box(
        (x0 - t, x0, y0 - t + 0.002, y1 + t - 0.002, z0 + t, z1 - t),
        "metal",
        {5: ("interior", None)},
    )
    b.box(
        (x1, x1 + t, y0 - t + 0.002, y1 + t - 0.002, z0 + t, z1 - t),
        "metal",
        {4: ("interior", None), 5: ("sideart", None)},
    )
    b.box(
        (x0 - t + 0.005, x1 + t - 0.005, y0 - t, y0, z0 + t, z1 - t),
        "metal",
        {3: ("interior", None)},
    )
    b.box(
        (x0 - t, x1 + t, y0 - t, y1 + t, z0, z0 + t), "metal", {1: ("interior", None)}
    )
    b.box(
        (x0 - t, x1 + t, y0 - t, y1 + t, z1 - t, z1),
        "edge",
        {0: ("interior", None), 1: ("topart", ((0, 1), (1, 1), (1, 0), (0, 0)))},
    )
    # Narrow front returns reinforce the genuine open face without closing it.
    b.box(
        (x0 - t + 0.002, x0 + t * 0.2, y1 - t * 0.8, y1 + t * 0.12, z0 + t, z1 - t),
        "edge",
    )
    b.box(
        (x1 - t * 0.2, x1 + t - 0.002, y1 - t * 0.8, y1 + t * 0.12, z0 + t, z1 - t),
        "edge",
    )
    b.box(
        (
            x0 + t * 0.2,
            x1 - t * 0.2,
            y1 - t * 0.8,
            y1 + t * 0.12,
            z1 - t * 1.6,
            z1 - t * 0.2,
        ),
        "edge",
    )
    b.box(
        (
            x0 + t * 0.2,
            x1 - t * 0.2,
            y1 - t * 0.8,
            y1 + t * 0.12,
            z0 + t * 0.2,
            z0 + t * 1.6,
        ),
        "edge",
    )


def _shelf(b, z, x0, x1):
    b.box((x0, x1, -DEPTH / 2, DEPTH / 2 - 0.004, z - 0.018, z), "shelf")


def _loop_handle(b, x, y, z):
    # Three overlapping closed bars form a shallow U pull anchored into the lip.
    b.box(
        (x - 0.036, x - 0.026, y - 0.020, y + 0.016, z - 0.012, z + 0.036), "hardware"
    )
    b.box(
        (x + 0.026, x + 0.036, y - 0.020, y + 0.016, z - 0.012, z + 0.036), "hardware"
    )
    b.box(
        (x - 0.035, x + 0.035, y - 0.001, y + 0.022, z + 0.029, z + 0.039), "hardware"
    )


def _shelves(b):
    lo, hi = -WIDTH / 2, WIDTH / 2
    b.box((-0.012, 0.012, -DEPTH / 2, DEPTH / 2, 0.175, HEIGHT - WALL), "interior")
    for z in (0.19, 0.535, 0.865):
        _shelf(b, z, lo, 0.001)
        _loop_handle(b, (lo + 0.001) / 2, DEPTH / 2 - 0.008, z - 0.025)


def _small_cabinet(b):
    _shelf(b, 1.244, -WIDTH / 2, WIDTH / 2)
    x0, x1 = -0.408, -0.045
    y0, y1 = -0.150, 0.241
    z0, z1 = 0.172, 0.768
    b.box((x0, x1, y0, y1, z0, z1), "metal")
    # Inset door leaves a real frame and has finite hinges and a projecting pull.
    b.box(
        (x0 + 0.025, x1 - 0.025, y1 - 0.009, y1 + 0.015, z0 + 0.045, z1 - 0.045), "edge"
    )
    b.box(
        (x0 + 0.042, x1 - 0.042, y1 + 0.010, y1 + 0.017, z0 + 0.060, z1 - 0.060),
        "metal",
    )
    for x in (x0 + 0.015, x1 - 0.015):
        for z in (z0 + 0.10, z1 - 0.10):
            b.box(
                (x - 0.012, x + 0.012, y1 + 0.010, y1 + 0.030, z - 0.024, z + 0.024),
                "hardware",
            )
    # Rounded knob and angled metal lever are anchored into the door face.
    b.segment(
        (-0.24, y1 + 0.009, 0.50), (-0.24, y1 + 0.052, 0.511), 0.016, "hardware", 10
    )
    b.segment(
        (-0.24, y1 + 0.046, 0.507), (-0.20, y1 + 0.050, 0.545), 0.010, "hardware", 8
    )


def build(name, props, values, source, images):
    b = Builder(name, props, values, source, images)
    _body(b)
    b.box(
        (-WIDTH / 2, WIDTH / 2, -DEPTH / 2, DEPTH / 2 + 0.003, 0.018, 0.172), "interior"
    )
    if b.style == "shelves":
        _shelves(b)
    else:
        _small_cabinet(b)
    if b.mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {name}: {b.mesh.triangles()}")
    return b


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing, style = NAMES[name]
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "Locker"
        or props.get("GroupName") != "Ro-MG GL-DD"
    ):
        raise ValueError("source facing or locker metadata changed: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas scale")
    if source_art is None or not NAMES.keys() <= source_art.keys():
        raise ValueError("all four original locker source facings are required")
    if (
        hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()
        != SOURCE_HASHES[name]
    ):
        raise ValueError("source image changed: " + name)
    b = build(name, props, values, image, images)
    shape = (
        "open three-shelf locker with side-emblem panel, shelf handles and finite metal shell"
        if style == "shelves"
        else "two open upper locker shelves above a lower cabinet with inset hinged door and metal pull"
    )
    return b.mesh, shape
