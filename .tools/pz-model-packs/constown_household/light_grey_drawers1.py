"""Finite light-gray two-drawer nightstand with an open lower cubby."""

from collections import deque
from pathlib import Path
import math
import sys

from PIL import Image

ROOT = next(
    path
    for path in Path(__file__).resolve().parents
    if (path / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = tuple(f"pineville_tiles_02_{i}" for i in range(52, 56))
PREFIX = "constown_light_grey_drawers1_"
VALUES = {
    "pineville_tiles_02_52": (831, 212, 102, 116, 24, 138, 128, 256),
    "pineville_tiles_02_53": (197, 475, 96, 116, 6, 138, 128, 256),
    "pineville_tiles_02_54": (841, 95, 103, 115, 5, 128, 128, 256),
    "pineville_tiles_02_55": (0, 477, 97, 115, 24, 128, 128, 256),
}
PROPERTIES = {
    "pineville_tiles_02_52": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "drawers 01",
        "Facing": "W",
        "GroupName": "Light gray",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Wood",
        "Material2": "Screws",
        "PickUpLevel": "2",
        "PickUpTool": "Hammer",
        "PickUpWeight": "100",
        "PlaceTool": "Hammer",
        "ScrapSize": "Small",
        "Surface": "34",
        "container": "sidetable",
        "solidtrans": "",
    },
    "pineville_tiles_02_53": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "drawers 01",
        "Facing": "N",
        "GroupName": "Light gray",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Wood",
        "Material2": "Screws",
        "PickUpLevel": "2",
        "PickUpTool": "Hammer",
        "PickUpWeight": "100",
        "PlaceTool": "Hammer",
        "ScrapSize": "Small",
        "Surface": "34",
        "container": "sidetable",
        "solidtrans": "",
    },
    "pineville_tiles_02_54": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "drawers 01",
        "Facing": "E",
        "GroupName": "Light gray",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Wood",
        "Material2": "Screws",
        "PickUpLevel": "2",
        "PickUpTool": "Hammer",
        "PickUpWeight": "100",
        "PlaceTool": "Hammer",
        "ScrapSize": "Small",
        "Surface": "34",
        "container": "sidetable",
        "solidtrans": "",
    },
    "pineville_tiles_02_55": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "drawers 01",
        "Facing": "S",
        "GroupName": "Light gray",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Wood",
        "Material2": "Screws",
        "PickUpLevel": "2",
        "PickUpTool": "Hammer",
        "PickUpWeight": "100",
        "PlaceTool": "Hammer",
        "ScrapSize": "Small",
        "Surface": "34",
        "container": "sidetable",
        "solidtrans": "",
    },
}
FACING_SIZE = {
    "S": (0.9351, 0.6221, 0.8354),
    "E": (0.9056, 0.5600, 0.8866),
    "N": (0.9642, 0.6282, 0.8414),
    "W": (0.9540, 0.6420, 0.8384),
}
FACING_DEGREES = {"S": 0, "E": 270, "N": 180, "W": 90}
CENTERS = {
    "S": (-0.0361328125, -0.1162109375),
    "E": (-0.111328125, 0.044921875),
    "N": (0.0087890625, 0.1044921875),
    "W": (0.06640625, 0.00390625),
}
CAMERA = (0.638, 0.638, 0.431)


