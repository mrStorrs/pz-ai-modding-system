"""Source-fitted shower tray and wall-mounted plumbing for HavenFall."""

import math
from PIL import Image
from model_geometry import Mesh


NAMES = ("HavenFall-bathroom-01_30", "HavenFall-bathroom-01_31")
TURN = {"S": 0, "E": -90, "N": 180, "W": 90}


def sampled(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def opaque_source(name, values, image, images, ceramic):
    key = "hf_shower_source_" + name.rsplit("_", 1)[1]
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), tuple(ceramic) + (255,))
        canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        pixels = canvas.load()
        for y in range(canvas.height):
            for x in range(canvas.width):
                r, g, b, a = pixels[x, y]
                if a < 255:
                    pixels[x, y] = (
                        (r * a + ceramic[0] * (255 - a) + 127) // 255,
                        (g * a + ceramic[1] * (255 - a) + 127) // 255,
                        (b * a + ceramic[2] * (255 - a) + 127) // 255,
                        255,
                    )
        images[key] = canvas
    return key


def source_uv(p, turn):
    a = math.radians(turn)
    x, y, z = p
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - 78.383666 * z) / 256)


def textured_face(mesh, points, material, turn):
    mesh.face(points, material, [source_uv(p, turn) for p in points])


def octagon(rx, ry, z, chamfer):
    return [
        (-rx + chamfer, -ry, z),
        (rx - chamfer, -ry, z),
        (rx, -ry + chamfer, z),
        (rx, ry - chamfer, z),
        (rx - chamfer, ry, z),
        (-rx + chamfer, ry, z),
        (-rx, ry - chamfer, z),
        (-rx, -ry + chamfer, z),
    ]


def rounded_loop(rx, ry, z, power=2.0, count=24):
    return [
        (
            rx
            * math.copysign(
                abs(math.cos(i * math.tau / count)) ** (2 / power),
                math.cos(i * math.tau / count),
            ),
            ry
            * math.copysign(
                abs(math.sin(i * math.tau / count)) ** (2 / power),
                math.sin(i * math.tau / count),
            ),
            z,
        )
        for i in range(count)
    ]


def square_loop(rx, ry, z, cut=0.008):
    return [
        (rx, 0, z),
        (rx, ry - cut, z),
        (rx - cut, ry, z),
        (0, ry, z),
        (-rx + cut, ry, z),
        (-rx, ry - cut, z),
        (-rx, 0, z),
        (-rx, -ry + cut, z),
        (-rx + cut, -ry, z),
        (0, -ry, z),
        (rx - cut, -ry, z),
        (rx, -ry + cut, z),
    ]


def connect(mesh, lower, upper, material, turn=None):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        pts = [lower[i], lower[j], upper[j], upper[i]]
        if turn is None:
            mesh.face(pts, material)
        else:
            textured_face(mesh, pts, material, turn)


