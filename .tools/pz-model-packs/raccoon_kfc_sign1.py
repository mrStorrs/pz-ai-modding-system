"""Exclusive original KFC Sign1 sections of a supported, raked slatted fascia."""

from collections import deque
import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_kfc_0", "shisan_kfc_1", "shisan_kfc_2"}
PREFIX = "kfc_sign1_"
GRID = {"shisan_kfc_0": (0, 2), "shisan_kfc_1": (0, 1), "shisan_kfc_2": (0, 0)}
H = 170 / 78.383666
LENGTH = 5.71875
LEFT_Y = 2.203125
DEPTH = 0.0625
JOIN = 82.5
K = 0.125 / H
GAIN = 1 / (0.65 + 0.35 * (0.3 + 0.8660254 * K) / math.sqrt(1 + K * K))
GAIN_TOP = 1 / (0.65 + 0.35 * 0.8660254)
CUTS = {
    "shisan_kfc_0": (None, -45.5),
    "shisan_kfc_1": (-45.5, 20.5),
    "shisan_kfc_2": (20.5, JOIN),
}


def base_x(z):
    return -0.3125 - 0.125 * z / H


def front_depth(q):
    if q <= 0.0625 or q >= LENGTH - 0.0625:
        return 0
    depth = -0.004
    for n in range(25):
        center = 0.0745 + n * 0.234375
        if not 0.0625 < center < LENGTH - 0.0625:
            continue
        d = abs(q - center)
        if d <= 0.0065:
            depth = min(depth, -0.004 - 0.008 * (1 - d / 0.0065))
    return depth


def whole_component():
    """Complete six-cell physical component before source-column ownership cuts."""
    m = Mesh()
    qs = {0.0, 0.0625, 0.0705, LENGTH - 0.0705, LENGTH - 0.0625, LENGTH}
    for n in range(25):
        center = 0.0745 + n * 0.234375
        if 0.0625 < center < LENGTH - 0.0625:
            qs.update((center - 0.0065, center, center + 0.0065))
    qs = sorted(qs)
    zs = [0, 0.050, 0.058, H - 0.068, H - 0.060, H]

    def front(q, z):
        factor = min(1, max(0, (z - 0.05) / 0.008), max(0, (H - 0.060 - z) / 0.008))
        return (base_x(z) + front_depth(q) * factor, LEFT_Y + 0.21875 * z / H - q, z)

    def back(q, z):
        return (base_x(z) - DEPTH, LEFT_Y + 0.21875 * z / H - q, z)

    def polygon(ps, key, reverse=False):
        if reverse:
            ps = [ps[0]] + ps[:0:-1]
        for j in range(1, len(ps) - 1):
            points = [ps[0], ps[j], ps[j + 1]]
            a = [points[1][k] - points[0][k] for k in range(3)]
            b = [points[2][k] - points[0][k] for k in range(3)]
            normal = [
                a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
                for k in range(3)
            ]
            length = math.sqrt(sum(v * v for v in normal))
            normal = tuple(v / length for v in normal)
            m.face(points, key, [(0, 0), (1, 0), (1, 1)], normals=[normal] * 3)

    for za, zb in zip(zs, zs[1:]):
        for qa, qb in zip(qs, qs[1:]):
            polygon(
                [front(qa, za), front(qa, zb), front(qb, zb), front(qb, za)],
                PREFIX + "art",
            )
    polygon([back(0, 0), back(LENGTH, 0), back(LENGTH, H), back(0, H)], PREFIX + "red")
    polygon(
        [back(0, H), back(LENGTH, H)] + [front(q, H) for q in reversed(qs)],
        PREFIX + "art",
    )
    polygon(
        [back(0, 0), back(LENGTH, 0)] + [front(q, 0) for q in reversed(qs)],
        PREFIX + "art",
        True,
    )
    polygon(
        [back(0, 0), back(0, H)] + [front(0, z) for z in reversed(zs)], PREFIX + "art"
    )
    polygon(
        [back(LENGTH, 0), back(LENGTH, H)] + [front(LENGTH, z) for z in reversed(zs)],
        PREFIX + "art",
        True,
    )
    return m


def column_clip(mesh, low=None, high=None):
    out = Mesh()
    for face_index, (ps, key, uv) in enumerate(mesh.faces):
        normal = mesh.face_normals[face_index][0]
        vertices = list(zip(ps, uv))
        if low is not None:
            vertices = clip_polygon(vertices, -64, 64, 64 - low)
        if high is not None:
            vertices = clip_polygon(vertices, 64, -64, high - 64)
        vertices = clean_polygon(vertices)
        vertices = clean_polygon(
            [
                (tuple(math.floor(v * 1e6 + 0.5000001) / 1e6 for v in p), uv)
                for p, uv in vertices
            ]
        )
        for i in range(1, len(vertices) - 1):
            out.face(
                [vertices[j][0] for j in (0, i, i + 1)],
                key,
                [vertices[j][1] for j in (0, i, i + 1)],
                normals=[normal] * 3,
            )
    return out


def materials(images, art):
    if PREFIX + "art" in images:
        return
    canvas = Image.new("RGBA", (256, 320))
    for name in sorted(NAMES):
        v, im = art[name]
        gx, gy = GRID[name]
        canvas.alpha_composite(im, (128 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
    field = canvas.copy()
    valid = {
        (x, y)
        for y in range(320)
        for x in range(256)
        if canvas.getpixel((x, y))[3] > 160
    }
    todo = deque(sorted(valid))
    seen = set(valid)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < 256 and 0 <= q[1] < 320 and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                todo.append(q)
    pixels = field.load()
    for y in range(320):
        for x in range(256):
            gain = GAIN_TOP if 54 <= y + 0.5 * (x - 128) <= 58 else GAIN
            r, g, b, a = pixels[x, y]
            pixels[x, y] = tuple(min(255, round(v * gain)) for v in (r, g, b)) + (255,)
    images[PREFIX + "art"] = field
    images[PREFIX + "red"] = Image.new("RGBA", (8, 8), (150, 8, 7, 255))


def paint(mesh, images):
    out = Mesh()
    for face_index, (ps, key, uv) in enumerate(mesh.faces):
        if key == PREFIX + "art":
            uv = [
                (
                    (64 * (x - y) + 64 + 128 - 0.5) / 255,
                    (224 + 32 * (x + y) - 78.383666 * z - 0.5) / 319,
                )
                for x, y, z in ps
            ]
            if any(not 0 <= v <= 1 for p in uv for v in p):
                key = PREFIX + "red"
                uv = [(0, 0), (1, 0), (1, 1)]
        out.face(ps, key, uv, normals=mesh.face_normals[face_index])
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Sign1 needs all three original source sections")
    materials(images, source_art)
    m = column_clip(whole_component(), *CUTS[name])
    m = paint(m, images)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = m.transformed(dx=-gx, dy=-gy)
    return (
        m,
        "Original red KFC slatted fascia section with recessed grooves, raised trim, finite depth, floor edge and top-back wall contact; exclusive uncapped ownership joins",
    )