def _opaque(image, values, facing):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    px = canvas.load()
    owners = [-1] * (128 * 256)
    queue = deque()
    for y in range(256):
        for x in range(128):
            if px[x, y][3] >= 200:
                i = y * 128 + x
                owners[i] = i
                queue.append(i)
    if not queue:
        raise ValueError("source has no opaque finish")
    while queue:
        i = queue.popleft()
        x, y = i % 128, i // 128
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 128 and 0 <= ny < 256:
                j = ny * 128 + nx
                if owners[j] < 0:
                    owners[j] = owners[i]
                    queue.append(j)
    out = Image.new("RGBA", canvas.size)
    target = out.load()
    for y in range(256):
        for x in range(128):
            j = owners[y * 128 + x]
            target[x, y] = px[j % 128, j // 128][:3] + (255,)
    knob_centers = {
        "S": ((15, 41), (43, 54), (15, 59), (41, 71)),
        "E": ((54, 54), (79, 42), (56, 71), (82, 61)),
    }.get(facing, ())
    if knob_centers:
        ox, oy = values[4], values[5]
        pixels = out.load()
        for sx, sy in knob_centers:
            cx, cy = ox + sx, oy + sy
            samples = []
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    radius = math.hypot(dx, dy)
                    if (
                        2.5 <= radius <= 4.5
                        and 0 <= cx + dx < 128
                        and 0 <= cy + dy < 256
                    ):
                        samples.append(pixels[cx + dx, cy + dy][:3])
            fill = tuple(
                sorted(channel)[len(channel) // 2] for channel in zip(*samples)
            )
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if (
                        dx * dx + dy * dy <= 3
                        and 0 <= cx + dx < 128
                        and 0 <= cy + dy < 256
                    ):
                        pixels[cx + dx, cy + dy] = fill + (255,)
    return out


def _expose(image, factor):
    source = image.load()
    out = Image.new("RGBA", image.size)
    target = out.load()
    for y in range(image.height):
        for x in range(image.width):
            p = source[x, y]
            target[x, y] = tuple(min(255, round(c * factor)) for c in p[:3]) + (255,)
    return out


def _images(images, source_art):
    textures = {}
    for name in NAMES:
        base = PREFIX + name + "_projection_base"
        if base not in images:
            images[base] = _opaque(
                source_art[name][1], source_art[name][0], PROPERTIES[name]["Facing"]
            )
        keys = {
            "vertical": PREFIX + name + "_projection_vertical",
            "top": PREFIX + name + "_projection_top",
        }
        for group, factor in (("vertical", 1.26), ("top", 1.05)):
            if keys[group] not in images:
                images[keys[group]] = _expose(images[base], factor)
        textures[name] = keys
    return textures


def _box(mesh, x0, x1, y0, y1, z0, z1, tag):
    mesh.boxes.append((x0, x1, y0, y1, z0, z1, tag))


def _knob(mesh, center, radius, depth, tag):
    x, y, z = center
    start = (x, y - depth / 2, z)
    end = (x, y + depth / 2, z)
    mesh.segment(start, end, radius, tag, sides=10)


def _dresser(width, depth, height, facing):
    m = Mesh()
    m.boxes = []
    x0, x1 = -width / 2, width / 2
    y0, y1 = -depth / 2, depth / 2
    side = 0.035
    back = 0.035
    top = 0.045
    foot = 0.065
    ix0, ix1 = x0 + side, x1 - side
    front = y1
    front_in = front - 0.045
    # Outer shell, with a physically open lower cubby and the drawer cavity behind its fronts.
    _box(m, x0, x1, y0, y0 + back, foot, height - top, "shell")
    _box(m, x0, x0 + side, y0, y1, foot, height - top, "shell")
    _box(m, x1 - side, x1, y0, y1, foot, height - top, "shell")
    _box(m, x0, x1, y0, y1, height - top, height, "top")
    _box(m, ix0, ix1, y0 + back, front_in, 0.07, 0.105, "inside")
    _box(m, x0, x1, y0, y1, 0, foot, "base")
    # Open lower cubby: its roof, bottom and back are real boards; the front ray passes into it.
    cubby_top = 0.31
    cubby_floor = 0.10
    _box(m, ix0, ix1, y0 + back, front_in, cubby_floor, cubby_floor + 0.025, "inside")
    _box(m, ix0, ix1, y0 + back, front_in, cubby_top, cubby_top + 0.025, "inside")
    # Two supported drawer boxes and their distinct face panels.
    drawer_edges = ((0.36, 0.565), (0.585, 0.79))
    handle_dx, handle_dz = (0.09, 0.08) if facing == "S" else (0.0, 0.0)
    for z0, z1 in drawer_edges:
        _box(
            m,
            ix0 + 0.012,
            ix1 - 0.012,
            y0 + back + 0.015,
            front_in + 0.014,
            z0 + 0.025,
            z1 - 0.015,
            "inside",
        )
        _box(
            m,
            ix0 + 0.012,
            ix1 - 0.012,
            front_in - 0.008,
            front + 0.003,
            z0,
            z1,
            "drawer",
        )
        for xx in (x0 + 0.245, x1 - 0.245):
            _knob(
                m,
                (xx + handle_dx, front + 0.015, (z0 + z1) / 2 + handle_dz),
                0.018,
                0.045,
                "hardware",
            )
    # Continuous vertical stiles and horizontal rails frame the drawers and lower opening.
    rail = 0.032
    _box(m, x0, x0 + rail, front_in, front, 0.07, height - top, "frame")
    _box(m, x1 - rail, x1, front_in, front, 0.07, height - top, "frame")
    _box(m, ix0, ix1, front_in, front, 0.31, 0.345, "frame")
    _box(m, ix0, ix1, front_in, front, 0.565, 0.585, "frame")
    _box(m, ix0, ix1, front_in, front, 0.79, 0.825, "frame")
    for i, (a, b, c, d, e, f, tag) in enumerate(m.boxes):
        drift = i * 0.00021
        m.box(
            a - drift,
            b + drift,
            c - drift,
            d + drift,
            e - min(0.002, e),
            f + drift,
            tag,
        )
    return m


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    l = math.sqrt(sum(v * v for v in n))
    if l < 1e-12:
        raise ValueError("degenerate dresser face")
    return tuple(v / l for v in n)


def _uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    if not (-2.5 <= u <= 129.5 and -2.5 <= v <= 257.5):
        raise ValueError(f"projection outside canvas: {(u, v)}")
    return (max(0, min(1, (u - 0.5) / 127)), max(0, min(1, (v - 0.5) / 255)))


def _finish(mesh, facing, texture):
    deg = FACING_DEGREES[facing]
    c = CENTERS[facing]
    math.radians(deg)
    rotated = mesh.transformed(degrees=deg, dx=c[0], dy=c[1])
    out = []
    for pts, tag, _ in rotated.faces:
        if (
            tag != "hardware"
            and sum(a * b for a, b in zip(_normal(pts), CAMERA)) > 0.06
        ):
            group = "top" if _normal(pts)[2] > 0.7 else "vertical"
            out.append((pts, texture[group], [_uv(p) for p in pts]))
        else:
            {
                "hardware": (42, 39, 33),
                "inside": (68, 66, 56),
                "base": (72, 70, 59),
                "shell": (143, 141, 122),
                "frame": (156, 154, 136),
                "drawer": (177, 175, 157),
                "top": (190, 188, 168),
            }.get(tag, (148, 146, 128))
            key = PREFIX + tag
            out.append((pts, key, [(0.5, 0.5)] * len(pts)))
    rotated.faces = out
    return rotated


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        tuple(values) != VALUES[name]
        or image.size != tuple(values[2:4])
        or props != PROPERTIES[name]
    ):
        raise ValueError("audited drawer source metadata mismatch")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("all four drawer source facings are required")
    for sprite in NAMES:
        v, im = source_art[sprite]
        if tuple(v) != VALUES[sprite] or im.size != VALUES[sprite][2:4]:
            raise ValueError("source set mismatch")
    textures = _images(images, source_art)
    colors = {
        "hardware": (42, 39, 33),
        "inside": (68, 66, 56),
        "base": (72, 70, 59),
        "shell": (143, 141, 122),
        "frame": (156, 154, 136),
        "drawer": (177, 175, 157),
        "top": (190, 188, 168),
    }
    for tag, color in colors.items():
        k = PREFIX + tag
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), color + (255,))
    mesh = _finish(
        _dresser(*FACING_SIZE[props["Facing"]], props["Facing"]),
        props["Facing"],
        textures[name],
    )
    mesh.faces = [
        (p, key if key.startswith(PREFIX) and key[len(PREFIX) :] in colors else key, uv)
        for p, key, uv in mesh.faces
    ]
    return (
        mesh,
        f"Light gray two-drawer cabinet with open lower cubby and supported top; {mesh.triangles()} triangles",
    )
