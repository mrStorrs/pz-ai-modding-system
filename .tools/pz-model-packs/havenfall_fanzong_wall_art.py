"""Finite HavenFall art panels with original trim and efficient opaque backing."""

from collections import deque
from hashlib import sha256
from statistics import median

from PIL import Image

from cathaya_radioactive_barrel import padded

from cathaya_emoji_restricted import (
    _area,
    _loops,
    _separate_touching_holes,
    _split_repeated_vertices,
)
from model_geometry import Mesh
from raccoon_juke_box import inside, simplify, triangulate

OWNER = "HavenFall"
PREFIX = "havenfall_fanzong_"
SOURCE = {
    "HavenFall-f_wallvines-03_16": (
        (67, 789, 5, 95, 61, 161, 128, 256),
        "6a01b31249a80394fdb2ac66bc246ac0ff555fcad27d8e284fd176155c488e15",
        {
            "CustomName": "Painting04-1",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_17": (
        (499, 770, 64, 198, 2, 58, 128, 256),
        "f070c03d8eafce5848621a38579666398d6d280273c359acbfc28ab819458626",
        {
            "CustomName": "Painting04-2",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_18": (
        (287, 767, 64, 213, 2, 43, 128, 256),
        "565dc75ac4703ad4bf6ddef2f995d61d23ce78e2d17202c343c05d91f62f1bb1",
        {
            "CustomName": "Painting04-3",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_19": (
        (565, 770, 64, 187, 2, 69, 128, 256),
        "50c1ff1d7d2d656b8bfba3bd8178a97dac4907c2373bc586b5792612c3697fd2",
        {
            "CustomName": "Painting04-4",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_20": (
        (221, 767, 64, 217, 2, 39, 128, 256),
        "d10f6c6e47ce852574b79d4a3eb32efaa337b95a588b710caa7142bbea6b43a0",
        {
            "CustomName": "Painting04-5",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_21": (
        (762, 743, 63, 194, 2, 62, 128, 256),
        "482c087d95322982fdca79984a5349d6ec0e02c2138e0ca2face832eeec6c9e4",
        {
            "CustomName": "Painting04-6",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_24": (
        (75, 727, 64, 256, 2, 0, 128, 256),
        "ed1f3c401217d850ccaa9ae5a93505f55ead47e61368d49abbba57254284f4da",
        {
            "CustomName": "Painting03-1",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_25": (
        (301, 509, 64, 256, 2, 0, 128, 256),
        "e395bb12310925ac0490f1d3074ccae08e6f2a208611cbf172a8b648f9f6ce4e",
        {
            "CustomName": "Painting03-2",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_26": (
        (367, 507, 64, 256, 2, 0, 128, 256),
        "de5f3f833ad883bd5fe8e816b856e0aaeaaa9119829f8d73416a4ed9389aa0ba",
        {
            "CustomName": "Painting03-3",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_27": (
        (433, 473, 64, 256, 2, 0, 128, 256),
        "d5e998152c67f6a73058f526d33f105ba369d1ac1c469905b7691b6e6c03a931",
        {
            "CustomName": "Painting03-4",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_28": (
        (499, 512, 64, 256, 2, 0, 128, 256),
        "be99feee93cd28a05e8f08cc4b8179351b263e853432cc66f9f2a6f64705760f",
        {
            "CustomName": "Painting03-5",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_29": (
        (697, 743, 63, 256, 2, 0, 128, 256),
        "bffb9a918ff565ef25383c5d56d80baff06bf07146b44fc3d0e9100c057a8ae7",
        {
            "CustomName": "Painting03-6",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_32": (
        (565, 512, 64, 256, 2, 0, 128, 256),
        "0721027e1918721a5cd9bdf3912bedbfea6ecad80e2b088e67078c6ee399e698",
        {
            "CustomName": "Painting02-1",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_33": (
        (367, 765, 64, 256, 2, 0, 128, 256),
        "dbe655f53508d25fae5599d909eb88c0c1d6cd5055da1ffd0c19b8a028be2838",
        {
            "CustomName": "Painting02-2",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_34": (
        (631, 507, 64, 256, 2, 0, 128, 256),
        "67ae860b51ec4161309c1c45f3f6db69b620e1255539dc35da62faea25690c61",
        {
            "CustomName": "Painting02-3",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_35": (
        (433, 731, 64, 256, 2, 0, 128, 256),
        "c7c258995c1978bb7eb8a447ade8db40c126f96cc5f8b7c75d51e9e7adaa7d4c",
        {
            "CustomName": "Painting02-4",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_36": (
        (714, 485, 64, 256, 2, 0, 128, 256),
        "52b3d8085b37d4e79e29efadcbcdbd14a38ccf62bc888b0ce0365ff14d751d64",
        {
            "CustomName": "Painting02-5",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_37": (
        (228, 509, 71, 256, 2, 0, 128, 256),
        "b86d0a31b0ca8b1d8ef88a1d67d7a5b1eeca673980cfea08b0fea1d7b5f8fb2a",
        {
            "CustomName": "Painting02-6",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_40": (
        (153, 647, 66, 256, 0, 0, 128, 256),
        "bdddbdb1fcd8349dce5de589ec5fcee95740e8e9037c2a65218289acc0feda7c",
        {
            "CustomName": "Painting01-1",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_41": (
        (792, 468, 64, 256, 2, 0, 128, 256),
        "92a56de62e0f06f288c306e70ccc6d7c0c0b3f0c0b12ce4a287e7298ff9bd748",
        {
            "CustomName": "Painting01-2",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_42": (
        (858, 479, 64, 256, 2, 0, 128, 256),
        "d45de9b37e3f5277ec99b38ae92bc8c40720277820a95a7ba99834b73d31a32a",
        {
            "CustomName": "Painting01-3",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_43": (
        (631, 765, 64, 256, 2, 0, 128, 256),
        "6fdf09e75b392a6092dee456de8f3f0abae7469d83fc56422312145b16db5656",
        {
            "CustomName": "Painting01-4",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_44": (
        (924, 479, 64, 256, 2, 0, 128, 256),
        "90e58f56bee7e97a9047110114284e926a55143a025ac079e38c0d403befd00b",
        {
            "CustomName": "Painting01-5",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
    "HavenFall-f_wallvines-03_45": (
        (866, 681, 63, 256, 2, 0, 128, 256),
        "bcc29fb8706364ea6a6c5475c319f35882bcd979831560be0f954e33d64969aa",
        {
            "CustomName": "Painting01-6",
            "Facing": "E",
            "GroupName": "ESHF_fanzong",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "10",
            "WallOverlay": "",
            "alwaysDraw": "",
        },
    ),
}
NAMES = tuple(SOURCE)
FRONT = -0.47
WALL = -0.50
K = 78.383666


def _components(image):
    mask = image.getchannel("A")
    w, h = mask.size
    pixels = mask.load()
    counts = mask.histogram()
    partially_visible = sum(counts[30:])
    inked = sum(counts[128:])
    cutoff = 58 if partially_visible > 1.23 * max(1, inked) else 30
    active = {(x, y) for y in range(h) for x in range(w) if pixels[x, y] >= cutoff}
    groups = []
    while active:
        start = min(active, key=lambda q: (q[1], q[0]))
        active.remove(start)
        queue = deque([start])
        points = [start]
        while queue:
            x, y = queue.popleft()
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in active:
                    active.remove(q)
                    queue.append(q)
                    points.append(q)
        if len(points) >= 7:
            groups.append(points)
    return groups


def _simplified(loop, epsilon):
    i = max(range(len(loop)), key=lambda k: (loop[k][0], loop[k][1]))
    path = loop[i:] + loop[:i] + [loop[i]]
    x, y = path[0]
    j = max(
        range(1, len(path) - 1),
        key=lambda k: (path[k][0] - x) ** 2 + (path[k][1] - y) ** 2,
    )
    return simplify(path[: j + 1], epsilon)[:-1] + simplify(path[j:], epsilon)[:-1]


def _profile(group, name, narrow):
    original = _separate_touching_holes(
        [loop for traced in _loops(group) for loop in _split_repeated_vertices(traced)]
    )
    positive = [loop for loop in original if _area(loop) > 0]
    negative = [loop for loop in original if _area(loop) < -2.6]
    for outer in positive:
        holes = [loop for loop in negative if inside(loop[0], outer)]
        for tolerance in (0.29, 0.12, 0) if narrow else (0.74, 0.46, 0.24, 0):
            surround = _simplified(outer, tolerance)
            if len(surround) < 3:
                continue
            rings = [surround]
            for hole in holes:
                simplified = _simplified(hole, tolerance)
                if len(simplified) >= 3 and _area(simplified) < -2:
                    rings.append(simplified)
            try:
                points, triangles = triangulate(rings[0], rings[1:])
            except (AssertionError, ValueError):
                continue
            used = {
                tuple(sorted((points[a], points[b])))
                for tri in triangles
                for a, b in zip(tri, tri[1:] + tri[:1])
            }
            if any(
                tuple(sorted((a, b))) not in used
                for ring in rings
                for a, b in zip(ring, ring[1:] + ring[:1])
            ):
                continue
            yield rings, points, triangles
            break
        else:
            raise ValueError(f"Could not triangulate audited print silhouette: {name}")


def _world(p, x, values):
    u, v = p[0] + values[4], p[1] + values[5]
    y = x + 1 - u / 64
    return x, y, (224 + 32 * (x + y) - v) / K


def _finish(image):
    albedo = Image.new("RGBA", image.size)
    colors = list(image.getdata())
    pixels = []
    for r, g, b, a in colors:
        exposure = max(0.755, max(r, g, b) / 255)
        pixels.append(tuple(min(255, round(c / exposure)) for c in (r, g, b)) + (a,))
    albedo.putdata(pixels)
    if image.width <= 8:
        albedo = padded(albedo)
    threshold = max(30, round(max(p[3] for p in colors) * 0.79))
    wood = tuple(median(p[c] for p in colors if p[3] >= threshold) for c in range(3))
    tone = tuple(max(15, min(128, round(c * 0.45))) for c in wood)
    back = Image.new("RGBA", (16, 16))
    back.putdata(
        [
            tuple(
                round(c * (0.89 + 0.018 * ((x * 11 + y * 3 + x * y) % 12)))
                for c in tone
            )
            + (255,)
            for y in range(16)
            for x in range(16)
        ]
    )
    return albedo, back


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    metadata, digest, expected = SOURCE[name]
    actual = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if actual != expected:
        raise ValueError(f"Audited HavenFall art properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall artwork is required: {name}")
    for record, crop in ((values, image), source_art[name]):
        if (
            tuple(record) != metadata
            or crop.mode != "RGBA"
            or crop.size != metadata[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall artwork changed: {name}")
    token = PREFIX + name.rsplit("_", 1)[1]
    art, back = token + "_art", token + "_back"
    if art not in images:
        images[art], images[back] = _finish(image)
    mesh = Mesh()
    w, h = image.size
    for group in _components(image):
        for rings, points, triangles in _profile(group, name, w <= 8):
            front = [_world(p, FRONT, values) for p in points]
            rear = [_world(p, WALL, values) for p in points]
            if w <= 8:
                uv = [((x + 0.5) / (w + 1), (y + 0.5) / (h + 1)) for x, y in points]
            else:
                uv = [
                    (
                        max(0, min(1, (x - 0.5) / max(1, w - 1))),
                        max(0, min(1, (y - 0.5) / max(1, h - 1))),
                    )
                    for x, y in points
                ]
            rear_uv = [(x / w, y / h) for x, y in points]
            for tri in triangles:
                mesh.face([front[i] for i in tri], art, [uv[i] for i in tri])
                mesh.face(
                    [rear[i] for i in reversed(tri)],
                    back,
                    [rear_uv[i] for i in reversed(tri)],
                )
            for ring in rings:
                for a, b in zip(ring, ring[1:] + ring[:1]):
                    mesh.face(
                        [
                            _world(b, FRONT, values),
                            _world(a, FRONT, values),
                            _world(a, WALL, values),
                            _world(b, WALL, values),
                        ],
                        back,
                    )
    if not mesh.faces or mesh.triangles() > 5000:
        raise ValueError(f"HavenFall source contour exceeds drawable limits: {name}")
    return (
        mesh,
        "Source-contoured painted print with a finite backing seated against the original wall plane.",
    )
