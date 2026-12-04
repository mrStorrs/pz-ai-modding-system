#!/usr/bin/env python3
"""Render offline front/rear QA sheets without starting Project Zomboid."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def render(mesh, atlas, rear=False, size=220):
    width = height = size
    image = Image.new("RGB", (width, height), (33, 38, 45))
    pixels = image.load()
    depth = [-1e9] * (width * height)
    tex = atlas.image.load()
    u = (-0.8, 0.6, 0) if rear else (0.8, -0.6, 0)
    v = (0.3, 0.4, 0.8660254) if rear else (-0.3, -0.4, 0.8660254)
    camera = (-0.519615, -0.69282, 0.5) if rear else (0.519615, 0.69282, 0.5)
    vertices = [p for ps, _, _ in mesh.faces for p in ps]
    xs, ys = [dot(p, u) for p in vertices], [dot(p, v) for p in vertices]
    scale = min(size * 19 / 22 / max(max(xs) - min(xs), 0.1),
                size * 19 / 22 / max(max(ys) - min(ys), 0.1))
    midx, midy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def project(p):
        return (
            size / 2 + (dot(p, u) - midx) * scale,
            size / 2 - (dot(p, v) - midy) * scale,
            dot(p, camera),
        )

    for face_index, (ps, material, uv) in enumerate(mesh.faces):
        a = tuple(ps[1][j] - ps[0][j] for j in range(3))
        b = tuple(ps[2][j] - ps[0][j] for j in range(3))
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(dot(n, n))
        if length < 1e-10:
            raise ValueError("degenerate preview face")
        n = tuple(x / length for x in n)
        if dot(n, camera) <= 0:
            continue
        shade = 0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254)))
        normals = mesh.face_normals.get(face_index)
        vertex_shades = (
            [
                0.65 + 0.35 * max(0, dot(normal, (0.3, 0.4, 0.8660254)))
                for normal in normals
            ]
            if normals is not None
            else [shade] * len(ps)
        )
        if getattr(atlas, "normalized_uv", False):
            xx, yy, ww, hh = atlas.rects[material]
        else:
            xx, yy, ww, hh = atlas.rects[material]
            xx, yy, ww, hh = xx + 0.5, yy + 0.5, ww - 1, hh - 1
        points = [
            project(p) + (xx + ut * ww, yy + vt * hh, light)
            for p, (ut, vt), light in zip(ps, uv, vertex_shades)
        ]
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            ax, ay, az, au, av, al = a
            bx, by, bz, bu, bv, bl = b
            cx, cy, cz, cu, cv, cl = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-8:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    index = y * width + x
                    if z <= depth[index]:
                        continue
                    color = tex[
                        int(aa * au + bb * bu + cc * cu),
                        int(aa * av + bb * bv + cc * cv),
                    ]
                    if color[3] < 128:
                        continue
                    depth[index] = z
                    light = (
                        aa * al + bb * bl + cc * cl if normals is not None else shade
                    )
                    pixels[x, y] = tuple(int(channel * light) for channel in color[:3])
    return image
