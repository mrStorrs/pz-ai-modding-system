"""Two-cell woven hammock with finite cloth supported by curved timber ends."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {f"HavenFall-tables-01_{i}" for i in range(80, 84)}
CLOTH = "havenfall_hammock_canvas"
TIMBER = "havenfall_hammock_wood"
ROPE = "havenfall_hammock_rope"
GRID = {"E": ((0, 0), (1, 0)), "S": ((0, 0), (0, 1))}
CROSS = tuple(-1 + 2 * i / 14 for i in range(15))


def cloth_point(x, t):
    length = max(-1, min(1, (x - 0.5) / 0.696))
    spread = 0.334 - 0.038 * abs(length) ** 1.5
    y = spread * t
    z = 0.324 + 0.565 * abs(length) ** 1.76 + 0.133 * t * t
    z += 0.017 * math.cos(t * math.pi * 6) * (0.48 + 0.52 * abs(length))
    return (x, y, z)


def make_cloth(mesh):
    # A shared midpoint produces matching vertices at the native cell seam.
    samples = [-0.196 + 0.696 * i / 14 for i in range(15)]
    samples += [0.5 + 0.696 * i / 14 for i in range(1, 15)]
    top = [[cloth_point(x, t) for t in CROSS] for x in samples]
    bottom = [[(x, y, z - 0.019) for x, y, z in row] for row in top]
    for i, (one, two) in enumerate(zip(top, top[1:])):
        for j in range(len(CROSS) - 1):
            a, b, c, d = one[j], two[j], two[j + 1], one[j + 1]
            mesh.face([a, b, c], CLOTH)
            mesh.face([a, c, d], CLOTH)
            one_l, two_l = bottom[i], bottom[i + 1]
            a, b, c, d = one_l[j], two_l[j], two_l[j + 1], one_l[j + 1]
            mesh.face([c, b, a], CLOTH)
            mesh.face([d, c, a], CLOTH)
    for i in range(len(top) - 1):
        mesh.face([bottom[i][0], bottom[i + 1][0], top[i + 1][0], top[i][0]], CLOTH)
        mesh.face([bottom[i + 1][-1], bottom[i][-1], top[i][-1], top[i + 1][-1]], CLOTH)
    for j in range(len(CROSS) - 1):
        mesh.face([bottom[0][j + 1], bottom[0][j], top[0][j], top[0][j + 1]], CLOTH)
        mesh.face([bottom[-1][j], bottom[-1][j + 1], top[-1][j + 1], top[-1][j]], CLOTH)
    return samples[0], samples[-1]


def stand(mesh):
    # Sweep one continuous bent beam and share its true cut surface at assembly.
    points = []
    for i in range(25):
        t = 2 * i / 24 - 1
        x = 0.5 + 0.945 * t
        z = 0.064 + 1.263 * abs(t) ** 2.92
        slope = math.copysign(1.263 * 2.92 * abs(t) ** 1.92 / 0.945, t)
        length = math.hypot(1, slope)
        cross = (-slope / length, 0, 1 / length)
        points.append(
            [
                (x + 0.040 * b * cross[0], 0.044 * a, z + 0.044 * b * cross[2])
                for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))
            ]
        )
    mesh.face(list(reversed(points[0])), TIMBER)
    for lower, upper in zip(points, points[1:]):
        for j in range(4):
            k = (j + 1) % 4
            mesh.face([lower[j], lower[k], upper[k], upper[j]], TIMBER)
    mesh.face(points[-1], TIMBER)
    for direction in (-1, 1):
        anchor_x = 0.5 + direction * 0.538
        tie_x = 0.5 + direction * 0.945
        mesh.box(anchor_x - 0.046, anchor_x + 0.046, -0.392, 0.392, 0, 0.057, TIMBER)
        for side in (-1, 1):
            mesh.segment(
                (anchor_x, side * 0.295, 0.051),
                (anchor_x, 0, 0.311),
                0.022,
                TIMBER,
                sides=6,
            )
        mesh.frustum(tie_x, 0, 1.289, 0.041, 0.039, 0.069, TIMBER, 8)


def build():
    mesh = Mesh()
    ends = make_cloth(mesh)
    stand(mesh)
    for index, x in enumerate(ends):
        tie_x = 0.5 + (-0.945, 0.945)[index]
        mesh.segment(
            cloth_point(x, -1.02), cloth_point(x, 1.02), 0.029, TIMBER, sides=7
        )
        for t in (-0.94, -0.76, -0.55, -0.33, -0.12, 0.12, 0.33, 0.55, 0.76, 0.94):
            u, v, z = cloth_point(x, t)
            mesh.segment((tie_x, 0, 1.310), (u, v, z - 0.010), 0.0055, ROPE, sides=5)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = build()
    whole.faces = [
        (
            [
                (0.5 + 1.18 * (x - 0.5) + 0.075, y - 0.30 * (x - 0.5) + 0.075, z)
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in whole.faces
    ]
    if facing == "S":
        # Swap horizontal axes and reverse winding to preserve the mirrored reference.
        whole.faces = [
            ([(y, x, z) for x, y, z in reversed(points)], material, list(reversed(uv)))
            for points, material, uv in whole.faces
        ]
    mesh = partition(
        whole.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=GRID[facing])
    )
    for material, color in (
        (CLOTH, (151, 126, 92)),
        (ROPE, (167, 144, 105)),
        (TIMBER, (66, 48, 32)),
    ):
        images[material] = Image.new("RGBA", (1, 1), (*color, 255))
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "Two-cell hammock with a continuous sagged cloth shell, wooden spreaders and supporting cord fans",
    )
