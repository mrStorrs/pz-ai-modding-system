"""Build the source-observed chain-only bollard spans with real interlocking links."""

import math
import hashlib
from collections import Counter
from statistics import median

from PIL import Image
from model_geometry import Mesh
from community_yellow_bollard_post import CENTER_X, CENTER_Y, BODY_RADIUS

OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "community_bollard_chains_"
NAMES = tuple(f"city_deco_tk_01_{i}" for i in (9, 10, 11, 12))
FACINGS = {
    "city_deco_tk_01_9": "E",
    "city_deco_tk_01_10": "E",
    "city_deco_tk_01_11": "S",
    "city_deco_tk_01_12": "S",
}
SOURCE_ORIGIN = (CENTER_X, CENTER_Y)
SOURCE_Z_PER_PIXEL = 78.383666
LINK_HALF_LENGTH = 0.024
LINK_HALF_HEIGHT = 0.016
WIRE_RADIUS = 0.0061
LINK_SEGMENTS = (8, 6)
MAX_LINKS = 34
TWIST_DEGREES = -40.0


def metal_field(images, source_art):
    key = PREFIX + "sampled_steel"
    if key in images:
        return key
    gray = []
    for name in NAMES:
        _, crop = source_art[name]
        for r, g, b, a in crop.convert("RGBA").getdata():
            if a > 24 and min(r, g, b) > 55 and max(r, g, b) - min(r, g, b) < 42:
                gray.append(round((r + g + b) / 3))
    if not gray:
        raise ValueError("Missing original gray chain pixels")
    base = round(median(gray))
    field = Image.new("RGBA", (1, 1), (base, base, base, 255))
    images[key] = field
    return key


def source_profile(name, values, crop, facing):
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas for {name}: {values[6:8]}")
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    samples = []
    for screen_x in range(canvas.width):
        weighted_y = []
        total = 0
        for screen_y in range(canvas.height):
            r, g, b, alpha = pixels[screen_x, screen_y]
            if alpha == 0:
                continue
            weight = alpha
            weighted_y.append((screen_y + 0.5, weight))
            total += weight
        if not total:
            continue
        centroid_y = sum(y * weight for y, weight in weighted_y) / total
        screen_u = screen_x + 0.5
        origin_u = 64 + 64 * (SOURCE_ORIGIN[0] - SOURCE_ORIGIN[1])
        s = (origin_u - screen_u) / 64 if facing == "E" else (screen_u - origin_u) / 64
        ground_v = 224 + 32 * (sum(SOURCE_ORIGIN) + s)
        z = (ground_v - centroid_y) / SOURCE_Z_PER_PIXEL
        samples.append((s, z))
    if len(samples) < 8:
        raise ValueError(f"Chain artwork too sparse to recover a span for {name}")
    samples.sort()
    import numpy as np

    coefficients = np.polyfit([s for s, z in samples], [z for s, z in samples], 2)
    return [(s, float(np.polyval(coefficients, s))) for s, z in samples]


