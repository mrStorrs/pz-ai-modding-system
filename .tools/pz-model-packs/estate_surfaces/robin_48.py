"""Finite wall-mounted panels carrying the original Ro-Miku TAB art."""

from __future__ import annotations

from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh

NAMES = {f"robin_{i}" for i in range(48, 52)}
PREFIX = "estate_robin_48_"
WALL_THICKNESS = 0.01
CAMERA_SLOPE = 0.5


def opaque_image(images, name, source):
    key = PREFIX + name + "_print"
    if key not in images:
        canvas = Image.new("RGBA", (source.width, source.height), (0, 0, 0, 255))
        canvas.paste(source.convert("RGBA"))
        channels = [
            canvas.getchannel(i).point(lambda c: round(c + 0.36 * c * (255 - c) / 255))
            for i in range(3)
        ]
        canvas = Image.merge("RGBA", (*channels, Image.new("L", canvas.size, 255)))
        images[key] = canvas
    return key


def sampled_backing(images, source_art):
    key = PREFIX + "backing"
    if key not in images:
        border = []
        for name in sorted(NAMES):
            sprite = source_art[name][1].convert("RGBA")
            for x in range(sprite.width):
                column = [sprite.getpixel((x, y)) for y in range(sprite.height)]
                opaque = [p for p in column if p[3] >= 200]
                if opaque:
                    border.extend((opaque[0], opaque[-1]))
        dark = sorted(border, key=lambda rgb: sum(rgb[:3]))[: max(1, len(border) // 4)]
        field = Image.new("RGBA", (8, 8))
        field.putdata([dark[i * (len(dark) - 1) // 63][:3] + (255,) for i in range(64)])
        images[key] = field
    return key


def source_corners(image, expansion=0.0):
    alpha = image.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value >= 128 else 0).getbbox()
    if bounds is None:
        raise ValueError("painting art has no opaque pixels")
    left, top, right, bottom = bounds
    # The art edges are the projection of a straight rectangular print.
    # Alpha bounds are pixel edges; face UVs sample their adjacent pixel centers.
    x0, y0 = float(left) - expansion, float(top) - expansion
    x1, y1 = float(right) + expansion, float(bottom) + expansion
    width = x1 - x0
    if width < 4:
        raise ValueError("painting panel is unexpectedly narrow")
    if image.info.get("facing") == "E":
        return {
            "top_right": (x1, y0),
            "top_left": (x0, y0 + width * CAMERA_SLOPE),
            "bottom_left": (x0, y1),
            "bottom_right": (x1, y1 - width * CAMERA_SLOPE),
        }
    return {
        "top_left": (x0, y0),
        "top_right": (x1, y0 + width * CAMERA_SLOPE),
        "bottom_right": (x1, y1),
        "bottom_left": (x0, y1 - width * CAMERA_SLOPE),
    }


def world_point(facing, pixel, normal_coordinate):
    u, v = pixel
    if facing == "E":
        x = normal_coordinate
        y = 1 + x - u / 64
    elif facing == "S":
        y = normal_coordinate
        x = u / 64 + y - 1
    else:
        raise ValueError(f"unsupported source facing: {facing}")
    z = (224 + 32 * (x + y) - v) / 78.383666
    return (x, y, z)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if props.get("MoveType") != "WallObject":
        raise ValueError(
            f"unexpected placement class for {name}: {props.get('MoveType')}"
        )

    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    facing = props["Facing"]
    canvas.info["facing"] = facing
    corners = source_corners(canvas)
    texture_corners = corners
    front_plane = -0.5 + WALL_THICKNESS
    back_plane = -0.5
    front = {
        key: world_point(facing, pixel, front_plane) for key, pixel in corners.items()
    }
    pair = ("robin_48", "robin_49") if facing == "E" else ("robin_50", "robin_51")
    heights = {"top": [], "bottom": []}
    for sibling in pair:
        dims, sprite = source_art[sibling]
        sprite = sprite.copy()
        sprite.info["facing"] = facing
        for corner, (u, v) in source_corners(sprite).items():
            point = world_point(facing, (u + dims[4], v + dims[5]), front_plane)
            heights[corner.split("_")[0]].append(point[2])
    front = {
        key: (x, y, sum(heights[key.split("_")[0]]) / 4)
        for key, (x, y, _) in front.items()
    }
    axis = 0 if facing == "E" else 1
    back = {
        key: tuple(back_plane if i == axis else q for i, q in enumerate(point))
        for key, point in front.items()
    }

    perimeter = ["top_left", "top_right", "bottom_right", "bottom_left"]
    print_key = opaque_image(images, name, canvas)
    backing_key = sampled_backing(images, source_art)

    def uv(corner):
        u, v = texture_corners[corner]
        return (
            (u - 0.5) / (values[6] - 1),
            (v - 0.5) / (values[7] - 1),
        )

    mesh = Mesh()
    mesh.face(
        [front[key] for key in perimeter], print_key, [uv(key) for key in perimeter]
    )
    mesh.face([back[key] for key in reversed(perimeter)], backing_key)
    for index, key in enumerate(perimeter):
        next_key = perimeter[(index + 1) % len(perimeter)]
        mesh.face([front[next_key], front[key], back[key], back[next_key]], backing_key)

    return (
        mesh,
        "Original planar Ro-Miku TAB print on a thin, opaque four-sided panel. The back contacts the renderer's audited E/S wall plane; each source grid cell owns only its own section. Hidden backing finish is sampled from the print edge.",
    )
