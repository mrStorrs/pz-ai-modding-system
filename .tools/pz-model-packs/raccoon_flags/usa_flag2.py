"""Source-fitted wall-mounted US flag on its outward-sloping wooden staff."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd_58"
VALUES = (815, 860, 46, 96, 1, 42, 128, 256)
PIXEL_HASH = "4e07822512ceb74f5530b2175128c8ccd2dd2f3aadb64b705342a206e238595f"
P = "usa_flag2_"
K = 78.383666
WALL = -0.5


def source_flag_mask(image):
    mask = Image.new("L", image.size, 0)
    src = image.convert("RGBA")
    a = src.load()
    out = mask.load()
    for y in range(image.height):
        staff_x = 38.0 - 0.525 * y
        for x in range(image.width):
            r, g, b, alpha = a[x, y]
            # The brown staff follows a separate diagonal centerline; fabric lies to its right.
            out[x, y] = 255 if alpha > 0 and x >= staff_x + 1.2 else 0
    return mask


def flag_texture(image, images):
    key = P + "cloth"
    if key in images:
        return
    mask = source_flag_mask(image)
    rgba = image.convert("RGBA")
    px = rgba.load()
    m = mask.load()
    for y in range(image.height):
        for x in range(image.width):
            if not m[x, y]:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (px[x, y][0], px[x, y][1], px[x, y][2], px[x, y][3])
    rgba.info.update(
        source_owned=True, source_mask="alpha and right of pole centerline"
    )
    images[key] = rgba
    back = Image.new("RGBA", image.size, (0, 0, 0, 0))
    src = rgba.load()
    dst = back.load()
    for y in range(image.height):
        row = [x for x in range(image.width) if src[x, y][3] >= 128]
        if row:
            left, right = min(row), max(row)
            for x in row:
                dst[x, y] = src[left + right - x, y]
    images[P + "cloth_back"] = back
    pole = []
    s = image.convert("RGBA").load()
    for y in range(image.height):
        cx = 38.0 - 0.525 * y
        for x in range(image.width):
            c = s[x, y]
            if c[3] >= 32 and abs(x - cx) <= 2.5 and c[0] > c[1] * 1.15 and c[2] < 125:
                pole.append(c[:3])
    if not pole:
        raise ValueError("No original wood-staff pixels found")
    color = tuple(round(sum(p[i] for p in pole) / len(pole)) for i in range(3))
    images[P + "wood"] = Image.new("RGBA", (16, 16), (*color, 255))


def from_screen(px, py, depth=WALL):
    # Facing E is mounted on the X=0 wall plane; preserve source pixels through folds.
    U = 1 + px
    V = 42 + py
    y = depth - (U - 64) / 64
    z = (224 + 32 * (depth + y) - V) / K
    return depth, y, z


def fold_depth(u, v):
    return (
        WALL
        + 0.04
        + 0.018 * math.sin(math.tau * (1.35 * u + 0.24 * v))
        + 0.009 * math.sin(math.tau * (3.3 * u - 0.12 * v))
    )


def add_fabric(mesh, image):
    mask = source_flag_mask(image).load()
    w, h = image.size
    step = 2
    active = set()
    for y in range(6, 96, step):
        for x in range(0, 46, step):
            if mask[min(w - 1, x + 1), min(h - 1, y + 1)]:
                active.add((x, y))
    for y in range(0, h - step, step):
        for x in range(0, w - step, step):
            corners = ((x, y), (x + step, y), (x, y + step), (x + step, y + step))
            a, b, c, d = (corner in active for corner in corners)
            if a == d and b == c and a != b:
                candidate = [corner for corner in corners if corner not in active]
                selected = max(
                    candidate,
                    key=lambda p: bool(
                        mask[min(w - 1, p[0] + 1), min(h - 1, p[1] + 1)]
                    ),
                )
                active.add(selected)

    def front(x, y):
        u = x / w
        v = y / h
        return from_screen(x, y, fold_depth(u, v))

    def back(x, y):
        u = x / w
        v = y / h
        return from_screen(x, y, fold_depth(u, v) - 0.008)

    def uv(x, y):
        return (x / w, y / h)

    for x, y in sorted(active, key=lambda q: (q[1], q[0])):
        x1 = min(x + step, w)
        y1 = min(y + step, h)
        p00, p10, p11, p01 = front(x, y), front(x1, y), front(x1, y1), front(x, y1)
        b00, b10, b11, b01 = back(x, y), back(x1, y), back(x1, y1), back(x, y1)
        u00, u10, u11, u01 = uv(x, y), uv(x1, y), uv(x1, y1), uv(x, y1)
        key = P + "cloth"
        mesh.face([p00, p10, p11], key, [u00, u10, u11])
        mesh.face([p00, p11, p01], key, [u00, u11, u01])
        # The back texture mirrors within the cloth silhouette without moving its alpha mask.
        mesh.face([b11, b10, b00], P + "cloth_back", [uv(x1, y1), uv(x1, y), uv(x, y)])
        mesh.face([b01, b11, b00], P + "cloth_back", [uv(x, y1), uv(x1, y1), uv(x, y)])
        edges = (
            (("top", (x, y), (x1, y)), (0, -step)),
            (("right", (x1, y), (x1, y1)), (step, 0)),
            (("bottom", (x1, y1), (x, y1)), (0, step)),
            (("left", (x, y1), (x, y)), (-step, 0)),
        )
        for (_, a, b), (dx, dy) in edges:
            if (x + dx, y + dy) in active:
                continue
            fa, fb = front(*a), front(*b)
            ba, bb = back(*a), back(*b)
            mesh.face([fb, fa, ba, bb], key, [uv(*b), uv(*a), uv(*a), uv(*b)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if (
        tuple(values) != VALUES
        or hashlib.sha256(image.tobytes()).hexdigest() != PIXEL_HASH
    ):
        raise ValueError("USA Flag2 source identity changed")
    if props.get("CustomName") != "USA Flag2" or props.get("Facing") != "E":
        raise ValueError("Unexpected USA Flag2 metadata")
    flag_texture(image, images)
    m = Mesh()
    add_fabric(m, image)
    # Staff centerline is recovered from the dark wood pixels from its finial to the tapered foot.
    centers = [(38, 1), (32, 13), (25, 27), (18, 41), (11, 54), (5, 66), (1, 73)]
    rod = [from_screen(x + 0.5, y + 0.5, WALL + 0.05) for x, y in centers]
    m.segment(rod[0], rod[-1], 0.016, P + "wood", 8)
    m.ellipsoid(*rod[0], 0.022, 0.022, 0.022, P + "wood", 8, 4)
    # Hidden wall cleats contact the Facing E X=0 wall plane and intersect the staff.
    for index in (2, 5):
        x, y = centers[index]
        _, cy, cz = from_screen(x + 0.5, y + 0.5, WALL + 0.05)
        m.box(
            WALL,
            WALL + 0.055,
            cy - 0.010,
            cy + 0.010,
            cz - 0.012,
            cz + 0.012,
            P + "wood",
        )
    m.box(WALL, -0.462, 0.297, 0.312, 1.602, 1.625, P + "wood")
    if m.triangles() > 5000:
        raise ValueError(f"flag exceeds triangle budget: {m.triangles()}")
    return (
        m,
        "Single east-facing USA flag with source-masked folded fabric, wooden angled staff and concealed wall cleats",
    )
