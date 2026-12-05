"""Source-fitted WSN wall locker with a recessed floral panel."""

from collections import deque
import hashlib
import json
import math
from nearest_pixels import nearest_pixels

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_wsn_locker_"
PAD = 2
K = 78.383666
WALL = -0.5
FRONT = 0.045
SOURCE = {
    "robin_decoration01_14": {
        "values": (962, 384, 58, 82, 6, 37, 128, 256),
        "rgba_sha": "d0619e50089571221d67a11deb4b9bd6f741edabda01307abcda4929e82a5421",
        "art_sha": "4d5d09cd4299094c72ec3944a897b4651d50aa411eb0ef1a1e5ec45904901445",
        "props_sha": "84b9ea4d7ad76a836f5e94de9098ddfb00323f6c28d378cb7290d5257e761965",
        "facing": "E",
        "outer": ((61, 37), (6, 64), (6, 119), (61, 92)),
        "inner": ((57, 40), (10, 67), (10, 116), (57, 89)),
    },
    "robin_decoration01_15": {
        "values": (962, 299, 58, 83, 63, 37, 128, 256),
        "rgba_sha": "39e8c08e42915349d5daf65f8cb102ea81ec403e8ffebf171e22d31cd467ac9f",
        "art_sha": "8deeb7ad20d9a24419d9a41b78ee14ae322da912469b8d144343ecddfe8ceed9",
        "props_sha": "07cd9b4f69477692c398d2a4ff73f07933bbeb09f88e38456ca56e099e5fbac2",
        "facing": "S",
        "outer": ((63, 37), (119, 64), (119, 119), (63, 92)),
        "inner": ((67, 40), (115, 67), (115, 116), (67, 89)),
    },
}
EXPECTED_PROPS = {
    "robin_decoration01_14": {
        "ContainerCapacity": "20",
        "CustomName": "Locker",
        "Facing": "E",
        "GroupName": "Ro-Miku WSN",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "attachedW": "",
        "container": "militarylocker",
    },
    "robin_decoration01_15": {
        "ContainerCapacity": "20",
        "CustomName": "Locker",
        "Facing": "S",
        "GroupName": "Ro-Miku WSN",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "attachedN": "",
        "container": "militarylocker",
    },
}


