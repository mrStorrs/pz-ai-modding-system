"""Source-matched Ro-Miku MF-WE four-drawer cabinet."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from match_semantics import art_hash
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_furniture01_40", "robin_furniture01_41")
PREFIX = "estate_cabinet_mfwe_"
EXPECTED = {
    "robin_furniture01_40": (
        "6677ae98da84b8b34ed857b2b567ecfb3167244f76e8e2183a78b2e40d5d793d",
        (513, 505, 96, 157, 6, 88, 128, 256),
    ),
    "robin_furniture01_41": (
        "d04301a0f3be0ebaf689bbb1657311065fa7945263b61455b9b0d16799031599",
        (404, 749, 96, 157, 24, 88, 128, 256),
    ),
}
EXPECTED_PROPERTIES = {
    "robin_furniture01_40": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "50",
        "CustomName": "Cabinet",
        "Facing": "E",
        "GroupName": "Ro-Miku MF-WE",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Screws",
        "MaterialType": "Wood",
        "PickUpWeight": "50",
        "ScrapSize": "Large",
        "Surface": "53",
        "container": "counter",
        "solidtrans": "",
    },
    "robin_furniture01_41": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "CanScrap": "",
        "ContainerCapacity": "50",
        "CustomName": "Cabinet",
        "Facing": "S",
        "GroupName": "Ro-Miku MF-WE",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Screws",
        "MaterialType": "Wood",
        "PickUpWeight": "50",
        "ScrapSize": "Large",
        "Surface": "53",
        "container": "counter",
        "solidtrans": "",
    },
}
CAMERA = np.array((0.6123724357, 0.6123724357, 0.5))
K = 78.383666
BOUNDS = (-0.4138, 0.1696, -0.4953, 0.4609, 0.0, 1.3586)


def material(images, label, rgb, size=(8, 8)):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", size, tuple(rgb) + (255,))
    return key


def box(mesh, bounds, key):
    mesh.box(*bounds, key)


def source_texture(name, values, image, images, direction):
    suffix = name.rsplit("_", 1)[1]
    key = PREFIX + "source_" + suffix + "_" + direction
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (29, 27, 26, 255))
        canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        factor = {"x": 1 / 0.755, "y": 1 / 0.79, "z": 1 / 0.953109}.get(direction)
        if factor is None:
            raise ValueError("unknown projected surface direction")
        pixels = np.asarray(canvas).copy()
        raw = pixels[:, :, :3].astype(float)
        pixels[:, :, :3] = np.rint(np.clip(raw * factor, 0, 255)).astype(np.uint8)
        images[key] = Image.fromarray(pixels)
    return key


def cylinder_x(mesh, x0, x1, y, z, r, key, sides=12):
    front = [
        (
            x1,
            y + r * math.cos(i * math.tau / sides),
            z + r * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    back = [(x0, p[1], p[2]) for p in front]
    mesh.face(back[::-1], key)
    mesh.face(front, key)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([back[i], back[j], front[j], front[i]], key)


def project_front(mesh, keys, skip):
    out = Mesh()
    for points, mat, uv in mesh.faces:
        a = np.asarray(points[1]) - points[0]
        b = np.asarray(points[2]) - points[0]
        n = np.cross(a, b)
        length = float(np.linalg.norm(n))
        if length < 1e-10:
            raise ValueError("degenerate cabinet surface")
        n /= length
        if mat not in skip and float(n @ CAMERA) > 0.04:
            axis = max(((abs(n[0]), "x"), (abs(n[1]), "y"), (abs(n[2]), "z")))[1]
            coords = []
            for x, y, z in points:
                u = 64 + 64 * (x - y)
                v = 224 + 32 * (x + y) - K * z
                coords.append(
                    (max(0, min(127, u - 0.5)) / 127, max(0, min(255, v - 0.5)) / 255)
                )
            out.face(points, keys[axis], coords)
        else:
            out.face(points, mat, uv)
    return out


def fit_source_footprint(mesh, knob, scale=0.955, dx=-0.019, dy=0.034, zscale=1.025):
    out = Mesh()
    centers = [
        (b + t) / 2
        for b, t in ((0.16, 0.385), (0.415, 0.64), (0.67, 0.895), (0.925, 1.205))
    ]
    for points, mat, uv in mesh.faces:
        if mat == knob:
            zc = min(
                centers,
                key=lambda center: abs(
                    center - sum(p[2] for p in points) / len(points)
                ),
            )
            ys = -0.345
            transformed = [
                (scale * x + dx, scale * ys + dy + (y - ys), zscale * zc + (z - zc))
                for x, y, z in points
            ]
        else:
            transformed = [
                (scale * x + dx, scale * y + dy, zscale * z) for x, y, z in points
            ]
        out.face(transformed, mat, uv)
    return out


def build_e(images, knob):
    wood = material(images, "case_wood", (43, 39, 35))
    dark = material(images, "dark_edges", (28, 27, 26))
    pale = material(images, "drawer_wood", (174, 169, 157))
    base = material(images, "base", (35, 33, 31))
    m = Mesh()
    x0, x1, y0, y1, _, z1 = BOUNDS

    # Base, cabinet shell and top board are separate finite pieces with overlapping seams.
    box(m, (x0, x1, y0, y1, 0, 0.135), base)
    box(m, (x0, x0 + 0.044, y0 - 0.003, y1 + 0.003, 0.12, z1 - 0.085), wood)
    box(m, (x0 - 0.003, x1, y0, y0 + 0.047, 0.12, z1 - 0.085), wood)
    box(m, (x0 - 0.003, x1, y1 - 0.047, y1, 0.12, z1 - 0.085), wood)
    box(m, (x0 + 0.025, x1 - 0.025, y0 + 0.04, y1 - 0.04, z1 - 0.105, z1), pale)

    # Cabinet divider shelves support four actual closed drawer boxes.
    ylo, yhi = y0 + 0.065, y1 - 0.065
    rows = ((0.16, 0.385), (0.415, 0.64), (0.67, 0.895), (0.925, 1.205))
    for bottom, top in rows:
        # Inner drawer shell stays behind its separately modeled face.
        box(m, (x0 + 0.075, x1 - 0.008, ylo, yhi, bottom + 0.008, top - 0.008), wood)
        # A full-width divider board sits directly under each drawer shell.
        box(
            m,
            (
                x0 + 0.045,
                x1 - 0.035,
                ylo - 0.012,
                yhi + 0.012,
                bottom - 0.025,
                bottom + 0.008,
            ),
            dark,
        )
    # Recessed vertical rails frame drawer openings while the shelves remain visible at each gap.
    box(m, (x1 - 0.026, x1 + 0.012, y0 + 0.035, y0 + 0.064, 0.13, 1.27), dark)
    box(m, (x1 - 0.026, x1 + 0.012, y1 - 0.064, y1 - 0.035, 0.13, 1.27), dark)

    # Four pale fronts with dark shadow gaps; the close-fit knobs physically overlap each face.
    for bottom, top in rows:
        face_bottom = bottom + 0.004
        face_top = top - 0.008
        box(
            m,
            (x1 - 0.008, x1 + 0.024, ylo - 0.005, yhi + 0.005, face_bottom, face_top),
            pale,
        )
        cylinder_x(
            m,
            x1 + 0.020,
            x1 + 0.054,
            -0.345,
            (face_bottom + face_top) / 2,
            0.018,
            knob,
            12,
        )

    # Top fascia and a small lower toe-kick are visible around the drawer stack.
    box(m, (x1 - 0.027, x1 + 0.012, y0 + 0.03, y1 - 0.03, 1.205, 1.278), dark)
    box(m, (x0 + 0.035, x1 - 0.025, y0 + 0.05, y1 - 0.05, 0.125, 0.16), wood)

    if m.triangles() > 5000:
        raise ValueError("cabinet triangle budget exceeded")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both exact cabinet facings are required")
    if props != EXPECTED_PROPERTIES[name]:
        raise ValueError("Source properties changed: " + name)
    digest, expected_values = EXPECTED[name]
    if tuple(values) != expected_values or art_hash(values, image) != digest:
        raise ValueError("Approved cabinet source changed: " + name)
    keys = {
        axis: source_texture(name, values, image, images, axis)
        for axis in ("x", "y", "z")
    }
    knob = material(images, "pull", (23, 22, 21))
    mesh = build_e(images, knob)
    mesh = fit_source_footprint(mesh, knob)
    if props["Facing"] == "S":
        mesh = mesh.transformed(90)
    mesh = project_front(mesh, keys, {knob})
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded: " + name)
    return (
        mesh,
        "Ro-Miku MF-WE dark wood cabinet with four separate pale drawer fronts, source-visible label/pull details, internal supported drawers and a pale wood cap.",
    )
