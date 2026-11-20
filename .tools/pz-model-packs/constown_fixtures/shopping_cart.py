"""Source-shaped open-wire shopping carts with real basket, frame and casters."""

from math import dist
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
PREFIX = "constown_shopping_cart_"
NAMES = tuple(f"pineville_tiles_03_{i}" for i in range(48, 52))
FACING = {
    "pineville_tiles_03_48": "E",
    "pineville_tiles_03_49": "S",
    "pineville_tiles_03_50": "W",
    "pineville_tiles_03_51": "N",
}
SPECS = {
    "pineville_tiles_03_48": ([0, 506, 97, 243, 12, 0, 128, 256], "E"),
    "pineville_tiles_03_49": ([750, 248, 97, 244, 18, 0, 128, 256], "S"),
    "pineville_tiles_03_50": ([649, 241, 99, 106, 22, 142, 128, 256], "W"),
    "pineville_tiles_03_51": ([766, 140, 99, 106, 12, 143, 128, 256], "N"),
}
ROTATION = {"E": 270, "S": 270, "W": 90, "N": 0}
XY_SCALE = {
    "pineville_tiles_03_48": 0.92,
    "pineville_tiles_03_49": 0.92,
    "pineville_tiles_03_50": 0.95,
    "pineville_tiles_03_51": 0.95,
}
TRANSLATION = {
    "pineville_tiles_03_48": (0.008, 0.054),
    "pineville_tiles_03_49": (0.072, -0.009),
    "pineville_tiles_03_50": (0.157, 0.031),
    "pineville_tiles_03_51": (0.090, 0.129),
}
METAL = (144, 144, 144)
BRIGHT = (178, 178, 178)
SHADE = (58, 58, 58)
TIRE = (59, 60, 60)
HUB = (127, 128, 128)


def _material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _rod(mesh, a, b, radius, material, sides=6):
    if dist(a, b) > 1e-7:
        mesh.segment(
            a, b, radius, material, sides=min(sides, 4 if radius < 0.017 else 6)
        )


def _wire_box(mesh, x0, x1, y0, y1, z, radius, material):
    corners = ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
    for i, a in enumerate(corners):
        _rod(mesh, a, corners[(i + 1) % 4], radius, material)


def _basket(mesh, metal, bright, shade, top_z):
    bottom_z = 0.36
    bottom_x, bottom_y = 0.40, 0.255
    top_x, top_y = 0.48, 0.30
    # Continuous rolled top lip and lower basket rim hold the open wire shell.
    _wire_box(mesh, -top_x, top_x, -top_y, top_y, top_z, 0.014, bright)
    _wire_box(mesh, -bottom_x, bottom_x, -bottom_y, bottom_y, bottom_z, 0.011, metal)
    for fraction in (0.34, 0.67):
        z = bottom_z + (top_z - bottom_z) * fraction
        hx = bottom_x + (top_x - bottom_x) * fraction
        hy = bottom_y + (top_y - bottom_y) * fraction
        _wire_box(mesh, -hx, hx, -hy, hy, z, 0.008, metal)

    # Closely spaced vertical basket wires form real apertures on all four sides.
    for i in range(13):
        t = -1 + i / 6
        xb = bottom_x * t
        xt = top_x * t
        for sign in (-1, 1):
            yb, yt = sign * bottom_y, sign * top_y
            _rod(
                mesh,
                (xb, yb, bottom_z),
                (xt, yt, top_z),
                0.007,
                bright if i % 2 == 0 else metal,
            )
    for i in range(1, 8):
        t = -1 + i / 4
        yb, yt = bottom_y * t, top_y * t
        for sign in (-1, 1):
            _rod(
                mesh,
                (sign * bottom_x, yb, bottom_z),
                (sign * top_x, yt, top_z),
                0.007,
                metal,
            )

    # Bottom lattice is an actual open wire floor, not a painted basket insert.
    for i in range(1, 6):
        t = -1 + i / 3
        _rod(
            mesh,
            (bottom_x * t, -bottom_y, bottom_z + 0.008),
            (bottom_x * t, bottom_y, bottom_z + 0.008),
            0.006,
            metal,
        )
    for i in range(1, 4):
        t = -1 + i / 2
        _rod(
            mesh,
            (-bottom_x, bottom_y * t, bottom_z + 0.008),
            (bottom_x, bottom_y * t, bottom_z + 0.010),
            0.006,
            metal,
        )


def _handle(mesh, metal, bright, shade, top_z):
    for side in (-1, 1):
        back = (-0.46, side * 0.277, top_z - 0.13)
        middle = (-0.497, side * 0.285, top_z + 0.042)
        hand = (-0.563, side * 0.287, top_z + 0.088)
        _rod(mesh, back, middle, 0.016, metal, 6)
        _rod(mesh, middle, hand, 0.017, bright, 6)
    _rod(
        mesh,
        (-0.563, -0.29, top_z + 0.088),
        (-0.563, 0.29, top_z + 0.088),
        0.020,
        shade,
        6,
    )


