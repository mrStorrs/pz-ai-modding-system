"""Source-matched estate double sink counter and its separate floor plate."""

import math

from PIL import Image

from model_geometry import Mesh


NAMES = {
    "robin_cooking01_48",
    "robin_cooking01_49",
    "robin_cooking01_50",
    "robin_cooking01_51",
}
PREFIX = "estate_white_sink_"
K = 78.383666
TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}
PLATE_RINGS = {
    "robin_cooking01_48": ((19.0, 227.0), (66.0, 247.0)),
    "robin_cooking01_49": ((66.0, 205.0), (27.0, 229.0)),
    "robin_cooking01_50": ((59.0, 204.0), (99.0, 228.0)),
    "robin_cooking01_51": ((104.0, 226.0), (58.0, 247.0)),
}


def _canvas(image, values):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _color(image, region, pick):
    crop = image.crop(region)
    samples = []
    for r, g, b, a in crop.getdata():
        if a < 225:
            continue
        if pick == "white" and min(r, g, b) > 130 and max(r, g, b) - min(r, g, b) < 26:
            samples.append((r, g, b))
        elif pick == "tan" and r > g + 8 and g > b + 5 and 55 < r < 190:
            samples.append((r, g, b))
        elif (
            pick == "chrome" and min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 18
        ):
            samples.append((r, g, b))
        elif pick == "dark" and max(r, g, b) < 90:
            samples.append((r, g, b))
        elif (
            pick == "rim"
            and 40 < max(r, g, b) < 115
            and max(r, g, b) - min(r, g, b) < 15
        ):
            samples.append((r, g, b))
    if not samples:
        fallback = {
            "white": (190, 186, 178),
            "tan": (118, 91, 52),
            "chrome": (177, 181, 181),
            "dark": (29, 30, 30),
            "rim": (62, 63, 64),
        }[pick]
        return fallback
    samples.sort(key=lambda c: sum(c))
    return samples[len(samples) // 2]


def _material(images, key, rgb):
    key = PREFIX + key
    if key not in images:
        images[key] = Image.new("RGBA", (1, 1), tuple(rgb) + (255,))
    return key


def _ring(cx, cy, rx, ry, corner, z):
    return [
        (cx - rx + corner, cy - ry, z),
        (cx + rx - corner, cy - ry, z),
        (cx + rx, cy - ry + corner, z),
        (cx + rx, cy + ry - corner, z),
        (cx + rx - corner, cy + ry, z),
        (cx - rx + corner, cy + ry, z),
        (cx - rx, cy + ry - corner, z),
        (cx - rx, cy - ry + corner, z),
    ]


def _prism(mesh, cx, cy, rx, ry, corner, z0, z1, mat):
    low = _ring(cx, cy, rx, ry, corner, z0)
    high = _ring(cx, cy, rx, ry, corner, z1)
    mesh.face(list(reversed(low)), mat)
    mesh.face(high, mat)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([low[i], low[j], high[j], high[i]], mat)


def _basin(mesh, cx, cy, metal, inside, floor, rim):
    """Closed bowl shell with a real upper opening and inset flat well."""
    outside_bottom = _ring(cx, cy, 0.165, 0.154, 0.052, 0.788)
    outside_rim = _ring(cx, cy, 0.205, 0.183, 0.061, 0.893)
    inside_rim = _ring(cx, cy, 0.177, 0.155, 0.050, 0.893)
    inside_floor = _ring(cx, cy, 0.139, 0.111, 0.039, 0.816)
    mesh.face(list(reversed(outside_bottom)), metal)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face(
            [outside_bottom[i], outside_bottom[j], outside_rim[j], outside_rim[i]],
            metal,
        )
        mesh.face([outside_rim[i], outside_rim[j], inside_rim[j], inside_rim[i]], rim)
        mesh.face(
            [inside_rim[i], inside_rim[j], inside_floor[j], inside_floor[i]], inside
        )
    mesh.face(inside_floor, floor)


def _counter_slab(mesh, counter, back_y, z0=0.760, z1=0.893):
    x0, x1, y0, y1 = -0.485, 0.485, back_y, 0.325
    xs = [x0, -0.33, -0.03, 0.03, 0.33, x1]
    ys = [y0, -0.105, 0.105, y1]
    perimeter = [(x, y0) for x in xs]
    perimeter += [(x1, y) for y in ys[1:]]
    perimeter += [(x, y1) for x in reversed(xs[:-1])]
    perimeter += [(x0, y) for y in reversed(ys[1:-1])]
    center = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    for i, point in enumerate(perimeter):
        nxt = perimeter[(i + 1) % len(perimeter)]
        mesh.face([center, (nxt[0], nxt[1], z0), (point[0], point[1], z0)], counter)
    for a, b in zip(perimeter, perimeter[1:] + perimeter[:1]):
        mesh.face(
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            counter,
        )
    for xi in range(len(xs) - 1):
        for yi in range(len(ys) - 1):
            cx, cy = (xs[xi] + xs[xi + 1]) * 0.5, (ys[yi] + ys[yi + 1]) * 0.5
            in_basin = any(
                abs(cx - bx) < 0.14 and abs(cy) < 0.10 for bx in (-0.18, 0.18)
            )
            if in_basin:
                continue
            mesh.face(
                [
                    (xs[xi], ys[yi], z1),
                    (xs[xi + 1], ys[yi], z1),
                    (xs[xi + 1], ys[yi + 1], z1),
                    (xs[xi], ys[yi + 1], z1),
                ],
                counter,
            )


def _rect_basin(mesh, cx, metal, inside, floor, rim):
    outer_top = [
        (round(cx - 0.15, 3), -0.105, 0.893),
        (round(cx + 0.15, 3), -0.105, 0.893),
        (round(cx + 0.15, 3), 0.105, 0.893),
        (round(cx - 0.15, 3), 0.105, 0.893),
    ]
    raised = [(x, y, 0.957) for x, y, _ in outer_top]
    inner_top = [
        (cx - 0.126, -0.081, 0.957),
        (cx + 0.126, -0.081, 0.957),
        (cx + 0.126, 0.081, 0.957),
        (cx - 0.126, 0.081, 0.957),
    ]
    inner_floor = [
        (cx - 0.103, -0.061, 0.816),
        (cx + 0.103, -0.061, 0.816),
        (cx + 0.103, 0.061, 0.816),
        (cx - 0.103, 0.061, 0.816),
    ]
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer_top[i], outer_top[j], raised[j], raised[i]], metal)
        mesh.face([raised[i], raised[j], inner_top[j], inner_top[i]], rim)
        mesh.face([inner_top[i], inner_top[j], inner_floor[j], inner_floor[i]], inside)
    mesh.face(inner_floor, floor)


