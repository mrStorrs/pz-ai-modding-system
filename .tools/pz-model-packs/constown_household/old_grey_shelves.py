"""Source-fitted, finite old grey shelf carcass for Constown42."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {f"pineville_tiles_02_{i}" for i in range(36, 40)}
PREFIX = "constown_old_grey_shelves_"
K = 78.383666
FACING_ROTATION = {"S": 0, "E": 270, "N": 180, "W": 180}
NAME_ROTATION = {"pineville_tiles_02_38": 90}
BOUNDS = {
    "pineville_tiles_02_36": (-0.484375, 0.46875, -0.453125, 0.0, 2.002968),
    "pineville_tiles_02_37": (-0.460938, -0.023438, -0.507812, 0.460938, 2.002968),
    "pineville_tiles_02_38": (-0.015625, 0.4375, -0.484375, 0.46875, 2.015726),
    # Sprite 39 is the same full-height carcass as 38 shifted 28 source pixels left.
    "pineville_tiles_02_39": (-0.234375, 0.21875, -0.265625, 0.6875, 2.015726),
}


def _source_texture(images, name, values, image):
    key = PREFIX + "source_" + name
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.paste(image, (values[4], values[5]))
        px = canvas.load()
        q = deque()
        for y in range(256):
            for x in range(128):
                if px[x, y][3] >= 128:
                    px[x, y] = (*px[x, y][:3], 255)
                    q.append((x, y))
        while q:
            x, y = q.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < 128 and 0 <= ny < 256 and px[nx, ny][3] < 128:
                    px[nx, ny] = px[x, y]
                    q.append((nx, ny))
        # A fully opaque page prevents source silhouette alpha from carving the carcass.
        for y in range(256):
            for x in range(128):
                if px[x, y][3] == 0:
                    px[x, y] = (155, 154, 133, 255)
        images[key] = canvas
    return key


def _solid(images, label, rgb):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), (*rgb, 255))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in FACING_ROTATION:
        raise ValueError(f"Unexpected facing for {name}: {facing}")
    bounds = BOUNDS[name]
    x0, x1, y0, y1, height = bounds
    width, depth = x1 - x0, y1 - y0
    rotation = NAME_ROTATION.get(name, FACING_ROTATION[facing])
    theta = math.radians(rotation)
    co, si = round(math.cos(theta)), round(math.sin(theta))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = (depth, width) if facing in {"E", "W"} else (width, depth)
    lx0, lx1, ly0, ly1 = -sx / 2, sx / 2, -sy / 2, sy / 2
    source_key = _source_texture(images, name, values, image)
    gray = _solid(images, "opaque_lightgrey", (150, 149, 129))
    brown = _solid(images, "opaque_brown", (83, 48, 25))

    # The occupied union is polygonized on exact panel boundaries. This removes
    # internal overlaps while leaving the three front openings as real air.
    t = min(0.060, sx * 0.075, sy * 0.12)
    back = min(0.035, sy * 0.09)
    boxes = [
        (lx0, lx0 + t, ly0, ly1, 0, height),
        (lx1 - t, lx1, ly0, ly1, 0, height),
        (lx0 + t, lx1 - t, ly0, ly0 + back, 0, height),
        (lx0 + t, lx1 - t, ly0 + back, ly1, 0, 0.12),
        (lx0, lx1, ly0, ly1, 0.0, 0.12),
        (lx0, lx1, ly0, ly1, height - 0.10, height),
        (lx0 + t, lx1 - t, ly0 + back, ly1, 1.26, 1.31),
        (lx0 + t, lx1 - t, ly0 + back, ly1, 0.64, 0.69),
    ]
    xs = sorted({v for b in boxes for v in b[:2]})
    ys = sorted({v for b in boxes for v in b[2:4]})
    zs = sorted({v for b in boxes for v in b[4:6]})
    occ = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for k in range(len(zs) - 1):
                mx, my, mz = (
                    (xs[i] + xs[i + 1]) / 2,
                    (ys[j] + ys[j + 1]) / 2,
                    (zs[k] + zs[k + 1]) / 2,
                )
                if any(
                    a <= mx <= b and c <= my <= d and e <= mz <= f
                    for a, b, c, d, e, f in boxes
                ):
                    occ.add((i, j, k))

    m = Mesh()
    # Direction and UV maps for consistently outward boundary quads.
    dirs = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

    def material_for(normal, local):
        nx, ny, nz = normal
        a, b, c, d, e, f = local
        # Source-facing projection supplies observed grey paint, wear and screws.
        wx, wy = co * nx - si * ny, si * nx + co * ny
        if wx > 0.5 or wy > 0.5 or nz > 0.5:
            return source_key
        # Hidden board surfaces keep the brown wood finish.
        if (
            e >= 0.64 - 1e-6
            and f <= 0.69 + 1e-6
            and a >= lx0 + t - 1e-6
            and b <= lx1 - t + 1e-6
            and c >= ly0 + back - 1e-6
            and d <= ly1 + 1e-6
        ):
            return brown
        return gray

    def tex_uv(p):
        wx, wy, wz = cx + co * p[0] - si * p[1], cy + si * p[0] + co * p[1], p[2]
        u = (64 + 64 * (wx - wy)) / 128
        v = (224 + 32 * (wx + wy) - K * wz) / 256
        return (max(0, min(1, u)), max(0, min(1, v)))

    for i, j, k in sorted(occ):
        a, b = xs[i], xs[i + 1]
        c, d = ys[j], ys[j + 1]
        e, f = zs[k], zs[k + 1]
        coords = [
            [(a, c, e), (a, c, f), (a, d, f), (a, d, e)],
            [(b, c, e), (b, d, e), (b, d, f), (b, c, f)],
            [(a, c, e), (b, c, e), (b, c, f), (a, c, f)],
            [(a, d, e), (a, d, f), (b, d, f), (b, d, e)],
            [(a, c, e), (a, d, e), (b, d, e), (b, c, e)],
            [(a, c, f), (b, c, f), (b, d, f), (a, d, f)],
        ]
        for di, normal in enumerate(dirs):
            ni, nj, nk = i + normal[0], j + normal[1], k + normal[2]
            if (ni, nj, nk) in occ:
                continue
            points = coords[di]
            mat = material_for(normal, (a, b, c, d, e, f))
            world = []
            for x, y, z in points:
                world.append((cx + co * x - si * y, cy + si * x + co * y, z))
            uvs = (
                [tex_uv((x, y, z)) for x, y, z in points]
                if mat == source_key
                else [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
            m.face(world, mat, uvs)
    return (
        m,
        "Finite light-grey painted wood shelving carcass: open front, three real bays, two gray shelf boards and one brown center board; source views sampled onto visible exterior planes",
    )
