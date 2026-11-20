"""Awnings with source-measured fabric edges, brackets, and physical tears."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from raccoon_juke_box import triangulate

OWNER = "HavenFall"
PREFIX = "havenfall_awnings_"
K = 78.383666
CORNERS = ((60, 138), (124, 169), (64, 231.5), (0, 200.5))
TEAR = (
    (36.3, 216.8),
    (38.6, 217.3),
    (39.5, 219.1),
    (42.3, 219.2),
    (43.9, 217.7),
    (44.6, 215.1),
    (42.0, 214.7),
    (40.2, 215.5),
)
HEM = (
    218,
    220,
    221,
    222,
    222,
    222,
    221,
    220,
    227,
    229,
    230,
    230,
    230,
    230,
    230,
    229,
    234,
    236,
    238,
    238,
    239,
    238,
    237,
    241,
    243,
    243,
    244,
    244,
    243,
    243,
    241,
    239,
    235,
)
FABRIC_COLORS = ("blue", "tan", "wine", "grey", "green")
COLORS = {
    "blue": (94, 110, 144),
    "tan": (134, 117, 86),
    "wine": (130, 81, 90),
    "grey": (109, 116, 121),
    "green": (84, 126, 96),
    "brace": (59, 56, 53),
}


def face_ring(u, v, skin=0):
    s = (62.5 * (u - 60) + 60 * (v - 138)) / 5860
    t = (64 * (v - 138) - 31 * (u - 60)) / 5860
    x, y = -0.5625 + s, -0.50 + 0.9375 * t
    z = (224 + 32 * (x + y) - v) / K + skin
    return x, y, z


def roof(mesh, torn, material):
    holes = [TEAR] if torn else []
    points, triangles = triangulate(CORNERS, holes)
    top = [face_ring(*p) for p in points]
    bottom = [face_ring(*p, -0.020) for p in points]
    for tri in triangles:
        mesh.face([top[i] for i in tri], material)
        mesh.face([bottom[i] for i in reversed(tri)], material)
    for ring in [CORNERS, *holes]:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            mesh.face(
                [
                    face_ring(*b),
                    face_ring(*a),
                    face_ring(*a, -0.020),
                    face_ring(*b, -0.020),
                ],
                material,
            )


def scalloped_apron(mesh, material):
    top_left = []
    lower_left = []
    for i, v in enumerate(HEM):
        u = 2 * i
        x, y, z = face_ring(u, 200.5 + 31 * u / 64)
        top_left.append((x, y - 0.012, z + 0.007))
        lower_left.append((x, y - 0.012, (224 + 32 * (x + y - 0.012) - (v + 0.35)) / K))
    top_right = [(x, y + 0.022, z - 0.005) for x, y, z in top_left]
    lower_right = [(x, y + 0.022, z) for x, y, z in lower_left]
    for i in range(len(HEM) - 1):
        j = i + 1
        a, b = top_left[i], top_left[j]
        c, d = top_right[i], top_right[j]
        e, f = lower_left[i], lower_left[j]
        g, h = lower_right[i], lower_right[j]
        for ring in ((a, b, d, c), (e, g, h, f), (a, e, f, b), (c, d, h, g)):
            mesh.face(list(ring), material)
    mesh.face([top_left[0], top_right[0], lower_right[0], lower_left[0]], material)
    mesh.face([top_right[-1], top_left[-1], lower_left[-1], lower_right[-1]], material)


def side_bracket(mesh):
    x = 0.410
    material = PREFIX + "brace"

    def point(u, v):
        y = x - (u - 64) / 64
        return (x, y, (224 + 32 * (x + y) - v) / K)

    mesh.box(0.391, 0.426, -0.500, -0.461, 0.217, 0.670, material)
    mesh.segment(point(122.4, 169), point(122.4, 203), 0.013, material, 8)
    mesh.segment(point(121.9, 201.9), point(65.3, 231.2), 0.014, material, 8)
    mesh.segment(point(121.6, 202.9), point(103.0, 192.9), 0.010, material, 7)
    mesh.segment(point(103.0, 192.9), point(101.8, 188.6), 0.012, material, 7)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-canopy-01_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    facing = props["Facing"]
    tint_index = (number - 8) // 16
    tone = FABRIC_COLORS[tint_index]
    color = PREFIX + tone
    for key in (tone, "brace"):
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*COLORS[key], 255))
    torn = number % 16 in (3, 9)
    mesh = Mesh()
    roof(mesh, torn, color)
    scalloped_apron(mesh, color)
    side_bracket(mesh)
    if facing == "E":
        mesh.faces = [
            (
                [(y, x + 0.03125, z + 1 / K) for x, y, z in reversed(points)],
                role,
                list(reversed(uv)),
            )
            for points, role, uv in mesh.faces
        ]
    paint_observed_faces(mesh, name, values, image, images)
    if torn:
        detailing = "with a true irregular tear and matching frayed cloth"
    elif number % 16 in (0, 1, 11, 12):
        detailing = "with the original independently mapped repair patches"
    else:
        detailing = "with the original unpatched cloth"
    return (
        mesh,
        f"Wall-supported sloped awning with shaped fabric valance and open metal side brace, {detailing}",
    )
