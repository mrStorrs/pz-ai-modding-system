"""Source-fitted Ro-Miku SGT-BCM counter with a real worktop and drawers."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_furniture03_46_"
NAMES = {"robin_furniture03_46": "N", "robin_furniture03_47": "W"}
SOURCE_HASHES = {
    "robin_furniture03_46": "6cef44c31a9cffa9467f8f21ee137ec29c8b61e278f542b7181b9c644b8ab4db",
    "robin_furniture03_47": "13be366416801f4f4ae5b92127d2745ef4eb2f0cb51eb02938b676e0d78b61a1",
}
WIDTH = 0.57
DEPTH = 0.96
TOP_WIDTH = 0.61
TOP_DEPTH = 1.00
TOP_Z = 35 * 2.4494896 / 96
TOP_THICKNESS = 0.055
BODY_TOP = TOP_Z - TOP_THICKNESS
CAMERA_SLOPE = 78.383666
SHIFT = {"N": (-0.164, 0.008), "W": (-0.0075, -0.1485)}


def _volume(mesh):
    value = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            value += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return value


def _edge_errors(mesh):
    edges = {}
    key = lambda p: tuple(round(x, 7) for x in p)
    for points, _, _ in mesh.faces:
        for i, p in enumerate(points):
            a, b = key(p), key(points[(i + 1) % len(points)])
            edges[a, b] = edges.get((a, b), 0) + 1
    return sum(n != edges.get((b, a), 0) for (a, b), n in edges.items())


def _canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _rgb(source, x, y, fallback, predicate=None):
    ix, iy = int(math.floor(x)), int(math.floor(y))
    if not (0 <= ix < source.width and 0 <= iy < source.height):
        return fallback
    pixel = source.getpixel((ix, iy))
    if pixel[3] < 128 or (predicate is not None and not predicate(pixel[:3])):
        return fallback
    return pixel[:3]


def _median(source, predicate, fallback):
    colors = [p[:3] for p in source.getdata() if p[3] >= 128 and predicate(p[:3])]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _world(point, facing):
    x, y, z = point
    ox, oy = SHIFT[facing]
    if facing == "W":
        return y + ox, x + oy, z
    return x + ox, y + oy, z


def _projected(source, facing, plane, fallback, size, gain=1.0):
    out = Image.new("RGBA", size, fallback + (255,))
    for py in range(size[1]):
        for px in range(size[0]):
            u, v = (px + 0.5) / size[0], (py + 0.5) / size[1]
            if plane == "top":
                point = (
                    -TOP_WIDTH / 2 + u * TOP_WIDTH,
                    TOP_DEPTH / 2 - v * TOP_DEPTH,
                    TOP_Z,
                )
            elif plane == "side":
                point = (-WIDTH / 2 + u * WIDTH, DEPTH / 2, (1 - v) * BODY_TOP)
            else:
                raise ValueError(plane)
            x, y, z = _world(point, facing)
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - CAMERA_SLOPE * z
            sampled = _rgb(source, sx - 0.5, sy - 0.5, fallback)
            color = tuple(
                max(0, min(255, round(channel * gain))) for channel in sampled
            )
            out.putpixel((px, py), color + (255,))
    return out


class Builder:
    def __init__(self, name, props, values, image, images):
        self.name = name
        self.facing = NAMES[name]
        self.source = _canvas(values, image)
        self.mesh = Mesh()
        src = self.source
        self.colors = {
            "side": _median(
                src, lambda c: max(c) - min(c) < 18 and 15 <= c[0] <= 75, (38, 37, 36)
            ),
            "inside": _median(
                src, lambda c: max(c) - min(c) < 18 and c[0] < 40, (26, 26, 25)
            ),
            "teal": _median(
                src,
                lambda c: c[1] > c[0] * 1.3 and c[2] > c[0] * 1.25 and 25 < c[0] < 100,
                (31, 115, 111),
            ),
            "edge": _median(
                src,
                lambda c: max(c) - min(c) < 22 and 75 <= c[0] <= 150,
                (116, 114, 110),
            ),
            "white": _median(
                src, lambda c: max(c) - min(c) < 24 and c[0] > 170, (194, 191, 184)
            ),
            "orange": _median(
                src,
                lambda c: c[0] > c[1] * 1.35 and c[1] > c[2] * 1.2 and c[0] > 90,
                (192, 121, 33),
            ),
            "grille": (35, 35, 34),
            "louver": (67, 66, 63),
        }
        self.keys = {}
        for key, color in self.colors.items():
            self._image(images, key, Image.new("RGBA", (16, 16), color + (255,)))
        # Keep the dark powder coat on end panels and the back, including its mottling.
        sample_x = values[4] + (8 if self.facing == "N" else image.width - 20)
        dark_patch = src.crop((sample_x, values[5]+52, sample_x+12, values[5]+64))
        pixels = [p for p in dark_patch.getdata() if p[3] == 255 and max(p[:3]) < 85]
        if len(pixels) >= 16:
            finish = Image.new("RGBA", (12,12))
            finish.putdata([pixels[i % len(pixels)] for i in range(144)])
            images[self.keys["side"]] = finish
        self._image(
            images,
            "sideart",
            _projected(src, self.facing, "side", self.colors["side"], (96, 96)),
        )
        self._image(
            images,
            "topart",
            _projected(src, self.facing, "top", self.colors["edge"], (128, 128), 1.06),
        )

    def _image(self, images, key, image):
        name = PREFIX + self.name + "_" + key
        images.setdefault(name, image)
        self.keys[key] = name

    def box(
        self, bounds, material, overrides=None, front_aperture=None, front_material=None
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
        materials = [material] * len(faces)
        if front_aperture is not None:
            ya, yb, za, zb, depth = front_aperture
            faces = []
            materials = []

            def add(points, key=material):
                faces.append(points)
                materials.append(key)

            ys = (y0, ya, yb, y1)
            zs = (z0, za, zb, z1)
            for low, high in zip(ys, ys[1:]):
                add(((x0, low, z0), (x0, high, z0), (x1, high, z0), (x1, low, z0)))
            for low, high in zip(ys, ys[1:]):
                add(((x0, low, z1), (x1, low, z1), (x1, high, z1), (x0, high, z1)))
            for low, high in zip(zs, zs[1:]):
                add(((x0, y0, low), (x1, y0, low), (x1, y0, high), (x0, y0, high)))
            for low, high in zip(zs, zs[1:]):
                add(
                    ((x0, y1, low), (x0, y1, high), (x1, y1, high), (x1, y1, low)),
                    "sideart",
                )
            for low, high in zip(ys, ys[1:]):
                for bottom, top in zip(zs, zs[1:]):
                    add(
                        (
                            (x0, low, bottom),
                            (x0, low, top),
                            (x0, high, top),
                            (x0, high, bottom),
                        )
                    )
            front_key = front_material or material
            for low, high in zip(ys, ys[1:]):
                add(
                    ((x1, low, z0), (x1, high, z0), (x1, high, za), (x1, low, za)),
                    front_key,
                )
                add(
                    ((x1, low, zb), (x1, high, zb), (x1, high, z1), (x1, low, z1)),
                    front_key,
                )
            for low, high in ((y0, ya), (yb, y1)):
                add(
                    ((x1, low, za), (x1, high, za), (x1, high, zb), (x1, low, zb)),
                    front_key,
                )
            add(
                (
                    (x1, ya, za),
                    (x1, yb, za),
                    (x1 - depth, yb, za),
                    (x1 - depth, ya, za),
                ),
                "inside",
            )
            add(
                (
                    (x1, ya, zb),
                    (x1 - depth, ya, zb),
                    (x1 - depth, yb, zb),
                    (x1, yb, zb),
                ),
                "inside",
            )
            add(
                (
                    (x1, ya, za),
                    (x1 - depth, ya, za),
                    (x1 - depth, ya, zb),
                    (x1, ya, zb),
                ),
                "inside",
            )
            add(
                (
                    (x1, yb, za),
                    (x1, yb, zb),
                    (x1 - depth, yb, zb),
                    (x1 - depth, yb, za),
                ),
                "inside",
            )
            add(
                (
                    (x1 - depth, ya, za),
                    (x1 - depth, yb, za),
                    (x1 - depth, yb, zb),
                    (x1 - depth, ya, zb),
                ),
                "grille",
            )
        uv_top = ((0, 1), (1, 1), (1, 0), (0, 0))
        uv_front = ((0, 1), (1, 1), (1, 0), (0, 0))
        part = Mesh()
        for i, points in enumerate(faces):
            key, uv = (overrides or {}).get(i, (materials[i], None))
            if uv is None and key == "topart" and i == 1:
                uv = uv_top
            if (
                uv is None
                and key == "sideart"
                and all(abs(p[1] - y1) < 1e-9 for p in points)
            ):
                uv = tuple(
                    ((p[0] - x0) / (x1 - x0), 1 - (p[2] - z0) / (z1 - z0))
                    for p in points
                )
            if uv is None and i == 5:
                uv = uv_front
            if uv is None:
                uv = ((0, 0), (1, 0), (1, 1), (0, 1))
            if self.facing == "W":
                points = [(p[1], p[0], p[2]) for p in reversed(points)]
                uv = tuple(reversed(uv))
            ox, oy = SHIFT[self.facing]
            points = [(p[0] + ox, p[1] + oy, p[2]) for p in points]
            part.face(points, self.keys[key], uv)
        if _volume(part) <= 1e-10 or _edge_errors(part):
            raise ValueError(
                f"invalid closed counter part volume={_volume(part):.6f} edges={_edge_errors(part)}"
            )
        self.mesh.add(part)

    def segment(self, a, b, radius, material, sides=8):
        part = Mesh()
        part.segment(
            _world(a, self.facing),
            _world(b, self.facing),
            radius,
            self.keys[material],
            sides,
        )
        if _volume(part) < 0:
            part.faces = [
                (list(reversed(p)), m, list(reversed(uv))) for p, m, uv in part.faces
            ]
        if _volume(part) <= 1e-10 or _edge_errors(part):
            raise ValueError("invalid closed grille member")
        self.mesh.add(part)

    def frame(self, bounds, opening, material):
        x0, x1, y0, y1, z0, z1 = bounds
        ya, yb, za, zb = opening
        ys = (y0, ya, yb, y1)
        zs = (z0, za, zb, z1)
        faces = []
        for low, high in zip(ys, ys[1:]):
            faces.append(((x1, low, zb), (x1, high, zb), (x1, high, z1), (x1, low, z1)))
            faces.append(((x1, low, z0), (x1, high, z0), (x1, high, za), (x1, low, za)))
        faces.extend(
            (
                ((x1, y0, za), (x1, ya, za), (x1, ya, zb), (x1, y0, zb)),
                ((x1, yb, za), (x1, y1, za), (x1, y1, zb), (x1, yb, zb)),
            )
        )
        for low, high in zip(ys, ys[1:]):
            faces.append(((x0, low, zb), (x0, low, z1), (x0, high, z1), (x0, high, zb)))
            faces.append(((x0, low, z0), (x0, low, za), (x0, high, za), (x0, high, z0)))
        faces.extend(
            (
                ((x0, y0, za), (x0, y0, zb), (x0, ya, zb), (x0, ya, za)),
                ((x0, yb, za), (x0, yb, zb), (x0, y1, zb), (x0, y1, za)),
            )
        )
        for low, high in zip(zs, zs[1:]):
            faces.append(((x0, y0, low), (x1, y0, low), (x1, y0, high), (x0, y0, high)))
            faces.append(((x0, y1, low), (x0, y1, high), (x1, y1, high), (x1, y1, low)))
        for low, high in zip(ys, ys[1:]):
            faces.append(((x0, low, z0), (x0, high, z0), (x1, high, z0), (x1, low, z0)))
            faces.append(((x0, low, z1), (x1, low, z1), (x1, high, z1), (x0, high, z1)))
        faces.extend(
            (
                ((x0, ya, za), (x0, ya, zb), (x1, ya, zb), (x1, ya, za)),
                ((x0, yb, za), (x1, yb, za), (x1, yb, zb), (x0, yb, zb)),
                ((x0, ya, za), (x1, ya, za), (x1, yb, za), (x0, yb, za)),
                ((x0, ya, zb), (x0, yb, zb), (x1, yb, zb), (x1, ya, zb)),
            )
        )
        part = Mesh()
        for points in faces:
            if self.facing == "W":
                points = [(p[1], p[0], p[2]) for p in reversed(points)]
            ox, oy = SHIFT[self.facing]
            points = [(p[0] + ox, p[1] + oy, p[2]) for p in points]
            part.face(points, self.keys[material], ((0, 0), (1, 0), (1, 1), (0, 1)))
        if _volume(part) <= 1e-10 or _edge_errors(part):
            raise ValueError("invalid closed louver frame")
        self.mesh.add(part)


def _counter(b):
    w, d = WIDTH, DEPTH
    x0, x1 = -w / 2, w / 2
    y0, y1 = -d / 2, d / 2
    # Closed carcass sits on the floor; the original stone cap is a separate slab.
    grille_z0, grille_z1 = 0.040, 0.280
    aperture = (y0 + 0.075, y1 - 0.075, grille_z0 + 0.018, grille_z1 - 0.018, 0.14)
    b.box((x0+0.010, x1-0.008, y0+0.008, y1-0.008, 0, 0.035), "side")
    b.box((x0, x1, y0, y1, 0.034, BODY_TOP), "side", None, aperture, "teal")
    # Three shallow service drawers with long raised pulls and small ochre labels.
    for z0, z1 in ((0.617, 0.763), (0.469, 0.612), (0.321, 0.464)):
        b.box((x1 - 0.003, x1 + 0.018, y0 + 0.035, y1 - 0.035, z0, z1), "teal")
        # The reference pulls are narrow rounded bars, not broad flat drawer strips.
        b.segment(
            (x1 + 0.028, y0 + 0.035, z1 - 0.020),
            (x1 + 0.028, y1 - 0.035, z1 - 0.020),
            0.026,
            "white",
            8,
        )
        b.box(
            (x1 + 0.015, x1 + 0.034, y1 - 0.19, y1 - 0.105, z0 + 0.050, z0 + 0.070),
            "orange",
        )
    # Lower framed vent door, black aperture field and finite diagonal louvers.
    z0, z1 = grille_z0, grille_z1
    frame_y0, frame_y1 = y0 + 0.035, y1 - 0.035
    frame_x0, frame_x1 = x1 - 0.004, x1 + 0.020
    b.frame((frame_x0, frame_x1, frame_y0, frame_y1, z0, z1), aperture[:4], "teal")
    lo, hi = y0 + 0.086, y1 - 0.086
    b.box(
        (x1 + 0.004, x1 + 0.023, frame_y0, frame_y1, z0 + 0.021, z0 + 0.036), "inside"
    )
    for i in range(9):
        y = lo + (hi - lo) * (i + 0.5) / 9
        b.segment(
            (x1 + 0.022, min(hi, y + 0.070), z0 + 0.025),
            (x1 + 0.022, max(lo, y - 0.070), z1 - 0.025),
            0.009,
            "louver",
            6,
        )
    b.box(
        (x1 + 0.015, x1 + 0.040, y1 - 0.26, y1 - 0.065, z1 - 0.029, z1 - 0.003),
        "orange",
    )
    # Thick light stone worktop with a source-projected sampled top finish.
    b.box(
        (
            -TOP_WIDTH / 2,
            TOP_WIDTH / 2,
            -TOP_DEPTH / 2,
            TOP_DEPTH / 2,
            BODY_TOP - 0.004,
            TOP_Z,
        ),
        "edge",
        {1: ("topart", None)},
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("Facing") != NAMES[name]
        or props.get("CustomName") != "Counter"
        or props.get("GroupName") != "Ro-Miku SGT-BCM"
    ):
        raise ValueError("source counter metadata changed: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas scale")
    if source_art is None or not NAMES.keys() <= source_art.keys():
        raise ValueError("both original counter facings are required")
    if (
        hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()
        != SOURCE_HASHES[name]
    ):
        raise ValueError("source image changed: " + name)
    b = Builder(name, props, values, image, images)
    _counter(b)
    if b.mesh.triangles() > 5000:
        raise ValueError("triangle budget exceeded")
    return (
        b.mesh,
        "Floor-supported teal service counter with three drawers, raised handles, lower louvered cabinet and source-finished stone top",
    )
