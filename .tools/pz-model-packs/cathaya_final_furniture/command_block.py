"""Finite command-block model with source-exact printed cube faces."""

import hashlib
import json
import random
from collections import Counter

from PIL import Image
from model_geometry import Mesh
from authored_models import project_front

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_36", "cathaya_furniture_03_37"}
PREFIX = "cathaya_command_block_"
VALUES = {
    "cathaya_furniture_03_36": (254, 107, 112, 124, 7, 129, 128, 256),
    "cathaya_furniture_03_37": (234, 233, 112, 124, 7, 129, 128, 256),
}
HASHES = {
    "cathaya_furniture_03_36": "1d07da97e7bf22db4a3bddcaa18aa92b73a2d1b61c15fab2a5b0581f90522cd6",
    "cathaya_furniture_03_37": "053c0515163f66dfd90de848cba61fcea4b5f207c871b2672b0fb7c5c03f9316",
}
PROPS = {
    name: {
        "BedType": "goodBed",
        "BlocksPlacement": "",
        "CanBreak": "",
        "ContainerCapacity": "100",
        "ContainerPosition": "Low",
        "CustomName": "block",
        "Facing": facing,
        "Freezer": "",
        "FreezerCapacity": "50",
        "GroupName": "command",
        "IsLow": "",
        "IsMoveAble": "",
        "IsStackable": "",
        "IsTable": "",
        "IsTrashCan": "",
        "ItemHeight": "30",
        "LightRadius": "100",
        "PickUpWeight": "400",
        "ScrapUseSkill": "",
        "ScrapUseTool": "",
        "Surface": "30",
        "bed": "",
        "container": "crate",
        "fuelAmount": "1000",
        "lightB": "1",
        "lightG": "1",
        "lightR": "255",
        "lightswitch": "",
        "solidtrans": "",
        "water": "",
        "waterAmount": "6324",
        "waterMaxAmount": "6324",
    }
    for name, facing in (
        ("cathaya_furniture_03_36", "S"),
        ("cathaya_furniture_03_37", "E"),
    )
}
FULL = (0, 0, 128, 256, 0, 0, 128, 256)
ROTATION = {"S": 0, "E": 270}


def source_canvas(values, image):
    canvas = Image.new("RGBA", (values[-2], values[-1]))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def signed_volume(mesh):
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


def validate_closed(mesh):
    directed = Counter()
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            a = tuple(round(q, 7) for q in a)
            b = tuple(round(q, 7) for q in b)
            directed[a, b] += 1
    undirected = Counter()
    for a, b in directed:
        undirected[tuple(sorted((a, b)))] += directed[a, b]
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError("Command block must be a closed outward shell")
    if signed_volume(mesh) <= 0:
        raise ValueError("Command block has non-positive signed volume")


def brown_sample(canvas):
    samples = [
        pixel[:3]
        for pixel in canvas.getdata()
        if pixel[3] > 200
        and pixel[0] > pixel[1] > pixel[2]
        and 35 <= pixel[2] <= 115
        and 45 <= pixel[1] <= 165
        and pixel[0] - pixel[2] >= 35
    ]
    if not samples:
        raise ValueError("No opaque brown block surface pixels were found")
    return tuple(sorted(channel)[len(samples) // 2] for channel in zip(*samples))


def mottled_body_texture(source_art):
    samples = []
    for name in sorted(NAMES):
        values, image = source_art[name]
        canvas = source_canvas(values, image)
        samples.extend(
            pixel[:3]
            for pixel in canvas.getdata()
            if pixel[3] > 200
            and pixel[0] > pixel[1] > pixel[2]
            and 35 <= pixel[2] <= 115
            and 45 <= pixel[1] <= 165
            and 70 <= pixel[0] <= 220
            and 15 <= pixel[0] - pixel[1] <= 80
            and 5 <= pixel[1] - pixel[2] <= 75
        )
    if not samples:
        raise ValueError("No sampled brown surface palette for unseen faces")
    rng = random.Random(303736)
    size = 48
    seeds = [
        (rng.randrange(size), rng.randrange(size), rng.choice(samples))
        for _ in range(48)
    ]
    swatch = Image.new("RGBA", (size, size))
    for y in range(size):
        for x in range(size):
            _, _, color = min(
                seeds, key=lambda seed: (seed[0] - x) ** 2 + (seed[1] - y) ** 2
            )
            swatch.putpixel((x, y), color + (255,))
    return swatch


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        tuple(values) != VALUES[name]
        or props != PROPS[name]
        or source_hash(values, image) != HASHES[name]
    ):
        raise ValueError(f"{name}: source metadata or artwork changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("both original command-block orientations are required")

    canvas = source_canvas(values, image)
    prefix = PREFIX + name + "_"
    body_key, print_key = PREFIX + "body", prefix + "print"
    brown = brown_sample(canvas)
    if body_key not in images:
        images[body_key] = mottled_body_texture(source_art)
    projection = Image.new("RGBA", (128, 256), brown + (255,))
    projection.alpha_composite(canvas)
    images[print_key] = projection

    # Source silhouette fits a near-cubic 0.875 m block with its base on the floor.
    block = Mesh()
    block.box(-0.4375, 0.4375, -0.4375, 0.4375, 0.0, 0.869, body_key)
    block.faces = [
        (points, material, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for points, material, _ in block.faces
    ]
    block = block.transformed(degrees=ROTATION[props["Facing"]])
    block = block.transformed(dx=0.0078125, dy=0.0234375)
    block = project_front(block, print_key, FULL, projection)
    validate_closed(block)
    if block.triangles() > 5000:
        raise ValueError(f"{name}: exceeded 5000 triangle budget")
    return (
        block,
        "Near-cubic solid command block with source-aligned top and side control-panel prints and sampled brown body finish",
    )
