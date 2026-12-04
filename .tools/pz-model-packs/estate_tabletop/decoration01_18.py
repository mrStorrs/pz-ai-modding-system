"""Source-fitted finite Ro-Miku CD-V3 deck for Estate 39."""

import hashlib
import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
FACING_TURN = {"S": 0, "E": 270, "N": 180, "W": 90}
K = 78.383666
BASE_Z = 34 / 96 * math.sqrt(6)
WIDTH = 0.65
DEPTH = 0.41
HEIGHT = 0.24
NAMES = {
    "robin_decoration01_18": "E",
    "robin_decoration01_19": "S",
    "robin_decoration01_20": "W",
    "robin_decoration01_21": "N",
}
HASHES = {
    "robin_decoration01_18": "4a1b90f6301d3da9010a50e32468d35b71b8a0c13346e2e4e518abbd177b4fd5",
    "robin_decoration01_19": "dc8afdf83e9dee933acd8f3967dc2cff7c9770770e9951cba659b259fe74c340",
    "robin_decoration01_20": "cdb92ac27993c1c94cb54897e0806f2ec032a95c97dae6a75ca27624f2297595",
    "robin_decoration01_21": "ac5334090a2007b0d732bc525dc01fa41d2b4d7493a0edcb5c0977c6412a3521",
}
PREFIX = "estate_cd_v3_"
_RESTORED_CACHE = {}


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _rotate(point, degrees):
    x, y, z = point
    angle = math.radians(degrees)
    c, s = round(math.cos(angle)), round(math.sin(angle))
    return x * c - y * s, x * s + y * c, z


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _anchor(canvas, facing):
    bounds = (
        canvas.getchannel("A").point(lambda value: 255 if value >= 128 else 0).getbbox()
    )
    if bounds is None:
        raise ValueError("Source art has no visible pixels")
    turn = FACING_TURN[facing]
    xhalf, yhalf = WIDTH / 2, DEPTH / 2
    points = [
        _rotate((x, y, z), turn)
        for x in (-xhalf, xhalf)
        for y in (-yhalf, yhalf)
        for z in (BASE_Z, BASE_Z + HEIGHT)
    ]
    projected = [_project(p) for p in points]
    target = bounds
    du = (
        target[0]
        + target[2]
        - min(p[0] for p in projected)
        - max(p[0] for p in projected)
    ) / 2
    dv = (
        target[1]
        + target[3]
        - min(p[1] for p in projected)
        - max(p[1] for p in projected)
    ) / 2
    a, b = du / 64, dv / 32
    return (a + b) / 2, (b - a) / 2


def _full_art(source_art):
    cache_key = tuple(
        (
            name,
            tuple(source_art[name][0]),
            hashlib.sha256(source_art[name][1].tobytes()).hexdigest(),
        )
        for name in sorted(NAMES)
    )
    if cache_key in _RESTORED_CACHE:
        return _RESTORED_CACHE[cache_key]
    restored = {}
    for name, facing in NAMES.items():
        values, image = source_art[name]
        full = _source_canvas(values, image)
        if hashlib.sha256(full.tobytes()).hexdigest() != HASHES[name]:
            raise ValueError(f"Full-canvas source hash changed for {name}")
        restored[name] = (facing, _anchor(full, facing), full)
    _RESTORED_CACHE[cache_key] = restored
    return restored


def _sample(canvas, uv):
    x, y = int(math.floor(uv[0])), int(math.floor(uv[1]))
    if not (0 <= x < canvas.width and 0 <= y < canvas.height):
        return None
    sample = canvas.getpixel((x, y))
    return sample if sample[3] >= 64 else None


