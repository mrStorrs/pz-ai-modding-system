"""HavenFall signboards, three-dimensional ice cream cone and shop bell."""

from math import cos, pi, sin
from statistics import median

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_storage01_furniture.paint import paint_observed_faces
from havenfall_windows.geometry import store
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_shop_signs_"
WALL_SIGNS = {0, 1, 2, 3, 4, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28}
COLORS = {
    "case": (57, 58, 50, 255),
    "paint": (93, 77, 48, 255),
    "shaft": (45, 49, 47, 255),
    "metal": (69, 66, 55, 255),
    "bell": (200, 188, 149, 255),
    "waffle": (164, 119, 68, 255),
    "ice": (109, 123, 170, 255),
    "petal": (160, 177, 211, 255),
}


def upright_quad(mesh, low_depth, high_depth, z0, z1, key, width=0.535):
    front = [
        (-width / 2, low_depth, z0),
        (width / 2, low_depth, z0),
        (width / 2, high_depth, z1),
        (-width / 2, high_depth, z1),
    ]
    back = [(x, y - 0.035, z) for x, y, z in front]
    for ring in (front[::-1], back):
        mesh.face(ring, key)
    for j in range(4):
        k = (j + 1) % 4
        mesh.face([front[j], front[k], back[k], back[j]], key)


def a_frame(facing):
    mesh = Mesh()
    for depth, upper in ((0.278, 0.027), (-0.358, -0.006)):
        upright_quad(mesh, depth, upper, 0.036, 1.025, PREFIX + "case")
        for x in (-0.255, 0.255):
            mesh.box(
                x - 0.020,
                x + 0.020,
                depth - 0.031,
                depth + 0.030,
                0,
                0.061,
                PREFIX + "case",
            )
            mesh.segment(
                (x, depth, 0.036), (x, upper, 1.021), 0.024, PREFIX + "shaft", 8
            )
    upright_quad(mesh, 0.288, 0.047, 0.094, 0.983, PREFIX + "paint", 0.464)
    for x in (-0.213, 0.213):
        mesh.segment(
            (x - 0.032, 0.026, 1.003),
            (x + 0.032, 0.026, 1.003),
            0.036,
            PREFIX + "metal",
        )
        mesh.segment((x, -0.264, 0.222), (x, 0.218, 0.222), 0.0095, PREFIX + "shaft", 6)
    mesh.faces = [
        ([(1.109 * x, 1.125 * y, 1.031 * z) for x, y, z in points], key, uv)
        for points, key, uv in mesh.faces
    ]
    if facing == "E":
        return mesh.transformed(270, dx=0.024, dy=-0.006)
    return mesh.transformed(dx=-0.006, dy=0.024)


def cone():
    mesh = Mesh()
    x, y = -0.434, -0.402
    for low, high, z, height in (
        (0.019, 0.244, 0, 0.784),
        (0.221, 0.263, 0.768, 0.045),
        (0.253, 0.232, 0.806, 0.029),
    ):
        mesh.frustum(x, y, z, low, high, height, PREFIX + "waffle", 12)
    for i, (z, r, level) in enumerate(
        (
            (0.84, 0.181, 0.09),
            (0.99, 0.287, 0.132),
            (1.19, 0.277, 0.15),
            (1.43, 0.216, 0.15),
            (1.70, 0.154, 0.14),
            (1.95, 0.103, 0.13),
            (2.15, 0.067, 0.110),
            (2.32, 0.034, 0.079),
        )
    ):
        r *= 1.28
        mesh.ellipsoid(x, y, z, r, r, level * 1.52, PREFIX + "ice", 12, 5)
        if i < 7:
            for j in range(7 if i < 4 else 5):
                angle = 2 * pi * j / (7 if i < 4 else 5) + i * 0.49
                ox, oy = x + 0.78 * r * cos(angle), y + 0.78 * r * sin(angle)
                height = z + 0.044 * sin(2 * angle + 0.3 * i)
                bead = max(0.039, r * 0.41)
                mesh.ellipsoid(
                    ox, oy, height, bead, bead, bead * 0.75, PREFIX + "petal", 7, 4
                )
    return mesh


