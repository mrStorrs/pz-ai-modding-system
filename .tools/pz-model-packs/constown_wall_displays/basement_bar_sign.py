"""Finite three-cell basement sign with one source-owned mesh per grid tile."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAMES = (
    "pineville_signs_03_13",
    "pineville_signs_03_14",
    "pineville_signs_03_15",
)
GRID = {name: (i, 0) for i, name in enumerate(NAMES)}
SOURCE_HASHES = {
    "pineville_signs_03_13": "1b0e73dbfe0e351eb79b61b59389cbb27fa75337b98c2fc1b40b831b1857ef14",
    "pineville_signs_03_14": "e37fadb03cd5d62483e40243341b6e136d976489185b49b1a1829e16e185dc32",
    "pineville_signs_03_15": "66ad00a47f0416db7ff954bdf7afa3d8b8856f5c68376e13eac7129701c83ae4",
}
PREFIX = "constown_basement_bar_sign_"
K = 78.383666
FRONT_Y = -0.42
BACK_Y = -0.50
SOURCE_PLANE_Y = (FRONT_Y + BACK_Y) / 2
SEAM_GAP = 0.0001
CANVAS = (320, 384)

# Source-alpha silhouette corners in the correctly composited whole image,
# measured at pixel-cell edges. This omits print and border detail from geometry.
OUTLINE = (
    (59, 121),
    (64, 119),
    (248, 211),
    (250, 212),
    (250, 285),
    (244, 288),
    (64, 198),
    (59, 195),
)


def _source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _median(colors):
    if not colors:
        raise ValueError("No source-owned sign color samples")
    return tuple(
        sorted(color[channel] for color in colors)[len(colors) // 2]
        for channel in range(3)
    )


def _build_materials(images, source_art):
    front_key = PREFIX + "printed_front"
    back_key = PREFIX + "painted_back"
    edge_key = PREFIX + "painted_edge"
    if front_key in images and back_key in images and edge_key in images:
        return front_key, back_key, edge_key
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("The full three-cell source family is required")

    scene = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    sources = []
    for name in NAMES:
        values, image = source_art[name]
        if image.size != (values[2], values[3]) or tuple(values[-2:]) != (128, 256):
            raise ValueError("Basement sign source packing/canvas changed: " + name)
        if (
            list(values)
            != {
                NAMES[0]: [562, 396, 64, 109, 59, 118, 128, 256],
                NAMES[1]: [197, 710, 63, 111, 59, 116, 128, 256],
                NAMES[2]: [958, 0, 64, 109, 58, 115, 128, 256],
            }[name]
        ):
            raise ValueError("Basement sign source crop changed: " + name)
        if _source_hash(values, image) != SOURCE_HASHES[name]:
            raise ValueError("Basement sign original artwork hash changed: " + name)
        sources.append((name, values, image.convert("RGBA")))

    for name, values, image in sorted(
        sources,
        key=lambda item: sum(GRID[item[0]]),
    ):
        gx, gy = GRID[name]
        tile = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        tile.alpha_composite(image, (values[4], values[5]))
        scene.alpha_composite(tile, (64 * (gx - gy), 32 * (gx + gy)))

    rgba = scene.load()
    face_samples = [
        pixel[:3]
        for pixel in scene.getdata()
        if pixel[3] >= 200
        and pixel[1] > pixel[0] * 1.25
        and pixel[1] > pixel[2] * 1.20
        and pixel[0] < 100
    ]
    green = _median(face_samples)
    opaque_front = Image.new("RGBA", CANVAS, green + (255,))
    opaque_front.alpha_composite(scene)
    opaque_front.putalpha(255)

    edge_samples = []
    for y in range(CANVAS[1]):
        for x in range(CANVAS[0]):
            r, g, b, a = rgba[x, y]
            if a < 180 or not (g > r * 1.2 and g > b * 1.2):
                continue
            if any(
                not (0 <= nx < CANVAS[0] and 0 <= ny < CANVAS[1])
                or rgba[nx, ny][3] < 128
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                edge_samples.append((r, g, b))
    edge = _median(edge_samples)
    back = green
    images[front_key] = opaque_front
    images[edge_key] = Image.new("RGBA", (8, 8), edge + (255,))
    images[back_key] = Image.new("RGBA", (8, 8), back + (255,))
    return front_key, back_key, edge_key


def _clip_x(poly, bound, keep_greater):
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ina = a[0] >= bound if keep_greater else a[0] <= bound
        inb = b[0] >= bound if keep_greater else b[0] <= bound
        if ina:
            result.append(a)
        if ina != inb:
            t = (bound - a[0]) / (b[0] - a[0])
            result.append((bound, a[1] + (b[1] - a[1]) * t))
    compact = []
    for p in result:
        if not compact or math.dist(p, compact[-1]) > 1e-8:
            compact.append(p)
    if len(compact) > 1 and math.dist(compact[0], compact[-1]) <= 1e-8:
        compact.pop()
    return compact


def _remove_collinear(poly):
    points = list(poly)
    changed = True
    while changed and len(points) > 3:
        changed = False
        kept = []
        for index, point in enumerate(points):
            a = points[index - 1]
            b = points[(index + 1) % len(points)]
            cross = (point[0] - a[0]) * (b[1] - point[1]) - (point[1] - a[1]) * (
                b[0] - point[0]
            )
            if abs(cross) <= 1e-7:
                changed = True
            else:
                kept.append(point)
        if len(kept) < 3:
            raise ValueError("Source sign contour collapsed during simplification")
        points = kept
    return points


def _point_from_source(u, v, gx, y):
    x_global = (u - 64) / 64 + y
    z = max(0.0, (224 + 32 * (x_global + y) - v) / K)
    return (x_global - gx, y, z)


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(value * value for value in n))
    if length < 1e-10:
        raise ValueError("Degenerate basement sign face")
    return tuple(value / length for value in n)


def _face(mesh, points, material, uv, outward):
    points, uv = list(points), list(uv)
    for start in range(len(points)):
        rotated_points = points[start:] + points[:start]
        rotated_uv = uv[start:] + uv[:start]
        try:
            _normal(rotated_points)
        except ValueError:
            continue
        points, uv = rotated_points, rotated_uv
        break
    normal = _normal(points)
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points.reverse()
        uv.reverse()
        normal = tuple(-value for value in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _section(name, props, images, source_art):
    front_key, back_key, edge_key = _build_materials(images, source_art)
    gx, gy = GRID[name]
    front_outline = list(OUTLINE)
    low, high = min(u for u, _ in OUTLINE), max(u for u, _ in OUTLINE)
    if gx > 0:
        low = 59 + 64 * gx + SEAM_GAP * 64
    if gx < 2:
        high = 59 + 64 * (gx + 1) - SEAM_GAP * 64
    clipped = _clip_x(front_outline, low, True)
    clipped = _clip_x(clipped, high, False)
    clipped = _remove_collinear(clipped)
    if len(clipped) < 3:
        raise ValueError("Empty cell section after exclusive grid clipping: " + name)

    source_outline = [_point_from_source(u, v, gx, SOURCE_PLANE_Y) for u, v in clipped]
    front = [(x, FRONT_Y, z) for x, _, z in source_outline]
    back = [(x, BACK_Y, z) for x, _, z in source_outline]
    center = (
        sum(point[0] for point in front) / len(front),
        sum(point[2] for point in front) / len(front),
    )
    front_uv = []
    for x, _, z in front:
        x_global = x + gx
        u = 64 + 64 * (x_global - FRONT_Y)
        v = 224 + 32 * (x_global + FRONT_Y) - K * z
        front_uv.append(((u - 0.5) / (CANVAS[0] - 1), (v - 0.5) / (CANVAS[1] - 1)))
    mesh = Mesh()
    _face(mesh, front, front_key, front_uv, (0, 1, 0))
    _face(mesh, back[::-1], back_key, [(0, 0)] * len(back), (0, -1, 0))

    for i in range(len(front)):
        j = (i + 1) % len(front)
        side = [front[i], front[j], back[j], back[i]]
        midpoint = tuple(sum(point[k] for point in side) / 4 for k in range(3))
        outward = (midpoint[0] - center[0], 0, midpoint[2] - center[1])
        _face(mesh, side, edge_key, [(0, 0), (1, 0), (1, 1), (0, 1)], outward)

    return (
        mesh,
        front_key,
        {
            "grid": [gx, gy],
            "source_outline_uv": clipped,
            "front_y": FRONT_Y,
            "back_wall_y": BACK_Y,
            "front_min_z": min(p[2] for p in front),
            "front_max_z": max(p[2] for p in front),
            "world_x_bounds": [
                min(p[0] + gx for p in front),
                max(p[0] + gx for p in front),
            ],
        },
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in GRID:
        return None
    expected = {
        "CustomName": "Sign",
        "Facing": "S",
        "ForceSingleItem": "",
        "GroupName": "The basement bar",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "attachedN": "",
    }
    if any(props.get(key) != value for key, value in expected.items()):
        raise ValueError("Basement sign moveable properties changed: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("Basement sign canvas scale changed: " + name)
    if tuple(map(int, props.get("SpriteGridPos", "-1,-1").split(","))) != GRID[name]:
        raise ValueError("Basement sign grid ownership changed: " + name)
    mesh, _key, spec = _section(name, props, images, source_art)
    return mesh, (
        "Source-textured finite green bar sign panel, S-facing with rear at Y=-0.5, "
        f"exclusive {spec['grid']} section; full source print is shared across all three cells"
    )
