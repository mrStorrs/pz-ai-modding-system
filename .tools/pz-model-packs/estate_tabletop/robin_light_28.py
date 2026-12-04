"""Build source-fitted continuous lab light channels for the Estate 39 facings."""

import math

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


OWNER = "Estate 39"
NAMES = {"robin_light_28", "robin_light_29"}
PREFIX = "estate_robin_light_28_"
WALL = -0.5
K = 78.383666
HEIGHT_SCALE = 0.85
DEPTH_SCALE = 0.986
SPECS = {
    "robin_light_28": ("E", "attachedW", 32.5, 24.1),
    "robin_light_29": ("S", "attachedN", 93.5, 25.1),
}


def _materials(image, images, facing):
    rgba = image.convert("RGBA")
    columns = [[] for _ in range(rgba.width)]
    for x in range(rgba.width):
        for y in range(rgba.height):
            r, g, b, alpha = rgba.getpixel((x, y))
            if alpha >= 128:
                columns[x].append((r, g, b))

    def neutral(rgb):
        return max(rgb) - min(rgb) <= 12

    def teal(rgb):
        return rgb[1] > rgb[0] + 28 and rgb[2] > rgb[0] + 20

    filters = {
        "teal": teal,
        "teal_shadow": lambda rgb: teal(rgb) and sum(rgb) < 375,
        "channel": lambda rgb: neutral(rgb) and 165 <= sum(rgb) < 345,
        "metal": neutral,
        "bright": lambda rgb: neutral(rgb) and sum(rgb) >= 555,
    }
    materials = {}
    for part, accepts in filters.items():
        strips = {x: [rgb for rgb in column if accepts(rgb)]
                  for x, column in enumerate(columns)}
        strips = {x: strip for x, strip in strips.items() if strip}
        if not strips:
            raise ValueError(f"Missing {part} source pixels for lab rail {facing}")
        start, end = min(strips), max(strips)
        field = Image.new("RGBA", (end - start + 1, 4))
        for u in range(field.width):
            source_x = min(strips, key=lambda x: abs(x - start - u))
            strip = strips[source_x]
            for v in range(field.height):
                field.putpixel((u, v), (*strip[round(v * (len(strip) - 1) / 3)], 255))
        key = PREFIX + part + "_" + facing
        images[key] = field
        materials[part] = key
    return materials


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
    scaled = (local[0] * 0.985, local[1] * DEPTH_SCALE, local[2] * HEIGHT_SCALE)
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


def _build(name, facing, u0, v0, image, images):
    axes = ((0., -1., 0.), (1., 0., 0.), (0., 0., 1.)) if facing == "E" else (
        (1., 0., 0.), (0., 1., 0.), (0., 0., 1.))
    root = _world_root(facing, u0, v0)
    materials = _materials(image, images, facing)
    mesh = Mesh()

    def box(s0,s1,n0,n1,h0,h1,part):
        _box(mesh,root,axes,s0,s1,n0,n1,h0,h1,materials[part])

    box(-.415,.415,0,.045,-.020,.035,"metal")
    box(-.415,.415,.042,.052,-.008,.008,"bright")
    box(-.410,.410,.113,.202,-.078,-.047,"teal_shadow")
    box(-.410,.410,.190,.205,-.060,-.019,"teal")
    box(-.410,-.390,.113,.199,-.058,-.019,"teal")
    box(.390,.410,.113,.199,-.058,-.019,"teal")
    box(-.390,.390,.113,.190,-.047,-.040,"channel")
    for station in (-.285,0,.285):
        box(station-.028,station+.028,.010,.064,-.042,.050,"bright")
        _beam(mesh,root,axes,(station,.046,.008),(station,.165,-.048),
              .024,.020,materials["metal"])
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
    description = f"{facing}-facing teal wall track with three silver brackets supporting a continuous teal channel"
    orient_components(mesh)
    return mesh, description
