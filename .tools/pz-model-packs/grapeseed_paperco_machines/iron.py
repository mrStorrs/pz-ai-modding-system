"""Directional wear from the visible axial ribs and dark exhaust mouth."""

import numpy as np
from PIL import Image

from source_fit import source_canvas


def iron_swatches(images, art):
    canvas = source_canvas(*art)
    # End grain and raised edges are just one or two pixels wide in the native sprite.
    strips = {
        "iron_lid": ((57, 171), (69, 165), (71, 166), (59, 172)),
        "iron_flank": ((65, 175), (73, 171), (73, 173), (65, 177)),
        "iron_tip": ((79, 173), (80, 173), (80, 177), (79, 177)),
        "iron_mouth": ((38, 193), (41, 193), (41, 195), (38, 195)),
    }
    for key, corners in strips.items():
        if key in images:
            continue
        a, b, c, d = map(np.array, corners)
        pixels = []
        for v in np.linspace(0, 1, 6):
            for u in np.linspace(0, 1, 16):
                x, y = np.rint((1 - v) * (a + u * (b - a)) + v * (d + u * (c - d))).astype(int)
                red, green, blue, alpha = canvas[y, x]
                if alpha < 200:
                    raise ValueError(f"Paper Co. iron sample outside sprite: {key}")
                pixels.append((red, green, blue))
        rgb = np.array(pixels)
        if key != "iron_mouth":
            # Remove projected rib shadows from the broad field; the mesh supplies their depth.
            blend = 0.42 if key == "iron_tip" else 0.25
            rgb = rgb * blend + np.median(rgb, axis=0) * (1 - blend)
        images[key] = Image.fromarray(rgb.astype(np.uint8).reshape(6, 16, 3)).convert("RGBA")


def iron_face(points, material):
    points = np.asarray(points)
    a, b, c = points[:3]
    normal = np.cross(b - a, c - a)
    axis = np.argmax(np.abs(normal))
    if material == "bore":
        key = "iron_mouth"
    elif material == "fin":
        key = "iron_flank" if axis == 0 else "iron_tip"
    else:
        key = "iron_lid" if axis == 2 else "iron_flank"
    remaining = [j for j in range(3) if j != axis]
    coords = points[:, remaining]
    minimum, span = coords.min(axis=0), np.ptp(coords, axis=0)
    return key, [tuple(uv) for uv in (coords - minimum) / np.maximum(span, 1e-9)]