def _face_material(images, restored, model_name, face_name, face, size, fallback):
    key = f"{PREFIX}{model_name}_{face_name}"
    if key in images:
        return key
    texture = Image.new("RGBA", size, fallback + (255,))
    pixels = texture.load()
    normal = {
        "top": (0, 0, 1),
        "y_minus": (0, -1, 0),
        "y_plus": (0, 1, 0),
        "x_minus": (-1, 0, 0),
        "x_plus": (1, 0, 0),
    }[face_name]
    for py in range(size[1]):
        for px in range(size[0]):
            u = (px + 0.5) / size[0]
            v = (py + 0.5) / size[1]
            inset_u = 1.5 / size[0]
            inset_v = 1.5 / size[1]
            sample_u = min(1 - inset_u, max(inset_u, u))
            sample_v = min(1 - inset_v, max(inset_v, v))
            point = face(sample_u, sample_v)
            candidates = []
            for source_name, (facing, (dx, dy), canvas) in restored.items():
                if face_name == "top" and source_name != model_name:
                    continue
                view_normal = _rotate(normal, FACING_TURN[facing])
                if (
                    face_name != "top"
                    and 0.6123724357 * view_normal[0] + 0.6123724357 * view_normal[1]
                    <= 0
                ):
                    continue
                turned = _rotate(point, FACING_TURN[facing])
                sx, sy = _project((turned[0] + dx, turned[1] + dy, turned[2]))
                sample = _sample(canvas, (sx, sy))
                if sample is not None:
                    candidates.append(
                        (sample[3], source_name == model_name, source_name, sample)
                    )
            if candidates:
                _, _, _, sample = max(
                    candidates, key=lambda row: (row[1], row[0], row[2])
                )
                facing = NAMES[model_name]
                turned_normal = _rotate(normal, FACING_TURN[facing])
                light_dot = max(
                    0,
                    0.3 * turned_normal[0]
                    + 0.4 * turned_normal[1]
                    + 0.8660254 * turned_normal[2],
                )
                shade = 0.65 + 0.35 * light_dot
                rgb = tuple(
                    min(255, int(round(channel / shade))) for channel in sample[:3]
                )
                if face_name == "top":
                    if px == 0 or py == 0 or px == size[0] - 1 or py == size[1] - 1:
                        rgb = (38, 121, 117)
                elif py == size[1] - 1:
                    rgb = (38, 121, 117)
                pixels[px, py] = rgb + (255,)
    images[key] = texture
    return key


def _face_points():
    x0, x1 = -WIDTH / 2, WIDTH / 2
    y0, y1 = -DEPTH / 2, DEPTH / 2
    z0, z1 = BASE_Z, BASE_Z + HEIGHT
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    return {
        "top": [e, f, g, h],
        "bottom": [a, d, c, b],
        "y_minus": [a, b, f, e],
        "y_plus": [d, h, g, c],
        "x_minus": [a, e, h, d],
        "x_plus": [b, c, g, f],
    }


def _quad_uv(face_name, point):
    x, y, z = point
    x0, x1 = -WIDTH / 2, WIDTH / 2
    y0, y1 = -DEPTH / 2, DEPTH / 2
    z0 = BASE_Z
    if face_name == "top":
        return (x - x0) / WIDTH, (y - y0) / DEPTH
    if face_name == "x_plus":
        return (y - y0) / DEPTH, (z - z0) / HEIGHT
    if face_name == "x_minus":
        return (y1 - y) / DEPTH, (z - z0) / HEIGHT
    if face_name == "y_plus":
        return (x - x0) / WIDTH, (z - z0) / HEIGHT
    return (x1 - x) / WIDTH, (z - z0) / HEIGHT