def _chassis(mesh, metal, bright, shade, tire, hub):
    frame_z = 0.18
    # Rectangular undercarriage, crossmembers, and four diagonal basket supports.
    _wire_box(mesh, -0.34, 0.34, -0.235, 0.235, frame_z, 0.015, bright)
    _rod(mesh, (-0.14, -0.225, frame_z), (-0.14, 0.225, frame_z), 0.013, metal)
    _rod(mesh, (0.14, -0.225, frame_z), (0.14, 0.225, frame_z), 0.013, metal)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _rod(
                mesh,
                (sx * 0.40, sy * 0.255, 0.35),
                (sx * 0.34, sy * 0.235, 0.19),
                0.014,
                metal,
            )
            _rod(
                mesh,
                (sx * 0.35, sy * 0.21, 0.31),
                (sx * 0.34, sy * 0.235, 0.19),
                0.009,
                shade,
            )

    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.34, sy * 0.235
            # Swivel stem and fork support each wheel at the physical floor plane.
            _rod(mesh, (x, y, 0.18), (x, y, 0.09), 0.016, bright, sides=10)
            _rod(mesh, (x, y, 0.11), (x, y, 0.068), 0.012, metal)
            # A finite flat tread seats each caster on the floor.
            side_walls = []
            for sign in (-1, 1):
                outline = []
                for i in range(8):
                    angle = (i + 0.5) * math.tau / 8
                    z = (
                        0
                        if math.sin(angle) < -0.91
                        else 0.068 + 0.068 * math.sin(angle)
                    )
                    outline.append((x + 0.068 * math.cos(angle), y + sign * 0.029, z))
                side_walls.append(outline)
            a, b = side_walls
            mesh.face(a, tire)
            for i in range(8):
                j = (i + 1) % 8
                mesh.face((a[j], a[i], b[i], b[j]), tire)
            mesh.face(b[::-1], tire)
            mesh.segment((x, y - 0.038, 0.068), (x, y + 0.038, 0.068), 0.018, hub, 6)
            for side in (-1, 1):
                yy = y + side * 0.034
                _rod(mesh, (x - 0.018, y, 0.126), (x, yy, 0.068), 0.011, metal)


def _cart(images, raised_handle, top_z):
    metal = _material(images, "metal", METAL)
    bright = _material(images, "bright_metal", BRIGHT)
    shade = _material(images, "dark_metal", SHADE)
    tire = _material(images, "tire", TIRE)
    hub = _material(images, "hub", HUB)
    mesh = Mesh()
    _basket(mesh, metal, bright, shade, top_z)
    if raised_handle:
        _handle(mesh, metal, bright, shade, top_z)
    else:
        # These opposite original views show the hand grip along the basket lip
        # without raised uprights; retain that source-visible facing difference.
        grip_z = top_z + 0.005
        _rod(
            mesh,
            (-0.46, -0.285, grip_z),
            (-0.46, 0.285, grip_z),
            0.025,
            shade,
            sides=10,
        )
        for sy in (-1, 1):
            _rod(
                mesh,
                (-0.46, sy * 0.285, top_z - 0.025),
                (-0.46, sy * 0.285, top_z + 0.025),
                0.010,
                metal,
            )
    _chassis(mesh, metal, bright, shade, tire, hub)
    return mesh


def _oriented(mesh, degrees, dx, dy, name):
    rotated = mesh.transformed(degrees, dx=dx, dy=dy)
    out = Mesh()
    for points, material, uv in rotated.faces:
        scale = XY_SCALE[name]
        out.face([(p[0] * scale, p[1] * scale, p[2]) for p in points], material, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_values, facing = SPECS[name]
    if (
        list(values) != expected_values
        or image.size != tuple(values[2:4])
        or props.get("Facing") != facing
    ):
        raise ValueError(
            f"Changed source identity or packing for {name}: {props}, {values}, {image.size}"
        )
    expected = {
        "BlocksPlacement": "",
        "ContainerCapacity": "50",
        "CustomName": "cart",
        "Facing": facing,
        "GroupName": "Shoping",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Nails",
        "PickUpWeight": "80",
        "ScrapSize": "Small",
        "Surface": "30",
        "container": "shelves",
        "solidtrans": "",
    }
    if props != expected:
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    raised = name in ("pineville_tiles_03_48", "pineville_tiles_03_49")
    mesh = _cart(images, raised, 0.96 if raised else 0.77)
    dx, dy = TRANSLATION[name]
    mesh = _oriented(mesh, ROTATION[facing], dx, dy, name)
    sx, sy, sz, dx, dy, tx, ty = {
        48: (1.065, 0.888, 1.096, 0, -0.016, 0.037, 0),
        49: (0.946, 1.016, 1.105, -0.017, 0.017, 0.015, 0.042),
        50: (1.008, 0.885, 1.115, 0, 0, 0.007, 0.070),
        51: (0.885, 1, 1.066, 0.016, 0, 0.023, -0.052),
    }[int(name.rsplit("_", 1)[1])]
    mesh.faces = [
        (
            [
                (x * sx + dx + z * tx, y * sy + dy + z * ty, z * sz)
                for x, y, z in points
            ],
            key,
            uv,
        )
        for points, key, uv in mesh.faces
    ]
    mesh.face_normals.clear()
    return mesh, (
        f"Open silver-gray steel shopping cart, {facing} facing; tapered wire basket, open top and grid floor, "
        "raised rear U-handle, braced four-rail undercarriage, four swivel casters grounded at Z=0; "
        f"source packed size {image.width}x{image.height} at trim {values[4:6]}"
    )
