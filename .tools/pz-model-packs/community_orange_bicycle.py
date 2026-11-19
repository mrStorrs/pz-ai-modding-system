"""Build source-fit orange bicycle sections from real wheel/frame geometry."""

import math
import hashlib
from pathlib import Path
import sys
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from mesh_clip import partition

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = (
    "DylansGardenStuff01_48",
    "DylansGardenStuff01_49",
    "DylansGardenStuff01_50",
    "DylansGardenStuff01_51",
)
K = 78.383666
SPOKE_PHASE = 0.0
GRID = {"S": ((0, 0), (0, 1)), "E": ((0, 0), (1, 0))}
ROTATION = {"S": 0, "E": 270}


def _sampled_palette(source_art):
    pixels = []
    for name in NAMES:
        image = source_art[name][1]
        pixels.extend(px for px in image.getdata() if px[3] >= 128)
    gold = [
        px[:3]
        for px in pixels
        if px[0] > 70 and px[1] > 55 and px[0] > px[1] * 1.12 and px[2] < 95
    ]
    silver = [
        px[:3]
        for px in pixels
        if max(px[:3]) - min(px[:3]) <= 18 and 88 <= sum(px[:3]) // 3 <= 185
    ]
    rubber = [
        px[:3]
        for px in pixels
        if max(px[:3]) - min(px[:3]) <= 16 and 10 <= sum(px[:3]) // 3 <= 48
    ]

    def median_color(rows):
        if not rows:
            raise ValueError("Missing measured bicycle coating")
        return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*rows))

    palette = {
        "frame": tuple(min(255, round(c * 1.30)) for c in median_color(gold)),
        "metal": tuple(min(255, round(c * 1.25)) for c in median_color(silver)),
        "rubber": median_color(rubber),
        "dark": (22, 22, 23),
        "fork": (36, 36, 37),
        "tire_side": (44, 44, 44),
        "frame_highlight": (151, 123, 59),
    }
    return palette


def _material(images, name, color):
    key = "community_orange_bicycle_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (1, 1), tuple(color) + (255,))
    return key


def _tube(mesh, a, b, radius, material, sides=8):
    part = Mesh()
    part.segment(a, b, radius, material, sides)
    mesh.add(part)


def _wheel_torus(mesh, center, radius, tube, material, sides=24, rings=6, axle_shift=0):
    part = Mesh()
    part.torus(0, 0, 0, radius, tube, material, sides, rings)
    cx, cy, cz = center
    # Maps a horizontal construction torus into a vertical YZ wheel plane.
    for points, key, uv in part.faces:
        mesh.face(
            [(cx + v[2] + axle_shift, cy + v[0], cz + v[1]) for v in points], key, uv
        )


def _wheel(mesh, center, mats):
    face_start = len(mesh.faces)
    x, y, z = center
    _wheel_torus(mesh, center, 0.260, 0.020, mats["rubber"], 32, 8)
    for i in range(face_start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        if abs(sum(p[0] - x for p in ps) / len(ps)) > 0.012:
            mesh.faces[i] = (ps, mats["tire_side"], uv)
    for side in (-1, 1):
        _wheel_torus(mesh, (x + side * 0.009, y, z), 0.236, 0.008, mats["metal"], 28, 6)
    _tube(mesh, (x - 0.043, y, z), (x + 0.043, y, z), 0.013, mats["metal"], 10)
    for side in (-1, 1):
        flange_x = x + side * 0.018
        _tube(
            mesh,
            (flange_x - 0.004, y, z),
            (flange_x + 0.004, y, z),
            0.027,
            mats["metal"],
            12,
        )
    spoke_count = 32
    for side in (-1, 1):
        sx = x + side * 0.015
        for index in range(spoke_count):
            angle = index * math.tau / spoke_count + SPOKE_PHASE
            offset = 0.14 if index % 2 else -0.14
            start = (sx, y + 0.024 * math.cos(angle), z + 0.024 * math.sin(angle))
            end = (
                sx,
                y + 0.236 * math.cos(angle + offset),
                z + 0.236 * math.sin(angle + offset),
            )
            _tube(mesh, start, end, 0.005, mats["metal"], 4)

    for i in range(face_start, len(mesh.faces)):
        ps, k, uv = mesh.faces[i]
        mesh.faces[i] = (
            [
                (x + (a - x) * 1.2, y + (b - y) * 1.2, z + (c - z) * 1.2)
                for a, b, c in ps
            ],
            k,
            uv,
        )


def _saddle(mesh, center, mats):
    x, y, z = center
    outline = [
        (-0.060, -0.10),
        (0.060, -0.10),
        (0.043, 0.035),
        (0.024, 0.095),
        (-0.024, 0.095),
        (-0.043, 0.035),
    ]
    lower = [(x + dx, y + dy, z - 0.014) for dx, dy in outline]
    upper = [(x + dx * 0.96, y + dy, z + 0.014) for dx, dy in outline]
    mesh.face(list(reversed(lower)), mats["dark"])
    mesh.face(upper, mats["dark"])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], mats["dark"])


