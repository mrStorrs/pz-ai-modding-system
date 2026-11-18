"""Finite reference-shaped wasteland boulders with source-owned stone finishes."""

import math
from statistics import median
from collections import deque
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
K = 78.383666
CONFIG = {
    "shisan_wasteland_68": {
        "values": (399, 487, 84, 82, 20, 166, 128, 256),
        "props": {
            "BlocksPlacement": "",
            "CustomName": "Rock5",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "solidtrans": "",
        },
        "prefix": "wasteland_rock5_",
        "fit": [
            1.0326597845076244,
            -0.015919013917351486,
            0.030869078368504548,
            0.9090483767136325,
        ],
        "radius": (0.51, 0.43),
        "levels": [
            (0.82, 0, 0, 0.14),
            (1, 0.035, -0.005, 0.14),
            (0.91, 0.23, -0.035, 0.14),
            (0.69, 0.39, -0.1, 0.14),
            (0.42, 0.49, -0.18, 0.14),
            (0.3, 0.575, -0.18, 0.14),
        ],
        "top": (-0.21, 0.14, 0.635),
        "floor": (0, 0.14, 0),
        "grain": (45, 205, 69, 221),
    },
    "shisan_wasteland_69": {
        "values": (123, 418, 94, 59, 21, 183, 128, 256),
        "props": {
            "BlocksPlacement": "",
            "CustomName": "Rock6",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "solidtrans": "",
        },
        "prefix": "wasteland_rock6_",
        "fit": [
            1.0073766096343666,
            -0.045134416282531266,
            -0.11615035300243287,
            0.8529997858184589,
        ],
        "radius": (0.68, 0.48),
        "levels": [
            (0.82, 0, 0.05, 0.14),
            (1, 0.03, 0.05, 0.14),
            (0.93, 0.12, 0.07, 0.1),
            (0.8, 0.24, 0.15, 0.09),
            (0.55, 0.36, 0.27, 0.08),
            (0.3, 0.456, 0.35, 0.075),
        ],
        "top": (0.37, 0.075, 0.526),
        "floor": (0.05, 0.14, 0),
        "grain": (52, 204, 80, 220),
    },
}


def uv(p, values, size):
    x, y, z = p
    return (
        (64 + 64 * (x - y) - values[4] + 8 - 0.5) / (size[0] + 15),
        (224 + 32 * (x + y) - K * z - values[5] + 8 - 0.5) / (size[1] + 15),
    )


