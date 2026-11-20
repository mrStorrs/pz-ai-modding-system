"""Source-faithful high wall counter assemblies for HavenFall."""

import math
from itertools import pairwise

from model_geometry import Mesh
from PIL import Image

OWNER = "HavenFall"
PREFIX = "hf_hanging07_counter_"
NAMES = {"HavenFall-conuters-01_68": "S", "HavenFall-conuters-01_70": "E"}


def _projected_uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - 78.383666 * z) / 255
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def _carcass(source_key, wood_key, xs, ys, zs):
    mesh = Mesh()
    floor_top = zs[2]
    occupied = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for k in range(len(zs) - 1):
                x = (xs[i] + xs[i + 1]) * 0.5
                y = (ys[j] + ys[j + 1]) * 0.5
                z = (zs[k] + zs[k + 1]) * 0.5
                in_bounds = xs[0] <= x <= xs[-1] and ys[0] <= y <= ys[-1]
                if not in_bounds or not 1.818 <= z <= 2.4495:
                    continue
                is_cap = z >= 2.375
                in_body = zs[1] <= z < 2.375
                is_back = y <= -0.465 and in_body
                is_end = (x <= -0.46 or x >= 0.402) and in_body
                is_floor = zs[0] <= z <= floor_top
                is_upper = 2.31 <= z < 2.375
                is_divider = -0.035 <= x <= 0.005 and in_body
                at_front = y >= 0.075 and in_body
                door = -0.46 <= x <= -0.035 and floor_top <= z < 2.31 and y >= 0.035
                front_frame = at_front and (
                    x <= -0.46
                    or x >= 0.39
                    or -0.035 <= x <= 0.005
                    or z <= floor_top + 0.035
                    or z >= 2.31
                )
                if (
                    is_cap
                    or is_back
                    or is_end
                    or is_floor
                    or is_upper
                    or is_divider
                    or door
                    or front_frame
                ):
                    occupied.add((i, j, k))

    sides = [
        (
            (-1, 0, 0),
            lambda x, y, z: [
                (x, y, z),
                (x, y, z + 1),
                (x, y + 1, z + 1),
                (x, y + 1, z),
            ],
        ),
        (
            (1, 0, 0),
            lambda x, y, z: [
                (x + 1, y, z),
                (x + 1, y + 1, z),
                (x + 1, y + 1, z + 1),
                (x + 1, y, z + 1),
            ],
        ),
        (
            (0, -1, 0),
            lambda x, y, z: [
                (x, y, z),
                (x + 1, y, z),
                (x + 1, y, z + 1),
                (x, y, z + 1),
            ],
        ),
        (
            (0, 1, 0),
            lambda x, y, z: [
                (x, y + 1, z),
                (x, y + 1, z + 1),
                (x + 1, y + 1, z + 1),
                (x + 1, y + 1, z),
            ],
        ),
        (
            (0, 0, -1),
            lambda x, y, z: [
                (x, y, z),
                (x, y + 1, z),
                (x + 1, y + 1, z),
                (x + 1, y, z),
            ],
        ),
        (
            (0, 0, 1),
            lambda x, y, z: [
                (x, y, z + 1),
                (x + 1, y, z + 1),
                (x + 1, y + 1, z + 1),
                (x, y + 1, z + 1),
            ],
        ),
    ]
    for i, j, k in occupied:
        for (di, dj, dk), corners in sides:
            if (i + di, j + dj, k + dk) in occupied:
                continue
            ids = corners(i, j, k)
            points = [(xs[a], ys[b], zs[c]) for a, b, c in ids]
            normal = _normal(points)
            material = (
                source_key
                if sum(a * b for a, b in zip(normal, (0.6124, 0.6124, 0.5))) > 0
                else wood_key
            )
            mesh.face(points, material, [_projected_uv(p) for p in points])
    return mesh


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _outward_closed_components(mesh):
    edge_faces = {}
    for face_index, (points, _, _) in enumerate(mesh.faces):
        for i, a in enumerate(points):
            b = points[(i + 1) % len(points)]
            edge_faces.setdefault(tuple(sorted((a, b))), []).append(face_index)
    adjacency = [set() for _ in mesh.faces]
    for faces in edge_faces.values():
        if len(faces) == 2:
            adjacency[faces[0]].add(faces[1])
            adjacency[faces[1]].add(faces[0])
    remaining = set(range(len(mesh.faces)))
    while remaining:
        seed = remaining.pop()
        stack, component = [seed], {seed}
        while stack:
            current = stack.pop()
            for neighbor in adjacency[current]:
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        volume = 0.0
        for face_index in component:
            points = mesh.faces[face_index][0]
            for j in range(1, len(points) - 1):
                a, b, c = points[0], points[j], points[j + 1]
                normal = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[i] * normal[i] for i in range(3)) / 6
        if volume < 0:
            for face_index in component:
                points, material, uv = mesh.faces[face_index]
                mesh.faces[face_index] = (points[::-1], material, uv[::-1])


