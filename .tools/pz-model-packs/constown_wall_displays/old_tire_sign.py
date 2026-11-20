"""Build one physical Old Tire sign and partition it over its four source tiles."""

import hashlib
import math
import statistics

import numpy as np
from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh
from grapeseed_letter_signs.geometry import strip_faces, tiles


OWNER = "Constown42"
NAMES = tuple(f"pineville_signs_03_{i}" for i in range(16, 20))
PREFIX = "constown_old_tire_sign_"
GRID = tuple((i, 0) for i in range(4))
SOURCE_VALUES = {
    "pineville_signs_03_16": (760, 192, 64, 112, 54, 125, 128, 256),
    "pineville_signs_03_17": (66, 644, 63, 214, 54, 42, 128, 256),
    "pineville_signs_03_18": (291, 130, 67, 234, 48, 9, 128, 256),
    "pineville_signs_03_19": (360, 130, 66, 222, 51, 1, 128, 256),
}
SOURCE_HASHES = {
    "pineville_signs_03_16": "48b11b6f6413512ec765f924b0431903ac57453afa008c4b394238363cd5c63c",
    "pineville_signs_03_17": "b47fe8a2b6be5f999b54e3236ee712f7aaaf399c1acd652245e6f35300d60fa4",
    "pineville_signs_03_18": "ac56813c921e5a80caa1cd7e78a205b61f3fd3a60952b2130680ef4315f1a2bc",
    "pineville_signs_03_19": "58e21192fcb22e35896d5c05990796b00b9b328745e29fdd68ec5115754ecc22",
}
K = 78.383666
SOURCE_SIZE = (320, 352)
WALL_Y = -0.50
TIRE_CENTER = (1.96, 1.06)
TIRE_RADII = (1.50, 1.30)
TIRE_PROFILE = (
    (0.58, -0.50),
    (0.96, -0.50),
    (1.00, -0.45),
    (1.00, -0.34),
    (0.97, -0.285),
    (0.91, -0.25),
    (0.80, -0.225),
    (0.69, -0.245),
    (0.63, -0.285),
    (0.60, -0.35),
)
TEXT_FRONT_Y = -0.105
TEXT_BACK_Y = -0.240
FRONT_EXPOSURE = 1.23
_TEXT_MASK = None


def _rgb_median(pixels, fallback):
    if not pixels:
        return tuple(fallback)
    return tuple(int(statistics.median(pixel[i] for pixel in pixels)) for i in range(3))


def _expose(color):
    return tuple(min(255, round(channel * FRONT_EXPOSURE)) for channel in color)