def _screen(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _point(row, u, v, depth=FRONT):
    if row["facing"] == "S":
        x, y = WALL + FRONT + (u - 64) / 64, WALL + FRONT
    else:
        x, y = WALL + FRONT, WALL + FRONT - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    if row["facing"] == "S":
        y = WALL + depth
    else:
        x = WALL + depth
    return x, y, z


def _uv(u, v, size):
    w, h = size
    return (
        (max(0.0, min(127.0, u)) + PAD - 0.5) / (w - 1),
        (max(0.0, min(255.0, v)) + PAD - 0.5) / (h - 1),
    )


def _canvas(image, values):
    _, _, w, h, ox, oy, cw, ch = values
    if image.size != (w, h) or (cw, ch) != (128, 256):
        raise ValueError("WSN source packing changed")
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    pixels = canvas.load()
    filled = {
        (x, y): pixels[x, y][:3]
        for y in range(ch)
        for x in range(cw)
        if pixels[x, y][3] >= 24
    }
    queue = deque(filled)
    while queue:
        x, y = queue.popleft()
        rgb = filled[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < cw and 0 <= ny < ch and (nx, ny) not in filled:
                filled[nx, ny] = rgb
                queue.append((nx, ny))
    for y in range(ch):
        for x in range(cw):
            pixel = pixels[x, y]
            pixels[x, y] = (pixel[:3] if pixel[3] else filled[x, y]) + (255,)
    padded = Image.new("RGBA", (cw + 2 * PAD, ch + 2 * PAD))
    padded.paste(canvas, (PAD, PAD))
    for y in range(ch):
        padded.putpixel((0, y + PAD), canvas.getpixel((0, y)))
        padded.putpixel((cw + 2 * PAD - 1, y + PAD), canvas.getpixel((cw - 1, y)))
    for x in range(cw):
        padded.putpixel((x + PAD, 0), canvas.getpixel((x, 0)))
        padded.putpixel((x + PAD, ch + 2 * PAD - 1), canvas.getpixel((x, ch - 1)))
    for x, y, sx, sy in (
        (0, 0, 0, 0),
        (cw + 2 * PAD - 1, 0, cw - 1, 0),
        (0, ch + 2 * PAD - 1, 0, ch - 1),
        (cw + 2 * PAD - 1, ch + 2 * PAD - 1, cw - 1, ch - 1),
    ):
        padded.putpixel((x, y), canvas.getpixel((sx, sy)))
    return padded


def _patch(canvas, box, accept):
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    coords = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if accept(*canvas.getpixel((x0 + x + PAD, y0 + y + PAD))[:3])
    ]
    if not coords:
        raise ValueError(f"No source-owned WSN material pixels in {box}")
    patch = Image.new("RGBA", (width, height))
    patch.putdata(
        [
            canvas.getpixel((x0 + x + PAD, y0 + y + PAD))[:3] + (255,)
            for x, y in nearest_pixels(coords, width, height)
        ]
    )
    colors = list(patch.getdata())
    base = tuple(sorted(p[i] for p in colors)[len(colors) // 2] for i in range(3))
    patch.putdata(
        [
            tuple(max(base[i] - 4, min(base[i] + 4, p[i])) for i in range(3)) + (255,)
            for p in colors
        ]
    )
    return patch


def _materials(name, art, values, images):
    root = PREFIX + name + "_"
    if root + "source" in images:
        return {k: root + k for k in ("source", "panel", "frame_side")}, images[
            root + "source"
        ].size
    canvas = _canvas(art, values)
    images[root + "source"] = canvas
    row = SOURCE[name]
    if row["facing"] == "S":
        regions = {
            "panel": ((101, 80, 108, 87), lambda r, g, b: max(r, g, b) < 60),
            "frame_side": (
                (64, 84, 70, 90),
                lambda r, g, b: 90 < r < 185 and r > g > b,
            ),
        }
    else:
        regions = {
            "panel": ((13, 80, 20, 87), lambda r, g, b: max(r, g, b) < 60),
            "frame_side": (
                (58, 84, 64, 90),
                lambda r, g, b: 90 < r < 185 and r > g > b,
            ),
        }
    for key, (box, accept) in regions.items():
        images[root + key] = _patch(canvas, box, accept)
    return {k: root + k for k in ("source", "panel", "frame_side")}, canvas.size


def _face(mesh, row, points, material, size, source=False):
    points = list(points)
    uv = [_uv(*_screen(p), size) for p in points] if source else None
    mesh.face(points, material, uv)


def _solid(
    mesh,
    row,
    source_loop,
    depth,
    thickness,
    material,
    size,
    front_source=False,
    side_material=None,
    back_material=None,
):
    start = len(mesh.faces)
    front = [_point(row, u, v, depth) for u, v in source_loop]
    back = [_point(row, u, v, depth - thickness) for u, v in source_loop]
    cam = (1, 0, 0) if row["facing"] == "E" else (0, 1, 0)

    def normal(points):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        return (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )

    if sum(normal(front)[i] * cam[i] for i in range(3)) < 0:
        front.reverse()
        back.reverse()
    _face(mesh, row, front, material, size, front_source)
    _face(mesh, row, back[::-1], back_material or material, size)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        _face(
            mesh,
            row,
            [front[i], back[i], back[j], front[j]],
            side_material or material,
            size,
        )
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "WSN panel")
    ]


def _frame(mesh, row, materials, size):
    start = len(mesh.faces)
    outer, inner = row["outer"], row["inner"]
    cam = (1, 0, 0) if row["facing"] == "E" else (0, 1, 0)
    of = [_point(row, u, v, FRONT) for u, v in outer]
    inf = [_point(row, u, v, FRONT) for u, v in inner]
    ob = [_point(row, u, v, 0) for u, v in outer]
    inb = [_point(row, u, v, 0) for u, v in inner]
    for i in range(4):
        j = (i + 1) % 4
        points = [of[i], of[j], inf[j], inf[i]]
        v1 = tuple(points[1][k] - points[0][k] for k in range(3))
        v2 = tuple(points[2][k] - points[0][k] for k in range(3))
        n = (
            v1[1] * v2[2] - v1[2] * v2[1],
            v1[2] * v2[0] - v1[0] * v2[2],
            v1[0] * v2[1] - v1[1] * v2[0],
        )
        reverse = sum(n[k] * cam[k] for k in range(3)) < 0
        if reverse:
            points.reverse()
        _face(mesh, row, points, materials["source"], size, True)
        back_by_front = {of[i]: ob[i], of[j]: ob[j], inf[j]: inb[j], inf[i]: inb[i]}
        back = [back_by_front[p] for p in points[::-1]]
        _face(mesh, row, back, materials["frame_side"], size)
        outer_a, outer_b = (of[j], of[i]) if reverse else (of[i], of[j])
        outer_ba, outer_bb = back_by_front[outer_a], back_by_front[outer_b]
        _face(
            mesh,
            row,
            [outer_b, outer_a, outer_ba, outer_bb],
            materials["frame_side"],
            size,
        )
        inner_a, inner_b = (inf[i], inf[j]) if reverse else (inf[j], inf[i])
        inner_ba, inner_bb = back_by_front[inner_a], back_by_front[inner_b]
        _face(
            mesh,
            row,
            [inner_b, inner_a, inner_ba, inner_bb],
            materials["frame_side"],
            size,
        )
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "WSN frame")
    ]


