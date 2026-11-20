"""Finite plane-mounted Willowbrook wall pieces with their original face artwork."""

from hashlib import sha256
import json
from statistics import median

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from model_geometry import Mesh

from .source import SOURCE, verify_crop

OWNER = "Willowbrook Bastion!"
NAMES = tuple(SOURCE)


def store(images, label, image):
    name = (
        f"willow_{label}_{image.width}x{image.height}_"
        + sha256(image.tobytes()).hexdigest()[:16]
    )
    images[name] = image
    return name


def direction(props, image):
    if props.get("Facing") in {"S", "E"}:
        return props["Facing"]
    alpha = image.getchannel("A")
    rises = []
    for x in range(image.width):
        ys = [y for y in range(image.height) if alpha.getpixel((x, y)) >= 145]
        if len(ys) > 4:
            rises.append((x, ys[0], ys[-1]))
    if len(rises) > 5:
        i, j = len(rises) // 5, len(rises) * 4 // 5
        slope = (rises[j][1] - rises[i][1] + rises[j][2] - rises[i][2]) / max(
            1, 2 * (rises[j][0] - rises[i][0])
        )
        if slope < -0.08:
            return "E"
    return "S"


def closed_profile(image, threshold, bridge=True):
    alpha = image.getchannel("A")
    mask = alpha.point(lambda a: 255 if a >= threshold else 0)
    if bridge:
        mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    p = mask.load()
    source = alpha.load()
    for y in range(mask.height - 1):
        for x in range(mask.width - 1):
            corners = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
            a, b, c, d = tuple(p[i] > 0 for i in corners)
            if a == d and b == c and a != b:
                p[max((i for i in corners if not p[i]), key=source.__getitem__)] = 255
    profile = image.copy()
    profile.putalpha(mask)
    return profile


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    verify_crop(name, values, image)
    props = props.get("_SourceProperties", props)
    encoded = json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Willowbrook wall properties changed: {name}")
    facing = direction(props, image)
    material = store(images, "mounted_ink", finish(image, facing))
    pixels = [p[:3] for p in image.getdata() if p[3] >= 150]
    tint = tuple(round(median(channel) * 0.68) for channel in zip(*pixels))
    back = store(images, "panel_back", Image.new("RGBA", (4, 4), tint + (255,)))
    is_rigid = props.get("CustomName") != "Painting" or name.startswith("ZDWallDeco01_")
    thickness = 0.036 if is_rigid else 0.014
    threshold = 120 if not props.get("CustomName") == "Wall Light" else 95
    mask = closed_profile(image, threshold, bridge=is_rigid)
    mesh = Mesh()
    add_panel(
        mesh,
        _components(mask),
        name,
        values,
        facing,
        -0.5 + thickness,
        -0.5,
        material,
        back,
        image.size,
    )
    if not mesh.faces or mesh.triangles() > 5000:
        raise ValueError(f"Unexportable mounted piece: {name}")
    return mesh, (
        "Closed Willowbrook wall-mounted decorative panel"
        if is_rigid
        else "Finite Willowbrook wall print with the selected source artwork"
    )
