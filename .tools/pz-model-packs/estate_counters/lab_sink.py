"""Source-shaped metal laboratory sink for the Estate 39 movable sink sprite."""

import math
from PIL import Image
from model_geometry import Mesh


def _sampled_material(images, image, name, region, fallback, sample="mode"):
    key = "estate_lab_sink_" + name
    if key in images:
        return key
    crop = image.crop(region).convert("RGBA")
    pixels = [p[:3] for p in crop.getdata() if p[3] > 200]
    if pixels:
        counts = {}
        for color in pixels:
            counts[color] = counts.get(color, 0) + 1
        if sample == "median":
            pixels.sort(key=lambda c: sum(c) / 3)
            rgb = pixels[len(pixels) // 2]
        elif sample == "bright":
            rgb = max(counts, key=lambda c: (sum(c), counts[c]))
        elif sample == "dark":
            rgb = min(counts, key=lambda c: (sum(c), -counts[c]))
        else:
            rgb = max(counts, key=counts.get)
    else:
        rgb = fallback
    tex = Image.new("RGBA", (1, 1), tuple(rgb) + (255,))
    images[key] = tex
    return key


def _rounded_ring(cx, cy, rx, ry, cut, z):
    return [
        (cx - rx + cut, cy - ry, z),
        (cx + rx - cut, cy - ry, z),
        (cx + rx, cy - ry + cut, z),
        (cx + rx, cy + ry - cut, z),
        (cx + rx - cut, cy + ry, z),
        (cx - rx + cut, cy + ry, z),
        (cx - rx, cy + ry - cut, z),
        (cx - rx, cy - ry + cut, z),
    ]


def _closed_basin(mesh, cx, cy, metal, inner, rim):
    # A rounded rectangle outside surrounds an elliptical pressed-steel bowl.
    ring = _rounded_ring(cx, cy, 0.247, 0.182, 0.030, 1.046)
    angles = [math.atan2((y - cy) / 0.182, (x - cx) / 0.247) for x, y, z in ring]
    outer_top, inner_top, outer_bottom, inner_floor = [], [], [], []
    for i, (x, y, z) in enumerate(ring):
        nx, ny, _ = ring[(i + 1) % len(ring)]
        a = angles[i]
        turn = (angles[(i + 1) % len(ring)] - a) % math.tau
        for j in range(4):
            fraction = j / 4
            ox, oy = x + (nx - x) * fraction, y + (ny - y) * fraction
            angle = a + turn * fraction
            outer_top.append((ox, oy, 1.046))
            outer_bottom.append((cx + (ox - cx) * 0.95, cy + (oy - cy) * 0.95, 0.86))
            inner_top.append(
                (
                    cx + 0.216 * math.cos(angle),
                    cy + 0.022 + 0.137 * math.sin(angle),
                    1.046,
                )
            )
            inner_floor.append(
                (
                    cx + 0.153 * math.cos(angle),
                    cy + 0.022 + 0.086 * math.sin(angle),
                    0.938,
                )
            )
    for i in range(len(outer_top)):
        j = (i + 1) % len(outer_top)
        mesh.face([(cx, cy, 0.86), outer_bottom[j], outer_bottom[i]], metal)
        mesh.face([outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]], metal)
        mesh.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], rim)
        mesh.face([inner_top[i], inner_top[j], inner_floor[j], inner_floor[i]], inner)
    mesh.face(inner_floor, inner)