def _add_clutter(mesh, source_key, wood_key, shelf_z):
    # Low lumpy debris follows the pale irregular source cluster and sits on
    # the cubby's actual lower board.
    forms = [
        (0.040, -0.225, 0.027, 0.118, 0.027, 0.0),
        (0.132, -0.315, 0.055, 0.103, 0.038, 0.9),
        (0.252, -0.190, 0.052, 0.091, 0.024, 1.7),
        (0.348, -0.297, 0.035, 0.074, 0.031, 2.4),
    ]
    camera = (0.6124, 0.6124, 0.5)
    for cx, cy, rx, ry, height, phase in forms:
        rings = []
        for level, factor in enumerate((0.67, 1.0, 0.39)):
            z = shelf_z - 0.003 + height * (0.0, 0.62, 1.0)[level]
            ring = []
            for i in range(8):
                angle = i * math.tau / 8 + phase
                wobble = 1 + 0.08 * math.sin(i * 1.71 + phase)
                ring.append(
                    (
                        cx + rx * factor * wobble * math.cos(angle),
                        cy + ry * factor * wobble * math.sin(angle),
                        z,
                    )
                )
            rings.append(ring)
        faces = [list(reversed(rings[0])), rings[-1]]
        for lower, upper in pairwise(rings):
            for i in range(8):
                j = (i + 1) % 8
                faces.append([lower[i], lower[j], upper[j], upper[i]])
        for points in faces:
            n = _normal(points)
            use_source = sum(a * b for a, b in zip(n, camera)) > 0
            mesh.face(
                points,
                source_key if use_source else wood_key,
                [_projected_uv(p) for p in points],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (values[6], values[7]), (35, 29, 23, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    rgb = canvas.convert("RGB")
    opaque_source = Image.new("RGBA", canvas.size)
    opaque_source.paste(rgb)
    key = PREFIX + NAMES[name] + "_source_sampled_surface"
    images[key] = opaque_source
    wood_key = PREFIX + NAMES[name] + "_sampled_wood"
    wood = Image.new("RGBA", (16, 16), (80, 62, 43, 255))
    sample = rgb.crop((48, 12, 80, 28)).resize((16, 16), Image.Resampling.BILINEAR)
    wood.paste(sample, (0, 0))
    images[wood_key] = wood

    # Dimensions follow the source's four top corners and the high installed
    # proxy anchor; the back edge remains on the intended half-tile wall plane.
    if NAMES[name] == "S":
        xs = [-0.5, -0.465, -0.46, -0.035, 0.005, 0.39, 0.402, 0.4375]
        ys = [-0.5, -0.465, 0.035, 0.075, 0.105]
        zbottom = 1.818
    else:
        xs = [-0.5, -0.465, -0.46, -0.035, 0.005, 0.39, 0.402, 0.5]
        ys = [-0.5, -0.465, 0.025, 0.055, 0.074]
        zbottom = 1.842
    zs = [
        zbottom,
        zbottom + 0.037,
        zbottom + 0.057,
        zbottom + 0.092,
        2.31,
        2.375,
        2.4495,
    ]
    mesh = _carcass(key, wood_key, xs, ys, zs)
    _add_clutter(mesh, key, wood_key, zbottom + 0.057)

    if NAMES[name] == "E":
        rotated = mesh.transformed(-90)
        mirrored = Mesh()
        for points, material, uv in rotated.faces:
            reflected = [(x, -y, z) for x, y, z in reversed(points)]
            mirrored.face(reflected, material, list(reversed(uv)))
        mesh = mirrored
    # Reproject the sampled material after the facing transform. Its UVs stay
    # in image-top-origin space; Atlas.uv performs the single OBJ V flip.
    mesh.faces = [
        (points, material, [_projected_uv(p) for p in points])
        for points, material, _ in mesh.faces
    ]
    _outward_closed_components(mesh)
    description = (
        "High-mounted wooden counter with integral rear wall board, thick top, "
        "closed left-hand cabinet door, center divider, bottom shelf and open "
        "right-hand cubby containing four low finite supported clutter forms."
    )
    return mesh, description
