"""Estate 39 two-cell garden worktable reconstructed from its four sections."""

from model_geometry import Mesh
from PIL import Image

PREFIX = "egarden_"
NAMES = {
    "robin_garden01_0": ("E", 0, 1),
    "robin_garden01_2": ("E", 0, 0),
    "robin_garden01_4": ("S", 0, 0),
    "robin_garden01_6": ("S", 1, 0),
}

COLORS = {
    "wood": (141, 107, 63),
    "wood_light": (191, 156, 111),
    "wood_edge": (123, 98, 67),
    "frame": (34, 33, 32),
    "frame_light": (77, 71, 66),
    "slat": (33, 32, 31),
    "slat_edge": (121, 116, 110),
    "peg": (48, 47, 46),
    "hole": (22, 21, 20),
}


def material_images(images, source_art):
    reference = Image.new("RGBA", (320, 290))
    for name, offset in (("robin_garden01_0", 1), ("robin_garden01_2", 0)):
        values, sprite = source_art[name]
        reference.alpha_composite(
            sprite, (110 - 64 * offset + values[4], 32 * offset + values[5])
        )
    reference = reference.crop(reference.getbbox())
    # These interior patches follow the timber and metal along the workbench's long axis.
    patches = {
        "wood_light": (90, 132, 44, 11),
        "wood": (42, 50, 32, 7),
        "wood_edge": (82, 140, 32, 4),
        "frame": (46, 152, 1, 16),
        "frame_light": (68, 62, 1, 7),
        "peg": (98, 30, 18, 8),
        "slat": (96, 86, 25, 2),
        "slat_edge": (96, 86, 25, 2),
    }
    images.setdefault(
        PREFIX + "hole", Image.new("RGBA", (2, 2), (*COLORS["hole"], 255))
    )
    for part, (cx, cy, length, width) in patches.items():
        key = PREFIX + part
        if key in images:
            continue
        field = Image.new("RGBA", (32, 16))
        for x in range(32):
            dx = (x / 31 - 0.5) * length
            for y in range(16):
                dy = (y / 15 - 0.5) * width
                color = reference.getpixel((round(cx + dx), round(cy - dx * 0.5 + dy)))
                rgb = tuple(color[:3])
                if part in ("wood", "wood_edge", "wood_light"):
                    if color[3] < 230 or rgb[0] - rgb[2] < 35:
                        rgb = COLORS[part]
                    if part == "wood_edge":
                        rgb = tuple(round(c * 0.83) for c in rgb)
                elif part in ("slat", "slat_edge"):
                    level = max(0, min(140, round(sum(rgb) / 3)))
                    if part == "slat":
                        level = round(15 + level * 0.22)
                    else:
                        level = round(59 + level * 0.39)
                    rgb = (level, level, level)
                elif part == "peg":
                    value = min(60, max(43, round(sum(rgb) / 3)))
                    rgb = (value, value, value)
                elif max(rgb) - min(rgb) > 18 or color[3] < 230:
                    rgb = COLORS[part]
                field.putpixel((x, y), (*rgb, 255))
        images[key] = field
    return {key: PREFIX + key for key in COLORS}


