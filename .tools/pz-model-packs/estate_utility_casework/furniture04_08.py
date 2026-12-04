"""Stackable AC-02 steel crates with six latch pockets and a recessed mesh lid."""

from PIL import Image
from model_geometry import Mesh
from estate_utility_casework.furniture04_00 import HEIGHT, _materials, _panel

NAMES = tuple(f"robin_furniture04_{i}" for i in range(8, 11))
POCKETS = [
    (u - 0.045, u + 0.045, v - 0.08, v + 0.08, 0.020)
    for u in (0.12, 0.47, 0.83)
    for v in (0.163, 0.87)
]
GRILLE = (0.115, 0.860, 0.395, 0.665, 0.032)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    level = NAMES.index(name)
    if (props.get("GroupName"), props.get("CustomName"), props.get("Surface")) != (
        "Ro-MG AC-02",
        "Crate",
        str(32 * (level + 1)),
    ):
        raise ValueError(f"AC-02 crate metadata changed for {name}")
    if (
        not source_art
        or name not in source_art
        or tuple(values[2:]) != (110, 120, 8, 129 - level * 62, 128, 256)
    ):
        raise ValueError(f"AC-02 source art changed for {name}")
    keys = _materials(name, image, images)
    mesh = Mesh()
    zbase = level * HEIGHT

    def point(u, v, depth=0):
        return -0.461 + 0.86 * v, 0.415 - 0.86 * u, zbase + HEIGHT - depth

    screen_key = f"estate_ac02_{name}_grille"
    backing_key = f"estate_ac02_{name}_backing"
    screen = images[keys["lid"]].copy()
    for u in range(8, 55):
        for v in range(26, 42):
            pixel = screen.getpixel((u, v))
            if sum(pixel[:3]) < 162:
                screen.putpixel((u, v), (*pixel[:3], 0))
    images[screen_key] = screen
    images[backing_key] = Image.new("RGBA", (4, 4), (40, 39, 39, 255))
    holes = [*POCKETS, GRILLE]
    us = sorted({0, 1, *(v for hole in holes for v in hole[:2])})
    vs = sorted({0, 1, *(v for hole in holes for v in hole[2:4])})

    def depth(u, v):
        return next((dep for a, b, c, d, dep in holes if a < u < b and c < v < d), 0)

    def face(vertices, material=None):
        mesh.face(
            [point(*p) for p in vertices],
            material or keys["lid"],
            [p[:2] for p in vertices],
        )

    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            u, v = (a + b) / 2, (c + d) / 2
            h = depth(u, v)
            face(
                [(a, c, h), (b, c, h), (b, d, h), (a, d, h)],
                backing_key if h == GRILLE[4] else None,
            )
            for l, r, near in (
                ((a, c), (b, c), depth(u, c - 0.00001)),
                ((b, c), (b, d), depth(b + 0.00001, v)),
                ((b, d), (a, d), depth(u, d + 0.00001)),
                ((a, d), (a, c), depth(a - 0.00001, v)),
            ):
                if near < h:
                    face([(*r, h), (*l, h), (*l, near), (*r, near)])

    a, b, c, d, _ = GRILLE
    aperture = [
        (a - 0.001, c - 0.001),
        (b + 0.001, c - 0.001),
        (b + 0.001, d + 0.001),
        (a - 0.001, d + 0.001),
    ]
    upper = [(*uv, 0.009) for uv in aperture]
    lower = [(*uv, 0.011) for uv in aperture]
    face(upper, screen_key)
    face(lower[::-1], screen_key)
    for i in range(4):
        j = (i + 1) % 4
        face([upper[i], lower[i], lower[j], upper[j]])
    for edge, stops, normal, key in (
        (lambda t: (0, t), vs, (0, 1, 0), "skull"),
        (lambda t: (t, 1), us, (1, 0, 0), "emblem"),
        (lambda t: (1, 1 - t), [1 - v for v in reversed(vs)], (0, -1, 0), "reverse"),
        (lambda t: (1 - t, 0), [1 - u for u in reversed(us)], (-1, 0, 0), "reverse"),
    ):
        tl, tr = point(*edge(0)), point(*edge(1))
        corners = (tl, tr, (*tr[:2], zbase), (*tl[:2], zbase))
        start = len(mesh.faces)
        _panel(mesh, corners, normal, keys[key], 0.014)
        # Subdivide the outside lip to share every vertex with the perforated lid.
        pts, mat, uv = mesh.faces.pop(start)
        outline = [point(*edge(t)) for t in stops] + pts[-2:]
        coords = [(t, 0) for t in stops] + uv[-2:]
        center = tuple(sum(p[k] for p in pts) / 4 for k in range(3))
        mid = (0.5, 0.0275)
        for k, p in enumerate(outline):
            q = (k + 1) % len(outline)
            mesh.face([center, p, outline[q]], mat, [mid, coords[k], coords[q]])
    bottom = [(0, 0), (0, 1), (1, 1), (1, 0)]
    mesh.face([(*point(u, v)[:2], zbase) for u, v in bottom], keys["bottom"], bottom)
    return (
        mesh,
        "Stackable steel crate with six sunken latch pockets, a central mesh grille and source-marked graphite panels.",
    )