def sample_height(profile, s):
    if s <= profile[0][0]:
        a, b = profile[:2]
        return a[1] + (s - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
    if s >= profile[-1][0]:
        a, b = profile[-2:]
        return b[1] + (s - b[0]) * (b[1] - a[1]) / (b[0] - a[0])
    lo, hi = 0, len(profile) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if profile[mid][0] < s:
            lo = mid
        else:
            hi = mid
    s0, z0 = profile[lo]
    s1, z1 = profile[hi]
    t = (s - s0) / (s1 - s0)
    return z0 + (z1 - z0) * t


def normalize(v):
    length = math.sqrt(sum(value * value for value in v))
    return tuple(value / length for value in v)


def scale(v, amount):
    return tuple(value * amount for value in v)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def torus_link(center, major_axis, vertical_axis, material):
    major_axis = normalize(major_axis)
    vertical_axis = normalize(vertical_axis)
    plane_normal = normalize(
        (
            major_axis[1] * vertical_axis[2] - major_axis[2] * vertical_axis[1],
            major_axis[2] * vertical_axis[0] - major_axis[0] * vertical_axis[2],
            major_axis[0] * vertical_axis[1] - major_axis[1] * vertical_axis[0],
        )
    )
    major_segments, tube_segments = LINK_SEGMENTS
    rows = []
    for i in range(major_segments):
        theta = i * math.tau / major_segments
        c, s = math.cos(theta), math.sin(theta)
        point = add(
            center,
            add(
                scale(major_axis, LINK_HALF_LENGTH * c),
                scale(vertical_axis, LINK_HALF_HEIGHT * s),
            ),
        )
        ellipse_normal = normalize(
            add(
                scale(major_axis, LINK_HALF_HEIGHT * c),
                scale(vertical_axis, LINK_HALF_LENGTH * s),
            )
        )
        row = []
        for j in range(tube_segments):
            phi = j * math.tau / tube_segments
            outward = add(
                scale(ellipse_normal, math.cos(phi)), scale(plane_normal, math.sin(phi))
            )
            row.append(add(point, scale(outward, WIRE_RADIUS)))
        rows.append(row)
    mesh = Mesh()
    for i in range(major_segments):
        k = (i + 1) % major_segments
        for j in range(tube_segments):
            l = (j + 1) % tube_segments
            mesh.face([rows[i][j], rows[k][j], rows[k][l], rows[i][l]], material)
    return mesh


def validate_link(mesh):
    directed_edges = Counter()
    signed_volume = 0.0
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            edge = tuple(round(value, 8) for value in a), tuple(
                round(value, 8) for value in b
            )
            directed_edges[edge] += 1
        a = points[0]
        for index in range(1, len(points) - 1):
            b, c = points[index], points[index + 1]
            signed_volume += (
                sum(
                    a[axis]
                    * (
                        b[(axis + 1) % 3] * c[(axis + 2) % 3]
                        - b[(axis + 2) % 3] * c[(axis + 1) % 3]
                    )
                    for axis in range(3)
                )
                / 6
            )
    undirected = Counter()
    directions = Counter()
    for (a, b), count in directed_edges.items():
        key = tuple(sorted((a, b)))
        undirected[key] += count
        directions[key] += count if a < b else -count
    if any(count != 2 or directions[key] != 0 for key, count in undirected.items()):
        raise ValueError(
            "A chain link is not an individually closed consistently oriented shell"
        )
    if signed_volume <= 0:
        raise ValueError(
            f"A chain link does not have positive outward volume: {signed_volume}"
        )
    return signed_volume


def make_chain(name, values, image, images, source_art, facing):
    profile = source_profile(name, values, image, facing)
    s_min, s_max = profile[0][0], max(1.0 - BODY_RADIUS + 0.023, profile[-1][0])
    span = s_max - s_min
    links = min(MAX_LINKS, max(2, round(span / 0.032) + 1))
    start = s_min + LINK_HALF_LENGTH
    end = s_max - LINK_HALF_LENGTH
    cross_axis = (1.0, 0.0, 0.0) if facing == "E" else (0.0, 1.0, 0.0)
    material = metal_field(images, source_art)
    mesh = Mesh()
    link_volumes = []
    centers = []
    for index in range(links):
        t = index / (links - 1)
        s = start + (end - start) * t
        x = SOURCE_ORIGIN[0] + (0.0 if facing == "E" else s)
        y = SOURCE_ORIGIN[1] + (s if facing == "E" else 0.0)
        centers.append((x, y, sample_height(profile, s)))
    for index, center in enumerate(centers):
        tangent = normalize(
            tuple(
                centers[min(index + 1, links - 1)][component]
                - centers[max(index - 1, 0)][component]
                for component in range(3)
            )
        )
        vertical = normalize(
            (
                cross_axis[1] * tangent[2] - cross_axis[2] * tangent[1],
                cross_axis[2] * tangent[0] - cross_axis[0] * tangent[2],
                cross_axis[0] * tangent[1] - cross_axis[1] * tangent[0],
            )
        )
        if vertical[2] < 0:
            vertical = scale(vertical, -1)
        angle = math.radians(TWIST_DEGREES)
        first = add(
            scale(vertical, math.cos(angle)), scale(cross_axis, math.sin(angle))
        )
        other = add(
            scale(vertical, -math.sin(angle)), scale(cross_axis, math.cos(angle))
        )
        secondary = first if index % 2 == 0 else other
        link = torus_link(center, tangent, secondary, material)
        link_volumes.append(validate_link(link))
        link.smooth({material})
        mesh.add(link)
    pitch_max = max(math.dist(a, b) for a, b in zip(centers, centers[1:]))
    return (
        mesh,
        s_min,
        s_max,
        profile,
        links,
        min(link_volumes),
        max(link_volumes),
        pitch_max,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = SOURCE[name]
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != expected["properties"]
        or list(values) != expected["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["rgba_sha256"]
    ):
        raise ValueError(f"Unexpected original bollard chain: {name}")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError(
            "All four inspected bollard-chain source sections are required"
        )
    facing = FACINGS[name]
    if props.get("Facing") != facing or props.get("SpriteGridPos"):
        raise ValueError(f"Facing/grid metadata changed for {name}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas scale for {name}")
    mesh, s_min, s_max, _, links, volume_min, volume_max, pitch_max = make_chain(
        name, values, image, images, source_art, facing
    )
    description = (
        f"{facing}-facing suspended span with {links} individually closed outward steel torus links "
        f"({mesh.triangles()} triangles); source-guided attached length {s_min:.3f}–{s_max:.3f} "
        f"from separate bollard anchors, maximum adjacent link-center pitch {pitch_max:.5f}, "
        f"link volume {volume_min:.7f}–{volume_max:.7f}"
    )
    phase, height = SOURCE_POSE[name]
    mesh = mesh.transformed(
        dx=phase if facing == "S" else 0, dy=phase if facing == "E" else 0, dz=height
    )
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + name + "_finish_",
        uniform_materials={PREFIX + "sampled_steel"},
    )
    mesh.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in mesh.faces
    ]
    return mesh, description


