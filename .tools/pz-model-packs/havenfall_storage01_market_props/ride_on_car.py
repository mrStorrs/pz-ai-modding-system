"""Finite source-fitted model for HavenFall's toy safari car."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_toycar_"
PALETTE = {
    "body": (201, 200, 190),
    "body_hi": (229, 228, 214),
    "body_shade": (154, 157, 154),
    "tire": (42, 43, 44),
    "tire_side": (52, 53, 53),
    "rim": (173, 173, 163),
    "rim_dark": (95, 99, 99),
    "black": (27, 29, 30),
    "grille": (35, 39, 39),
    "seat": (76, 77, 74),
    "amber": (242, 188, 109),
    "red": (190, 54, 40),
    "glass": (49, 52, 50),
}


def color_image(rgb):
    return Image.new("RGBA", (16, 16), tuple(rgb) + (255,))


def cylinder_x(mesh, x0, x1, y, z, radius, material, sides=16):
    if x0 > x1:
        x0, x1 = x1, x0
    ring0 = [
        (
            x0,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    ring1 = [
        (
            x1,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    mesh.face(ring0[::-1], material)
    mesh.face(ring1, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([ring0[i], ring0[j], ring1[j], ring1[i]], material)


def torus_x(mesh, x, y, z, radius, tube, material, sides=20, rings=8):
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        rows.append(
            [
                (
                    x + tube * math.sin(j * math.tau / rings),
                    y
                    + (radius + tube * math.cos(j * math.tau / rings))
                    * math.cos(theta),
                    z
                    + (radius + tube * math.cos(j * math.tau / rings))
                    * math.sin(theta),
                )
                for j in range(rings)
            ]
        )
    for i in range(sides):
        k = (i + 1) % sides
        for j in range(rings):
            l = (j + 1) % rings
            mesh.face([rows[i][j], rows[k][j], rows[k][l], rows[i][l]], material)


def swept_arch(mesh, path, x_center, material, width=0.04, thickness=0.016, sides=8):
    rings = []
    for i, point in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        tangent = [after[j] - before[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = [v / length for v in tangent]
        ref = (1, 0, 0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        norm = math.sqrt(sum(v * v for v in u))
        u = [v / norm for v in u]
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        center = (x_center, point[1], point[2])
        rings.append(
            [
                tuple(
                    center[j]
                    + thickness * u[j] * math.cos(k * math.tau / sides)
                    + width * v[j] * math.sin(k * math.tau / sides)
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for i in range(len(rings) - 1):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face(
                [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], material
            )


def tube_between(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides=sides)


def source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (u / 127, v / 255)


def prism_x(mesh, x0, x1, profile, material, source_material=None, source_edges=(3,)):
    """Closed extrusion of a counter-clockwise (y,z) source silhouette."""
    left = [(x0, y, z) for y, z in profile]
    right = [(x1, y, z) for y, z in profile]
    mesh.face(
        right,
        source_material or material,
        [source_uv(point) for point in right] if source_material else None,
    )
    mesh.face(left[::-1], material)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        face_points = [left[i], left[j], right[j], right[i]]
        is_hood = i in source_edges
        mesh.face(
            face_points,
            source_material if is_hood and source_material else material,
            [source_uv(point) for point in face_points]
            if is_hood and source_material
            else None,
        )


def add_wheel(mesh, cx, cy, cz, sign):
    outer = cx + sign * 0.038
    inner = cx - sign * 0.035
    torus_x(mesh, cx, cy, cz, 0.119, 0.029, "tire", 12, 6)
    cylinder_x(mesh, inner, outer, cy, cz, 0.094, "rim_dark", 16)
    cylinder_x(mesh, outer, outer + sign * 0.004, cy, cz, 0.069, "rim", 16)
    cylinder_x(
        mesh, outer + sign * 0.004, outer + sign * 0.008, cy, cz, 0.036, "rim_dark", 12
    )
    # A shallow hub cap preserves the bright inset visible in the original.
    cylinder_x(
        mesh, outer + sign * 0.008, outer + sign * 0.012, cy, cz, 0.022, "body_hi", 12
    )
    mesh.box(cx - 0.032, cx + 0.032, cy - 0.026, cy + 0.026, 0.0, 0.012, "tire")


def build_mesh(source_material=None):
    mesh = Mesh()
    # Tire centers are placed directly from the four source-projected wheel landmarks.
    for y in (0.36, -0.30):
        cylinder_x(mesh, -0.31, 0.31, y, 0.148, 0.035, "rim_dark", 10)
        for x, sign in ((-0.295, -1), (0.295, 1)):
            add_wheel(mesh, x, y, 0.148, sign)

    # Low ladder chassis and main body shell.
    mesh.box(-0.215, 0.215, -0.35, 0.45, 0.17, 0.265, "body_shade")
    mesh.box(-0.205, 0.205, -0.34, -0.196, 0.265, 0.37, "body")
    mesh.box(-0.205, 0.205, 0.105, 0.405, 0.265, 0.355, "body")

    # Rounded hood, front face and short rear tub, with visibly separate top surfaces.
    prism_x(
        mesh,
        -0.193,
        0.193,
        [
            (0.08, 0.32),
            (0.445, 0.32),
            (0.445, 0.36),
            (0.41, 0.423),
            (0.15, 0.446),
            (0.105, 0.40),
        ],
        "body",
        source_material,
    )
    mesh.box(-0.179, 0.179, 0.15, 0.38, 0.445, 0.452, "body_hi")
    mesh.box(-0.193, 0.193, -0.34, -0.205, 0.32, 0.37, "body")
    mesh.box(-0.176, 0.176, -0.334, -0.226, 0.37, 0.378, "body_hi")
    for side in (-1, 1):
        mesh.box(
            side * 0.16 if side > 0 else -0.245,
            side * 0.245 if side > 0 else -0.16,
            -0.41,
            -0.30,
            0.33,
            0.42,
            "body",
        )
    # Dark recessed hood pad with its thin raised surround.
    mesh.box(-0.071, 0.071, 0.258, 0.369, 0.449, 0.458, "body_shade")
    mesh.box(-0.058, 0.058, 0.272, 0.355, 0.456, 0.462, "black")

    # Front grille is a real dark recess with seven vertical and three horizontal ribs.
    mesh.box(-0.13, 0.13, 0.439, 0.457, 0.295, 0.423, "grille")
    for x in (-0.105, -0.07, -0.035, 0.0, 0.035, 0.07, 0.105):
        mesh.box(x - 0.004, x + 0.004, 0.454, 0.462, 0.304, 0.415, "rim_dark")
    for z in (0.322, 0.35, 0.378, 0.406):
        mesh.box(-0.124, 0.124, 0.455, 0.463, z - 0.003, z + 0.003, "rim_dark")
    for x in (-0.176, 0.176):
        mesh.box(x - 0.023, x + 0.023, 0.395, 0.462, 0.385, 0.430, "body")
        mesh.ellipsoid(x, 0.455, 0.414, 0.037, 0.019, 0.034, "amber", sides=10, rings=5)
        mesh.ellipsoid(
            x, 0.470, 0.414, 0.024, 0.009, 0.023, "body_hi", sides=10, rings=5
        )
    # Full-width rounded front bumper and its end returns.
    tube_between(mesh, (-0.225, 0.49, 0.245), (0.225, 0.49, 0.245), 0.021, "black", 10)
    tube_between(
        mesh, (-0.225, 0.49, 0.245), (-0.246, 0.465, 0.257), 0.018, "black", 10
    )
    tube_between(mesh, (0.225, 0.49, 0.245), (0.246, 0.465, 0.257), 0.018, "black", 10)
    for side in (-1, 1):
        tube_between(
            mesh,
            (side * 0.18, 0.43, 0.245),
            (side * 0.225, 0.49, 0.245),
            0.012,
            "rim_dark",
            8,
        )

    # Open driver/passenger well and rear seat. Raised side shoulders leave the cabin open.
    mesh.box(-0.178, 0.178, -0.196, 0.102, 0.31, 0.335, "glass")
    for x in (-0.226, 0.226):
        mesh.box(x - 0.022, x + 0.022, -0.198, -0.151, 0.32, 0.39, "body")
        mesh.box(x - 0.022, x + 0.022, 0.055, 0.115, 0.32, 0.393, "body")
        mesh.box(x - 0.028, x + 0.028, -0.17, 0.09, 0.285, 0.328, "body_hi")
    mesh.box(-0.17, 0.17, -0.335, -0.23, 0.345, 0.398, "seat")
    prism_x(
        mesh,
        -0.149,
        0.149,
        [(-0.32, 0.38), (-0.242, 0.38), (-0.242, 0.47), (-0.267, 0.53), (-0.32, 0.51)],
        "seat",
        "source_paint",
        source_edges=(1,),
    )
    mesh.box(-0.15, 0.15, -0.302, -0.291, 0.397, 0.486, "rim_dark")
    # Side steps sit between the wheel arches and are attached to both body shoulders.
    for x in (-0.252, 0.252):
        mesh.box(x - 0.018, x + 0.018, -0.168, 0.09, 0.285, 0.328, "rim_dark")

    # Sculpted fender strips follow the wheel tops without closing the visible arches.
    for side in (-1, 1):
        x0 = side * 0.24
        for cy in (0.36, -0.30):
            pts = []
            for i in range(13):
                angle = math.pi * i / 12
                pts.append(
                    (0, cy + 0.162 * math.cos(angle), 0.148 + 0.162 * math.sin(angle))
                )
            swept_arch(mesh, pts, x0, "body_hi", width=0.026, thickness=0.012, sides=6)
            if cy < 0:
                x0_inner, x1_outer = sorted((side * 0.188, side * 0.249))
                mesh.box(
                    x0_inner, x1_outer, cy - 0.040, cy + 0.035, 0.287, 0.316, "body"
                )

    # Rear lamps, bumper and the steering column/ring seen above the open cabin.
    for x, y, z in ((-0.23, -0.39, 0.42), (0.23, -0.39, 0.42)):
        mesh.ellipsoid(x, y, z, 0.024, 0.014, 0.03, "red", sides=10, rings=5)
    tube_between(
        mesh, (-0.218, -0.363, 0.251), (0.218, -0.363, 0.251), 0.018, "black", 10
    )
    mesh.ellipsoid(
        0.18, 0.12, 0.438, 0.062, 0.058, 0.035, "rim_dark", sides=10, rings=5
    )
    mesh.ellipsoid(0.18, 0.12, 0.456, 0.032, 0.031, 0.02, "body_hi", sides=10, rings=5)
    tube_between(
        mesh, (0.165, 0.088, 0.424), (0.25, 0.254, 0.689), 0.017, "rim_dark", 10
    )
    mesh.ellipsoid(0.219, 0.206, 0.632, 0.038, 0.036, 0.045, "black", sides=10, rings=5)
    mesh.ellipsoid(0.219, 0.206, 0.657, 0.023, 0.025, 0.028, "rim", sides=10, rings=5)
    mesh.torus(0.25, 0.254, 0.691, 0.135, 0.014, "black", sides=20, rings=6)
    tube_between(mesh, (0.25, 0.254, 0.691), (0.25, 0.254, 0.678), 0.017, "rim", 8)
    for angle in (0, 2.094, 4.189):
        endpoint = (
            0.25 + 0.133 * math.cos(angle),
            0.254 + 0.133 * math.sin(angle),
            0.691,
        )
        tube_between(mesh, (0.25, 0.254, 0.691), endpoint, 0.0055, "rim", 6)

    mesh.smooth({"tire", "amber", "red", "body_hi"})
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != "HavenFall-Storage-01_85":
        return None
    if props != {
        "CustomName": "ESHF_toycar01",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "PickUpWeight": "10",
    }:
        raise ValueError("HavenFall toy car source properties changed")
    for material, rgb in PALETTE.items():
        key = PREFIX + material
        images.setdefault(key, color_image(rgb))
    source_key = PREFIX + "source_paint"
    canvas = Image.new("RGBA", (values[6], values[7]), PALETTE["body"] + (255,))
    canvas.alpha_composite(image, (values[4], values[5]))
    pixels = canvas.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (
                min(255, round(r * 1.12)),
                min(255, round(g * 1.12)),
                min(255, round(b * 1.12)),
                255,
            )
    canvas.putalpha(255)
    images.setdefault(source_key, canvas)
    mesh = build_mesh("source_paint")
    for face_index, (points, material, uv) in enumerate(mesh.faces):
        adjusted = [
            (
                point[0] * 0.92 + 0.046875,
                point[1] * 0.92 + 0.015625,
                point[2],
            )
            for point in points
        ]
        mesh.faces[face_index] = (
            adjusted,
            material,
            [source_uv(point) for point in adjusted]
            if material == "source_paint"
            else uv,
        )
    source_camera = (0.6123724357, 0.6123724357, 0.5)
    for face_index, (points, material, uv) in enumerate(mesh.faces):
        if material == "source_paint":
            continue
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        if sum(normal[j] * source_camera[j] for j in range(3)) / length > 0.12:
            mesh.faces[face_index] = (
                points,
                "source_paint",
                [source_uv(point) for point in points],
            )
    mesh.smooth({"tire", "amber", "red", "body_hi"})
    mesh.faces = [
        (points, PREFIX + material, uv) for points, material, uv in mesh.faces
    ]
    mesh.face_normals = {index: normals for index, normals in mesh.face_normals.items()}
    return (
        mesh,
        "Four-wheel open-top ride-on car with source-fitted hood, grille, lights, fender arches, cabin, seat, steering wheel and supported floor tires",
    )