def _cylinder(mesh, x, y, z, radius, height, mat, sides=10):
    low = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    high = [(px, py, z + height) for px, py, _ in low]
    mesh.face(list(reversed(low)), mat)
    mesh.face(high, mat)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], mat)


def _rod(mesh, a, b, radius, mat, sides=8):
    mesh.segment(a, b, radius, mat, sides)


def _hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("floor plate source mask has fewer than three boundary points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _plate_component(source):
    alpha = source.getchannel("A")
    remaining = {
        (x, y) for y in range(256) for x in range(128) if alpha.getpixel((x, y)) >= 128
    }
    components = []
    while remaining:
        seed = remaining.pop()
        pending, component = [seed], [seed]
        while pending:
            x, y = pending.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    point = (x + dx, y + dy)
                    if point in remaining:
                        remaining.remove(point)
                        pending.append(point)
                        component.append(point)
        if component:
            components.append(component)
    low = [component for component in components if min(y for _, y in component) > 190]
    if len(low) != 1 or len(low[0]) != 1041:
        raise ValueError(
            f"expected one stable lower plate component, found {[len(c) for c in low]}"
        )
    return set(low[0])


def _plate(mesh, images, source, name, ring_mat):
    """Use the per-facing opaque plate contour; retain source pixels as finish."""
    component = _plate_component(source)
    points = []
    for x, y in component:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in component:
                points.extend(((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)))
    hull = _hull(points)

    plate_rgb = _color(source, (0, 185, 128, 256), "rim")
    texture = Image.new("RGBA", (128, 71), plate_rgb + (255,))
    raw = source.crop((0, 185, 128, 256)).convert("RGBA")
    output = texture.load()
    original = raw.load()
    for y in range(71):
        for x in range(128):
            color = original[x, y]
            if (x, y + 185) in component:
                output[x, y] = color[:3] + (255,)
            elif color[3] and any(
                (x + dx, y + 185 + dy) in component
                for dx in range(-3, 4)
                for dy in range(-3, 4)
            ):
                a = color[3] / 255
                output[x, y] = tuple(
                    round(color[i] * a + plate_rgb[i] * (1 - a)) for i in range(3)
                ) + (255,)
    texture_key = PREFIX + name + "_plate_photo"
    images[texture_key] = texture

    top, bottom, uv = [], [], []
    for sx, sy in hull:
        # Fixed source camera inverted directly at the measured plate surface.
        z = 0.012
        x = (sx - 64) / 128 + (sy - 224 + K * z) / 64
        y = -(sx - 64) / 128 + (sy - 224 + K * z) / 64
        top.append((x, y, z))
        bottom.append((x, y, 0.0))
        uv.append((sx / 128, (sy - 185) / 71))

    for i in range(1, len(top) - 1):
        mesh.face([top[0], top[i], top[i + 1]], texture_key, [uv[0], uv[i], uv[i + 1]])
        mesh.face([bottom[0], bottom[i + 1], bottom[i]], PREFIX + "plate_edge")
    for i in range(len(top)):
        j = (i + 1) % len(top)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], PREFIX + "plate_edge")
    for sx, sy in PLATE_RINGS[name]:
        z = 0.019
        x = (sx - 64) / 128 + (sy - 224 + K * z) / 64
        y = -(sx - 64) / 128 + (sy - 224 + K * z) / 64
        mesh.torus(x, y, z, 0.046, 0.009, ring_mat, sides=12, rings=4)