def wall_bell(facing):
    mesh = Mesh()
    axis = -0.053

    def world(u, v):
        d = axis - (u - 64) / 64
        z = (224 + 32 * (axis + d) - v) / 78.383666
        return (axis, d, z) if facing == "S" else (d, axis, z)

    if facing == "S":
        mesh.box(-0.077, -0.025, -0.500, -0.468, 2.046, 2.373, PREFIX + "shaft")
    else:
        mesh.box(-0.500, -0.468, -0.077, -0.025, 2.046, 2.373, PREFIX + "shaft")
    for knots in (
        ((94, 24), (94, 53)),
        ((94, 27), (90, 24), (85, 27), (79, 33), (73, 37), (68, 40)),
        ((94, 37), (92, 42), (91, 47), (88, 52), (84, 53), (81, 49), (81, 45)),
        (
            (93, 38),
            (90, 32),
            (86, 31),
            (83, 35),
            (84, 39),
            (88, 40),
            (90, 37),
            (88, 35),
        ),
        ((88, 45), (87, 48), (84, 47), (84, 44), (87, 43), (91, 43)),
        (
            (83, 43),
            (79, 39),
            (76, 40),
            (76, 43),
            (80, 45),
            (81, 49),
            (78, 51),
            (75, 49),
            (77, 46),
        ),
        (
            (73, 39),
            (69, 38),
            (65, 41),
            (65, 45),
            (68, 47),
            (72, 46),
            (73, 43),
            (70, 42),
            (68, 44),
        ),
        ((69, 45), (67, 48), (63, 51), (56, 55), (49, 59), (48, 56)),
    ):
        for (u, v), (j, k) in zip(knots, knots[1:]):
            a, b = world(u, v), world(j, k)
            start = tuple(x - 0.025 * (y - x) for x, y in zip(a, b))
            stop = tuple(y + 0.021 * (y - x) for x, y in zip(a, b))
            mesh.segment(start, stop, 0.014, PREFIX + "shaft", 6)
    hub = world(63, 63)
    mesh.segment(world(68, 44), hub, 0.018, PREFIX + "metal", 7)
    mesh.segment(world(59, 54), hub, 0.014, PREFIX + "metal", 7)
    mesh.segment(world(48, 58), world(48, 70), 0.012, PREFIX + "metal", 7)
    mesh.segment(world(48, 70), hub, 0.013, PREFIX + "metal", 6)
    variants = (
        ((62, 77), 0.153, 0.151),
        ((52, 88), 0.139, 0.119),
        ((68, 69), 0.101, 0.112),
        ((57, 93), 0.090, 0.087),
    )
    for i, ((u, v), radius, height) in enumerate(variants):
        x, y, z = world(u, v)
        mount = (x, y, z + height * 0.84)
        mesh.segment(hub, mount, 0.014, PREFIX + "metal", 7)
        mesh.frustum(x, y, z, radius, radius * 0.64, height, PREFIX + "bell", 12)
        mesh.frustum(
            x, y, z + 0.006, radius * 1.06, radius * 0.99, 0.024, PREFIX + "metal", 12
        )
        mesh.ellipsoid(
            x,
            y,
            z + height,
            radius * 0.64,
            radius * 0.64,
            0.033,
            PREFIX + "bell",
            10,
            4,
        )
        root, end = (x, y, z + 0.049), (x, y, z - 0.095 if i == 3 else z - 0.054)
        mesh.segment(root, end, 0.012, PREFIX + "metal", 7)
        mesh.ellipsoid(*end, 0.023, 0.018, 0.024, PREFIX + "bell", 8, 3)
    for j, (u, v) in enumerate(
        (
            (45, 72),
            (49, 66),
            (55, 68),
            (68, 61),
            (71, 63),
            (73, 75),
            (68, 86),
            (52, 71),
            (45, 83),
            (63, 87),
            (45, 76),
            (60, 92),
            (56, 97),
        )
    ):
        petal = world(u, v)
        mesh.segment(hub, petal, 0.010, PREFIX + "metal", 6)
        a, b = (0.050, 0.060) if facing == "S" else (0.060, 0.050)
        mesh.ellipsoid(*petal, a, b, 0.028 + 0.010 * (j % 3), PREFIX + "bell", 8, 4)
    return mesh


def wall_sign(name, number, props, values, image, materials):
    facing = props["Facing"]
    pixels = [p for p in image.getdata() if p[3] >= 128]
    tint = tuple(
        max(19, min(115, round(median(p[i] for p in pixels) * 0.69))) for i in range(3)
    )
    display = store(materials, "shop_sign", finish(image, facing))
    edge = store(materials, "shop_edge", Image.new("RGBA", (1, 1), (*tint, 255)))
    mesh = Mesh()
    front = -0.465 if 17 <= number <= 20 else -0.482
    shape = image
    if number == 24:
        # Preserve the open wire gaps while joining paths that meet at a pixel corner.
        shape = image.copy()
        for p in ((8, 74), (29, 69), (37, 64)):
            shape.putpixel(p, (0, 0, 0, 255))
    add_panel(
        mesh,
        _components(shape),
        name,
        values,
        facing,
        front,
        -0.50,
        display,
        edge,
        image.size,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-signs-01_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    for key, col in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), col)
    if number in WALL_SIGNS:
        return (
            wall_sign(name, number, props, values, image, images),
            "Finite wall-mounted cafe sign with independently mapped graphics and original cut-out lettering",
        )
    if 8 <= number <= 13:
        mesh = a_frame(props["Facing"])
        desc = "Grounded folding A-frame sidewalk sign with individual boards, hinge barrels, and the original storefront lettering"
    elif number == 16:
        mesh = cone()
        desc = "Tall ice cream shop display with a tapered waffle cone and tiered rounded lavender-blue scoops"
    elif number in (32, 33):
        mesh = wall_bell(props["Facing"])
        desc = "Wall-supported shop chime with a sculpted scroll bracket, suspended bells and small clappers"
    else:
        return None
    paint_observed_faces(mesh, name, values, image, images)
    return mesh, desc
