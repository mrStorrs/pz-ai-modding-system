"""Build the paired boiler-room control cabinets from their original source art."""

from pathlib import Path
from collections import deque
import math
from PIL import Image
from model_geometry import Mesh

NAMES = ("shisan_rpd5_24", "shisan_rpd5_25")
PREFIX = "boiler_room_device6_"
K = 78.383666
X0, X1 = -0.511, 0.539
Y0, Y1 = -0.412, -0.092
HEIGHT = 1.35
CENTER_X = (X0 + X1) / 2
BAYS = (-0.22, 0.28)
PORT_OFFSETS = (-0.259, -0.173, -0.087, -0.001, 0.085)
INDICATORS = (
    (-0.225, 0.040, 1.040, 0.240),
    (-0.045, 0.040, 1.040, 0.210),
    (0.040, 0.040, 1.040, 0.200),
)
HASHES = {
    "shisan_rpd5_24": "9ddd1c81103b39388f36a1dbecb44b4b28dfff3d465a7201a0e229673c02cc62",
    "shisan_rpd5_25": "c163d87f8a6e06c2a270bef9f11753931cfdcf1ad2b923bbf7d2a0bfa039dda3",
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(a):
    d = math.sqrt(dot(a, a))
    assert d > 1e-12
    return tuple(x / d for x in a)


def face_normal(points):
    return norm(
        cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )


def projected(p, turn=0):
    x, y, z = p
    if turn:
        x, y = y, -x
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def rgb_material(images, key, rgb):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (1, 1), tuple(map(int, rgb)) + (255,))
    return name


def tex_material(images, key):
    return PREFIX + key


def box(m, bounds, key, face_keys=None):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    assignments = face_keys or {0: key, 1: key, 2: key, 3: key, 4: key, 5: key}
    for offset in range(6):
        points, _, _ = m.faces[start + offset]
        facekey = assignments[offset]
        if offset == 1 or offset == 0:
            uv = [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points]
        elif offset in (2, 3):
            uv = [
                ((p[0] - x0) / (x1 - x0), 1 - (p[2] - z0) / (z1 - z0)) for p in points
            ]
        else:
            uv = [
                ((p[1] - y0) / (y1 - y0), 1 - (p[2] - z0) / (z1 - z0)) for p in points
            ]
        m.faces[start + offset] = (points, facekey, uv)
    return start