def _face_sampler(face_name, output_name):
    x0, x1 = -WIDTH / 2, WIDTH / 2
    y0, y1 = -DEPTH / 2, DEPTH / 2
    z0, z1 = BASE_Z, BASE_Z + HEIGHT
    if face_name == "top":
        return lambda u, v: (x0 + u * WIDTH, y0 + v * DEPTH, z1)
    if face_name == "x_plus":
        return lambda u, v: (x1, y0 + u * DEPTH, z0 + v * HEIGHT)
    if face_name == "x_minus":
        return lambda u, v: (x0, y1 - u * DEPTH, z0 + v * HEIGHT)
    if face_name == "y_plus":
        return lambda u, v: (x0 + u * WIDTH, y1, z0 + v * HEIGHT)
    return lambda u, v: (x1 - u * WIDTH, y0, z0 + v * HEIGHT)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("The CD-V3 deck requires all four source views")
    restored = _full_art(source_art)
    facing = NAMES[name]
    face_points = _face_points()
    m = Mesh()
    materials = {}
    fallback = {
        "top": (54, 56, 58),
        "bottom": (31, 32, 32),
        "y_minus": (30, 32, 33),
        "y_plus": (33, 35, 36),
        "x_minus": (31, 33, 34),
        "x_plus": (31, 33, 34),
    }
    for face_name in face_points:
        if face_name == "bottom":
            continue
        size = (48, 48) if face_name == "top" else (64, 32)
        materials[face_name] = _face_material(
            images,
            restored,
            name,
            face_name,
            _face_sampler(face_name, name),
            size,
            fallback[face_name],
        )
    # The folded lid and lower lip stand proud of the stamped front and rear panels.
    z0, z1 = BASE_Z, BASE_Z + HEIGHT

    def ring(z, inset):
        x = WIDTH / 2 - inset
        y = DEPTH / 2 - inset
        return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]

    levels = [
        ring(z0, 0.007),
        ring(z0 + 0.009, 0),
        ring(z0 + 0.019, 0),
        ring(z0 + 0.023, 0.005),
        ring(z1 - 0.018, 0.005),
        ring(z1 - 0.014, 0),
        ring(z1 - 0.006, 0),
        ring(z1, 0.006),
    ]
    bottom = f"{PREFIX}{name}_bottom"
    images[bottom] = Image.new("RGBA", (4, 4), fallback["bottom"] + (255,))
    m.face(levels[0][::-1], bottom)
    for lo, hi in zip(levels, levels[1:]):
        for i, side in enumerate(("y_minus", "x_plus", "y_plus", "x_minus")):
            j = (i + 1) % 4
            points = [lo[i], lo[j], hi[j], hi[i]]
            if lo is not levels[3] or side not in ("y_plus", "y_minus"):
                m.face(points, materials[side], [_quad_uv(side, p) for p in points])
                continue
            front = side == "y_plus"
            if front:
                u0, u1 = (0.105, 0.53) if facing == "E" else (0.465, 0.895)
                v0, v1 = 0.55, 0.68
            else:
                u0, u1 = (0.69, 0.84) if facing == "W" else (0.19, 0.34)
                v0, v1 = 0.10, 0.42
            y = points[0][1]

            def corner(u, v):
                x = WIDTH * (u - 0.5) if front else WIDTH * (0.5 - u)
                return (x, y, z0 + v * HEIGHT)

            hole = [corner(u, v) for u, v in ((u1, v0), (u0, v0), (u0, v1), (u1, v1))]
            back = [(x, y + (-0.012 if front else 0.012), z) for x, y, z in hole]
            for k in range(4):
                l = (k + 1) % 4
                panel = [points[k], points[l], hole[l], hole[k]]
                m.face(panel, materials[side], [_quad_uv(side, p) for p in panel])
                m.face([hole[k], hole[l], back[l], back[k]], bottom)
            m.face(back, materials[side], [_quad_uv(side, p) for p in hole])
    m.face(levels[-1], materials["top"], [_quad_uv("top", p) for p in levels[-1]])
    # CD-V3 is placed on the rib crests of the Surface=19 MF-LCT media counter.
    dx, dy = {
        "S": (0.0775, 0.0445),
        "W": (0.0215, 0.0245),
        "E": (0.0215, 0.0305),
        "N": (0.0715, 0.0445),
    }[facing]
    m = m.transformed(FACING_TURN[facing], dx=dx, dy=dy, dz=38 / K - BASE_Z)
    return (
        m,
        "Closed charcoal CD-V3 audio deck with source-textured pale control fascia, opposite magenta display fascia, inset end panels and folded teal-edged casing on the media counter",
    )
