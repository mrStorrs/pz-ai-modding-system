"""Authored geometry for the Friendship hall's single display table."""

import math
from PIL import Image

from model_geometry import Mesh


PREFIX = "friendship_hall_table1_"


def sampled_patch(images, key, source, box):
    if key in images:
        return key
    patch = source.crop(box).convert("RGBA")
    opaque = Image.new("RGBA", patch.size, (121, 80, 40, 255))
    opaque.alpha_composite(patch)
    images[key] = opaque.resize((32, 32), Image.Resampling.BICUBIC)
    return key


def pedestal(mesh, wood):
    profiles = ((0.10, 0.12), (0.27, 0.09), (0.59, 0.055), (0.645, 0.10))
    rings = [
        [
            (radius * math.cos(i * math.tau / 8),
             radius * math.sin(i * math.tau / 8), z)
            for i in range(8)
        ]
        for z, radius in profiles
    ]
    mesh.face(rings[0][::-1], wood)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lower[i], lower[j], upper[j], upper[i]], wood)
    mesh.face(rings[-1], wood)


def tabletop(mesh, wood, edge):
    def ring(hx, hy, cut, z):
        return [
            (-hx + cut, -hy, z), (hx - cut, -hy, z),
            (hx, -hy + cut, z), (hx, hy - cut, z),
            (hx - cut, hy, z), (-hx + cut, hy, z),
            (-hx, hy - cut, z), (-hx, -hy + cut, z),
        ]

    profiles = (
        ring(0.34, 0.26, 0.045, 0.645),
        ring(0.36, 0.28, 0.055, 0.70),
        ring(0.34, 0.26, 0.055, 0.735),
        ring(0.33, 0.25, 0.055, 0.75),
    )
    mesh.face(profiles[0][::-1], wood)
    for index, (lower, upper) in enumerate(zip(profiles, profiles[1:])):
        material = edge if index == 1 else wood
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(profiles[-1], wood)


def board(mesh, frame, edge, inset, brace):
    # The source shows a narrow framed upright panel with two braces through its lower opening.
    front = (1.0, 0.0, 0.0)
    right = (0.0, -1.0, 0.0)
    center = (0.0275, -0.0275, 1.065)
    half_width, half_height, depth = 0.28, 0.265, 0.025

    def point(u, z, offset):
        lean = 0.06 * (z + half_height) / (2 * half_height)
        return (
            center[0] + right[0] * u + front[0] * offset + lean,
            center[1] + right[1] * u + front[1] * offset - lean,
            center[2] + z,
        )

    start = len(mesh.faces)
    # The pale sign panel is inset within four wooden rails.
    outer = [(-half_width, -half_height), (half_width, -half_height),
             (half_width, half_height), (-half_width, half_height)]
    inner = [(-0.128, -0.225), (0.128, -0.225), (0.128, 0.225), (-0.128, 0.225)]
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([point(*outer[i], depth), point(*outer[j], depth),
                   point(*inner[j], depth), point(*inner[i], depth)], frame)
        mesh.face([point(*outer[j], -depth), point(*outer[i], -depth),
                   point(*inner[i], -depth), point(*inner[j], -depth)], frame)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([point(*outer[i], -depth), point(*outer[j], -depth),
                   point(*outer[j], depth), point(*outer[i], depth)], edge)
        mesh.face([point(*inner[j], -depth), point(*inner[i], -depth),
                   point(*inner[i], depth), point(*inner[j], depth)], frame)
    for i in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (points[::-1], material, uv[::-1])
    inner = [(u * 1.021,z * 1.021) for u,z in inner]
    inset_quad = [point(*p, depth * 0.25) for p in inner]
    back_quad = [point(*p, -depth * 0.25) for p in inner]
    panel_uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    mesh.face(inset_quad[::-1], inset, panel_uv[::-1])
    mesh.face(back_quad, inset, panel_uv)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([back_quad[j], back_quad[i], inset_quad[i], inset_quad[j]], frame)

    # Rear easel braces meet the tabletop and the lower board rail.
    mesh.segment(point(-0.11, -0.20, -0.028), (-0.13, -0.18, 0.74), 0.018, brace, 6)
    mesh.segment(point(0.11, -0.20, -0.028), (0.13, -0.18, 0.74), 0.018, brace, 6)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_rpd5_44":
        return None

    timber = sampled_patch(images, PREFIX + "sampled_wood", image, (12, 55, 34, 72))
    edge = sampled_patch(images, PREFIX + "sampled_edge", image, (31, 95, 49, 110))
    inset = sampled_patch(images, PREFIX + "sampled_panel", image, (58, 18, 72, 31))
    frame = sampled_patch(images, PREFIX + "sampled_frame", image, (53, 3, 70, 18))
    mesh = Mesh()

    # Crossed, tapered floor feet support a single turned pedestal under the tabletop.
    mesh.box(-0.34, 0.34, -0.045, 0.045, 0.035, 0.105, timber)
    mesh.box(-0.045, 0.045, -0.30, 0.30, 0.035, 0.105, timber)
    mesh.box(-0.37, -0.28, -0.055, 0.055, 0.0, 0.08, edge)
    mesh.box(0.28, 0.37, -0.055, 0.055, 0.0, 0.08, edge)
    mesh.box(-0.055, 0.055, -0.33, -0.24, 0.0, 0.08, edge)
    mesh.box(-0.055, 0.055, 0.24, 0.33, 0.0, 0.08, edge)

    pedestal(mesh, timber)
    tabletop(mesh, timber, edge)

    # A compact framed display board rises from the back half of the tabletop.
    board(mesh, frame, edge, inset, timber)
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        fitted.face(
            [(x * 1.02 + 0.28, y * 0.96 + 0.30, z * 1.02) for x, y, z in points],
            material,
            uv,
        )
    return fitted, "small cross-foot pedestal table with an upright framed display panel and joined rear braces"
