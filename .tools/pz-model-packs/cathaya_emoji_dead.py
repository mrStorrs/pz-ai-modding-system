"""Solid source-contoured skull and jaw wall cutouts."""

from PIL import Image
from model_geometry import Mesh
from raccoon_rpd_police_badge import _contours, _ear, _area

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_118": "E", "cathaya_furniture_03_119": "S"}
K = 78.383666
DEPTH = 0.003


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if props.get("Facing") != facing or props.get("MoveType") != "WallObject":
        raise ValueError("Skull cutout placement metadata changed")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Skull source scale changed")
    prefix = "cathaya_skull_cutout_" + name
    print_key = prefix + "_print"
    back_key = prefix + "_back"
    padded = Image.new("RGBA", (image.width + 6, image.height + 6))
    padded.paste(image, (3, 3))
    images.setdefault(print_key, padded)
    pixels = [p[:3] for p in image.getdata() if p[3] >= 128]
    color = tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))
    images.setdefault(back_key, Image.new("RGBA", (8, 8), color + (255,)))
    rings = _contours(image.getchannel("A").point(lambda a: 255 if a >= 32 else 0))
    if len(rings) != 2 or any(_area(r) <= 0 for r in rings):
        raise ValueError("Expected two source skull/jaw silhouettes")

    def point(p, back=False):
        u, v = p[0] + values[4], p[1] + values[5]
        plane = -0.5 + DEPTH
        if facing == "E":
            x, y = plane, plane - (u - 64) / 64
        else:
            x, y = plane + (u - 64) / 64, plane
        z = (224 + 32 * (x + y) - v) / K
        if back:
            if facing == "E":
                x = -0.5
            else:
                y = -0.5
        return x, y, z

    def uv(p):
        return ((p[0] + 2.5) / (image.width + 5), (p[1] + 2.5) / (image.height + 5))

    def outward(ps, st, target):
        a, b, c = ps[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(n[i] * target[i] for i in range(3)) < 0:
            return ps[::-1], st[::-1]
        return ps, st

    mesh = Mesh()
    target = (1, 0, 0) if facing == "E" else (0, 1, 0)
    for ring in rings:
        for ids in _ear(ring):
            ps, st = outward(
                [point(ring[i]) for i in ids], [uv(ring[i]) for i in ids], target
            )
            mesh.face(ps, print_key, st)
            ps, st = outward(
                [point(ring[i], True) for i in ids],
                [(0.5, 0.5)] * 3,
                tuple(-x for x in target),
            )
            mesh.face(ps, back_key, st)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            front = [point(a), point(b)]
            rear = [point(a, True), point(b, True)]
            ps = [front[1], front[0], rear[0], rear[1]]
            mesh.face(ps, back_key)
    return (
        mesh,
        "Two individually closed skull/jaw wall cutouts, source-contoured print, sampled plain reverse, finite 0.003 thickness and actual wall backing",
    )