def cylinder_y(m, x, y0, y1, z, r, key, sides=10):
    low = [
        (
            x + r * math.cos(i * math.tau / sides),
            y0,
            z + r * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    high = [
        (
            x + r * math.cos(i * math.tau / sides),
            y1,
            z + r * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    m.face(
        low,
        key,
        [
            (
                0.5 + 0.5 * math.cos(i * math.tau / sides),
                0.5 + 0.5 * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ],
    )
    m.face(
        high[::-1],
        key,
        [
            (
                0.5 + 0.5 * math.cos(i * math.tau / sides),
                0.5 - 0.5 * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ],
    )
    for i in range(sides):
        j = (i + 1) % sides
        m.face([low[i], high[i], high[j], low[j]], key)


def cylinder_z(m, x, y, z0, z1, r, key, sides=12):
    low = [
        (
            x + r * math.cos(i * math.tau / sides),
            y + r * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [
        (
            x + r * math.cos(i * math.tau / sides),
            y + r * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    m.face(low[::-1], key)
    m.face(high, key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([low[i], low[j], high[j], high[i]], key)


def dome(m, x, y, z, r, h, key, sides=12):
    rows = []
    for zoff, rad in [
        (0, r * 0.74),
        (h * 0.16, r),
        (h * 0.58, r * 0.84),
        (h * 0.88, r * 0.48),
        (h, r * 0.02),
    ]:
        rows.append(
            [
                (
                    x + rad * math.cos(i * math.tau / sides),
                    y + rad * math.sin(i * math.tau / sides),
                    z + zoff,
                )
                for i in range(sides)
            ]
        )
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rows[-1], key)


def cabinet_shell(m, front, side, top, steel, black, facing):
    calx, calz = (0.055, 0.0115) if facing == "E" else (0.0, 0.0)
    holes = [
        (c + dx + calx - 0.022, c + dx + calx + 0.022, 0.534 + calz, 0.559 + calz)
        for c in BAYS
        for dx in PORT_OFFSETS
    ]
    xs = sorted({X0, X1, *[edge for hole in holes for edge in hole[:2]]})
    ys = [Y0, Y1 - 0.012, Y1]
    zs = sorted({0.0, HEIGHT, *[edge for hole in holes for edge in hole[2:]]})
    occupied = set()
    for i in range(len(xs) - 1):
        for j in range(2):
            for k in range(len(zs) - 1):
                x, z = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
                if j == 1 and any(a < x < b and c < z < d for a, b, c, d in holes):
                    continue
                occupied.add((i, j, k))
    for i, j, k in sorted(occupied):
        cell = Mesh()
        cell.box(xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1], steel)
        for points, key, uv in cell.faces:
            nn = face_normal(points)
            axis = max(range(3), key=lambda a: abs(nn[a]))
            neighbor = [i, j, k]
            neighbor[axis] += 1 if nn[axis] > 0 else -1
            if tuple(neighbor) in occupied:
                continue
            coord = points[0][axis]
            outer = [(X0, X1), (Y0, Y1), (0.0, HEIGHT)][axis]
            if min(abs(coord - x) for x in outer) > 1e-9:
                key = black
            elif axis == 2:
                key = top if nn[2] > 0 else steel
            elif axis == 1:
                key = front if nn[1] > 0 else steel
            else:
                key = (
                    side
                    if ((facing == "S" and nn[0] > 0) or (facing == "E" and nn[0] < 0))
                    else steel
                )
            if key == front:
                uv = [((p[0] - X0) / (X1 - X0), 1 - p[2] / HEIGHT) for p in points]
            elif key == side:
                uv = [((p[1] - Y0) / (Y1 - Y0), 1 - p[2] / HEIGHT) for p in points]
            elif key == top:
                uv = [
                    ((p[0] - X0) / (X1 - X0), (p[1] - Y0) / (Y1 - Y0)) for p in points
                ]
            else:
                uv = [(0.5, 0.5)] * len(points)
            m.face(points, key, uv)


def canvas(art, name):
    values, image = art[name]
    out = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    out.alpha_composite(image, (values[4], values[5]))
    return out


def sample_center(image, x, y):
    x -= 0.5
    y -= 0.5
    ix = math.floor(x)
    iy = math.floor(y)
    fx = x - ix
    fy = y - iy
    out = [0.0, 0.0, 0.0, 0.0]
    for dx, dy, weight in (
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ):
        xx, yy = ix + dx, iy + dy
        if 0 <= xx < image.width and 0 <= yy < image.height:
            pixel = image.getpixel((xx, yy))
            for i in range(4):
                out[i] += pixel[i] * weight
    return out


def hardware_footprint(x, z):
    for c in BAYS:
        rects = [
            (
                c + dx - width / 2 - 0.018,
                c + dx + width / 2 + 0.018,
                base - 0.02,
                base + height + 0.02,
            )
            for dx, width, base, height in INDICATORS
        ]
        rects.extend(
            [
                (c + 0.06, c + 0.19, 1.18, 1.27),
                (c - 0.19, c + 0.19, 0.98, 1.05),
                (c - 0.065, c + 0.195, 0.72, 0.98),
                (c - 0.23, c - 0.12, 0.80, 0.93),
                (c - 0.28, c + 0.11, 0.52, 0.57),
                (c - 0.15, c + 0.15, 0.63, 0.68),
                (c - 0.18, c - 0.11, 1.10, 1.20),
            ]
        )
        if any(a <= x <= b and lo <= z <= hi for a, b, lo, hi in rects):
            return True
    return False


def surface_texture(source, facing, kind, size):
    width, height = size
    turn = 270 if facing == "E" else 0
    values = {}
    pending = []
    for j in range(height):
        v = j / (height - 1)
        for i in range(width):
            u = i / (width - 1)
            if kind == "front":
                point = (X0 + (X1 - X0) * u, Y1, HEIGHT * (1 - v))
            elif kind == "side":
                point = (
                    X1 if facing == "S" else X0,
                    Y0 + (Y1 - Y0) * u,
                    HEIGHT * (1 - v),
                )
            else:
                point = (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, HEIGHT)
            if kind == "front" and hardware_footprint(
                point[0] - (0.055 if facing == "E" else 0),
                point[2] - (0.0115 if facing == "E" else 0),
            ):
                continue
            if kind == "side" and any(
                abs(point[1] - yy) < 0.025 and abs(point[2] - zz) < 0.085
                for yy in (Y0 + 0.045, Y1 - 0.06)
                for zz in (0.20, 0.70, 1.17)
            ):
                continue
            if kind == "top" and any(
                math.hypot(point[0] - x, point[1] - y) < 0.12
                for x, y in ((-0.325, -0.336), (-0.083, -0.134))
            ):
                continue
            xx, yy, zz = point
            if turn:
                xx, yy = yy, -xx
            xx -= 0.027 + (0.002 if facing == "E" else 0)
            yy -= 0.027 - (0.051 if facing == "E" else 0)
            zz *= 1.32 / HEIGHT
            x, y = projected((xx, yy, zz))
            r, g, b, a = sample_center(source, x, y)
            chroma = max(r, g, b) - min(r, g, b)
            if (
                a >= 145
                and 48 < max(r, g, b) < 205
                and chroma < 62
                and not (r > g * 1.32 and r > b * 1.24)
            ):
                values[i, j] = tuple(min(255, round(c / 0.86)) for c in (r, g, b)) + (
                    255,
                )
                pending.append((i, j))
    if not pending:
        raise ValueError("No visible steel finish samples " + facing + "/" + kind)
    queue = deque(pending)
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in values:
                values[nx, ny] = values[x, y]
                queue.append((nx, ny))
    texture = Image.new("RGBA", size)
    texture.putdata([values[x, y] for y in range(height) for x in range(width)])
    return texture


def blue_finish(source, facing, c):
    size = (18, 22)
    values = {}
    queue = deque()
    clipped = 0
    for j in range(size[1]):
        z = 0.955 - 0.220 * j / (size[1] - 1)
        for i in range(size[0]):
            x = c + 0.066 - 0.106 + 0.212 * i / (size[0] - 1)
            y = Y1 + 0.024
            zz = z
            if facing == "E":
                x += 0.055
                zz += 0.0115
                x, y = y, -x
            x -= 0.027 + (0.002 if facing == "E" else 0)
            y -= 0.027 - (0.051 if facing == "E" else 0)
            zz *= 1.32 / HEIGHT
            px, py = projected((x, y, zz))
            r, g, b, a = sample_center(source, px, py)
            lever = (
                abs((c + 0.066 - 0.106 + 0.212 * i / (size[0] - 1)) - (c + 0.066))
                < 0.072
                and 0.865 < z < 0.945
            )
            blue = b > r * 1.2 and b > g * 0.98
            mark = (
                max(r, g, b) < 70
                and 0.06 < i / (size[0] - 1) < 0.94
                and 0.06 < j / (size[1] - 1) < 0.94
                and not lever
            )
            if a < 150 or not (blue or mark):
                continue
            shade = 0.79 if facing == "S" else 0.755
            clipped += sum(v / shade > 255 for v in (r, g, b))
            values[i, j] = tuple(min(255, round(v / shade)) for v in (r, g, b)) + (255,)
            queue.append((i, j))
    if not queue:
        raise ValueError("No observed blue housing surface samples")
    seeds = len(queue)
    while queue:
        x, y = queue.popleft()
        for xx, yy in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
            if 0 <= xx < size[0] and 0 <= yy < size[1] and (xx, yy) not in values:
                values[xx, yy] = values[x, y]
                queue.append((xx, yy))
    out = Image.new("RGBA", size)
    out.putdata([values[x, y] for y in range(size[1]) for x in range(size[0])])
    out.info.update(
        physical_source_surface="blue control housing front, actual projected footprint; lever excluded",
        eligible_source_pixels=seeds,
        exposure_clipped_channels=clipped,
    )
    return out


def prepare(images, art):
    if PREFIX + "front_S" in images:
        return
    sources = {n: canvas(art, n) for n in NAMES}
    for facing, name in (("S", NAMES[0]), ("E", NAMES[1])):
        src = sources[name]
        for kind, size in (
            ("front", (70, 106)),
            ("side", (20, 106)),
            ("top", (70, 22)),
        ):
            images[PREFIX + kind + "_" + facing] = surface_texture(
                src, facing, kind, size
            )
        for index, c in enumerate(BAYS):
            images[PREFIX + "blue_front_" + facing + str(index)] = blue_finish(
                src, facing, c
            )
    # Hardware colors come from matching source-color classes on the equipment.
    zones = {
        "steel": [
            (sources[NAMES[0]], (40, 174, 106, 224)),
            (sources[NAMES[1]], (26, 188, 88, 231)),
        ],
        "blue": [
            (sources[NAMES[0]], (35, 125, 108, 165)),
            (sources[NAMES[1]], (15, 124, 91, 180)),
        ],
        "white": [
            (sources[NAMES[0]], (35, 108, 108, 157)),
            (sources[NAMES[1]], (13, 108, 89, 176)),
        ],
        "button": [
            (sources[NAMES[0]], (35, 108, 108, 157)),
            (sources[NAMES[1]], (13, 108, 89, 176)),
        ],
        "dark": [
            (sources[NAMES[0]], (35, 125, 108, 166)),
            (sources[NAMES[1]], (13, 124, 89, 178)),
        ],
        "red": [
            (sources[NAMES[0]], (35, 108, 108, 157)),
            (sources[NAMES[1]], (13, 108, 89, 176)),
        ],
        "amber": [
            (sources[NAMES[0]], (53, 84, 92, 112)),
            (sources[NAMES[1]], (5, 91, 58, 128)),
        ],
        "hinge": [
            (sources[NAMES[0]], (109, 132, 126, 222)),
            (sources[NAMES[1]], (0, 134, 23, 225)),
        ],
    }

    def matches(key, r, g, b):
        if key == "steel":
            return (
                60 < r < 190
                and 55 < g < 185
                and 35 < b < 170
                and max(r, g, b) - min(r, g, b) < 62
            )
        if key == "blue":
            return b > r * 1.5 and b > g * 1.1 and g > r * 1.3 and b > 65
        if key in ("white", "button"):
            return min(r, g, b) > 125 and max(r, g, b) - min(r, g, b) < 65
        if key == "dark":
            return max(r, g, b) < 62
        if key == "red":
            return r > 85 and r > g * 1.18 and r > b * 1.12
        if key == "amber":
            return r > 145 and g > 85 and b < 120 and r > g * 1.12
        return 70 < max(r, g, b) < 190 and max(r, g, b) - min(r, g, b) < 58

    for key, parts in zones.items():
        pixels = []
        for source, rect in parts:
            x0, y0, x1, y1 = rect
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    r, g, b, a = source.getpixel((xx, yy))
                    if a > 180 and matches(key, r, g, b):
                        pixels.append((r, g, b))
        if not pixels:
            raise ValueError("No source pixels for " + key)
        rgb = tuple(round(sum(p[i] for p in pixels) / len(pixels)) for i in range(3))
        if key in ("blue", "white", "button"):
            rgb = tuple(min(255, round(c / 0.7725)) for c in rgb)
        rgb_material(images, key, rgb)
    for key, rgb in {
        "black": (24, 27, 25),
        "tagred": (162, 69, 65),
        "seam": (58, 61, 56),
        "edge": (103, 106, 96),
        "hinge_edge": (139, 141, 130),
    }.items():
        rgb_material(images, key, rgb)


def build(images, art, facing):
    prepare(images, art)
    turn = 270 if facing == "E" else 0
    front = tex_material(images, "front_" + facing)
    side = tex_material(images, "side_" + facing)
    top = tex_material(images, "top_" + facing)
    steel = tex_material(images, "steel")
    blue = tex_material(images, "blue")
    white = tex_material(images, "white")
    button = tex_material(images, "button")
    dark = tex_material(images, "dark")
    red = tex_material(images, "red")
    amber = tex_material(images, "amber")
    black = tex_material(images, "black")
    tagred = tex_material(images, "tagred")
    indicator = white
    seam = tex_material(images, "seam")
    edge = tex_material(images, "edge")
    hinge = tex_material(images, "hinge")
    hinge_edge = tex_material(images, "hinge_edge")
    m = Mesh()
    # One joined shell with two real front bays and full depth; opposite walls stay solid.
    cabinet_shell(m, front, side, top, steel, black, facing)
    # The central split and door margins sit on the front face and do not float.
    box(
        m,
        (CENTER_X - 0.006, CENTER_X + 0.006, Y1 - 0.003, Y1 + 0.004, 0.045, 1.265),
        seam,
    )
    for x in (X0 + 0.012, CENTER_X - 0.012, CENTER_X + 0.012, X1 - 0.012):
        box(m, (x - 0.003, x + 0.003, Y1 - 0.002, Y1 + 0.003, 0.045, 1.265), edge)
    hardware_start = len(m.faces)
    # Panel controls: separate finite gauges, tags, switches, raised blue units and vents.
    for c in BAYS:
        # Upper indicator with a dark housing and a pale window.
        for dx, width, base, height in INDICATORS:
            gx = c + dx
            box(
                m,
                (
                    gx - width / 2 - 0.012,
                    gx + width / 2 + 0.012,
                    Y1 - 0.002,
                    Y1 + 0.009,
                    base - 0.005,
                    base + height + 0.018,
                ),
                edge,
            )
            box(
                m,
                (
                    gx - width / 2,
                    gx + width / 2,
                    Y1 + 0.008,
                    Y1 + 0.014,
                    base + 0.008,
                    base + height,
                ),
                indicator,
            )
        box(m, (c + 0.079, c + 0.177, Y1 - 0.002, Y1 + 0.009, 1.195, 1.250), tagred)
        box(m, (c + 0.089, c + 0.167, Y1 + 0.008, Y1 + 0.014, 1.207, 1.238), indicator)
        box(m, (c - 0.163, c - 0.123, Y1 - 0.002, Y1 + 0.014, 1.13, 1.185), hinge)
        # Four round push buttons mounted on a shallow common strip.
        box(m, (c - 0.180, c + 0.190, Y1 - 0.001, Y1 + 0.007, 0.995, 1.045), edge)
        for index, dx in enumerate((-0.12, -0.04, 0.04, 0.12)):
            cylinder_y(
                m,
                c + 0.005 + dx,
                Y1 + 0.004,
                Y1 + 0.026,
                1.020,
                0.023,
                red if index == 1 else button,
                10,
            )
        # Blue controller housing and its actual raised black toggle bar.
        bx = c + 0.066
        blue_front = tex_material(images, "blue_front_" + facing + str(BAYS.index(c)))
        box(m, (bx - 0.118, bx + 0.118, Y1 - 0.002, Y1 + 0.017, 0.725, 0.965), edge)
        box(
            m,
            (bx - 0.106, bx + 0.106, Y1 + 0.016, Y1 + 0.024, 0.735, 0.955),
            blue,
            {0: blue, 1: blue, 2: blue, 3: blue_front, 4: blue, 5: blue},
        )
        box(m, (bx - 0.052, bx + 0.052, Y1 + 0.023, Y1 + 0.030, 0.879, 0.918), black)
        lever_start = len(m.faces)
        m.segment(
            (bx - 0.048, Y1 + 0.029, 0.918),
            (bx + 0.036, Y1 + 0.052, 0.888),
            0.010,
            black,
            8,
        )
        highlight = max(
            range(lever_start + 2, len(m.faces)),
            key=lambda i: face_normal(m.faces[i][0])[2],
        )
        points, _, uv = m.faces[highlight]
        m.faces[highlight] = (points, indicator, uv)
        # Small dark switch cluster, indicator lamp, and source-visible red light.
        sx = c - 0.174
        box(m, (sx - 0.045, sx + 0.045, Y1 - 0.002, Y1 + 0.010, 0.812, 0.909), dark)
        box(m, (sx - 0.034, sx + 0.034, Y1 + 0.009, Y1 + 0.014, 0.867, 0.895), black)
        # Five narrow lower ports are cut through the front skin and backed inside.
        # Lower small control knobs seen in the source beneath the vent row.
        for dx in (-0.115, 0, 0.115):
            cylinder_y(m, c + dx, Y1 - 0.001, Y1 + 0.015, 0.650, 0.014, button, 8)
    if facing == "E":
        for i in range(hardware_start, len(m.faces)):
            points, key, uv = m.faces[i]
            m.faces[i] = ([(x + 0.055, y, z + 0.0115) for x, y, z in points], key, uv)
    # Source shows two amber domes diagonally arranged across the top surface.
    caps = ((-0.325, -0.336), (-0.083, -0.134))
    for x, y in caps:
        cylinder_z(m, x, y, HEIGHT - 0.001, HEIGHT + 0.02, 0.044, edge, 12)
        dome(m, x, y, HEIGHT + 0.02, 0.073, 0.080, amber, 14)
    # Side hinges are placed on both physical ends; each view reveals one side.
    for sx in (X0, X1):
        sign = -1 if sx == X0 else 1
        for yy in (Y0 + 0.045, Y1 - 0.06):
            for z in (0.20, 0.70, 1.17):
                box(
                    m,
                    (
                        sx - 0.008 if sign < 0 else sx - 0.001,
                        sx + 0.001 if sign < 0 else sx + 0.008,
                        yy - 0.018,
                        yy + 0.018,
                        z - 0.075,
                        z + 0.075,
                    ),
                    hinge,
                )
                box(
                    m,
                    (
                        sx - 0.010 if sign < 0 else sx + 0.006,
                        sx - 0.006 if sign < 0 else sx + 0.010,
                        yy - 0.009,
                        yy + 0.009,
                        z - 0.062,
                        z + 0.062,
                    ),
                    hinge_edge,
                )
    # Uniform 1x1 materials need centered UVs; textured planes retain explicit UVs.
    for i, (ps, key, uv) in enumerate(m.faces):
        if key in {
            steel,
            blue,
            white,
            button,
            dark,
            red,
            amber,
            black,
            tagred,
            seam,
            edge,
            hinge,
            hinge_edge,
        }:
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    oriented = m.transformed(turn, dx=-0.027, dy=-0.027)
    height_scale = 1.32 / HEIGHT
    for index, (points, key, uv) in enumerate(oriented.faces):
        oriented.faces[index] = (
            [(x, y, z * height_scale) for x, y, z in points],
            key,
            uv,
        )
    if facing == "E":
        oriented = oriented.transformed(dx=-0.002, dy=0.051)
    return oriented


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Source artwork drift"
    assert (
        props.get("CustomName") == "Device6" and props.get("GroupName") == "Boiler room"
    )
    assert source_art and set(NAMES) <= set(source_art)
    for n in NAMES:
        assert art_hash(*source_art[n]) == HASHES[n], "Source context drift"
    facing = "S" if name.endswith("_24") else "E"
    assert props.get("Facing") == facing
    return (
        build(images, source_art, facing),
        "Two joined boiler-room electrical control cabinets with physical dials, gauges, switches, blue controller housings, vents, amber top caps and side hinges",
    )
