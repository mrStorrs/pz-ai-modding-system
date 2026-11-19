"""Measured four-tier sloped-frame metal racks with raised end handles."""

import hashlib
from PIL import Image
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"furniture_storage_ddd_01_30", "furniture_storage_ddd_01_31"}

SOURCE = {
    "furniture_storage_ddd_01_30": {
        "values": [347, 674, 103, 195, 6, 53, 128, 256],
        "sha256": "e2c041eda51f7453b45c455edfb843d6df65072bd5b04866e575a502243dc912",
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "20",
            "CustomName": "Shelf",
            "Facing": "E",
            "GroupName": "Dirkies Sloped Metal",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "Screws",
            "Material3": "MetalBars",
            "PickUpWeight": "20",
            "ScrapSize": "Small",
            "container": "shelves",
            "solidtrans": "",
        },
    },
    "furniture_storage_ddd_01_31": {
        "values": [128, 491, 108, 195, 18, 53, 128, 256],
        "sha256": "bd447977fbf2ccc31738c0a6abbec543760c63ad1c61661a0f46e1353444b423",
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "20",
            "CustomName": "Shelf",
            "Facing": "S",
            "GroupName": "Dirkies Sloped Metal",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "Screws",
            "Material3": "MetalBars",
            "PickUpWeight": "20",
            "ScrapSize": "Small",
            "container": "shelves",
            "solidtrans": "",
        },
    },
}
FRAME = {
    "floor_A_x": -0.40234375000000344,
    "floor_A_y": -0.42122395833333226,
    "floor_B_x": 0.47265624999999833,
    "floor_B_y": -0.45703125000000155,
    "floor_C_x": 0.4380859375000039,
    "floor_C_y": 0.2843098958333323,
    "floor_D_x": -0.4134765624999993,
    "floor_D_y": 0.28274739583332886,
    "top_left": -0.39863281249999943,
    "top_right": 0.44589843750000063,
    "top_back": -0.4342447916666679,
    "top_front": 0.014973958333333426,
    "height": 1.8199742022783176,
    "east_dx": -0.012369791666663105,
    "east_dy": 0.04687500000000283,
}
LEVELS = (1.755, 1.3375, 0.805, 0.3125)


def _post(mesh, bottom, top, material, half=0.0125):
    rings = [
        [
            (x - half, y - half, z),
            (x + half, y - half, z),
            (x + half, y + half, z),
            (x - half, y + half, z),
        ]
        for (x, y, z) in (bottom, top)
    ]
    low, high = rings
    mesh.face(low[::-1], material)
    mesh.face(high, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([low[i], low[j], high[j], high[i]], material)


def _corners(z):
    result = {}
    f = z / FRAME["height"]
    for label in "ABCD":
        tx = FRAME["top_left" if label in "AD" else "top_right"]
        ty = FRAME["top_back" if label in "AB" else "top_front"]
        bx = FRAME["floor_" + label + "_x"]
        by = FRAME["floor_" + label + "_y"]
        result[label] = (bx + (tx - bx) * f, by + (ty - by) * f, z)
    return result


def _plate(mesh, corners, z, material, thickness=0.025):
    top = [corners[label] for label in "ABCD"]
    bottom = [(x, y, z - thickness) for x, y, _ in top]
    mesh.face(bottom[::-1], material)
    mesh.face(top, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _paint(image, frame=False):
    colors = [
        p[:3]
        for p in image.getdata()
        if p[3] >= 200
        and (70 < min(p[:3]) and max(p[:3]) < 185 if frame else min(p[:3]) >= 180)
    ]
    if not colors:
        raise ValueError("Source metal finish samples missing")
    return tuple(sorted(p[c] for p in colors)[len(colors) // 2] for c in range(3))


def _own_finish(key, pixel):
    if "post" in key or "handle" in key:
        return max(pixel[:3]) < 205
    return True


def _build(name, values, image, images):
    mesh = Mesh()
    top = _corners(FRAME["height"])
    bottom = _corners(0)
    rgb = _paint(image)
    frame_rgb = _paint(image, frame=True)
    prefix = "community_sloped_shelves_" + name.rsplit("_", 1)[1] + "_"
    plate = prefix + "plates"
    images[plate] = Image.new("RGBA", (8, 8), rgb + (255,))
    for label in "ABCD":
        key = prefix + "post_part_" + label
        images[key] = Image.new("RGBA", (8, 8), frame_rgb + (255,))
        _post(mesh, bottom[label], top[label], key)
    for z in LEVELS:
        _plate(mesh, _corners(z), z, plate)
    for index, (a, b) in enumerate((("A", "D"), ("B", "C"))):
        key = prefix + "handle_part_" + str(index)
        images[key] = Image.new("RGBA", (8, 8), frame_rgb + (255,))
        x = top[a][0]
        y0, y1 = top[a][1], top[b][1]
        mesh.box(
            x - 0.0125,
            x + 0.0125,
            y0 - 0.002,
            y1 + 0.002,
            FRAME["height"] - 0.025,
            FRAME["height"] - 0.002,
            key,
        )
    if name.endswith("_30"):
        mesh = mesh.transformed(270, dx=FRAME["east_dx"], dy=FRAME["east_dy"])
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    finish_source_surfaces(
        mesh, canvas, images, prefix + "finish_", accept_source_pixel=_own_finish
    )
    return (
        mesh,
        "Four measured finite metal shelves supported by four splayed uprights, with two raised open end handles and actual floor feet",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original != SOURCE[name]["properties"]:
        raise ValueError("Sloped-shelf source properties changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both measured source facings are required")
    for other in NAMES:
        v, im = source_art[other]
        record = SOURCE[other]
        if (
            list(v) != record["values"]
            or hashlib.sha256(im.tobytes()).hexdigest() != record["sha256"]
        ):
            raise ValueError("Sloped-shelf source pixels/packing changed")
    if (
        list(values) != SOURCE[name]["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["sha256"]
    ):
        raise ValueError("Sloped-shelf source argument changed")
    return _build(name, values, image, images)
