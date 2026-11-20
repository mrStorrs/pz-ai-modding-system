"""Source-fitted padded swivel chair for the Stars office."""

import math
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"
from model_geometry import Mesh

PREFIX = "stars_office_chair1_"
NAME = "shisan_rpd5_76"


def sampled_color(image, crop, key, percentile):
    samples = [
        pixel for pixel in image.crop(crop).convert("RGBA").getdata() if pixel[3] > 0
    ]
    if not samples:
        raise ValueError(f"No visible source pixels for {key} in {crop}")

    def channel_value(channel):
        ordered = sorted((pixel[channel], pixel[3]) for pixel in samples)
        target = sum(weight for _, weight in ordered) * percentile
        accumulated = 0
        for value, alpha in ordered:
            accumulated += alpha
            if accumulated >= target:
                return value
        return ordered[-1][0]

    return tuple(channel_value(channel) for channel in range(3))


def source_materials(image, values, images):
    regions = {
        "back": ((3, 5, 31, 49), 0.62),
        "seat": ((28, 26, 72, 56), 0.70),
        "arm": ((12, 45, 72, 79), 0.70),
        "chrome": ((16, 82, 65, 97), 0.85),
        "rubber": ((17, 96, 24, 104), 0.45),
        "frame": ((28, 76, 55, 84), 0.58),
    }
    result = {}
    for name, (crop, percentile) in regions.items():
        key = PREFIX + name
        if key not in images:
            base = sampled_color(image, crop, name, percentile)
            canvas = Image.new("RGBA", (128, 256), base + (255,))
            canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
            images[key] = canvas
        result[name] = key
    return result


def rounded_ring(cx, cy, z, rx, ry, sides=20, power=0.72):
    points = []
    for i in range(sides):
        angle = math.tau * i / sides
        cosine, sine = math.cos(angle), math.sin(angle)
        x = math.copysign(abs(cosine) ** power, cosine)
        y = math.copysign(abs(sine) ** power, sine)
        points.append((cx + rx * x, cy + ry * y, z))
    return points


def padded_bucket(mesh, material):
    specs = (
        (0.29, -0.045, 0.22, 0.26),
        (0.35, -0.035, 0.275, 0.32),
        (0.60, -0.025, 0.29, 0.33),
        (0.70, -0.025, 0.27, 0.31),
        (0.75, -0.03, 0.235, 0.27),
    )
    rings = [rounded_ring(0, cy, z, rx, ry) for z, cy, rx, ry in specs]
    count = len(rings[0])
    bottom_cap = len(mesh.faces)
    mesh.face(rings[0][::-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(rings[-1], material)
    return bottom_cap


def padded_back(mesh, material):
    specs = (
        (0.63, 0.12, 0.18, 0.105),
        (0.82, 0.18, 0.215, 0.115),
        (1.06, 0.25, 0.205, 0.105),
        (1.235, 0.31, 0.145, 0.085),
        (1.315, 0.325, 0.065, 0.05),
    )
    rings = [rounded_ring(0, y, z, rx, ry) for z, y, rx, ry in specs]
    count = len(rings[0])
    lower_cap = len(mesh.faces)
    mesh.face(rings[0][::-1], material)
    upper_cap = len(mesh.faces)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    return lower_cap, upper_cap


def apply_source_projection(mesh):
    projected = []
    for face, material, _ in mesh.faces:
        first, second, third = face[:3]
        u = tuple(second[i] - first[i] for i in range(3))
        v = tuple(third[i] - first[i] for i in range(3))
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        normal_length = math.sqrt(sum(component * component for component in normal))
        source_visible = normal_length > 1e-10 and sum(normal) / normal_length > 0.25
        uvs = []
        for x, y, z in face:
            if source_visible:
                screen_x = 64 + 64 * (x - y)
                screen_y = 224 + 32 * (x + y) - 78.383666 * z
                uvs.append(
                    (max(0, min(1, screen_x / 128)), max(0, min(1, screen_y / 256)))
                )
            else:
                uvs.append((0.01, 0.01))
        projected.append((face, material, uvs))
    mesh.faces = projected


def swivel_chair(image, values, images):
    material = source_materials(image, values, images)
    mesh = Mesh()

    # The padded lower chair shell forms both broad side wings around a distinct cushion.
    bucket_caps = padded_bucket(mesh, material["arm"])
    mesh.ellipsoid(0, -0.075, 0.755, 0.27, 0.30, 0.105, material["seat"], 20, 6)
    mesh.ellipsoid(-0.225, -0.015, 0.725, 0.065, 0.265, 0.065, material["arm"], 16, 5)
    mesh.ellipsoid(0.225, -0.015, 0.725, 0.065, 0.265, 0.065, material["arm"], 16, 5)
    back_caps = padded_back(mesh, material["back"])
    # Two hidden stays join the reclined shell to the seat frame.
    for x in (-0.145, 0.145):
        mesh.segment((x, 0.04, 0.43), (x, 0.20, 0.77), 0.027, material["frame"], 10)

    # Two opposing curved runners are the only supports visible in the source.
    mesh.segment((0, 0, 0.11), (0, 0, 0.43), 0.038, material["frame"], 12)
    mesh.ellipsoid(0, 0, 0.105, 0.095, 0.095, 0.045, material["chrome"], 16, 4)
    for i in range(2):
        angle = -math.pi / 4 + i * math.pi
        ux, uy = math.cos(angle), math.sin(angle)
        middle = (ux * 0.13, uy * 0.13, 0.055)
        end = (ux * 0.245, uy * 0.245, 0.075)
        mesh.segment(
            (ux * 0.045, uy * 0.045, 0.105), middle, 0.027, material["chrome"], 10
        )
        mesh.segment(middle, end, 0.027, material["chrome"], 10)
        wx, wy = ux * 0.245, uy * 0.245
        mesh.segment((wx, wy, 0.045), (wx, wy, 0.075), 0.015, material["frame"], 8)
        mesh.box(
            wx - 0.018, wx + 0.018, wy - 0.015, wy + 0.015, 0, 0.020, material["rubber"]
        )
        mesh.ellipsoid(wx, wy, 0.04, 0.035, 0.03, 0.04, material["rubber"], 12, 4)

    mesh.smooth({material["back"], material["seat"], material["arm"]})
    mesh.face_normals[bucket_caps] = [(0, 0, -1)] * len(mesh.faces[bucket_caps][0])
    mesh.face_normals[back_caps[0]] = [(0, 0, -1)] * len(mesh.faces[back_caps[0]][0])
    mesh.face_normals[back_caps[1]] = [(0, 0, 1)] * len(mesh.faces[back_caps[1]][0])

    # Centering the chair preserves the source canvas's tile anchor and floor row.
    mesh = mesh.transformed(dx=0.205, dy=0.205)
    apply_source_projection(mesh)
    return (
        mesh,
        "Padded black lounge swivel chair with rounded seat/back, upholstered side arms, twin chrome pedestal runners and black casters",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    return swivel_chair(image, values, images)