def _whole_bicycle(palette, images):
    mats = {key: _material(images, key, color) for key, color in palette.items()}
    m = Mesh()
    front_y = 1.06
    head_y, head_low, head_high = 0.76, 0.70, 0.88
    bar_y, bar_z = 0.84, 0.97
    rear = (0.08, -0.08, 0.336)
    front = (0.08, front_y, 0.336)
    _wheel(m, rear, mats)
    _wheel(m, front, mats)
    rear_y, rear_z = rear[1], rear[2]
    front_y, front_z = front[1], front[2]
    crank_y, crank_z = 0.42, 0.365
    seat_y, seat_z = 0.305, 0.69
    center_x = 0.08
    _tube(
        m,
        (center_x, seat_y, seat_z),
        (center_x, crank_y, crank_z),
        0.027,
        mats["frame"],
        8,
    )
    _tube(
        m,
        (center_x, seat_y, seat_z),
        (center_x, head_y, head_high),
        0.027,
        mats["frame"],
        8,
    )
    _tube(
        m,
        (center_x, crank_y, crank_z),
        (center_x, head_y + 0.08, head_low),
        0.027,
        mats["frame"],
        8,
    )
    for side in (-1, 1):
        inner = center_x + side * 0.022
        outer = center_x + side * 0.054
        rear_axle = (outer, rear_y, rear_z)
        chain_knee = (outer, 0.33, crank_z)
        seat_knee = (outer, seat_y - 0.08, seat_z - 0.04)
        _tube(m, (inner, crank_y, crank_z), chain_knee, 0.018, mats["frame"], 7)
        _tube(m, chain_knee, rear_axle, 0.018, mats["frame"], 7)
        _tube(m, (inner, seat_y, seat_z), seat_knee, 0.018, mats["frame"], 7)
        _tube(m, seat_knee, rear_axle, 0.018, mats["frame"], 7)
        fork_knee = (outer, 0.88, 0.65)
        fork_middle = (outer, (head_y + 0.08 + front_y) / 2, (head_low + front_z) / 2)
        _tube(m, (inner, head_y + 0.08, head_low), fork_knee, 0.019, mats["fork"], 7)
        _tube(m, fork_knee, fork_middle, 0.019, mats["fork"], 7)
        _tube(m, fork_middle, (outer, front_y, front_z), 0.014, mats["metal"], 7)
        _tube(
            m,
            (inner, head_y, head_high),
            (inner, head_y + 0.08, head_low),
            0.018,
            mats["fork"],
            7,
        )
    _tube(m, (center_x, seat_y, seat_z), (center_x, 0.22, 0.92), 0.012, mats["dark"], 8)
    _saddle(m, (center_x, 0.22, 0.93), mats)
    _tube(
        m,
        (center_x, head_y, head_high),
        (center_x, bar_y, bar_z),
        0.012,
        mats["metal"],
        8,
    )
    _tube(
        m,
        (center_x - 0.19, bar_y, bar_z),
        (center_x + 0.19, bar_y, bar_z),
        0.009,
        mats["dark"],
        8,
    )
    for side in (-1, 1):
        sx = center_x + side * 0.18
        _tube(
            m,
            (sx, bar_y, bar_z),
            (sx, bar_y + 0.04, bar_z + 0.01),
            0.014,
            mats["dark"],
            8,
        )
        _tube(
            m,
            (center_x + side * 0.12, bar_y, bar_z),
            (center_x + side * 0.11, bar_y - 0.03, bar_z - 0.08),
            0.005,
            mats["metal"],
            6,
        )
    _tube(
        m,
        (center_x - 0.045, crank_y, crank_z),
        (center_x + 0.045, crank_y, crank_z),
        0.014,
        mats["metal"],
        10,
    )
    _wheel_torus(
        m,
        (center_x, crank_y, crank_z),
        0.080,
        0.004,
        mats["metal"],
        18,
        4,
        axle_shift=0.042,
    )
    _tube(
        m,
        (center_x + 0.042, crank_y - 0.13, crank_z - 0.04),
        (center_x + 0.042, crank_y + 0.13, crank_z + 0.04),
        0.006,
        mats["dark"],
        6,
    )
    _tube(
        m,
        (center_x - 0.042, crank_y + 0.13, crank_z + 0.04),
        (center_x - 0.042, crank_y - 0.13, crank_z - 0.04),
        0.006,
        mats["dark"],
        6,
    )
    for side, dy, dz in ((1, -0.13, -0.04), (-1, 0.13, 0.04)):
        px = center_x + side * 0.045
        py = crank_y + dy
        pz = crank_z + dz
        _tube(m, (px - 0.035, py, pz), (px + 0.035, py, pz), 0.010, mats["dark"], 6)
    drive_x = center_x + 0.042
    _tube(
        m,
        (center_x + 0.036, rear_y, rear_z),
        (center_x + 0.048, rear_y, rear_z),
        0.035,
        mats["metal"],
        12,
    )
    for sign in (-1, 1):
        _tube(
            m,
            (drive_x, rear_y + 0.027, rear_z + sign * 0.014),
            (drive_x, crank_y - 0.060, crank_z + sign * 0.054),
            0.003,
            mats["dark"],
            5,
        )
    # The bridge clears the tire; side arms connect its actual mounts to the rim pads.
    brake_z = rear_z + 0.22
    for wheel_y, is_front in ((rear_y, False), (front_y, True)):
        if is_front:
            mount_y = 0.95 + (0.88 - 0.95) * (brake_z - 0.518) / (0.65 - 0.518)
            pad_y = wheel_y - math.sqrt((0.236 * 1.2) ** 2 - 0.22**2)
        else:
            mount_y = rear_y + (0.225 - rear_y) * (brake_z - rear_z) / (0.65 - rear_z)
            pad_y = wheel_y + math.sqrt((0.236 * 1.2) ** 2 - 0.22**2)
        arch_z = rear_z + math.sqrt(0.336**2 - (mount_y - wheel_y) ** 2) + 0.017
        _tube(
            m,
            (center_x - 0.065, mount_y, arch_z),
            (center_x + 0.065, mount_y, arch_z),
            0.007,
            mats["fork"],
            6,
        )
        for side in (-1, 1):
            mount = (center_x + side * 0.065, mount_y, brake_z)
            _tube(m, mount, (mount[0], mount[1], arch_z), 0.007, mats["fork"], 6)
            pad = (center_x + side * 0.024, pad_y, brake_z)
            _tube(m, mount, pad, 0.006, mats["metal"], 6)
            _tube(
                m,
                (pad[0], pad[1], pad[2] - 0.008),
                (pad[0], pad[1], pad[2] + 0.008),
                0.005,
                mats["dark"],
                6,
            )
    triangles = Mesh()
    for ps, k, uv in m.faces:
        points = [(x, y, max(0, z - 0.012)) for x, y, z in ps]
        for j in range(1, len(points) - 1):
            triangles.face(
                [points[0], points[j], points[j + 1]], k, [uv[0], uv[j], uv[j + 1]]
            )
    m = triangles
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or any(n not in source_art for n in NAMES):
        raise ValueError("All four original bicycle section images are required")
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError("Original bicycle source changed")
    for source_name in NAMES:
        v, im = source_art[source_name]
        if (
            list(v) != SOURCE[source_name]["values"]
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest()
            != SOURCE[source_name]["rgba_sha256"]
        ):
            raise ValueError("Original matching bicycle source changed")
    facing = props.get("Facing")
    if facing not in GRID:
        raise ValueError(f"Unknown bicycle facing for {name}: {facing}")
    if props.get("CustomName") != "Bicycle" or props.get("GroupName") != "Orange":
        raise ValueError(f"Unexpected bicycle source properties for {name}: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(
            f"Unexpected bicycle source packing for {name}: {values}/{image.size}"
        )
    whole = _whole_bicycle(_sampled_palette(source_art), images).transformed(
        ROTATION[facing]
    )
    dx, dy = (0.112, 0.144) if facing == "S" else (0.03125, 0.171875)
    whole = whole.transformed(dx=dx, dy=dy)
    cells = GRID[facing]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    partition_props = dict(props, _GridCells=cells)
    section = partition(whole.transformed(dx=-gx, dy=-gy), partition_props)
    # Paint boundaries share the tire's continuous surface normal.
    sidewall = {
        i
        for i, (ps, key, uv) in enumerate(section.faces)
        if key == "community_orange_bicycle_tire_side"
    }
    for i in sidewall:
        ps, key, uv = section.faces[i]
        section.faces[i] = (ps, "community_orange_bicycle_rubber", uv)
    section.smooth(
        {"community_orange_bicycle_rubber", "community_orange_bicycle_metal"}
    )
    for i in sidewall:
        ps, key, uv = section.faces[i]
        section.faces[i] = (ps, "community_orange_bicycle_tire_side", uv)
    from projected_solid_finish import finish_source_surfaces

    selected = Mesh()
    indices = []
    for i, (ps, key, uv) in enumerate(section.faces):
        if key.rsplit("_", 1)[-1] in {"frame", "metal", "highlight"}:
            indices.append(i)
            selected.face(ps, key, uv, section.face_normals.get(i))
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))

    def owns(key, pixel):
        r, g, b, a = pixel
        if "frame" in key:
            return r > 70 and r > g * 1.1 and g > b * 1.1
        return max(r, g, b) - min(r, g, b) < 25 and min(r, g, b) > 65

    if indices:
        used = {key for ps, key, uv in selected.faces}
        finish_source_surfaces(
            selected,
            canvas,
            images,
            "community_bicycle_" + name + "_",
            uniform_materials=used,
            accept_source_pixel=owns,
        )
        for i, face in zip(indices, selected.faces):
            ps, key, uv = face
            section.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    return (
        section,
        f"Orange bicycle {facing} section with two finite wheel rings, crossed spokes, source-fitted frame, fork, crank, pedals, saddle and handlebar; {section.triangles()} triangles",
    )


