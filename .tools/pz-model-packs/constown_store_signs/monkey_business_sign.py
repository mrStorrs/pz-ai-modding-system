"""Source-fitted finite blade sign for the Monkey Business wall tile."""

from collections import deque
import math
from statistics import median

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_signs_01_16"}
PREFIX = "constown_monkey_business_sign_"
K = 78.383666
FACE_PIXELS = ((69, 26), (111, 47), (111, 68), (69, 47))
ANCHOR_X = -0.5
BACK_DEPTHS = (0.1, 0.1, 0.1, 0.1)
BACK_DZ = (0.0, 0.0, -0.03, -0.03)


def restored(values, image):
    canvas = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def world_from_source(u, v, y):
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def source_from_world(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def uv_from_source(u, v):
    return (u - 0.5) / 127, (v - 0.5) / 255


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(dot(n, n))
    if length < 1e-12:
        raise ValueError("degenerate sign face")
    return tuple(value / length for value in n)


def add_outward(mesh, points, uv, key, desired):
    if dot(normal(points), desired) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    mesh.face(points, key, uv)


def opaque_source(canvas, key, images):
    if key in images:
        return key
    rgba = canvas.convert("RGBA")
    source, alpha = rgba.load(), rgba.getchannel("A").load()
    nearest = [[None] * rgba.width for _ in range(rgba.height)]
    todo = deque()
    for y in range(rgba.height):
        for x in range(rgba.width):
            if alpha[x, y] >= 16:
                nearest[y][x] = (x, y)
                todo.append((x, y))
    while todo:
        x, y = todo.popleft()
        origin = nearest[y][x]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= nx < rgba.width
                and 0 <= ny < rgba.height
                and nearest[ny][nx] is None
            ):
                nearest[ny][nx] = origin
                todo.append((nx, ny))
    pixels = []
    for y in range(rgba.height):
        for x in range(rgba.width):
            sx, sy = nearest[y][x]
            r, g, b, a = source[sx, sy]
            if a < 255:
                matte = (249, 232, 201)
                r, g, b = (
                    round(r * a / 255 + matte[i] * (255 - a) / 255)
                    for i, r in enumerate((r, g, b))
                )
            pixels.append((r, g, b, 255))
    image = Image.new("RGBA", rgba.size)
    image.putdata(pixels)
    images[key] = image
    return key


def sampled_back(canvas, key, images):
    if key not in images:
        pixels = [
            canvas.getpixel((x, y))[:3]
            for y in range(42, 68)
            for x in range(112, 120)
            if canvas.getpixel((x, y))[3] >= 128
        ]
        rgb = (
            tuple(round(median(pixel[i] for pixel in pixels)) for i in range(3))
            if pixels
            else (100, 94, 80)
        )
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("Facing") != "S"
        or props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "Sign"
        or props.get("GroupName") != "Support Your Local Monkey Business"
        or "attachedW" not in props
    ):
        raise ValueError(f"Unexpected sign metadata for {name}: {props}")
    canvas = restored(values, image)
    left_y = ANCHOR_X - (FACE_PIXELS[0][0] - 64) / 64
    top_left = world_from_source(*FACE_PIXELS[0], left_y)

    def horizontal_delta(a, b):
        width_px = b[0] - a[0]
        width_py = b[1] - a[1]
        return (width_px / 64 + width_py / 32) / 2, (width_py / 32 - width_px / 64) / 2

    dx, dy = horizontal_delta(FACE_PIXELS[0], FACE_PIXELS[1])
    dx_bottom, dy_bottom = horizontal_delta(FACE_PIXELS[3], FACE_PIXELS[2])
    bottom_left = world_from_source(*FACE_PIXELS[3], left_y)
    front = [
        top_left,
        (top_left[0] + dx, top_left[1] + dy, top_left[2]),
        (bottom_left[0] + dx_bottom, bottom_left[1] + dy_bottom, bottom_left[2]),
        bottom_left,
    ]
    width_length = math.hypot(dx, dy)
    front_normal = (-dy / width_length, dx / width_length, 0)
    front_key = opaque_source(canvas, PREFIX + name + "_print", images)
    back_key = sampled_back(canvas, PREFIX + name + "_reverse", images)

    back = [
        (point[0], point[1] - BACK_DEPTHS[i], point[2] + BACK_DZ[i])
        for i, point in enumerate(front)
    ]
    front_uv = [uv_from_source(u, v) for u, v in FACE_PIXELS]
    back_uv = [uv_from_source(*source_from_world(point)) for point in back]
    mesh = Mesh()
    add_outward(mesh, front, front_uv, front_key, front_normal)
    add_outward(
        mesh,
        list(reversed(back)),
        list(reversed(back_uv)),
        back_key,
        tuple(-v for v in front_normal),
    )
    width_normal = (dx / width_length, dy / width_length, 0)
    edge_normals = (
        (0, 0, 1),
        width_normal,
        (0, 0, -1),
        tuple(-v for v in width_normal),
    )
    for i in range(4):
        j = (i + 1) % 4
        points = [front[i], front[j], back[j], back[i]]
        uv = front_uv[i], front_uv[j], back_uv[j], back_uv[i]
        material = opaque_source(canvas, PREFIX + name + f"_edge_{i}", images)
        add_outward(mesh, points, uv, material, edge_normals[i])

    if not any(abs(point[0] + 0.5) < 1e-9 for point in front):
        raise ValueError("west wall contact edge does not reach X=-0.5")
    if not any(
        all(abs(point[0] + 0.5) < 1e-9 for point in face) for face, _, _ in mesh.faces
    ):
        raise ValueError("sign has no finite face contact with its west-wall plane")
    return (
        mesh,
        "finite source-fitted cream Monkey Business signboard, printed face, solid edge depth and west-wall edge contact",
    )