def _validate(mesh):
    for start, stop, label in mesh._shells:
        edges = {}
        volume = 0.0
        for points, _, _ in mesh.faces[start:stop]:
            if any(not math.isfinite(v) for p in points for v in p):
                raise ValueError(f"{label} has non-finite vertices")
            for a, b in zip(points, points[1:] + points[:1]):
                qa, qb = tuple(round(v, 7) for v in a), tuple(round(v, 7) for v in b)
                edges.setdefault(tuple(sorted((qa, qb))), []).append((qa, qb))
            for i in range(1, len(points) - 1):
                a, b, c = points[0], points[i], points[i + 1]
                cr = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[k] * cr[k] for k in range(3)) / 6
        if any(len(v) != 2 or v[0] != v[1][::-1] for v in edges.values()):
            raise ValueError(f"{label} has open or inconsistently directed edges")
        if not math.isfinite(volume) or volume <= 0:
            raise ValueError(f"{label} has non-positive signed volume {volume}")
        if min(p[2] for f, _, _ in mesh.faces[start:stop] for p in f) < -1e-7:
            raise ValueError(f"{label} below floor")


def _make_one(name, props, values, image, images, source_art):
    row = SOURCE[name]
    if tuple(values) != row["values"] or props != EXPECTED_PROPS[name]:
        raise ValueError(f"Audited WSN metadata changed for {name}")
    if (
        source_art is None
        or name not in source_art
        or tuple(source_art[name][0]) != row["values"]
    ):
        raise ValueError("Original Estate 39 source art is required")
    original = source_art[name][1]
    if hashlib.sha256(original.tobytes()).hexdigest() != row["rgba_sha"]:
        raise ValueError(f"WSN source pixel hash changed for {name}")
    props_sha = hashlib.sha256(
        json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if props_sha != row["props_sha"]:
        raise ValueError(f"WSN source property hash changed for {name}")
    mats, size = _materials(name, original, values, images)
    mesh = Mesh()
    _solid(
        mesh,
        row,
        row["inner"],
        FRONT - 0.004,
        FRONT - 0.009,
        mats["source"],
        size,
        True,
        side_material=mats["panel"],
        back_material=mats["panel"],
    )
    _frame(mesh, row, mats, size)
    _validate(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget")
    return mesh, (
        f"Wall-mounted locker with the original framed blossom panel and recessed backing; {mesh.triangles()} triangles."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    return _make_one(name, props, values, image, images, source_art)
