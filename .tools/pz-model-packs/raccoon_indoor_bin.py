"""Source-shaped Raccoon City round indoor pedal bins, offline assets only."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_78", "shisan_furniture_2_79"}
PREFIX = "raccoon_indoor_bin_"


def color(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def cylinder(mesh, radius0, radius1, z0, z1, key, sides=32, caps=True):
    bottom = [
        (
            radius0 * math.cos(i * math.tau / sides),
            radius0 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    top = [
        (
            radius1 * math.cos(i * math.tau / sides),
            radius1 * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [bottom[i], bottom[j], top[j], top[i]],
            key,
            [
                (i / sides, 1),
                ((i + 1) / sides, 1),
                ((i + 1) / sides, 0),
                (i / sides, 0),
            ],
        )
    if caps:
        mesh.face(bottom[::-1], key)
        mesh.face(top, key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Indoor bin requires original source art")
    body = PREFIX + "metal"
    if body not in images:
        # The uninterrupted body patch excludes the pedal, neck seam and hinge.
        patch = (
            source_art["shisan_furniture_2_78"][1]
            .crop((12, 24, 28, 48))
            .resize((64, 128), Image.Resampling.BILINEAR)
            .convert("RGBA")
        )
        patch.putalpha(255)
        images[body] = patch
    lid = color(images, "lid", (128, 117, 94))
    edge = color(images, "edge", (120, 125, 132))
    dark = color(images, "seam", (39, 43, 48))
    foot = color(images, "pedal", (135, 124, 97))
    hinge = color(images, "hinge", (158, 148, 117))
    mesh = Mesh()
    cylinder(mesh, 0.207, 0.222, 0, 0.018, edge)
    cylinder(mesh, 0.222, 0.225, 0.018, 0.555, body)
    cylinder(mesh, 0.225, 0.226, 0.555, 0.568, dark)
    cylinder(mesh, 0.226, 0.231, 0.568, 0.595, edge)
    cylinder(mesh, 0.231, 0.223, 0.595, 0.613, lid)
    # Hinge and pedal are closed solids rather than baked into the curved skin.
    mesh.box(-0.05, 0.05, -0.255, -0.183, 0.589, 0.628, hinge)
    mesh.box(-0.039, 0.039, -0.260, -0.247, 0.599, 0.619, edge)
    mesh.box(-0.043, 0.043, 0.191, 0.265, 0.015, 0.047, dark)
    mesh.box(-0.077, 0.077, 0.239, 0.321, 0.026, 0.056, foot)
    mesh.box(-0.060, 0.060, 0.260, 0.313, 0.056, 0.062, hinge)
    scaled = Mesh()
    lid_key = PREFIX + "source_lid"
    if lid_key not in images:
        v, pixels = source_art["shisan_furniture_2_78"]
        opaque = Image.new("RGBA", pixels.size, (128, 117, 94, 255))
        opaque.alpha_composite(pixels)
        ImageDraw.Draw(opaque).polygon(
            ((29, 0), (40, 0), (40, 8), (32, 8)), fill=(128, 117, 94, 255)
        )
        images[lid_key] = opaque
    v, pixels = source_art["shisan_furniture_2_78"]
    for points, key, uv in mesh.faces:
        ps = [(x * 0.86 - 0.025, y * 0.86 - 0.025, z * 0.90) for x, y, z in points]
        if key == lid and all(abs(p[2] - 0.613) < 1e-8 for p in points):
            key = lid_key
            uv = [
                (
                    max(0, min(1, (64 * (x - y) + 64 - v[4]) / v[2])),
                    max(0, min(1, (224 + 32 * (x + y) - 78.383666 * z - v[5]) / v[3])),
                )
                for x, y, z in ps
            ]
        scaled.face(ps, key, uv)
    center = scaled.transformed(dx=0.025, dy=0.025)
    return (
        center.transformed({"S": 0, "E": 270}[props["Facing"]], dx=-0.025, dy=-0.025),
        "Closed round stainless pedal bin with source-sampled metal barrel, warm-grey lid, rear hinge and front pedal",
    )