def _cylinder_z(mesh, x, y, z, radius, height, material, sides=10):
    bottom = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    top = [(px, py, z + height) for px, py, _ in bottom]
    mesh.face(list(reversed(bottom)), material)
    mesh.face(top, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("source floor plate has fewer than three boundary points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _source_floor_plate(mesh, images, image, values, name, facing, steel, chrome, dark):
    ox, oy = values[4], values[5]
    source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (ox, oy))
    alpha = source.getchannel("A")
    boundary = set()
    for y in range(180, 256):
        for x in range(128):
            if alpha.getpixel((x, y)) < 128:
                continue
            if x == 0 or alpha.getpixel((x - 1, y)) < 128:
                boundary.add((x, y))
                boundary.add((x, y + 1))
            if x == 127 or alpha.getpixel((x + 1, y)) < 128:
                boundary.add((x + 1, y))
                boundary.add((x + 1, y + 1))
            if y == 180 or alpha.getpixel((x, y - 1)) < 128:
                boundary.add((x, y))
                boundary.add((x + 1, y))
            if y == 255 or alpha.getpixel((x, y + 1)) < 128:
                boundary.add((x, y + 1))
                boundary.add((x + 1, y + 1))
    hull = _convex_hull(boundary)
    texture = source.crop((0, 180, 128, 256))
    texture.putalpha(
        texture.getchannel("A").point(lambda a: max(0, round((a - 51) * 255 / 204)))
    )
    centers = (
        ((58.5, 91.5), (18.5, 112.5))
        if facing == "E"
        else ((18.5, 91.5), (58.5, 112.5))
    )
    texture_key = "estate_lab_sink_" + name + "_floor_finish"
    images[texture_key] = texture

    turns = {"S": 0, "E": 270, "N": 180, "W": 90}
    angle = math.radians(turns.get(facing, 0))
    c, s = math.cos(angle), math.sin(angle)
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    top, bottom, uvs = [], [], []
    for px, py in hull:
        # The projected contour is the measured physical footprint of a floor
        # plate. Solve the actual source camera at its visible top surface.
        u, v, z = px, py, 0.018
        xf = (u - 64) / 128 + (v - 224 + 78.383666 * z) / 64
        yf = -(u - 64) / 128 + (v - 224 + 78.383666 * z) / 64
        xf -= tx
        yf -= ty
        x, y = c * xf + s * yf, -s * xf + c * yf
        top.append((x, y, z))
        bottom.append((x, y, 0.0))
        uvs.append(((px - 0.5) / 127, (py - 180.5) / 75))
    for i in range(1, len(top) - 1):
        mesh.face(
            [top[0], top[i], top[i + 1]], texture_key, [uvs[0], uvs[i], uvs[i + 1]]
        )
        mesh.face(
            [bottom[0], bottom[i + 1], bottom[i]],
            texture_key,
            [uvs[0], uvs[i + 1], uvs[i]],
        )
    for i in range(len(top)):
        j = (i + 1) % len(top)
        mesh.face(
            [bottom[i], bottom[j], top[j], top[i]],
            texture_key,
            [uvs[i], uvs[j], uvs[j], uvs[i]],
        )

    for px, py in centers:
        u, v, z = px + ox, py + 118, 0.018
        xf = (u - 64) / 128 + (v - 224 + 78.383666 * z) / 64 - tx
        yf = -(u - 64) / 128 + (v - 224 + 78.383666 * z) / 64 - ty
        x, y = c * xf + s * yf, -s * xf + c * yf
        _cylinder_z(mesh, x, y, 0.018, 0.024, 0.006, chrome, 12)
        _cylinder_z(mesh, x, y, 0.024, 0.015, 0.002, steel, 12)
        _cylinder_z(mesh, x, y, 0.026, 0.004, 0.001, dark, 8)


def _rod(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def _orient(mesh, facing):
    turns = {"S": 0, "E": 270, "N": 180, "W": 90}
    angle = math.radians(turns.get(facing, 0))
    c, s = math.cos(angle), math.sin(angle)
    # Tile geometry shows separate native pivots for the two original facings.
    # These measured shifts put each source canvas back on its actual local anchor.
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = (
            [(c * x - s * y + tx, s * x + c * y + ty, z) for x, y, z in points],
            material,
            uv,
        )
    return mesh


def plumbing_floor_plate(images, image, values, name, facing, steel, chrome, dark):
    """Return the shared two-fitting Estate plumbing plate at its native world pivot."""
    plate = Mesh()
    _source_floor_plate(plate, images, image, values, name, facing, steel, chrome, dark)
    return _orient(plate, facing)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ("robin_cooking01_54", "robin_cooking01_55"):
        return None

    # These medians come from distinct opaque source regions: steel body, basin
    # shadow and chrome highlights. Variant-specific keys prevent cross-facing
    # reuse when the source crop has a different cast.
    steel = _sampled_material(
        images, image, name + "_steel", (16, 4, 62, 54), (107, 112, 115)
    )
    cavity = _sampled_material(
        images, image, name + "_cavity", (36, 26, 48, 37), (110, 117, 122)
    )
    chrome = _sampled_material(
        images, image, name + "_chrome", (23, 8, 57, 29), (203, 212, 217), "bright"
    )
    dark = _sampled_material(
        images, image, name + "_drain", (36, 26, 48, 37), (79, 87, 93), "dark"
    )
    m = Mesh()

    # Build the detached lower artwork as a thin source-shaped floor plate
    # with two physical end recesses; its exact function remains uncertain.
    _source_floor_plate(
        m,
        images,
        image,
        values,
        name,
        props.get("Facing", "S"),
        steel,
        chrome,
        dark,
    )
    upper_start = len(m.faces)

    # Wall mounting rails sit behind the visible backsplash and reach the
    # native wall plane at local Y=-0.5 without changing the source-facing art.
    facing = props.get("Facing", "S")
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    wall_offset = tx if facing == "E" else ty
    wall_back = -0.5 - wall_offset
    m.box(-0.12, -0.07, wall_back, -0.238, 0.68, 0.90, steel)
    m.box(-0.12, -0.07, -0.252, -0.12, 0.80, 0.868, steel)

    # Wall-side backsplash and real basin cavity.
    m.box(-0.24, 0.24, -0.245, -0.215, 0.78, 1.24, steel)
    m.box(-0.241, 0.241, -0.246, -0.214, 1.229, 1.241, chrome)
    m.box(-0.245, 0.245, -0.254, -0.224, 0.76, 0.80, dark)

    # Closed shell with an open top and a real inset basin floor.
    _closed_basin(m, 0.0, 0.015, steel, cavity, chrome)
    # Drain is a recessed dark metal ring on the actual basin floor.
    _cylinder_z(m, 0.0, 0.010, 0.936, 0.033, 0.007, chrome, 12)
    _cylinder_z(m, 0.0, 0.010, 0.942, 0.021, 0.005, dark, 12)

    # The two low levers and short delivery spout sit on the back deck.
    for x in (-0.122, 0.122):
        _cylinder_z(m, x, -0.128, 1.040, 0.019, 0.045, steel, 10)
        _rod(
            m,
            (x, -0.128, 1.080),
            (x + (0.042 if x > 0 else -0.042), -0.126, 1.102),
            0.012,
            chrome,
        )
    _cylinder_z(m, 0, -0.135, 1.040, 0.021, 0.093, steel, 10)
    _rod(m, (0, -0.135, 1.125), (0, -0.025, 1.125), 0.023, chrome)
    _rod(m, (0, -0.032, 1.127), (0, -0.006, 1.098), 0.018, chrome)
    source = source_art["robin_cooking01_55"][1]
    # Keep the pressed bowl's wear continuous across the floor and curved sides.
    bowl_art = source.crop((11, 14, 57, 39))
    for y in range(14, 39):
        for x in range(11, 57):
            if ((x - 33) / 5) ** 2 + ((y - 31) / 3) ** 2 < 1:
                bowl_art.putpixel((x - 11, y - 14), source.getpixel((x + 7, y - 2)))
    bowl_art.putalpha(255)
    bowl_key = "estate_lab_sink_bowl_source"
    images[bowl_key] = bowl_art
    for index in range(upper_start, len(m.faces)):
        points, material, uv = m.faces[index]
        if material == cavity:
            uv = []
            for x, y, z in points:
                px = 33 + 64 * (x - y + 0.037)
                py = 31 + 32 * (x + y - 0.037) - 70 * (z - 0.938)
                uv.append(
                    (min(1, max(0, (px - 11) / 45)), min(1, max(0, (py - 14) / 24)))
                )
            m.faces[index] = (points, bowl_key, uv)
    m = _orient(m, props.get("Facing", "S"))
    return (
        m,
        "Estate 39 steel sink with basin cavity, paired controls, wall-contacting backsplash, concealed wall rail and separate source-shaped floor plate",
    )