def surface(mesh, points, finish, rear, values, size):
    a, b, c = points[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    facing = sum(v * w for v, w in zip(normal, (0.6123724357, 0.6123724357, 0.5)))
    if facing > 0.25 * math.sqrt(sum(v * v for v in normal)):
        mesh.face(points, finish, [uv(p, values, size) for p in points])
    else:
        axis = max(range(3), key=lambda i: abs(normal[i]))
        if axis == 2:
            coords = [(x, y) for x, y, z in points]
        elif axis == 0:
            coords = [(y, -z + 0.5) for x, y, z in points]
        else:
            coords = [(x, -z + 0.5) for x, y, z in points]
        mesh.face(
            points,
            rear,
            [((64 + 64 * u - 0.5) / 127, (64 + 64 * v - 0.5) / 127) for u, v in coords],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in CONFIG:
        return None
    cfg = CONFIG[name]
    prefix = cfg["prefix"]
    source_props = {
        k: v for k, v in props.items() if k not in {"_GridCells", "_GridBounds"}
    }
    if tuple(values) != cfg["values"] or source_props != cfg["props"]:
        raise ValueError("Boulder source identity or properties changed")
    if source_art is None or source_art.get(name, (None,))[0] != values:
        raise ValueError("Exact audited boulder artwork is required")
    finish = prefix + "source_sampled_opaque_stone"
    base = prefix + "sampled_finite_underside"
    rear = prefix + "own_stone_hidden_grain"
    if finish not in images:
        src = source_art[name][1].convert("RGBA")
        pixels = [p[:3] for p in src.getdata() if p[3] > 160]
        stone = tuple(round(median(p[i] for p in pixels)) for i in range(3))
        full = Image.new("RGBA", (128, 256))
        full.alpha_composite(src, (values[4], values[5]))
        grain = full.crop(cfg["grain"])
        if min(p[3] for p in grain.getdata()) < 200:
            raise ValueError("Hidden stone grain includes non-stone pixels")

        def sampled(u, v):
            # Mirrored repeats keep the inferred stone field continuous at tile edges.
            def reflect(t, n):
                t = t % (2 * n)
                return t if t < n else 2 * n - 1 - t

            return grain.getpixel((reflect(u, grain.width), reflect(v, grain.height)))[
                :3
            ]

        texture = Image.new("RGBA", (src.width + 16, src.height + 16))
        for y in range(texture.height):
            for x in range(texture.width):
                r, g, b, a = (
                    src.getpixel((x - 8, y - 8))
                    if 8 <= x < src.width + 8 and 8 <= y < src.height + 8
                    else (0, 0, 0, 0)
                )
                base_rgb = sampled(x + values[4] - 8, y + values[5] - 8)
                texture.putpixel(
                    (x, y),
                    tuple(
                        round(c * a / 255 + f * (1 - a / 255))
                        for c, f in zip((r, g, b), base_rgb)
                    )
                    + (255,),
                )
        images[finish] = texture
        # Propagate only opaque own-stone samples into the unseen field margins.
        box = src.getchannel("A").point(lambda a: 255 if a >= 200 else 0).getbbox()
        field = src.crop(box)
        owners = {}
        queue = deque()
        for y in range(field.height):
            for x in range(field.width):
                if field.getpixel((x, y))[3] >= 200:
                    owners[x, y] = field.getpixel((x, y))[:3]
                    queue.append((x, y))
        while queue:
            x, y = queue.popleft()
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= q[0] < field.width
                    and 0 <= q[1] < field.height
                    and q not in owners
                ):
                    owners[q] = owners[x, y]
                    queue.append(q)
        for q, c in owners.items():
            field.putpixel(q, c + (255,))
        field = field.resize((128, 128), Image.Resampling.BICUBIC)
        images[rear] = field
        images[base] = Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.62) for c in stone) + (255,)
        )

    def point(u, v, z):
        us, du, dv, zs = cfg["fit"]
        u = u * us + du
        v = v + dv
        return (u + v) * 0.5, (v - u) * 0.5, z * zs

    mesh = Mesh()
    count = 18
    angles = [math.tau * i / count + 0.13 for i in range(count)]
    variation = [
        1 + 0.075 * math.sin(3 * a + 0.4) + 0.035 * math.cos(5 * a - 0.2)
        for a in angles
    ]
    ru, rv = cfg["radius"]
    rings = []
    for scale, z, cu, cv in cfg["levels"]:
        rings.append(
            [
                point(
                    cu + scale * ru * variation[i] * math.cos(a),
                    cv + scale * rv * variation[i] * math.sin(a),
                    z,
                )
                for i, a in enumerate(angles)
            ]
        )
    top = point(*cfg["top"])
    center = point(*cfg["floor"])
    for i in range(count):
        j = (i + 1) % count
        mesh.face(
            (center, rings[0][j], rings[0][i]),
            base,
            ((0.5, 0.5), (j / count, 0), (i / count, 0)),
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            surface(
                mesh,
                (lower[i], lower[j], upper[j], upper[i]),
                finish,
                rear,
                values,
                image.size,
            )
    for i in range(count):
        j = (i + 1) % count
        surface(
            mesh, (rings[-1][i], rings[-1][j], top), finish, rear, values, image.size
        )
    return (
        mesh,
        "Finite irregular stone boulder with observed source-facing finish, inferred rear grain and grounded planar underside",
    )