SOURCE = {
    "DylansGardenStuff01_48": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Bicycle",
            "Facing": "S",
            "ForceSingleItem": "",
            "GroupName": "Orange",
            "IsMoveAble": "",
            "Material": "MetalBars",
            "Material2": "Plastic",
            "Material3": "PlasticHard",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,1",
            "solidtrans": "",
        },
        "values": [782, 701, 71, 103, 39, 136, 128, 256],
        "rgba_sha256": "e810983c6e667ab34462a8f8aec387f06afe919f180ce9d6abc9382339436d27",
    },
    "DylansGardenStuff01_49": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Bicycle",
            "Facing": "S",
            "ForceSingleItem": "",
            "GroupName": "Orange",
            "IsMoveAble": "",
            "Material": "MetalBars",
            "Material2": "Plastic",
            "Material3": "PlasticHard",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "solidtrans": "",
        },
        "values": [718, 891, 56, 78, 37, 159, 128, 256],
        "rgba_sha256": "6a151370108328f204f933d369188fc1ad2e09c65ccb7b11ec9398faaa894784",
    },
    "DylansGardenStuff01_50": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Bicycle",
            "Facing": "E",
            "ForceSingleItem": "",
            "GroupName": "Orange",
            "IsMoveAble": "",
            "Material": "MetalBars",
            "Material2": "Plastic",
            "Material3": "PlasticHard",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "solidtrans": "",
        },
        "values": [847, 806, 56, 78, 31, 153, 128, 256],
        "rgba_sha256": "4f4a2ea11fa0c6b5f67207ddef6504048ecfb4bcc632c1fa387904890cfb329e",
    },
    "DylansGardenStuff01_51": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Bicycle",
            "Facing": "E",
            "ForceSingleItem": "",
            "GroupName": "Orange",
            "IsMoveAble": "",
            "Material": "MetalBars",
            "Material2": "Plastic",
            "Material3": "PlasticHard",
            "PickUpWeight": "50",
            "SpriteGridPos": "1,0",
            "solidtrans": "",
        },
        "values": [706, 786, 71, 103, 14, 130, 128, 256],
        "rgba_sha256": "1ef67ada34c53524e69dc718ccf6f78eca7c81e56df171b31ce82aff3e12985b",
    },
}