def cylinder_between(mesh, a, b, radius, material, sides=10, front=None, turn=None):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(q * q for q in u))
    u = [q / ul for q in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for p in (a, b):
        rings.append(
            [
                tuple(
                    p[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    lo, hi = rings
    mesh.face(lo[::-1], material)
    textured_face(mesh, hi, front, turn) if front is not None else mesh.face(
        hi, material
    )
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lo[i], lo[j], hi[j], hi[i]], material)


def projected_disk(
    mesh,
    center,
    normal,
    horizontal,
    vertical,
    radius_u,
    radius_v,
    depth,
    side,
    front,
    turn,
):
    lo, hi = [], []
    for distance, ring in ((-depth / 2, lo), (depth / 2, hi)):
        c = tuple(center[k] + normal[k] * distance for k in range(3))
        for i in range(16):
            a = i * math.tau / 16
            ring.append(
                tuple(
                    c[k]
                    + horizontal[k] * radius_u * math.cos(a)
                    + vertical[k] * radius_v * math.sin(a)
                    for k in range(3)
                )
            )
    mesh.face(lo[::-1], side)
    textured_face(mesh, hi, front, turn)
    for i in range(16):
        j = (i + 1) % 16
        mesh.face([lo[i], lo[j], hi[j], hi[i]], side)


def ellipsoid(mesh, center, radii, material, sides=10, rings=4, turn=None):
    x, y, z = center
    rx, ry, rz = radii
    rows = []
    for j in range(1, rings):
        phi = -math.pi / 2 + j * math.pi / rings
        rows.append(
            [
                (
                    x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    z + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    for i in range(sides):
        k = (i + 1) % sides
        for points in (
            [(x, y, z - rz), rows[0][k], rows[0][i]],
            [rows[-1][i], rows[-1][k], (x, y, z + rz)],
        ):
            textured_face(
                mesh, points, material, turn
            ) if turn is not None else mesh.face(points, material)
    for lo, hi in zip(rows, rows[1:]):
        for i in range(sides):
            k = (i + 1) % sides
            points = [lo[i], lo[k], hi[k], hi[i]]
            textured_face(
                mesh, points, material, turn
            ) if turn is not None else mesh.face(points, material)


def mount_assembly(mesh, spans, facing, chrome):
    axis = 1 if facing == "S" else 0
    out = Mesh()
    shifts = []
    for lo, hi in spans:
        points = [p for polygons, _, _ in mesh.faces[lo:hi] for p in polygons]
        contact = min(points, key=lambda p: p[axis])
        shift = -0.496 - contact[axis]
        shifts.append((lo, hi, shift, contact))
    for index, (points, material, uv) in enumerate(mesh.faces):
        shift = next((delta for lo, hi, delta, _ in shifts if lo <= index < hi), 0)
        out.face(
            [(x + shift, y + shift, z + shift * 64 / 78.383666) for x, y, z in points],
            material,
            uv,
            mesh.face_normals.get(index),
        )
    for _, _, shift, contact in shifts:
        x, y, z = (
            contact[0] + shift,
            contact[1] + shift,
            contact[2] + shift * 64 / 78.383666,
        )
        # A small flange seats the real pipe assembly against the placement wall.
        if axis == 1:
            out.box(x - 0.036, x + 0.036, -0.5, -0.482, z - 0.037, z + 0.037, chrome)
        else:
            out.box(-0.5, -0.482, y - 0.036, y + 0.036, z - 0.037, z + 0.037, chrome)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None

    ceramic_rgb = (213, 202, 187)
    chrome_rgb = (131, 139, 140)
    dark_rgb = (30, 27, 25)
    leaf_rgb = (77, 91, 54)
    ceramic = sampled(images, "hf_shower_ceramic", ceramic_rgb)
    chrome = sampled(images, "hf_shower_chrome", chrome_rgb)
    chrome_dark = sampled(images, "hf_shower_chrome_shadow", (90, 95, 95))
    dark = sampled(images, "hf_shower_debris", dark_rgb)
    leaf = sampled(images, "hf_shower_leaf", leaf_rgb)
    texture = opaque_source(name, values, image, images, ceramic_rgb)
    turn = TURN.get(props.get("Facing", "S"), 0)
    m = Mesh()

    # The source/depth box is a 0.962-square, 0.211-high enamel tray. The
    # recessed octagonal bowl makes the drain area real geometry rather than
    # relying on the source image's dark pixels for depth.
    bottom = square_loop(0.4811, 0.4783, 0.0)
    outer = square_loop(0.4811, 0.4783, 0.2113)
    rim = rounded_loop(0.354, 0.351, 0.2113, 3.5, 12)
    bowl = rounded_loop(0.254, 0.250, 0.182, 2.2, 12)
    connect(m, bottom, outer, ceramic)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        textured_face(m, [outer[i], outer[j], rim[j], rim[i]], texture, turn)
        m.face([rim[i], rim[j], bowl[j], bowl[i]], ceramic)
    center = (0, 0, 0)
    for i in range(len(bottom)):
        j = (i + 1) % len(bottom)
        m.face([center, bottom[j], bottom[i]], ceramic)
    textured_face(m, bowl, texture, turn)

    if name.endswith("_30"):
        # The dark crumpled item sits at the source's near-left basin edge.
        ellipsoid(m, (0.25, 0.31, 0.215), (0.15, 0.13, 0.035), dark, 10, 3)
        ellipsoid(m, (0.34, 0.28, 0.223), (0.075, 0.065, 0.030), dark, 8, 3)
        ellipsoid(m, (0.18, 0.36, 0.220), (0.062, 0.075, 0.030), dark, 8, 3)

    # Drain sits below the basin floor and remains a bounded, closed fitting.
    drain_x, drain_y, drain_z = (0.045, 0.015, 0.183)
    m.ellipsoid(drain_x, drain_y, drain_z, 0.040, 0.040, 0.008, chrome_dark, 12, 3)
    m.ellipsoid(drain_x, drain_y, drain_z + 0.008, 0.023, 0.023, 0.004, chrome, 12, 3)

    # The camera-aligned elliptical head matches its measured 25x26 source
    # silhouette while retaining a thick casing, nozzle face and wall support.
    if props.get("Facing") == "E":
        head_center = (-0.008, -0.414, 2.080)
        nozzle_center = (-0.005, -0.324, 1.950)
        normal = (-0.612372, 0.612372, 0.5)
        horizontal = (0.707107, 0.707107, 0)
        vertical = (-0.353553, 0.353553, -0.866025)
        plate = (-0.018, -0.493, 1.955)
    else:
        head_center = (-0.024, -0.383, 2.080)
        nozzle_center = (-0.050, -0.363, 1.950)
        normal = (0.612372, 0.612372, 0.5)
        horizontal = (0.707107, -0.707107, 0)
        vertical = (0.353553, 0.353553, -0.866025)
        plate = (0.004, -0.493, 1.955)
    starts = len(m.faces)
    ellipsoid(m, plate, (0.064, 0.018, 0.064), texture, 12, 4, turn)
    ellipsoid(
        m,
        (plate[0], plate[1] + 0.015, plate[2]),
        (0.048, 0.015, 0.048),
        texture,
        12,
        4,
        turn,
    )
    back = tuple(head_center[i] - normal[i] * 0.045 for i in range(3))
    cylinder_between(m, (plate[0], plate[1] + 0.023, plate[2]), back, 0.020, chrome, 10)
    cylinder_between(m, plate, head_center, 0.025, chrome_dark, 8)
    projected_disk(
        m,
        head_center,
        normal,
        horizontal,
        vertical,
        0.105,
        0.093,
        0.050,
        chrome,
        texture,
        turn,
    )
    projected_disk(
        m,
        nozzle_center,
        normal,
        horizontal,
        vertical,
        0.080,
        0.070,
        0.045,
        chrome,
        texture,
        turn,
    )
    cylinder_between(m, head_center, nozzle_center, 0.022, chrome, 10)

    span_list = [(starts, len(m.faces))]

    # Control centers come from the two alpha components in each source crop,
    # projected at the authored depth-box height. The E crop's assembly is
    # offset from a strict rotation, so solve its actual facing independently.
    if props.get("Facing") == "E":
        controls = ((0.3133, -0.5273), (-0.0930, -0.5273))
    else:
        controls = ((-0.3307, -0.5030), (0.0760, -0.5030))
    z_control = 0.6673
    taps = [(x, y, z_control) for x, y in controls]
    for x, y, z in taps:
        begins = len(m.faces)
        ellipsoid(m, (x, y - 0.025, z), (0.034, 0.012, 0.034), chrome_dark, 10, 3)
        cylinder_between(m, (x, y - 0.020, z), (x, y - 0.004, z), 0.012, chrome, 8)
        ellipsoid(m, (x, y, z), (0.084, 0.064, 0.064), texture, 10, 3, turn)
        ellipsoid(m, (x, y + 0.012, z), (0.048, 0.038, 0.038), chrome, 10, 3)

        span_list.append((begins, len(m.faces)))

    # Facing 31 has a small green leafy item on the near-right basin rim. Keep
    # it as closed slender ellipsoids attached to a dark bounded base.
    if name.endswith("_31"):
        p = Mesh()
        ellipsoid(p, (0.18, 0.08, 0.201), (0.058, 0.045, 0.021), dark, 8, 3)
        facing_points = (
            (0.1155, -0.0565, 0.330),
            (0.2110, -0.1170, 0.370),
            (0.2325, -0.1425, 0.280),
            (0.1908, -0.0280, 0.220),
        )
        a = (0.18, 0.08, 0.217)
        for fx, fy, z in facing_points:
            angle = math.radians(-turn)
            center = (
                fx * math.cos(angle) - fy * math.sin(angle),
                fx * math.sin(angle) + fy * math.cos(angle),
                z,
            )
            cylinder_between(p, a, center, 0.0055, leaf, 6)
            radii = (0.042, 0.024, 0.014)
            ellipsoid(p, center, radii, leaf, 8, 3)
        m.add(p)

    # Turn the common physical assembly into the sprite's declared facing.
    m = mount_assembly(m.transformed(turn), span_list, props["Facing"], chrome)
    return (
        m,
        "source-fitted low shower tray with recessed basin, drain, wall-mounted shower head, lower pipe controls, and facing-specific debris",
    )
