"""Finite HavenFall record crate with source-projected wood finishes."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh
from raccoon_seafood_sign1 import triangulate

OWNER = "HavenFall"
NAME = "HavenFall-Storage-01_80"
NAMES = (NAME,)
HASH = "524478fc4d49ee449008d6cc893d4919c1f09fd7065465f0c2d9c3dbd819f325"
VALUES = (951, 91, 68, 77, 40, 172, 128, 256)
PROPERTIES = {
    "ContainerCapacity": "100",
    "CustomName": "ESHF_recordCrate01",
    "IsMoveAble": "",
    "IsSurfaceOffset": "",
    "IsTableTop": "",
    "PickUpWeight": "10",
    "container": "crate",
}

# These bounds are recovered from the approved source-shaped box and its exact
# 128x256 fixed-camera projection; the detached gray region in the art is shadow.
X0, X1 = -0.1912, 0.3212
Y0, Y1 = -0.3896, 0.1368
Z0, Z1 = 0.0, 0.4434
K = 78.383666
CAM_U = 64.0
CAM_V = 224.0


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def canvas_for(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def nearest_opaque(source, x, y, width, height):
    rgba = source[x, y]
    if rgba[3] >= 250:
        return (*rgba[:3], 255)
    for radius in range(1, 5):
        found = []
        for yy in range(max(0, y - radius), min(height, y + radius + 1)):
            for xx in range(max(0, x - radius), min(width, x + radius + 1)):
                if max(abs(xx - x), abs(yy - y)) == radius and source[xx, yy][3] >= 250:
                    found.append((xx, yy))
        if found:
            xx, yy = min(found, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
            matte = source[xx, yy][:3]
            alpha = rgba[3] / 255.0
            return tuple(
                round(rgba[i] * alpha + matte[i] * (1 - alpha)) for i in range(3)
            ) + (255,)
    raise ValueError("Could not recover opaque wood at the source face edge")


def face_texture(canvas, key, images, size, world_point):
    if key in images:
        return key
    width, height = size
    texture = Image.new("RGBA", size, (170, 140, 103, 255))
    dst = texture.load()
    src = canvas.load()
    for ty in range(height):
        for tx in range(width):
            p = world_point((tx + 0.5) / width, (ty + 0.5) / height)
            u = CAM_U + 64 * (p[0] - p[1])
            v = CAM_V + 32 * (p[0] + p[1]) - K * p[2]
            sx, sy = math.floor(u), math.floor(v)
            if not (0 <= sx < canvas.width and 0 <= sy < canvas.height):
                raise ValueError(
                    "Projected source face falls outside the original canvas"
                )
            dst[tx, ty] = nearest_opaque(src, sx, sy, canvas.width, canvas.height)
    images[key] = texture
    return key


def source_pixel(values, image, canvas_x, canvas_y):
    canvas = canvas_for(values, image)
    return nearest_opaque(
        canvas.load(), int(canvas_x), int(canvas_y), canvas.width, canvas.height
    )


def wood_material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*color[:3], 255))
    return key


def uv_front(x, z):
    return ((x - X0) / (X1 - X0), 1 - (z - Z0) / (Z1 - Z0))


def add_box(mesh, bounds, material, top_material=None, side_material=None):
    x0, x1, y0, y1, z0, z1 = bounds
    top_material = top_material or material
    side_material = side_material or material
    bottom = [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)]
    top = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    mesh.face(bottom, material, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face(top, top_material, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side_material)
    mesh.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side_material)
    mesh.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side_material)
    mesh.face([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], side_material)


def add_body(
    mesh, front_key, side_key, top_key, hidden_key, hole_back_key, hole_side_key
):
    # Top and the three unseen/reverse faces are closed solid shell surfaces.
    top = [(X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)]
    mesh.face(top, top_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face([(X0, Y0, Z0), (X0, Y1, Z0), (X1, Y1, Z0), (X1, Y0, Z0)], hidden_key)
    mesh.face([(X0, Y0, Z0), (X0, Y0, Z1), (X0, Y1, Z1), (X0, Y1, Z0)], hidden_key)
    mesh.face(
        [(X1, Y0, Z0), (X1, Y1, Z0), (X1, Y1, Z1), (X1, Y0, Z1)],
        side_key,
        [((Y1 - Y0) / (Y1 - Y0), 1), (0, 1), (0, 0), (1, 0)],
    )
    mesh.face([(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X0, Y0, Z1)], hidden_key)

    # Front face is triangulated around the source-measured handle opening.
    center_x, center_z = 0.0287, 0.2871
    rx, rz = 0.057, 0.018
    outer = [(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)]
    hole = [
        (
            center_x + rx * math.cos(-math.tau * j / 12),
            center_z + rz * math.sin(-math.tau * j / 12),
        )
        for j in range(12)
    ]
    poly, triangles = triangulate(outer, [hole])
    for ids in triangles:
        # (x,z) counterclockwise triangles point toward -Y; reverse for front +Y.
        points = [(poly[i][0], Y1, poly[i][1]) for i in reversed(ids)]
        mesh.face(
            points,
            front_key,
            [uv_front(x, z) for x, z in reversed([poly[i] for i in ids])],
        )

    # Four inset walls and an opaque dark back form a genuine recessed handhold.
    depth_y = Y1 - 0.028
    back_hole = [(x, z) for x, z in hole]
    for i in range(len(hole)):
        j = (i + 1) % len(hole)
        a, b = hole[i], hole[j]
        mesh.face(
            [
                (a[0], Y1, a[1]),
                (b[0], Y1, b[1]),
                (b[0], depth_y, b[1]),
                (a[0], depth_y, a[1]),
            ],
            hole_side_key,
        )
    mesh.face([(x, depth_y, z) for x, z in back_hole], hole_back_key)


def build(images, values, image):
    canvas = canvas_for(values, image)
    prefix = "havenfall_storage01_80_"
    top_key = face_texture(
        canvas,
        prefix + "top",
        images,
        (128, 128),
        lambda u, v: (X0 + u * (X1 - X0), Y0 + v * (Y1 - Y0), Z1),
    )
    front_key = face_texture(
        canvas,
        prefix + "front",
        images,
        (64, 64),
        lambda u, v: (X0 + u * (X1 - X0), Y1, Z1 - v * (Z1 - Z0)),
    )
    side_key = face_texture(
        canvas,
        prefix + "side",
        images,
        (64, 64),
        lambda u, v: (X1, Y0 + u * (Y1 - Y0), Z1 - v * (Z1 - Z0)),
    )
    wood = wood_material(images, prefix + "hidden_wood", (166, 131, 92))
    slot = wood_material(images, prefix + "slot_dark", (31, 28, 25))
    slot_edge = wood_material(images, prefix + "slot_edge", (76, 57, 42))
    mesh = Mesh()
    add_body(mesh, front_key, side_key, top_key, wood, slot, slot_edge)
    # The central packing tape follows the joined cardboard flaps.
    tape = wood_material(images, prefix + "packing_tape", (170, 143, 110))
    middle = (X0 + X1) * 0.5
    mesh.box(
        middle - 0.010,
        middle + 0.010,
        Y0 + 0.007,
        Y1 - 0.007,
        Z1 - 0.0005,
        Z1 + 0.0015,
        tape,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props != PROPERTIES or tuple(values) != VALUES:
        raise ValueError("HavenFall record-crate metadata or source packing changed")
    if source_hash(values, image) != HASH:
        raise ValueError("Approved HavenFall record-crate source changed")
    if source_art is None or name not in source_art:
        raise ValueError("The exact HavenFall source image is required")
    mesh = build(images, values, image)
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded")
    return (
        mesh,
        "Closed source-shaped record carton with projected lid and face finishes, one real recessed handhold, and direct finite floor support. The detached gray region in the sprite is a painted shadow, not geometry.",
    )
