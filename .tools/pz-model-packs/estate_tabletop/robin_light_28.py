"""Build source-fitted three-head track lights for the Estate 39 facings."""

import math

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


OWNER = "Estate 39"
NAMES = {"robin_light_28", "robin_light_29"}
PREFIX = "estate_robin_light_28_"
WALL = -0.5
K = 78.383666
HEIGHT_SCALE = 1.0
DEPTH_SCALE = 1.16
SPECS = {
    "robin_light_28": ("E", "attachedW", 32.5, 30.0),
    "robin_light_29": ("S", "attachedN", 93.5, 31.0),
}


def _median_color(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(pixels) // 2] for channel in zip(*pixels))


def _palette(image):
    pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 128]
    neutral = [p for p in pixels if max(p) - min(p) <= 12]
    cyan = [p for p in pixels if p[1] > p[0] + 28 and p[2] > p[0] + 20]
    dark_neutral = [p for p in neutral if 55 <= sum(p) / 3 < 115]
    light_neutral = [p for p in neutral if sum(p) / 3 >= 185]
    dark_cyan = [p for p in cyan if sum(p) / 3 < 125]
    return {
        "teal": _median_color(cyan, (58, 154, 149)),
        "teal_shadow": _median_color(dark_cyan, (26, 97, 93)),
        "channel": _median_color(dark_neutral, (89, 89, 89)),
        "metal": _median_color(neutral, (138, 142, 140)),
        "bright": _median_color(light_neutral, (201, 201, 201)),
        "lens": (218, 220, 218),
    }


def _mat(images, name, color):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(map(int, color)) + (255,))
    return key


def _world_root(facing, u, v):
    if facing == "E":
        x = WALL
        y = x - (u - 64) / 64
    else:
        y = WALL
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _world(root, axes, local):
    scaled = (local[0], local[1] * DEPTH_SCALE, local[2] * HEIGHT_SCALE)
    return tuple(
        root[i] + sum(axes[j][i] * scaled[j] for j in range(3)) for i in range(3)
    )


def _box(mesh, root, axes, s0, s1, n0, n1, h0, h1, material):
    def p(s, n, h):
        return _world(root, axes, (s, n, h))

    a = p(s0, n0, h0)
    b = p(s1, n0, h0)
    c = p(s1, n1, h0)
    d = p(s0, n1, h0)
    e = p(s0, n0, h1)
    f = p(s1, n0, h1)
    g = p(s1, n1, h1)
    h = p(s0, n1, h1)
    for face in (
        [d, c, b, a],
        [e, f, g, h],
        [a, e, h, d],
        [b, c, g, f],
        [a, b, f, e],
        [d, h, g, c],
    ):
        mesh.face(face, material)


def _beam(mesh, root, axes, start, end, width, thickness, material):
    ds, dn, dh = (end[i] - start[i] for i in range(3))
    length = math.sqrt(ds * ds + dn * dn + dh * dh)
    if length < 1e-9:
        raise ValueError("Degenerate track-light support")
    direction = (ds / length, dn / length, dh / length)
    wide = (1.0, 0.0, 0.0)
    across = (
        wide[1] * direction[2] - wide[2] * direction[1],
        wide[2] * direction[0] - wide[0] * direction[2],
        wide[0] * direction[1] - wide[1] * direction[0],
    )
    if math.sqrt(sum(value * value for value in across)) < 1e-9:
        wide = (0.0, 1.0, 0.0)
        across = (
            wide[1] * direction[2] - wide[2] * direction[1],
            wide[2] * direction[0] - wide[0] * direction[2],
            wide[0] * direction[1] - wide[1] * direction[0],
        )
    norm = math.sqrt(sum(value * value for value in across))
    across = tuple(value / norm for value in across)

    def ring(center):
        points = []
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            local = tuple(
                center[i] + wide[i] * width * x / 2 + across[i] * thickness * y / 2
                for i in range(3)
            )
            points.append(_world(root, axes, local))
        return points

    first, last = ring(start), ring(end)
    mesh.face(list(reversed(first)), material)
    mesh.face(last, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([first[i], first[j], last[j], last[i]], material)


def _spot_head(mesh, root, axes, base, material, lens):
    # The head points into the room and slightly down, like the source housings.
    direction = (0.0, 0.84, -0.543)
    length = math.sqrt(direction[1] ** 2 + direction[2] ** 2)
    direction = (0.0, direction[1] / length, direction[2] / length)
    wide = (1.0, 0.0, 0.0)
    radial = (0.0, direction[2], -direction[1])

    def ring(center, width, depth):
        return [
            _world(
                root,
                axes,
                tuple(
                    center[i] + wide[i] * math.cos(angle) * width / 2
                    + radial[i] * math.sin(angle) * depth / 2
                    for i in range(3)
                ),
            )
            for angle in (i * math.tau / 8 for i in range(8))
        ]

    start = base
    end = tuple(base[i] + direction[i] * 0.125 for i in range(3))
    rear = ring(start, 0.058, 0.054)
    front = ring(end, 0.089, 0.077)
    mesh.face(list(reversed(rear)), material)
    mesh.face(front, lens)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([rear[i], rear[j], front[j], front[i]], material)


def _build(name, facing, u0, v0, image, images):
    if facing == "E":
        axes = ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0))
    else:
        axes = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    root = _world_root(facing, u0, v0)
    k = {
        key: _mat(images, key + "_" + facing, value)
        for key, value in _palette(image).items()
    }
    mesh = Mesh()

    # Teal track extrusion with a recessed dark channel and metal edge strips.
    _box(mesh, root, axes, -0.42, 0.42, 0.0, 0.125, -0.034, 0.028, k["teal"])
    _box(mesh, root, axes, -0.405, 0.405, 0.029, 0.115, 0.028, 0.034, k["channel"])
    _box(mesh, root, axes, -0.405, 0.405, 0.008, 0.028, 0.028, 0.040, k["metal"])
    _box(mesh, root, axes, -0.405, 0.405, 0.118, 0.125, 0.012, 0.029, k["bright"])

    # Three separately mounted, pivoted spot heads with closed tapered housings.
    for index, s in enumerate((-0.33, 0.0, 0.33)):
        bracket_base = (s, 0.052, 0.026)
        pivot = (s, 0.105, 0.158)
        _beam(
            mesh,
            root,
            axes,
            (s, *bracket_base[1:]),
            (s, *pivot[1:]),
            0.030,
            0.010,
            k["metal"],
        )
        _box(
            mesh,
            root,
            axes,
            s - 0.014,
            s + 0.014,
            pivot[1] - 0.013,
            pivot[1] + 0.013,
            pivot[2] - 0.009,
            pivot[2] + 0.009,
            k["bright"],
        )
        head_base = (s, 0.119, 0.167)
        _spot_head(mesh, root, axes, head_base, k["metal"], k["lens"])

    wall_axis = 0 if facing == "E" else 1
    minimum_wall = min(
        point[wall_axis] for points, _, _ in mesh.faces for point in points
    )
    if abs(minimum_wall - WALL) > 1e-6:
        raise ValueError(f"{name} misses its wall plane: {minimum_wall}")
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing, attachment, u0, v0 = SPECS[name]
    if props.get("Facing") != facing or attachment not in props:
        raise ValueError(f"Unexpected source placement for {name}: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(
            f"Unexpected source dimensions for {name}: {values}, {image.size}"
        )
    mesh = _build(name, facing, u0, v0, image, images)
    description = f"{facing}-facing teal wall track with three supported silver spot heads and closed housings"
    orient_components(mesh)
    return mesh, description
