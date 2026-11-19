"""Finite wall trellises with source-measured leaves and connected hanging vines."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansGardenStuff02_38", "DylansGardenStuff02_39"}
K = 78.383666


def point(name, u, v, depth=0.0):
    if name.endswith("_38"):
        x = -0.5 + depth
        y = (64 + 64 * x - u) / 64
    else:
        y = -0.5 + depth
        x = (u - 64 + 64 * y) / 64
    return (x, y, (224 + 32 * (x + y) - v) / K)


def prism(mesh, front, back, material):
    import numpy as np

    center = np.mean(front + back, axis=0)
    faces = [front, list(reversed(back))]
    faces += [
        [front[i], front[(i + 1) % len(front)], back[(i + 1) % len(front)], back[i]]
        for i in range(len(front))
    ]
    for ps in faces:
        n = np.cross(np.array(ps[1]) - ps[0], np.array(ps[2]) - ps[0])
        if n @ (np.mean(ps, axis=0) - center) < 0:
            ps = ps[::-1]
        mesh.face(ps, material)


def beam(mesh, name, a, b, width, depth, material):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    ox, oy = -dy / length * width / 2, dx / length * width / 2
    uv = [
        (a[0] - ox, a[1] - oy),
        (b[0] - ox, b[1] - oy),
        (b[0] + ox, b[1] + oy),
        (a[0] + ox, a[1] + oy),
    ]
    prism(
        mesh,
        [point(name, u, v, depth) for u, v in uv],
        [point(name, u, v, 0) for u, v in uv],
        material,
    )


def nearest_segment(p, a, b):
    import numpy as np

    p, a, b = map(np.array, (p, a, b))
    d = b - a
    t = max(0.0, min(1.0, float((p - a) @ d / (d @ d))))
    return a + t * d


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    import numpy as np

    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original trellis sources are required")
    if (
        {
            k: v
            for k, v in props.items()
            if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
        }
        != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError("Original trellis source changed")
    for n in NAMES:
        v, im = source_art[n]
        if (
            list(v) != SOURCE[n]["values"]
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest() != SOURCE[n]["rgba_sha256"]
        ):
            raise ValueError("Original matching trellis source changed")
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    pixels = np.array(canvas)
    rgb = pixels[:, :, :3].astype(float)
    green = (
        (pixels[:, :, 3] >= 128)
        & (rgb[:, :, 1] > rgb[:, :, 0] * 1.10)
        & (rgb[:, :, 1] > rgb[:, :, 2] * 1.07)
        & (rgb[:, :, 1] > 24)
    )
    if not green.any():
        raise ValueError("Missing original foliage")
    wood = (
        (pixels[:, :, 3] >= 128)
        & (rgb[:, :, 0] > rgb[:, :, 1] * 0.85)
        & (rgb[:, :, 0] > rgb[:, :, 2] * 1.2)
        & ~green
    )
    if not wood.any():
        raise ValueError("Missing original trellis wood")
    prefix = "community_garden_art_" + name + "_"
    woodkey = prefix + "wood"
    stemkey = prefix + "stem"
    woodrgb = tuple(np.median(rgb[wood], axis=0).round().astype(int))
    leafrgb = tuple(np.median(rgb[green], axis=0).round().astype(int))
    images[woodkey] = Image.new("RGBA", (1, 1), woodrgb + (255,))
    images[stemkey] = Image.new(
        "RGBA", (1, 1), tuple(round(x * 0.65) for x in leafrgb) + (255,)
    )
    m = Mesh()
    corners = (
        [(4.5, 48.5), (63.5, 18.5), (63.5, 44.5), (4.5, 72.5)]
        if name.endswith("_38")
        else [(59.5, 18.5), (118.5, 45.5), (118.5, 72.5), (59.5, 43.5)]
    )
    for a, b in zip(corners, corners[1:] + corners[:1]):
        beam(m, name, a, b, 2.7, 0.022, woodkey)
    for t in (0.16, 0.34, 0.52, 0.70, 0.88):
        a = tuple((1 - t) * x + t * y for x, y in zip(corners[0], corners[1]))
        b = tuple((1 - t) * x + t * y for x, y in zip(corners[3], corners[2]))
        beam(m, name, a, b, 1.65, 0.018, woodkey)
    candidates = sorted(
        [(float(rgb[y, x, 1]), int(x), int(y)) for y, x in zip(*green.nonzero())],
        reverse=True,
    )
    seeds = []
    for brightness, x, y in candidates:
        if any((x - a) ** 2 + (y - b) ** 2 < 3.6**2 for a, b in seeds):
            continue
        seeds.append((x, y))
    # Each measured leaf attaches to a continuous hanging vine rooted on the top rail.
    lo = min(x for x, y in seeds)
    vines = {}
    assigned = {}
    for x, y in seeds:
        assigned.setdefault(int((x - lo) // 7), []).append((x, y))
    for lane, leaves in sorted(assigned.items()):
        center = sum(x for x, y in leaves) / len(leaves)
        t = (center - corners[0][0]) / (corners[1][0] - corners[0][0])
        t = max(0.025, min(0.975, t))
        root = (
            corners[0][0] + t * (corners[1][0] - corners[0][0]),
            corners[0][1] + t * (corners[1][1] - corners[0][1]),
        )
        path = [point(name, *root, 0.012)]
        for row in range(int(root[1]) + 6, max(y for x, y in leaves) + 9, 9):
            near = [(x, y) for x, y in leaves if abs(y - row) <= 7]
            u = sum(x for x, y in near) / len(near) if near else center
            v = min(row, max(y for x, y in leaves))
            path.append(
                point(
                    name, u + 0.5, v + 0.5, 0.022 + 0.006 * math.sin(row * 0.21 + lane)
                )
            )
        if len(path) == 1:
            path.append(point(name, center, max(y for x, y in leaves) + 0.5, 0.024))
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.0035, stemkey, sides=3)
        vines[lane] = path
    for index, (x, y) in enumerate(seeds):
        yy, xx = np.mgrid[
            max(0, y - 3) : min(256, y + 4), max(0, x - 3) : min(128, x + 4)
        ]
        selected = green[yy, xx]
        positions = np.column_stack((xx[selected], yy[selected]))
        cov = np.cov(positions.T) if len(positions) > 2 else np.eye(2)
        val, vec = np.linalg.eigh(cov)
        axis = vec[:, -1]
        long = max(1.8, min(3.0, math.sqrt(max(0.1, val[-1])) * 1.6))
        short = max(1.15, min(2.0, math.sqrt(max(0.1, val[0])) * 1.3))
        perp = np.array((-axis[1], axis[0]))
        center = np.array((x + 0.5, y + 0.5))
        depth = 0.025 + 0.006 * math.sin(index * 1.7)
        outline = [
            center + axis * long,
            center + perp * short * 1.3,
            center - axis * long,
            center - perp * short * 1.3,
        ]
        mid = point(name, *center, depth)
        front = point(name, *center, depth + 0.003)
        back = point(name, *center, depth - 0.003)
        tilt_side = 0.009 * math.sin(index * 2.1)
        tilt_long = 0.006 * math.cos(index * 1.31)

        def surface_depth(uv):
            delta = uv - center
            return (
                depth
                + tilt_side * (delta @ perp) / short
                + tilt_long * (delta @ axis) / long
            )

        ring = [point(name, *uv, surface_depth(uv)) for uv in outline]
        key = prefix + "leaf_" + str(index)
        sample = tuple(map(int, pixels[y, x, :3]))
        images[key] = Image.new("RGBA", (1, 1), sample + (255,))
        # One closed biconvex blade retains the pointed, finite leaf silhouette.
        center3 = np.array(mid)
        for tip in (front, back):
            for j in range(len(ring)):
                ps = [ring[j], ring[(j + 1) % len(ring)], tip]
                n = np.cross(np.array(ps[1]) - ps[0], np.array(ps[2]) - ps[0])
                if n @ (np.mean(ps, axis=0) - center3) < 0:
                    ps.reverse()
                m.face(ps, key)
        lane = int((x - lo) // 7)
        path = vines[lane]
        attachment = min(
            (nearest_segment(mid, a, b) for a, b in zip(path, path[1:])),
            key=lambda p: np.linalg.norm(p - mid),
        )
        base_uv = center - axis * long * 0.8
        base = point(name, *base_uv, surface_depth(base_uv))
        m.segment(tuple(attachment), base, 0.0025, stemkey, sides=3)
    from projected_solid_finish import finish_source_surfaces

    def owns(key, pixel):
        r, g, b, a = pixel
        if a < 128:
            return False
        is_green = g > r * 1.10 and g > b * 1.07 and g > 24
        return not is_green if key.endswith("_wood") else is_green

    finish_source_surfaces(
        m,
        canvas,
        images,
        prefix + "finish_",
        uniform_materials={woodkey, stemkey},
        accept_source_pixel=owns,
    )
    m.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in m.faces
    ]
    # Identical underside coatings share texels instead of paying atlas gutters per leaf.
    aliases = {}
    for key in sorted({k for ps, k, uv in m.faces}):
        field = images[key]
        identity = hashlib.sha256(
            f"{field.mode}:{field.width}:{field.height}:".encode() + field.tobytes()
        ).hexdigest()
        shared = "community_garden_art_material_" + identity
        images.setdefault(shared, field)
        aliases[key] = shared
    m.faces = [(ps, aliases[key], uv) for ps, key, uv in m.faces]
    for key in list(images):
        if key.startswith(prefix):
            del images[key]
    return (
        m,
        "Closed source-measured ivy leaves on finite connected hanging vines and a wall-contact wooden trellis; no raster backing or alpha-created shape",
    )


SOURCE = {
    "DylansGardenStuff02_38": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Garden Art",
            "Facing": "E",
            "IsHigh": "",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "100",
        },
        "values": [281, 895, 77, 116, 0, 13, 128, 256],
        "rgba_sha256": "a6323b4c5c232fc14d568610ed3887cc13e0848d52a3b8ffefc75eed6943ae79",
    },
    "DylansGardenStuff02_39": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Garden Art",
            "Facing": "S",
            "IsHigh": "",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "100",
        },
        "values": [198, 895, 81, 107, 47, 13, 128, 256],
        "rgba_sha256": "240fe768d9310c4d5d512f0060757b85b8aaeb82a4c92dd83a23a02c199ef6b3",
    },
}
