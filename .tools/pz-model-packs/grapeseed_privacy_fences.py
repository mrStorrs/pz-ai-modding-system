"""Tall boarded privacy panels with source-colored rails, plank grooves and terminal posts."""

import numpy as np
from PIL import Image

from grapeseed_picket_fences import finish
from model_geometry import Mesh
from source_fit import K, source_canvas, source_silhouette

PREFIX = "grapeseed_fences_01_"
NAMES = tuple(PREFIX + str(i) for i in range(8, 16))
# Measured face position, origin along the fence, plank depth, height and top offset.
PANEL_FIT = (
    (-0.480, -0.024, 0.020, 2.069, -0.008),
    (-0.459, -0.030, 0.026, 2.087, 0.008),
    (-0.468, -0.012, 0.026, 2.057, -0.008),
    (-0.453, -0.024, 0.0305, 2.069, 0.016),
)


def oriented(fixed, along, z, west):
    return (fixed, along, z) if west else (along, fixed, z)


def board(mesh, start, end, west, texture, surface, fit, along_lean):
    front, _, thickness, height, lean = fit
    back = front - thickness
    bevel = 0.005
    path = [(back + bevel, start), (front - bevel, start), (front, start + bevel),
            (front, end - bevel), (front - bevel, end), (back + bevel, end),
            (back, end - bevel), (back, start + bevel)]
    if not west:
        path.reverse()
    bottom = [oriented(fixed, along, 0, west) for fixed, along in path]
    top = [oriented(fixed + lean, along + along_lean, height, west) for fixed, along in path]

    def painted(points):
        uv = [surface(point) for point in points]
        mesh.face(points, texture, uv)

    painted(bottom[::-1])
    painted(top)
    for i in range(len(path)):
        j = (i + 1) % len(path)
        painted((bottom[i], bottom[j], top[j], top[i]))


def panel(mesh, images, sprite, name, west, corner, brown):
    values, image = sprite
    fit = PANEL_FIT[2*brown + int(not west)]
    front, offset, thickness, height, lean = fit
    canvas = source_canvas(values, image)
    # Read the broad side in plank coordinates, keeping runs of dirt continuous down each plank.
    us = np.arange(64) + (1 if west else 61)
    levels = np.arange(164)
    intercept = (224.8 if west else 161.6) + brown
    ground = intercept + (-0.5 if west else 0.5) * us
    ys = np.rint(ground[None, :] - (163-levels[:, None])).astype(int)
    sampled = canvas[ys, us[None, :]].copy()
    for x in range(len(us)):
        opaque = np.flatnonzero(sampled[:, x, 3] >= 160)
        sampled[:, x] = sampled[levels.clip(opaque.min(), opaque.max()), x]
    # Both rails hide the planks in the reference. Continue the grain from above and below.
    for low, high in ((32,55), (114,137)):
        for y in range(low, high+1):
            fraction = (y - low + 1) / (high - low + 2)
            a, b = sampled[2*low-2-y, :, :3], sampled[2*high+2-y, :, :3]
            sampled[y, :, :3] = np.rint((1-fraction)*a + fraction*b)
    key = name + ("-west" if west else "-north")
    paint = np.clip(sampled[:, :, :3] * 1.08, 0, 255).astype(np.uint8)
    images[key] = Image.fromarray(paint).convert("RGBA")

    crossing_front, _, crossing_depth, crossing_height, crossing_lean = PANEL_FIT[2*brown + int(west)]
    # Tile ends follow the adjoining perpendicular panel at every height.
    seam = crossing_front - crossing_depth/2
    along_lean = crossing_lean * height / crossing_height
    measured_edges = np.array([-0.5, -0.405, -0.155, 0.095, 0.345, 0.5]) + offset
    edges = measured_edges.copy()
    edges[0], edges[-1] = seam, seam + 1

    def surface(point):
        along = np.interp(point[1 if west else 0] - along_lean*point[2]/height, edges, measured_edges)
        return (np.clip((0.5-along+offset if west else along+0.5-offset), 0, 1),
                np.clip(1-point[2]/height, 0, 1))

    minimum = -0.39 if corner else edges[0]
    for a, b in zip(edges, edges[1:]):
        if b > minimum:
            board(mesh, max(a, minimum), b, west, key, surface, fit, along_lean)
    rails = Mesh()
    for low, high, depth in ((0.435, 0.573, 0.042), (1.495, 1.625, 0.032)):
        rail_face = front + lean * (low+high) / (2*height)
        # Across a tile seam the rail ends land inside the next terminal or corner post.
        bounds = (rail_face-0.003, rail_face+depth, -0.465, 0.535)
        if not west:
            bounds = (*bounds[2:], *bounds[:2])
        rails.box(*bounds, low, high, "rail")
    finish(rails, key+"-rails", values, image, images)
    mesh.add(rails)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "42Grapeseed" or name not in NAMES:
        raise ValueError(f"Unexpected tall fence: {name}")
    index = NAMES.index(name)
    kind = index % 4
    brown = int(index >= 4)
    mesh = Mesh()
    if kind in (2, 3):
        post_name = NAMES[2+4*brown]
        post_values, post_image = source_art[post_name]
        mask = source_silhouette(post_values, post_image)
        ys, xs = np.where(mask)
        width = (xs.max()-xs.min()+1)/128
        u = (xs.min()+xs.max()+1)/2
        v = ys.max()+0.75-32*width
        x, y = (u-64)/128+(v-224)/64, (v-224)/64-(u-64)/128
        mesh.box(x-width/2, x+width/2, y-width/2, y+width/2, 0,
                 (ys.max()-ys.min()+0.65-64*width)/K, "post")
        finish(mesh, post_name, post_values, post_image, images)
    for west, facing in ((True, 0), (False, 1)):
        if kind in (facing, 3):
            source_name = NAMES[4*brown+facing]
            panel(mesh, images, source_art[source_name], source_name, west, kind==3, brown)
    finish_name = "Dark stained" if brown else "Weathered white"
    section = ("west panel", "north panel", "terminal post", "corner")[kind]
    return mesh, f"{finish_name} privacy fence {section} with vertical grain and grime at ground level"