SOURCE = {
    "city_deco_tk_01_9": {
        "properties": {
            "CustomName": "Chain",
            "Facing": "E",
            "GroupName": "Yellow Bollard",
            "HitByCar": "",
            "HoppableW": "",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "PickUpWeight": "2",
            "WallWTrans": "",
            "wall": "",
        },
        "values": [788, 395, 57, 28, 7, 151, 128, 256],
        "rgba_sha256": "f0517e34dc2d9989dc0d1fa694dba86691271631508871188a667a0a86134484",
    },
    "city_deco_tk_01_10": {
        "properties": {
            "CustomName": "Chain",
            "Facing": "E",
            "GroupName": "Yellow Bollard",
            "HitByCar": "",
            "HoppableW": "",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "PickUpWeight": "2",
            "WallWTrans": "",
            "wall": "",
        },
        "values": [634, 889, 60, 38, 0, 149, 128, 256],
        "rgba_sha256": "93f5a82b24864a46310b02132f04d51fe862d0424d3a60d251ac32fc2caf9fbc",
    },
    "city_deco_tk_01_11": {
        "properties": {
            "CustomName": "Chain",
            "Facing": "S",
            "GroupName": "Yellow Bollard",
            "HitByCar": "",
            "HoppableN": "",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "PickUpWeight": "2",
            "WallNTrans": "",
            "wall": "",
        },
        "values": [505, 940, 63, 40, 65, 148, 128, 256],
        "rgba_sha256": "269ff76814e225e34a41338aa085ce9a8c71d6d5da7d1ca2e7a81f94252b58f4",
    },
    "city_deco_tk_01_12": {
        "properties": {
            "CustomName": "Chain",
            "Facing": "S",
            "GroupName": "Yellow Bollard",
            "HitByCar": "",
            "HoppableN": "",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "PickUpWeight": "2",
            "WallNTrans": "",
            "wall": "",
        },
        "values": [620, 509, 59, 28, 62, 152, 128, 256],
        "rgba_sha256": "dece75b2854b3ba85300d531ab8f006679236f5a645dc95b487be94813d11db2",
    },
}
SOURCE_POSE = {
    "city_deco_tk_01_9": (-0.006, 0),
    "city_deco_tk_01_10": (0, 0.0032),
    "city_deco_tk_01_11": (0.006, 0),
    "city_deco_tk_01_12": (0.003, 0),
}
