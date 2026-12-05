"""Build the Estate 39 Ro-Miku VAX-A workstation and its three canisters."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = next(
    parent
    for parent in Path(__file__).resolve().parents
    if (parent / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture_light01_56": "E", "robin_furniture_light01_57": "S"}
GROUP = "Ro-Miku VAX-A"
CUSTOM = "Dec"
SURFACE = 34
SUPPORT_Z = SURFACE / 96 * 2.4494896
K = 78.383666
PREFIX = "estate_vax_a_"
S_MIRROR_X = -0.015625
S_MIRROR_Y = 0.015625
RING_SEGMENTS = 10
FIT_DX = -0.02
FIT_DY = -0.02
FIT_Z = 0.97
SOURCE_EXPOSURE = 1.06


def _canvas(values, image):
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing/canvas: {values}")
    full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def _opaque(source):
    pixels = np.asarray(source.convert("RGBA")).copy()
    alpha = pixels[:, :, 3]
    known = alpha > 0
    height, width = known.shape
    owner = np.full((height, width), -1, dtype=np.int32)
    flat = owner.ravel()
    queue = []
    for index in np.flatnonzero(known):
        flat[index] = index
        queue.append(index)
    head = 0
    while head < len(queue):
        index = queue[head]
        head += 1
        y, x = divmod(index, width)
        source_index = flat[index]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width:
                neighbor = ny * width + nx
                if flat[neighbor] < 0:
                    flat[neighbor] = source_index
                    queue.append(neighbor)
    empty = ~known
    pixels[empty, :3] = pixels.reshape((-1, 4))[owner[empty], :3]
    pixels[:, :, :3] = np.clip(
        np.rint(pixels[:, :, :3].astype(np.float32) * SOURCE_EXPOSURE), 0, 255
    ).astype(np.uint8)
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def _palette(source_art):
    samples = np.concatenate(
        [
            np.asarray(image.convert("RGBA"))[
                np.asarray(image.convert("RGBA"))[:, :, 3] >= 200, :3
            ]
            for name in sorted(NAMES)
            for _, image in (source_art[name],)
        ],
        axis=0,
    ).astype(np.int16)
    red, green, blue = samples.T
    masks = {
        "case": (red > 135)
        & (green > 135)
        & (blue > 135)
        & (np.max(samples, axis=1) - np.min(samples, axis=1) < 25),
        "screen": (red < 100) & (green < 105) & (blue < 110),
        "aqua": (green > red + 20) & (blue > red + 20) & (blue > 105),
        "gold": (red > 110) & (green > 65) & (green < 175) & (blue < 100),
        "wood": (red > green + 18) & (green > blue + 20) & (red < 205),
        "dark": (red < 105) & (green < 105) & (blue < 105),
    }
    result = {}
    for key, mask in masks.items():
        if not np.any(mask):
            raise ValueError(f"No source pixels for {key}")
        result[key] = tuple(np.median(samples[mask], axis=0).round().astype(int))
    return result


def _solid(images, key, rgb, size=(8, 8), alpha=255):
    if key not in images:
        images[key] = Image.new("RGBA", size, tuple(map(int, rgb)) + (int(alpha),))
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _source_uv(point):
    u, v = _project(point)
    if not (-0.5 <= u <= 128.5 and -0.5 <= v <= 256.5):
        raise ValueError(f"Source UV outside the 128x256 canvas: {(u, v)}")
    return (u - 0.5) / 127, (v - 0.5) / 255


def _face(mesh, points, material, source=False, reverse=False):
    points = list(points)
    if reverse:
        points.reverse()
    uv = [_source_uv(point) for point in points] if source else None
    mesh.face(points, material, uv)


def _outline(x0, x1, y0, y1, bevel, z):
    return [
        (x0 + bevel, y0, z),
        (x1 - bevel, y0, z),
        (x1, y0 + bevel, z),
        (x1, y1 - bevel, z),
        (x1 - bevel, y1, z),
        (x0 + bevel, y1, z),
        (x0, y1 - bevel, z),
        (x0, y0 + bevel, z),
    ]


def _prism(
    mesh,
    bounds,
    bevel,
    side,
    top,
    bottom,
    top_source=False,
    side_source=False,
    x_front=None,
    x_back=None,
    x_front_source=False,
    x_back_source=False,
):
    x0, x1, y0, y1, z0, z1 = bounds
    lower = _outline(x0, x1, y0, y1, bevel, z0)
    upper = _outline(x0, x1, y0, y1, bevel, z1)
    _face(mesh, reversed(lower), bottom)
    _face(mesh, upper, top, source=top_source)
    for index in range(len(lower)):
        following = (index + 1) % len(lower)
        material = side
        source = side_source
        if index == 2 and x_front is not None:
            material, source = x_front, x_front_source
        elif index == 6 and x_back is not None:
            material, source = x_back, x_back_source
        _face(
            mesh,
            (lower[index], lower[following], upper[following], upper[index]),
            material,
            source=source,
        )


def _cylinder(
    mesh,
    center,
    radius,
    z0,
    z1,
    side,
    bottom,
    top,
    sides=RING_SEGMENTS,
    top_source=False,
):
    x, y = center
    lower = [
        (
            x + radius * math.cos(index * math.tau / sides),
            y + radius * math.sin(index * math.tau / sides),
            z0,
        )
        for index in range(sides)
    ]
    upper = [(px, py, z1) for px, py, _ in lower]
    _face(mesh, reversed(lower), bottom)
    _face(mesh, upper, top, source=top_source)
    for index in range(sides):
        following = (index + 1) % sides
        _face(
            mesh, (lower[index], lower[following], upper[following], upper[index]), side
        )


def _bottle(mesh, center, bottom_z, materials):
    x, y = center
    rings = [
        (bottom_z, 0.025),
        (bottom_z + 0.018, 0.027),
        (bottom_z + 0.105, 0.027),
        (bottom_z + 0.120, 0.019),
        (bottom_z + 0.138, 0.019),
    ]
    circles = [
        [
            (
                x + radius * math.cos(index * math.tau / RING_SEGMENTS),
                y + radius * math.sin(index * math.tau / RING_SEGMENTS),
                z,
            )
            for index in range(RING_SEGMENTS)
        ]
        for z, radius in rings
    ]
    _face(mesh, reversed(circles[0]), materials["aqua"])
    _face(mesh, circles[-1], materials["gold"])
    for row in range(len(circles) - 1):
        material = materials["aqua"]
        for index in range(RING_SEGMENTS):
            following = (index + 1) % RING_SEGMENTS
            _face(
                mesh,
                (
                    circles[row][index],
                    circles[row][following],
                    circles[row + 1][following],
                    circles[row + 1][index],
                ),
                material,
            )
    _cylinder(
        mesh,
        center,
        0.021,
        bottom_z + 0.135,
        bottom_z + 0.157,
        materials["gold"],
        materials["gold"],
        materials["gold"],
        sides=12,
    )


def _panel_x(mesh, x, y0, y1, z0, z1, material, source=False, reverse=False):
    points = [(x, y1, z0), (x, y1, z1), (x, y0, z1), (x, y0, z0)]
    _face(mesh, points, material, source=source, reverse=reverse)


def _box_x(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    bevel,
    side,
    front,
    back,
    front_source=False,
    side_source=False,
):
    _prism(
        mesh,
        (x0, x1, y0, y1, z0, z1),
        bevel,
        side,
        side,
        back,
        side_source=side_source,
        x_front=front,
        x_back=back,
        x_front_source=front_source,
    )


def _canonical(images, name, values, image, palette):
    source_key = PREFIX + name + "_source"
    if source_key not in images:
        images[source_key] = _opaque(_canvas(values, image))
    source = source_key
    # Use the largest contiguous patch of the original housing finish on unseen panels.
    pixels = np.asarray(image.convert("RGBA"))
    rgb = pixels[:, :, :3].astype(np.int16)
    mask = (pixels[:, :, 3] >= 220) & (rgb.min(axis=2) > 110) & (np.ptp(rgb, axis=2) < 28)
    side = 6
    counts = np.lib.stride_tricks.sliding_window_view(mask, (side, side)).sum(axis=(-1, -2))
    y, x = np.unravel_index(counts.argmax(), counts.shape)
    sample = rgb[y:y + side, x:x + side].copy()
    sample[~mask[y:y + side, x:x + side]] = palette["case"]
    case_side = PREFIX + name + "_case_finish"
    images[case_side] = Image.fromarray((sample * 0.86).astype(np.uint8)).convert("RGBA")
    bezel = _solid(images, PREFIX + "screen_bezel", palette["aqua"])
    screen = _solid(images, PREFIX + "screen_glass", palette["screen"])
    aqua = _solid(images, PREFIX + "vessel_aqua", palette["aqua"])
    gold = _solid(images, PREFIX + "vessel_caps", palette["gold"])
    wood = _solid(images, PREFIX + "tray_wood", palette["wood"])
    dark = _solid(images, PREFIX + "controls_dark", palette["dark"])
    cyan = _solid(images, PREFIX + "controls_aqua", palette["aqua"])
    materials = {"aqua": aqua, "gold": gold}
    mesh = Mesh()

    # Tower and lower chassis are a single supported housing with actual top and side planes.
    _prism(
        mesh,
        (-0.428, -0.070, -0.389, 0.095, SUPPORT_Z, 1.3344),
        0.012,
        source,
        source,
        case_side,
        top_source=True,
        side_source=True,
    )

    # A boxed CRT housing projects behind the integrated screen face.
    _prism(
        mesh,
        (-0.190, -0.075, -0.420, -0.115, 1.055, 1.320),
        0.010,
        case_side,
        source,
        case_side,
        top_source=True,
        side_source=True,
    )
    screen_y0, screen_y1 = -0.394, -0.143
    screen_z0, screen_z1 = 1.109, 1.299
    _box_x(
        mesh,
        -0.076,
        -0.052,
        screen_y0 - 0.022,
        screen_y1 + 0.022,
        screen_z0 - 0.022,
        screen_z1 + 0.022,
        0.004,
        bezel,
        bezel,
        case_side,
        side_source=False,
    )
    _box_x(
        mesh,
        -0.061,
        -0.043,
        screen_y0,
        screen_y1,
        screen_z0,
        screen_z1,
        0.002,
        screen,
        source,
        screen,
        front_source=True,
    )

    # Keyboard/control deck extends from the housing and retains its sampled face finish.
    _prism(
        mesh,
        (-0.083, 0.144, -0.180, 0.180, SUPPORT_Z, 1.070),
        0.010,
        source,
        source,
        case_side,
        top_source=True,
        side_source=True,
    )
    _cylinder(mesh, (0.028, 0.000), 0.043, 1.070, 1.083, dark, dark, dark, sides=16)
    _cylinder(mesh, (0.028, 0.000), 0.028, 1.082, 1.092, cyan, dark, cyan, sides=16)
    for index in range(5):
        y = 0.137 - index * 0.033
        _prism(
            mesh,
            (0.134, 0.147, y - 0.010, y + 0.010, 0.955, 1.034),
            0.003,
            cyan,
            cyan,
            dark,
        )

    # The source rack has two staggered rows of three blue sample vessels.
    tray_top = SUPPORT_Z + 0.038
    _prism(
        mesh,
        (-0.365, 0.043, 0.215, 0.445, SUPPORT_Z, tray_top),
        0.009,
        wood,
        source,
        wood,
        top_source=True,
        side_source=True,
    )
    for row in range(2):
        for column in range(3):
            x = -0.306 + column * 0.116 + row * 0.028
            y = 0.281 + row * 0.095
            _bottle(mesh, (x, y), tray_top - 0.001, materials)

    return mesh


def _s_point(point):
    x, y, z = point
    return y + S_MIRROR_X, x + S_MIRROR_Y, z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    expected = {
        "Facing": facing,
        "GroupName": GROUP,
        "CustomName": CUSTOM,
        "Surface": str(SURFACE),
    }
    for key, value in expected.items():
        if props.get(key) != value:
            raise ValueError(f"Unexpected {key} for {name}: {props}")
    for key in ("BlocksPlacement", "IsMoveAble", "IsSurfaceOffset", "IsTableTop"):
        if key not in props:
            raise ValueError(f"Missing original property {key}: {name}")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("Both source facings are required")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected original canvas for {name}: {values}")
    palette = _palette(source_art)
    mesh = _canonical(images, name, values, image, palette)
    fitted = Mesh()
    source_material = PREFIX + name + "_source"
    for points, material, uv in mesh.faces:
        mapped = [
            (
                x + FIT_DX,
                y + FIT_DY,
                SUPPORT_Z + (z - SUPPORT_Z) * FIT_Z,
            )
            for x, y, z in points
        ]
        if material == source_material:
            a, b, c = np.asarray(mapped[:3])
            normal = np.cross(b - a, c - a)
            observed = normal @ (0.6123724, 0.6123724, 0.5) > 0
            if observed:
                uv = [_source_uv(point) for point in mapped]
            else:
                corner = np.asarray(points).mean(axis=0)
                material = PREFIX + (
                    "tray_wood"
                    if corner[1] > 0.19 and corner[2] < SUPPORT_Z + 0.05
                    else name + "_case_finish"
                )
                uv = None
        fitted.face(mapped, material, uv)
    mesh = fitted
    mesh.smooth(
        (
            PREFIX + name + "_case_finish",
            PREFIX + "screen_bezel",
            PREFIX + "screen_glass",
            PREFIX + "vessel_aqua",
            PREFIX + "vessel_caps",
            PREFIX + "controls_dark",
            PREFIX + "controls_aqua",
        )
    )
    if facing == "S":
        reflected = Mesh()
        for face_index, (points, material, uv) in enumerate(mesh.faces):
            mapped = [_s_point(point) for point in reversed(points)]
            if material in (PREFIX + name + "_source",):
                uv = [_source_uv(point) for point in mapped]
            else:
                uv = list(reversed(uv))
            normals = mesh.face_normals.get(face_index)
            if normals is not None:
                normals = [
                    (normal[1], normal[0], normal[2]) for normal in reversed(normals)
                ]
            reflected.face(mapped, material, uv, normals)
        mesh = reflected
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    description = (
        f"{facing}-facing supported VAX-A workstation: closed white tower and keyboard/control deck, "
        f"recessed dark screen, six capped aqua vessels on a finite tray; Surface34 base "
        f"Z={SUPPORT_Z:.9f}; {mesh.triangles()} triangles"
    )
    return mesh, description