ORIENTATION_SHIFTS = {
    "N": (-11.5, 14.5),
    "E": (-11.0, -10.8),
    "S": (9.2, -10.8),
    "W": (9.5, 14.5),
}


def _orient(mesh, facing):
    angle = math.radians(TURNS[facing])
    c, s = math.cos(angle), math.sin(angle)
    # Measured whole-object art anchors differ by orientation in the source sheet.
    shift_u, shift_v = ORIENTATION_SHIFTS[facing]
    tx = shift_u / 128 + shift_v / 64
    ty = -shift_u / 128 + shift_v / 64
    for i, (points, mat, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [(c * x - s * y + tx, s * x + c * y + ty, z) for x, y, z in points],
            mat,
            uv,
        )
    return mesh


def _source_color_canvas(source, whole, kind):
    # Restrict samples to opaque parts of the fixture, never the transparent RGB.
    if kind == "counter":
        return _color(source, whole, "white")
    if kind == "cabinet":
        return _color(source, whole, "dark")
    if kind == "rim":
        return _color(source, whole, "rim")
    if kind == "basin":
        return _color(source, whole, "tan")
    return _color(source, whole, "chrome")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or set(source_art).intersection(NAMES) != NAMES:
        raise ValueError(
            "all four exact sink facings are required to preserve the plate and finish variants"
        )
    facing = props.get("Facing")
    if (
        facing not in TURNS
        or props.get("CustomName") != "Sink"
        or props.get("Surface") != "35"
    ):
        raise ValueError("sink metadata changed; remeasure before modeling")

    source = _canvas(image, values)
    opaque = (22, 112, 126, 235)
    counter_rgb = _source_color_canvas(source, opaque, "counter")
    cabinet_rgb = _source_color_canvas(source, (30, 183, 126, 212), "cabinet")
    rim_rgb = _source_color_canvas(source, (22, 135, 126, 184), "rim")
    basin_rgb = _source_color_canvas(source, (35, 125, 122, 176), "basin")
    chrome_rgb = _source_color_canvas(source, (40, 112, 122, 163), "chrome")

    cabinet = _material(images, name + "_cabinet", cabinet_rgb)
    counter = _material(images, name + "_counter", counter_rgb)
    rim = _material(images, name + "_rim", rim_rgb)
    basin = _material(images, name + "_basin", basin_rgb)
    drain = _material(images, name + "_drain", tuple(max(0, c - 38) for c in basin_rgb))
    chrome = _material(images, name + "_chrome", chrome_rgb)
    _material(images, "plate_edge", (57, 64, 65))
    plate_fitting = _material(images, name + "_plate_fitting", chrome_rgb)

    plate = Mesh()
    _plate(plate, images, source, name, plate_fitting)
    mesh = Mesh()

    # The visible lower casing ends at different source heights by Facing.
    # Its rear plane meets the corresponding wall edge in rendered tile space.
    lower_z = {"N": 0.577, "E": 0.334, "S": 0.334, "W": 0.577}[facing]
    back_y = {"N": -0.183, "E": -0.245, "S": -0.259, "W": -0.199}[facing]
    front_y = 0.105
    _prism(
        mesh,
        0.0,
        (back_y + front_y) / 2,
        0.360,
        (front_y - back_y) / 2,
        0.030,
        lower_z,
        0.770,
        cabinet,
    )
    _counter_slab(mesh, counter, back_y)
    shift_u, shift_v = ORIENTATION_SHIFTS[facing]
    if facing in {"S", "N"}:
        support_y = (
            -0.5 - (-shift_u / 128 + shift_v / 64)
            if facing == "S"
            else -0.5 + (-shift_u / 128 + shift_v / 64)
        )
    else:
        support_y = (
            -0.5 - (shift_u / 128 + shift_v / 64)
            if facing == "E"
            else -0.5 + (shift_u / 128 + shift_v / 64)
        )
    mesh.box(-0.29, 0.29, support_y, back_y + 0.014, lower_z + 0.04, 0.745, cabinet)

    # Two basin shells meet rectangular countertop apertures at their rims.
    for cx in (-0.18, 0.18):
        _rect_basin(mesh, cx, cabinet, basin, basin, rim)

    # Source-visible raised silver mixer and short dark control at the central rim.
    _cylinder(mesh, 0.0, 0.204, 0.888, 0.024, 0.060, chrome, 10)
    _rod(mesh, (0.0, 0.204, 0.943), (0.0, 0.204, 1.160), 0.015, chrome, 10)
    _rod(mesh, (0.0, 0.204, 1.160), (0.0, 0.150, 1.200), 0.015, chrome, 10)
    _rod(mesh, (0.0, 0.150, 1.200), (0.0, 0.045, 1.200), 0.015, chrome, 10)
    _rod(mesh, (0.0, 0.045, 1.200), (0.0, 0.015, 1.174), 0.013, chrome, 10)
    for point in (
        (0.0, 0.204, 1.160),
        (0.0, 0.150, 1.200),
        (0.0, 0.045, 1.200),
        (0.0, 0.015, 1.174),
    ):
        mesh.ellipsoid(*point, 0.015, 0.015, 0.015, chrome, sides=8, rings=4)
    _rod(mesh, (0.0, -0.190, 0.898), (0.0, -0.130, 0.898), 0.011, drain, 8)

    mesh = _orient(mesh, facing)
    mesh.faces = plate.faces + mesh.faces
    return (
        mesh,
        "Estate double sink counter with wall-supported dark cabinet, white slab, twin open recessed basins, source-visible mixer/control, and a separate source-shaped floor plate",
    )
