"""Grapeseed sneakers suspended by tied laces, from the original street prop."""

import math

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces
from source_fit import K

NAMES = ("misc_street_details_01_55",)


def source_point(u, v, z):
    across = (u - 64) / 128
    away = (v - 224 + K * z) / 64
    return away + across, away - across, z


def shoe(mesh, u, v, slant, height, collar_shift, pitch, depth, eyelet):
    hx, hy, hz = source_point(u, v, 0.026 + depth * 64 / K)

    def ring(center, length, width, level, rise=0):
        points = []
        for i in range(16):
            angle = i * math.tau / 16
            cosine = math.cos(angle)
            x = center + length * cosine
            y = width * math.sin(angle) * (0.93 + 0.14 * cosine)
            z = level - rise * cosine
            taper = min(1, max(0, (z - 0.044) / 0.10))
            points.append((hx + x + collar_shift * taper, hy + y + slant * x, hz + height * z + pitch * x))
        return points

    rings = [
        ring(0.066, 0.138, 0.059, 0),
        ring(0.066, 0.148, 0.063, 0.026),
        ring(0.060, 0.147, 0.065, 0.045),
        ring(0.045, 0.144, 0.061, 0.083, 0.031),
        ring(-0.048, 0.064, 0.050, 0.142, 0.018),
        ring(-0.050, 0.043, 0.032, 0.140, 0.016),
        ring(-0.050, 0.034, 0.024, 0.092, 0.007),
    ]
    mesh.face(rings[0][::-1], "sole")
    for lower, higher, material in zip(rings, rings[1:], ("sole", "welt", "upper", "vamp", "collar", "lining")):
        for i in range(16):
            j = (i + 1) % 16
            points = [lower[i], lower[j], higher[j], higher[i]]
            a, b = [(1 + math.cos(k * math.tau / 16)) / 2 for k in (i, j)]
            mesh.face(points, material, [(a, 1), (b, 1), (b, 0), (a, 0)])
    mesh.face(rings[-1], "lining")
    outer, inner = rings[4][eyelet], rings[5][eyelet]
    x, y, z = [(a + b) / 2 for a, b in zip(outer, inner)]
    return x, y, z - 0.009


def swatch(art, corners):
    # Interpolate along the native flank so its faded blue stripe continues onto the far side.
    field = Image.new("RGBA", (12, 4))
    for y in range(4):
        for x in range(12):
            u, v = x / 11, y / 3
            weights = [(1-u)*(1-v), u*(1-v), u*v, (1-u)*v]
            sample = tuple(round(sum(w*p[i] for w,p in zip(weights,corners))) for i in (0,1))
            color = art.getpixel(sample)
            if color[3] < 128:
                raise ValueError(f"Translucent shoe finish sample at {sample}")
            field.putpixel((x, y), color[:3] + (255,))
    return field


def accept_pixel(key, pixel):
    red, green, blue = pixel[:3]
    if key.endswith("sole"):
        return blue > red + 15
    if key.endswith("lining"):
        return red >= blue and red < 164
    if key.endswith("collar"):
        return red >= blue
    if key.endswith("vamp"):
        return red > blue - 10
    return True


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "42Grapeseed" or name not in NAMES or props:
        raise ValueError(f"Unexpected hanging shoe definition: {name}")
    mesh = Mesh()
    left = shoe(mesh, 56.375, 225, 0, 0.925, 0.0375, 0, 0.078, 14)
    right = shoe(mesh, 66.5, 224.25, 0.20, 0.80, 0.0438, 0.075, 0, 2)
    fork = source_point(62.5, 214, 0.225)
    knot = source_point(62.5, 198, 0.386)
    for start, end, radius in (
        (source_point(62.5, 172, 0.72), knot, 0.0078),
        (knot, fork, 0.0078), (fork, left, 0.006), (fork, right, 0.006),
        (knot, source_point(58.7, 199.4, 0.37), 0.009),
        (knot, source_point(66.9, 200.2, 0.36), 0.009),
    ):
        mesh.segment(start, end, radius, "lace", 6)
    strips = {
        "sole": ((6,54),(14,58),(16,58),(7,54)),
        "welt": ((6,53),(15,57),(16,58),(7,54)),
        "upper": ((5,46),(16,54),(16,56),(5,49)),
        "vamp": ((7,44),(15,53),(16,55),(7,48)),
        "collar": ((4,42),(8,42),(8,45),(4,45)),
        "lining": ((6,42),(7,42),(7,44),(6,44)),
        "lace": ((14,5),)*4,
    }
    for material, corners in strips.items():
        images[material] = swatch(image, corners)
    canvas = Image.new("RGBA", tuple(values[6:]))
    canvas.paste(image, tuple(values[4:6]))
    mesh.smooth({"upper", "vamp", "lining"})
    finish_source_surfaces(mesh, canvas, images, "sneaker_", accept_source_pixel=accept_pixel)
    return mesh, "Two suspended worn cream sneakers with recessed collars, faded blue rubber soles and tied laces"
