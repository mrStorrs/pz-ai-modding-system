"""Finite slotted garden-tool shelf with a supported lower platform."""

import hashlib

from authored_models import project_front
from furniture_templates import sampled_material
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = ("HavenFall-f_wallvines-02_88", "HavenFall-f_wallvines-02_89")
VALUES = {
    NAMES[0]: (561, 134, 93, 124, 6, 114, 128, 256),
    NAMES[1]: (658, 74, 93, 124, 31, 114, 128, 256),
}
HASHES = {
    NAMES[0]: "a4837c2189cc49e93ab93cd01ba1b461e5ebbb9df43029ccb5a85f1ab79f8a58",
    NAMES[1]: "bcdca62f93b4dc92db1a4e5f338ebe2f48969ef3005c993c1af692575a175999",
}
PROPERTIES = {
    NAMES[0]: {
        "BlocksPlacement": "",
        "ContainerCapacity": "100",
        "CustomName": "Shelves",
        "Facing": "E",
        "GroupName": "ESHF_gardentools02",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Screws",
        "MaterialType": "Wood",
        "PickUpWeight": "30",
        "ScrapSize": "Large",
        "container": "shelves",
        "solidtrans": "",
    },
    NAMES[1]: {
        "BlocksPlacement": "",
        "ContainerCapacity": "100",
        "CustomName": "Shelves",
        "Facing": "S",
        "GroupName": "ESHF_gardentools02",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Screws",
        "MaterialType": "Wood",
        "PickUpWeight": "30",
        "ScrapSize": "Large",
        "container": "shelves",
        "solidtrans": "",
    },
}
PREFIX = "havenfall_f_wallvines02_88_"
LENGTH = 1.078125
DEPTH = 0.375
HEIGHT = 0.9887264
CENTERS = {"E": (-0.234375, -0.0546875), "S": (-0.0390625, -0.25)}
TURNS = {"S": 0, "E": 270}


def _shelf(mesh, board, frame, rear):
    x0, x1 = -LENGTH / 2, LENGTH / 2
    y0, y1 = -DEPTH / 2, DEPTH / 2
    post = 0.050
    px = LENGTH / 2 - post / 2 - 0.025
    back_y = y0 + 0.045

    mesh.box(x0, x1, y0, y1, 0.0, 0.048, board)

    for x in (-px, px):
        mesh.box(
            x - post / 2,
            x + post / 2,
            back_y - post / 2,
            back_y + post / 2,
            0.034,
            HEIGHT - 0.065,
            frame,
        )

    mesh.box(x0 + 0.035, x1 - 0.035, back_y - 0.018, back_y + 0.018, 0.048, 0.355, rear)

    rail_z0, rail_z1 = 0.885, 0.930
    rail_y0, rail_y1 = back_y - 0.070, back_y + 0.070
    side_rail = 0.022
    mesh.box(
        x0 + 0.010, x1 - 0.010, rail_y0, rail_y0 + side_rail, rail_z0, rail_z1, board
    )
    mesh.box(
        x0 + 0.010, x1 - 0.010, rail_y1 - side_rail, rail_y1, rail_z0, rail_z1, board
    )
    count = 5
    slot_length = 0.065
    clear = 0.105
    total = count * slot_length + (count + 1) * clear
    if total > LENGTH - 0.04:
        raise ValueError("Top rail slots exceed the measured length")
    start = -(count * slot_length + (count - 1) * clear) / 2
    for index in range(count + 1):
        x = start - clear / 2 + index * (slot_length + clear)
        mesh.box(
            x - clear / 2, x + clear / 2, rail_y0, rail_y1, rail_z0, rail_z1, board
        )

    for x in (-px, px):
        mesh.box(
            x - post / 2,
            x + post / 2,
            back_y - post / 2,
            back_y + post / 2,
            rail_z1 - 0.010,
            HEIGHT,
            frame,
        )


def _build(board, frame, rear):
    mesh = Mesh()
    _shelf(mesh, board, frame, rear)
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

    board = sampled_material(image, images)
    frame = sampled_material(image, images, 0.76)
    rear = sampled_material(image, images, 0.88)
    mesh = _build(board, frame, rear)
    cx, cy = CENTERS[props["Facing"]]
    mesh = mesh.transformed(TURNS[props["Facing"]], cx, cy)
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
        "single-cell wooden garden-tool shelf with a floor-supported platform, low backboard, upright posts and five open top slots",
    )
