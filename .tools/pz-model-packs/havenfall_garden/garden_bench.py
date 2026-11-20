"""Finite HavenFall flowershop worktable with source-derived plank finish."""

import hashlib
import math

from PIL import Image
from authored_models import project_front
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = tuple(f"HavenFall-f_wallvines-02_{i}" for i in range(82, 86))
VALUES = {
    NAMES[0]: (464, 0, 95, 78, 6, 165, 128, 256),
    NAMES[1]: (464, 80, 95, 78, 28, 165, 128, 256),
    NAMES[2]: (561, 0, 95, 78, 28, 176, 128, 256),
    NAMES[3]: (464, 160, 95, 78, 6, 176, 128, 256),
}
HASHES = {
    NAMES[0]: "8ce8638aaef0ba03707c50e39c2a8888a2ccf622a3e667a3835b39493a305494",
    NAMES[1]: "359d505a9b2f17f46a17a30a2f575daaf2d1e3607899b4c8a84c35e057f7e286",
    NAMES[2]: "8ce8638aaef0ba03707c50e39c2a8888a2ccf622a3e667a3835b39493a305494",
    NAMES[3]: "359d505a9b2f17f46a17a30a2f575daaf2d1e3607899b4c8a84c35e057f7e286",
}
FACINGS = {NAMES[0]: "E", NAMES[1]: "S", NAMES[2]: "W", NAMES[3]: "N"}
PROPERTIES = {
    name: {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "table",
        "Facing": FACINGS[name],
        "GenericCraftingSurface": "true",
        "GroupName": "ESHF_flowershopwooden02",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Nails",
        "Material2": "Wood",
        "PickUpWeight": "30",
        "ScrapSize": "Small",
        "Surface": "14",
        "solidtrans": "",
    }
    for name in NAMES
}
PREFIX = "havenfall_f_wallvines02_82_"
LENGTH = 0.9866
WIDTH = 0.5259
HEIGHT = 0.4109
CENTERS = {
    "E": (-0.1382, 0.0273),
    "S": (0.0436, -0.1554),
    "W": (0.2082, 0.0273),
    "N": (0.0437, 0.1842),
}
TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}


def _material(images, key, rgb):
    name = PREFIX + key
    images.setdefault(name, Image.new("RGBA", (8, 8), tuple(rgb) + (255,)))
    return name


def _table(wood, underside, dark):
    mesh = Mesh()
    x0, x1 = -LENGTH / 2, LENGTH / 2
    y0, y1 = -WIDTH / 2, WIDTH / 2
    top = HEIGHT
    board_bottom = top - 0.035
    leg = 0.066
    lx = LENGTH / 2 - leg / 2 - 0.018
    ly = WIDTH / 2 - leg / 2 - 0.018

    for y in (-ly, ly):
        mesh.box(
            x0 + 0.012,
            x1 - 0.012,
            y - 0.030,
            y + 0.030,
            board_bottom - 0.045,
            board_bottom + 0.004,
            underside,
        )
    for x in (-lx, lx):
        mesh.box(
            x - 0.030,
            x + 0.030,
            y0 + 0.012,
            y1 - 0.012,
            board_bottom - 0.045,
            board_bottom + 0.004,
            underside,
        )

    gap = 0.004
    plank_width = (WIDTH - 2 * gap) / 3
    for index in range(3):
        low = y0 + index * (plank_width + gap)
        mesh.box(x0, x1, low, low + plank_width, board_bottom, top, wood)

    for x in (-lx, lx):
        for y in (-ly, ly):
            mesh.box(
                x - leg / 2,
                x + leg / 2,
                y - leg / 2,
                y + leg / 2,
                0,
                board_bottom + 0.002,
                underside,
            )

    rail_z0, rail_z1 = 0.105, 0.142
    for y in (-ly, ly):
        mesh.box(-lx + 0.012, lx - 0.012, y - 0.019, y + 0.019, rail_z0, rail_z1, dark)
    for x in (-lx, lx):
        mesh.box(x - 0.019, x + 0.019, -ly + 0.012, ly - 0.012, rail_z0, rail_z1, dark)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or dict(props) != PROPERTIES[name]:
        raise ValueError("Unexpected audited sprite metadata or packing")
    if hashlib.sha256(image.convert("RGBa").tobytes()).hexdigest() != HASHES[name]:
        raise ValueError("Approved source crop changed")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("The complete approved source-art map is required")
    for source_name in NAMES:
        if tuple(source_art[source_name][0]) != VALUES[source_name]:
            raise ValueError("Approved source-art packing changed")
    if source_art[name][1].tobytes() != image.tobytes():
        raise ValueError("Passed art differs from audited source")

    wood = _material(images, "wood", (160, 139, 104))
    underside = _material(images, "underside", (111, 90, 65))
    dark = _material(images, "stretcher", (111, 89, 63))
    mesh = _table(wood, underside, dark)
    cx, cy = CENTERS[props["Facing"]]
    mesh = mesh.transformed(TURNS[props["Facing"]], cx, cy, scale=0.93)
    mesh = project_front(mesh, name, values, image, images)
    mesh.faces = [
        (
            points,
            material,
            [
                (
                    min(1.0, u * image.width / (image.width - 1)),
                    min(1.0, v * image.height / (image.height - 1)),
                )
                for u, v in uv
            ]
            if material in (name, name + "_opaque")
            else uv,
        )
        for points, material, uv in mesh.faces
    ]
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "single-cell three-plank wood worktable with four legs, apron, and lower stretchers",
    )