def box_faces(bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    return [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]


def canonical_boxes():
    """Return source-measured continuous boards and finite supporting details."""
    boxes = []

    def add(x0, x1, y0, y1, z0, z1, mat):
        boxes.append(((x0, x1, y0, y1, z0, z1), mat))

    x0, x1, y0, y1 = -0.3767, 0.3700, -0.3498, 1.445
    add(x0, x1, y0+.004, y1-.004, 0.598, 0.629, "frame")
    add(x0, x1, y0+.14, y1-.14, 0.627, 0.682, "frame")
    for i in range(9):
        plank_x = x0 + i * (x1 - x0) / 9
        next_x = x0 + (i + 1) * (x1 - x0) / 9
        add(
            plank_x + 0.001,
            next_x - 0.007,
            y0 + 0.136,
            y1 - 0.136,
            0.679,
            0.708,
            "slat",
        )
    add(x0 + 0.019, x1 - 0.019, y0 + 0.022, y1 - 0.022, 0.138, 0.176, "wood_edge")
    for i in range(6):
        x = x0 + 0.022 + 0.116 * i
        add(x, x + 0.11, y0 + 0.024, y1 - 0.024, 0.174, 0.224, "wood_light")
    for y in (y0, y1 - 0.14):
        add(x0 - 0.004, x1 + 0.004, y, y + 0.14, 0.626, 0.718, "wood")
    for y in (y0, y1 - 0.073):
        for x in (x0, x1 - 0.081):
            add(x, x + 0.081, y, y + 0.073, 0, 0.604, "frame")

    # The two backs meet directly below a continuous timber cap.
    px0, px1 = -0.355, -0.325
    py0, py1 = -0.34, 0.52
    pz0, pz1 = 0.686, 1.245
    add(px0 - 0.025, px1 + 0.025, py0 - 0.025, y1, pz1 - 0.035, pz1 + 0.015, "wood")
    add(
        px0 - 0.025,
        px1 + 0.025,
        py0 - 0.025,
        py1 + 0.025,
        pz0 - 0.021,
        pz0 + 0.015,
        "wood_edge",
    )
    for y in (py0 - 0.013, py1 - 0.012, y1 - 0.024):
        add(px0 - 0.025, px1 + 0.025, y, y + 0.026, pz0, pz1, "wood_edge")
    ya, yb = py0 + 0.003, py1 - 0.003
    za, zb = pz0 + 0.013, pz1 - 0.025
    hole = 0.017
    low = za
    for row in range(4):
        z = za + (row + 0.5) * (zb - za) / 4
        add(px0, px1, ya, yb, low, z - hole, "peg")
        left = ya
        for col in range(5):
            y = ya + (col + 0.5) * (yb - ya) / 5
            add(px0, px1, left, y - hole, z - hole, z + hole, "peg")
            left = y + hole
        add(px0, px1, left, yb, z - hole, z + hole, "peg")
        low = z + hole
    add(px0, px1, ya, yb, low, zb, "peg")
    add(px0, px1, py1 - 0.005, y1, 0.701, pz1 - 0.025, "wood_light")

    for x in (-0.34, -0.147):
        add(x, x + 0.19, 0.518, 1.427, 1.139, 1.191, "wood_light")
    for y in (0.545, 1.357):
        add(-0.22, -0.165, y, y + 0.058, 0.706, 1.141, "frame_light")
    add(-0.345, -0.071, 0.518, 1.427, 1.112, 1.141, "wood")
    return boxes


def add_slat(mesh, clipped, facing, mats):
    xa, xb, ya, yb, za, zb = clipped
    if facing == "S":
        xa, xb, ya, yb = ya, yb, xa, xb
    span = xb - xa
    profile = [
        (xa, za),
        (xb, za),
        (xb, zb - 0.012),
        (xb - 0.25 * span, zb),
        (xa + 0.28 * span, zb + 0.002),
        (xa, zb - 0.009),
    ]

    def section(y):
        return [(x, y, z) if facing == "E" else (y, x, z) for x, z in profile]

    first, last = section(ya), section(yb)

    def surface(vs, finish):
        points = vs if facing == "E" else vs[::-1]
        uv = [
            ((b - ya) / (yb - ya), (a - xa) / span)
            for x, y, z in points
            for a, b in (((x, y) if facing == "E" else (y, x)),)
        ]
        mesh.face(points, mats[finish], uv)

    surface(first, "slat")
    surface(last[::-1], "slat")
    for j in range(len(profile)):
        k = (j + 1) % len(profile)
        surface(
            [first[k], first[j], last[j], last[k]],
            "slat_edge" if j == 2 else "slat",
        )


def build_section(facing, gx, gy, mats):
    cx0, cx1, cy0, cy1 = gx - 0.5, gx + 0.5, gy - 0.5, gy + 0.5
    mesh = Mesh()
    for bounds, material in canonical_boxes():
        x0, x1, y0, y1, z0, z1 = bounds
        xs, ys = ((x0, x1), (y0, y1)) if facing == "E" else ((y0, y1), (x0, x1))
        bx0, bx1 = max(xs[0], cx0), min(xs[1], cx1)
        by0, by1 = max(ys[0], cy0), min(ys[1], cy1)
        if bx1 - bx0 < 1e-6 or by1 - by0 < 1e-6:
            continue
        # A subpixel gap keeps both movable halves closed without overlapping end caps.
        inset = 0.0001
        if facing == "E":
            if min(ys) < cy0:
                by0 += inset
            if max(ys) > cy1:
                by1 -= inset
        else:
            if min(xs) < cx0:
                bx0 += inset
            if max(xs) > cx1:
                bx1 -= inset
        clipped = (bx0 - gx, bx1 - gx, by0 - gy, by1 - gy, z0, z1)
        if material == "slat":
            add_slat(mesh, clipped, facing, mats)
            continue
        for face in box_faces(clipped):
            uv = []
            coords = [
                (a + gx, b + gy, z) if facing == "E" else (b + gy, a + gx, z)
                for a, b, z in face
            ]
            flat_x = all(abs(p[0] - coords[0][0]) < 1e-7 for p in coords)
            flat_y = all(abs(p[1] - coords[0][1]) < 1e-7 for p in coords)
            for x, y, z in coords:
                along = (y - y0) / (y1 - y0)
                across = (x - x0) / (x1 - x0)
                high = (z1 - z) / (z1 - z0)
                uv.append(
                    (across if flat_y else along, high if flat_x or flat_y else across)
                )
            mat = material
            if (
                mat == "peg"
                and not flat_x
                and (flat_y or all(abs(p[2] - coords[0][2]) < 1e-8 for p in coords))
            ):
                mat = "hole"
            mesh.face(face, mats[mat], uv)
    for i, (points, key, uv) in enumerate(mesh.faces):
        fitted = []
        for x, y, z in points:
            depth, length = (x + gx, y + gy) if facing == "E" else (y + gy, x + gx)
            depth = depth * 0.9875 - 0.01125
            length = (length - 0.5) * 1.0125 + 0.52
            if z <= 0.224:
                height = z * 0.198 / 0.224
            elif z <= 0.71:
                height = 0.198 + (z - 0.224) * (0.76 - 0.198) / (0.71 - 0.224)
            else:
                height = 0.76 + (z - 0.71) * (1.249 - 0.76) / (1.26 - 0.71)
            wx, wy = (depth, length) if facing == "E" else (length, depth)
            fitted.append((wx - gx, wy - gy, height))
        mesh.faces[i] = (fitted, key, uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, gx, gy = NAMES[name]
    mats = material_images(images, source_art)
    mesh = build_section(facing, gx, gy, mats)
    return (
        mesh,
        "two-cell slatted garden worktable with lower shelf, supported end ledge and perforated board",
    )
