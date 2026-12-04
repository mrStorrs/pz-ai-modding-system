"""Rubber coils swept along the stacked and loose Grapeseed hose paths."""

import math

from PIL import Image

from model_geometry import Mesh


def coiled_hose(name, loose, box, image, images, position):
    u0, _, _, v1 = box
    tube = 0.034
    steps = 48
    sides = 6
    centers = []
    for i in range(steps + 1):
        t = i / steps
        angle = -1.08 - math.tau * 2.65 * t if loose else 0.43 + math.tau * 3.08 * t
        horizontal = math.cos(angle)
        depth = math.sin(angle)
        if loose:
            u_center = 34.4 + 10.1 * t
            height = tube + 0.09 * t
            radial = 0.345 - 0.052 * t + 0.020 * math.sin(angle * 2)
        else:
            u_center = 30.6 + 0.88 * t
            height = tube + 0.188 * t
            radial = 0.315 - 0.03 * t**4
        u = u0 + u_center + radial * 90.51 * horizontal
        v = (v1 - 12.9 + radial * 44.1 * depth - 4 * t - 2.5 * horizontal
             if loose else v1 - 11.4 + radial * 34.8 * depth - 0.95 * horizontal)
        x, y, _ = position(u, v)
        centers.append((x, y, height))
    if loose:
        # The free end emerges from under the last turn on the right.
        centers.insert(0, (*position(u0 + 81, v1 - 14)[:2], tube))
    crop = image.crop(image.getchannel("A").point(lambda a: 255 * (a >= 128)).getbbox())
    key = name + "_rubber"
    strip = Image.new("RGBA", (32, 12))
    samples = []
    for u in range(32):
        x = 15 + u
        y = round(3 + ((x - 31) / 13) ** 2) + (u // 6) % 2
        samples.append(crop.getpixel((x, y))[:3])
    base = [sorted(rgb[j] for rgb in samples)[22] for j in range(3)]
    for u in range(32):
        for v in range(12):
            gain = 0.70 + 0.36 * math.cos(math.tau * (v + 0.5) / 12)
            lane = round(2 * math.sin(math.tau * v / 12))
            sample = samples[(u + lane) % len(samples)]
            rgb = tuple(
                round((0.49 * mean + 0.51 * channel) * gain)
                for mean, channel in zip(base, sample)
            )
            strip.putpixel((u, v), (*rgb, 255))
    images[key] = strip
    mesh = Mesh()
    rows = []
    for i, (x, y, z) in enumerate(centers):
        before = centers[max(0, i - 1)]
        after = centers[min(i + 1, len(centers) - 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dx, dy)
        row = []
        for j in range(sides):
            angle = math.tau * j / sides
            width = tube * math.sin(angle)
            row.append((x - dy / length * width, y + dx / length * width, z + tube * math.cos(angle)))
        rows.append(row)
    mesh.face(rows[0], key)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        u = (i % 6) / 6
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([a[j], b[j], b[k], a[k]], key, [
                (u, j / sides), (u + 1 / 6, j / sides),
                (u + 1 / 6, (j + 1) / sides), (u, (j + 1) / sides),
            ])
    mesh.face(rows[-1][::-1], key)
    return mesh
