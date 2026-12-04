"""Paper Co. equipment with finishes recovered from the four original facings."""

import numpy as np
from PIL import Image

from nearest_pixels import nearest_pixels
from source_fit import project, render, source_canvas
from .geometry import flywheel_machine, generator
from .iron import iron_face, iron_swatches

PREFIX = "location_gas_paperco_01_"
NAMES = tuple(PREFIX + str(n) for n in range(16, 24))
# Source projection offsets (pixels), upper-frame lean, and height/width/depth ratios.
REGISTRATION = (
    (-3.1, -2.85, -2, 1.015, 1.0, 0.895),
    (-4.25, -2.45, 4, 1.02, 0.988, 0.88),
    (-3.1, -2.85, -2, 1.015, 1.0, 0.895),
    (-4.25, -2.45, 4, 1.02, 0.988, 0.88),
    (1.15, 0.65, -1, 1.0, 0.981, 0.955),
    (-0.6, -0.35, -4, 0.98, 0.988, 1.015),
    (0.4, 1.15, 8, 0.90, 0.963, 0.895),
    (-0.35, 0.4, -4, 0.93, 0.975, 0.94),
)


def placed(mesh, angle, portable):
    du, dv, lean, height, width, depth = REGISTRATION[angle + (0 if portable else 4)]
    oriented = mesh.transformed(degrees=90 * angle)
    for index, (points, material, uv) in enumerate(oriented.faces):
        fitted = []
        for x, y, z in points:
            across = (x - y) * width + (du + lean * z) / 64
            away = (x + y) * depth + dv / 32
            fitted.append(((away + across) / 2, (away - across) / 2, z * height))
        oriented.faces[index] = fitted, material, uv
    return oriented


def pigment(material, canvas):
    red, green, blue = canvas[..., 0], canvas[..., 1], canvas[..., 2]
    if material in ("rim", "belting", "vent", "cap"):
        return (np.maximum.reduce((red, green, blue)) - np.minimum.reduce((red, green, blue))) < 25
    if material == "end_enamel":
        return (green > blue + 12) & (green > red - 10)
    if material == "tank":
        return (green > blue + 25) & (red > blue + 20)
    if material == "wheel_face":
        return (red > green + 10) | ((red < 94) & (blue < 64))
    if material.startswith("wheel"):
        return (red > green + 10) & (green > blue + 4)
    if material in ("block", "base", "pipe"):
        return (red - green < 36) & (red < 146)
    return np.ones(red.shape, bool)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "42Grapeseed" or name not in NAMES or props:
        raise ValueError(f"Unexpected Paper Co. machine definition: {name}")
    index = NAMES.index(name)
    portable = index < 4
    if portable:
        meshes = [generator()] * 4
    else:
        high = flywheel_machine(high_outlet=True)
        low = flywheel_machine(high_outlet=False)
        meshes = [high, low, low, high]
    mesh = meshes[index % 4]
    group = NAMES[:4] if portable else NAMES[4:]
    materials = sorted({material for _, material, _ in mesh.faces})
    views = []
    finishes = {}
    for angle, sprite in enumerate(group):
        oriented = placed(meshes[angle], angle, portable)
        views.append(oriented)
        v, art = source_art[sprite]
        canvas = source_canvas(v, art)
        _, owners = render(oriented, v, labels=materials.index)
        for code, material in enumerate(materials):
            if material in ("fin", "head", "bore"):
                continue
            ys, xs = np.where((owners == code) & (canvas[..., 3] >= 175) & pigment(material, canvas))
            if not len(xs):
                continue
            x0, x1 = xs.min(), xs.max()
            y0, y1 = ys.min(), ys.max()
            width, height = int(x1 - x0 + 1), int(y1 - y0 + 1)
            key = f"{sprite}_{material}"
            if key not in images:
                seeds = list(zip((xs - x0).tolist(), (ys - y0).tolist()))
                nearest = np.asarray(nearest_pixels(seeds, width, height))
                rgb = canvas[y0 + nearest[:, 1], x0 + nearest[:, 0], :3]
                pixels = np.clip(rgb * 1.10, 0, 255).astype(np.uint8)
                images[key] = Image.fromarray(pixels.reshape(height, width, 3)).convert("RGBA")
            finishes[angle, material] = (key, x0, y0, width, height)

    if not portable:
        iron_swatches(images, source_art[NAMES[4]])
    current = index % 4
    output = views[current]
    faces = []
    for i, (points, material, original_uv) in enumerate(output.faces):
        if material in ("fin", "head", "bore"):
            key, uv = iron_face(mesh.faces[i][0], material)
            faces.append((points, key, uv))
            continue
        choices = []
        for angle, view in enumerate(views):
            if (angle, material) not in finishes:
                continue
            vertices = view.faces[i][0]
            a, b, c = np.asarray(vertices[:3])
            normal = np.cross(b - a, c - a)
            exposure = normal @ (0.6124, 0.6124, 0.5) / np.linalg.norm(normal)
            choices.append((exposure + (0.04 if angle == current else 0), angle))
        exposure, angle = max(choices)
        key, x0, y0, width, height = finishes[angle, material]
        if exposure > 0.12:
            uv = [
                (min(1, max(0, (u - x0 - 0.5) / max(1, width - 1))),
                 min(1, max(0, (v - y0 - 0.5) / max(1, height - 1))))
                for u, v in map(project, views[angle].faces[i][0])
            ]
        else:
            uv = [(0.41 + 0.18 * u, 0.41 + 0.18 * v) for u, v in original_uv]
        faces.append((points, key, uv))
    output.faces = faces
    return output, ("Caged portable generator with worn olive tank, fuel cap, labels and lower vents"
                    if portable else "Skid-mounted machine with orange cast flywheel cover, finned head and exhaust")