def _source_textures(source_art, images):
    global _TEXT_MASK
    keys = {
        "front": PREFIX + "front_source",
        "tire": PREFIX + "tire_source",
        "rubber": PREFIX + "rubber",
        "tread": PREFIX + "tread",
        "whitewall": PREFIX + "whitewall",
        "metal": PREFIX + "metal",
        "darkmetal": PREFIX + "darkmetal",
        "textback": PREFIX + "textback",
        "gold": PREFIX + "gold",
        "goldshade": PREFIX + "goldshade",
    }
    if all(key in images for key in keys.values()):
        if _TEXT_MASK is None:
            front = np.asarray(images[keys["front"]].convert("RGB"))
            hot = (
                (front[:, :, 0] >= 70)
                & (front[:, :, 0] > front[:, :, 1] * 1.28)
                & (front[:, :, 1] < 150)
                & (front[:, :, 2] < 125)
            )
            _TEXT_MASK = Image.fromarray(np.where(hot, 255, 0).astype(np.uint8), "L")
        return keys
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four original Old Tire sign sections are required")

    canvases = {}
    raw = Image.new("RGBA", (320, 352), (0, 0, 0, 0))
    for gx, name in enumerate(NAMES):
        values, packed = source_art[name]
        if tuple(values) != SOURCE_VALUES[name] or packed.size != (
            values[2],
            values[3],
        ):
            raise ValueError(
                f"Unexpected source packing for {name}: {values}/{packed.size}"
            )
        if hashlib.sha256(packed.tobytes()).hexdigest() != SOURCE_HASHES[name]:
            raise ValueError(f"Source pixel hash changed for {name}")
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(packed.convert("RGBA"), (values[4], values[5]))
        canvases[name] = canvas
        raw.alpha_composite(canvas, (64 * gx, 32 * gx))

    # Remove the renderer's isometric shear for object-space outlines. Keep the
    # exact projected front image separately for UV sampling on modeled faces.
    rectified = Image.new("RGBA", SOURCE_SIZE, (0, 0, 0, 0))
    raw_pixels, rectified_pixels = raw.load(), rectified.load()
    for v in range(raw.height):
        for u in range(raw.width):
            color = raw_pixels[u, v]
            if color[3] < 8:
                continue
            row = round(v - 0.5 * (u - 96) + 48)
            if 0 <= row < rectified.height and color[3] >= rectified_pixels[u, row][3]:
                rectified_pixels[u, row] = color

    warm_mask = Image.new("L", SOURCE_SIZE, 0)
    mask_pixels = warm_mask.load()
    warm, rubber_samples, neutral_samples, light_samples = [], [], [], []
    for y in range(rectified.height):
        for x in range(rectified.width):
            r, g, b, a = rectified_pixels[x, y]
            if a < 64:
                continue
            hot = r >= 70 and r > g * 1.28 and g < 150 and b < 125
            if hot:
                mask_pixels[x, y] = 255
                warm.append((r, g, b))
            brightness = (r + g + b) / 3
            neutral = max(r, g, b) - min(r, g, b) < 32
            if neutral and 14 <= brightness <= 90 and not hot:
                rubber_samples.append((r, g, b))
            if neutral and 65 <= brightness <= 175 and not hot:
                neutral_samples.append((r, g, b))
            if neutral and brightness >= 150:
                light_samples.append((r, g, b))

    rubber = _rgb_median(rubber_samples, (34, 32, 38))
    metal = _rgb_median(neutral_samples, (107, 109, 111))
    whitewall = _rgb_median(light_samples, (185, 185, 180))
    gold_pixels = [p for p in warm if p[1] > 55 and p[0] > p[1] * 1.12]
    gold = _rgb_median(gold_pixels, (190, 105, 24))
    dark_gold = _rgb_median(
        [p for p in warm if p[0] < 165 and p[1] > 25], (117, 50, 18)
    )
    darkmetal = tuple(max(0, round(channel * 0.47)) for channel in metal)

    front = Image.new("RGBA", SOURCE_SIZE, rubber + (255,))
    front.alpha_composite(rectified)
    front.putalpha(255)
    tire = front.copy()
    tire_pixels = tire.load()
    for y in range(tire.height):
        for x in range(tire.width):
            r, g, b = tire_pixels[x, y][:3]
            if (r >= 70 and r > g * 1.28 and g < 150 and b < 125) or min(r, g, b) > 150:
                tire_pixels[x, y] = rubber + (255,)

    for texture in (front, tire):
        rgb = np.asarray(texture.convert("RGB"), dtype=np.float32)
        texture.paste(
            Image.fromarray(
                np.clip(rgb * FRONT_EXPOSURE, 0, 255).astype(np.uint8), "RGB"
            )
        )
    images[keys["front"]] = front
    images[keys["tire"]] = tire
    images[keys["rubber"]] = Image.new("RGBA", (8, 8), _expose(rubber) + (255,))
    images[keys["tread"]] = Image.new(
        "RGBA", (8, 8), _expose(tuple(max(0, c - 7) for c in rubber)) + (255,)
    )
    images[keys["whitewall"]] = Image.new("RGBA", (8, 8), _expose(whitewall) + (255,))
    images[keys["metal"]] = Image.new("RGBA", (8, 8), _expose(metal) + (255,))
    images[keys["darkmetal"]] = Image.new("RGBA", (8, 8), _expose(darkmetal) + (255,))
    images[keys["textback"]] = Image.new(
        "RGBA", (8, 8), _expose(tuple(max(0, c // 2) for c in dark_gold)) + (255,)
    )
    images[keys["gold"]] = Image.new("RGBA", (8, 8), _expose(gold) + (255,))
    images[keys["goldshade"]] = Image.new("RGBA", (8, 8), _expose(dark_gold) + (255,))
    _TEXT_MASK = warm_mask
    return keys


def _area(polygon):
    return (
        sum(
            a[0] * b[1] - b[0] * a[1]
            for a, b in zip(polygon, polygon[1:] + polygon[:1])
        )
        / 2
    )


def _world(u, vrect, y):
    x = y + (u - 64) / 64
    z = (288 + 64 * y - vrect) / K
    return (x, y, z)


def _screen_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    vrect = v - 0.5 * (u - 96) + 48
    return (
        min(1.0, max(0.0, u / SOURCE_SIZE[0])),
        min(1.0, max(0.0, vrect / SOURCE_SIZE[1])),
    )


def _oriented_face(mesh, points, material, target, uv=None):
    a, b, c = points[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _loft(mesh, center, radii, profile, edge_materials, material_uvs=None, segments=48):
    cx, cz = center
    rx, rz = radii
    signed = _area(profile)
    if signed <= 0:
        raise ValueError("Loft profile must be counter-clockwise in radial/depth space")
    rings = []
    for i in range(segments):
        angle = math.tau * i / segments
        rings.append(
            [
                (cx + rx * q * math.cos(angle), y, cz + rz * q * math.sin(angle))
                for q, y in profile
            ]
        )
    for i in range(segments):
        ni = (i + 1) % segments
        for j, (q0, y0) in enumerate(profile):
            q1, y1 = profile[(j + 1) % len(profile)]
            points = [
                rings[i][j],
                rings[ni][j],
                rings[ni][(j + 1) % len(profile)],
                rings[i][(j + 1) % len(profile)],
            ]
            dq, dy = q1 - q0, y1 - y0
            angle = math.tau * (i + 0.5) / segments
            target = (dy * math.cos(angle), -dq, dy * math.sin(angle))
            material = edge_materials[j]
            uv = (
                [_screen_uv(p) for p in points]
                if material_uvs and material_uvs[j]
                else None
            )
            _oriented_face(mesh, points, material, target, uv)


def _disk(
    mesh, center, radii, y_back, y_front, material_front, material_side, segments=40
):
    cx, cz = center
    rx, rz = radii
    back = [
        (
            cx + rx * math.cos(math.tau * i / segments),
            y_back,
            cz + rz * math.sin(math.tau * i / segments),
        )
        for i in range(segments)
    ]
    front = [
        (
            cx + rx * math.cos(math.tau * i / segments),
            y_front,
            cz + rz * math.sin(math.tau * i / segments),
        )
        for i in range(segments)
    ]
    center_back, center_front = (cx, y_back, cz), (cx, y_front, cz)
    for i in range(segments):
        j = (i + 1) % segments
        _oriented_face(mesh, [center_back, back[j], back[i]], material_side, (0, -1, 0))
        _oriented_face(
            mesh,
            [center_front, front[i], front[j]],
            material_front,
            (0, 1, 0),
            [_screen_uv(p) for p in (center_front, front[i], front[j])],
        )
        angle = math.tau * (i + 0.5) / segments
        _oriented_face(
            mesh,
            [back[i], back[j], front[j], front[i]],
            material_side,
            (math.cos(angle), 0, math.sin(angle)),
        )


def _block(mesh, center, tangent, radial, half_t, half_r, half_y, material):
    x, y, z = center
    tl = math.hypot(tangent[0], tangent[1], tangent[2])
    rl = math.hypot(radial[0], radial[1], radial[2])
    t = tuple(v / tl for v in tangent)
    r = tuple(v / rl for v in radial)
    axis_y = (0, 1, 0)
    verts = {}
    for it in (-1, 1):
        for ir in (-1, 1):
            for iy in (-1, 1):
                verts[it, ir, iy] = tuple(
                    (x, y, z)[k]
                    + it * half_t * t[k]
                    + ir * half_r * r[k]
                    + iy * half_y * axis_y[k]
                    for k in range(3)
                )
    for axis, sign, target in (
        (0, -1, tuple(-v for v in t)),
        (0, 1, t),
        (1, -1, tuple(-v for v in r)),
        (1, 1, r),
        (2, -1, (0, -1, 0)),
        (2, 1, (0, 1, 0)),
    ):
        if axis == 0:
            coords = [(sign, -1, -1), (sign, 1, -1), (sign, 1, 1), (sign, -1, 1)]
        elif axis == 1:
            coords = [(-1, sign, -1), (1, sign, -1), (1, sign, 1), (-1, sign, 1)]
        else:
            coords = [(-1, -1, sign), (1, -1, sign), (1, 1, sign), (-1, 1, sign)]
        _oriented_face(mesh, [verts[c] for c in coords], material, target)


def _letter_geometry(mesh, mask, keys):
    step = 4
    cells = tiles(mask.convert("L"), step)
    fronts, borders = strip_faces(cells)

    def letter_point(point, depth):
        x, _, z = _world(point[0] * step, point[1] * step, TEXT_FRONT_Y)
        return x, depth, z

    for triangle in fronts:
        front = [letter_point(point, TEXT_FRONT_Y) for point in triangle]
        back = [letter_point(point, TEXT_BACK_Y) for point in reversed(triangle)]
        _oriented_face(
            mesh, front, keys["front"], (0, 1, 0), [_screen_uv(q) for q in front]
        )
        _oriented_face(mesh, back, keys["textback"], (0, -1, 0))
    for a, b in borders:
        af, bf = letter_point(a, TEXT_FRONT_Y), letter_point(b, TEXT_FRONT_Y)
        ab, bb = letter_point(a, TEXT_BACK_Y), letter_point(b, TEXT_BACK_Y)
        du, dv = b[0] - a[0], b[1] - a[1]
        _oriented_face(mesh, [af, ab, bb, bf], keys["goldshade"], (dv, 0, du))

    remaining = set(cells)
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        connected = [first]
        for u, v in connected:
            for adjacent in ((u - 1, v), (u + 1, v), (u, v - 1), (u, v + 1)):
                if adjacent in remaining:
                    remaining.remove(adjacent)
                    connected.append(adjacent)
        avg_u = sum(u for u, v in connected) / len(connected)
        avg_v = sum(v for u, v in connected) / len(connected)
        u, v = min(
            connected, key=lambda p: ((p[0] - avg_u) ** 2 + (p[1] - avg_v) ** 2, p)
        )
        tip = letter_point((u + 0.5, v + 0.5), TEXT_BACK_Y + 0.012)
        delta = WALL_Y + 0.012 - tip[1]
        end = (tip[0] + delta, WALL_Y + 0.012, tip[2] + 64 * delta / K)
        mesh.box(
            end[0] - 0.011,
            end[0] + 0.011,
            WALL_Y,
            WALL_Y + 0.026,
            end[2] - 0.012,
            end[2] + 0.012,
            keys["textback"],
        )
        mesh.segment(end, tip, 0.008, keys["textback"], 4)


def _whole_sign(keys):
    mesh = Mesh()
    cx, cz = TIRE_CENTER
    rx, rz = TIRE_RADII
    tire_edges = [keys["rubber"]] * len(TIRE_PROFILE)
    tire_front_edges = {2, 3, 4, 5, 6, 7, 8}
    for i in tire_front_edges:
        tire_edges[i] = keys["tire"]
    _loft(
        mesh,
        TIRE_CENTER,
        TIRE_RADII,
        TIRE_PROFILE,
        tire_edges,
        [i in tire_front_edges for i in range(len(TIRE_PROFILE))],
        22,
    )

    # Molded herringbone lugs are separate closed blocks embedded into the tread.
    for i in range(22):
        angle = math.tau * i / 22
        center = (
            cx + rx * 1.004 * math.cos(angle),
            -0.385,
            cz + rz * 1.004 * math.sin(angle),
        )
        tangent = (-rx * math.sin(angle), 0, rz * math.cos(angle))
        radial = (math.cos(angle) / rx, 0, math.sin(angle) / rz)
        _block(mesh, center, tangent, radial, 0.052, 0.021, 0.042, keys["tread"])

    # Continuous pale sidewall stripe and the inset metal rim are annular shells.
    stripe_profile = ((0.65, -0.275), (0.70, -0.275), (0.70, -0.225), (0.65, -0.225))
    _loft(
        mesh,
        TIRE_CENTER,
        TIRE_RADII,
        stripe_profile,
        [keys["rubber"], keys["rubber"], keys["whitewall"], keys["rubber"]],
        [False, False, True, False],
        24,
    )
    rim_profile = ((0.52, -0.255), (0.64, -0.255), (0.64, -0.205), (0.52, -0.205))
    _loft(
        mesh,
        TIRE_CENTER,
        TIRE_RADII,
        rim_profile,
        [keys["darkmetal"], keys["darkmetal"], keys["front"], keys["darkmetal"]],
        [False, False, True, False],
        22,
    )
    _disk(
        mesh,
        TIRE_CENTER,
        (rx * 0.50, rz * 0.50),
        -0.285,
        -0.205,
        keys["front"],
        keys["darkmetal"],
        22,
    )

    # Eight steel spokes join the hub to the rim; each is a finite closed prism.
    for i in range(8):
        angle = math.tau * i / 8
        start_q, end_q = 0.13, 0.49
        start = (
            cx + rx * start_q * math.cos(angle),
            -0.165,
            cz + rz * start_q * math.sin(angle),
        )
        end = (
            cx + rx * end_q * math.cos(angle),
            -0.165,
            cz + rz * end_q * math.sin(angle),
        )
        mesh.segment(start, end, 0.045, keys["metal"], 6)
    mesh.ellipsoid(
        cx, -0.155, cz, rx * 0.13, 0.035, rz * 0.13, keys["darkmetal"], 10, 3
    )
    mesh.ellipsoid(cx, -0.112, cz, rx * 0.038, 0.027, rz * 0.038, keys["metal"], 8, 3)

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    global _TEXT_MASK
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four exact Old Tire source canvases are required")
    expected_grid = int(name.rsplit("_", 1)[1]) - 16
    if (
        tuple(values) != SOURCE_VALUES[name]
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE_HASHES[name]
    ):
        raise ValueError(f"Source data changed for {name}")
    if props.get("Facing") != "S" or props.get("SpriteGridPos") != f"{expected_grid},0":
        raise ValueError(f"Unexpected facing/grid position for {name}: {props}")
    if (
        props.get("MoveType") != "WallObject"
        or props.get("GroupName") != "Old Tire"
        or props.get("CustomName") != "Sign"
    ):
        raise ValueError(f"Unexpected sign metadata for {name}: {props}")
    keys = _source_textures(source_art, images)
    whole = _whole_sign(keys)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if _TEXT_MASK is None:
        raise ValueError("Source text mask was not initialized")
    mask = _TEXT_MASK
    _letter_geometry(whole, mask, keys)
    local = whole.transformed(dx=-gx, dy=-gy)
    cells = [(*pos,) for pos in GRID]
    section = partition(local, dict(props, _GridCells=cells))
    if section.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {section.triangles()}")
    return (
        section,
        "Four-cell Old Tire wall sign with modeled treaded tire, pale sidewall stripe, inset wheel hardware and source-contoured extruded OLD TIRE / CAR REPAIR lettering",
    )
