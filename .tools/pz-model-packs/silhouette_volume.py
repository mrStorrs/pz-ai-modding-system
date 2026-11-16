"""Extrude thin cutout panels while retaining their source holes and placement."""

import math
from model_geometry import Mesh


def rectangles(image, threshold=180):
    runs = {}
    finished = []
    for y in range(image.height + 1):
        spans = []
        if y < image.height:
            x = 0
            while x < image.width:
                if image.getpixel((x, y))[3] <= threshold:
                    x += 1
                    continue
                start = x
                while x < image.width and image.getpixel((x, y))[3] > threshold:
                    x += 1
                spans.append((start, x))
        current = set(spans)
        for span, (start, last) in list(runs.items()):
            if span not in current:
                finished.append((span[0], start, span[1], last + 1))
                del runs[span]
        for span in spans:
            first, last = runs.get(span, (y, y))
            runs[span] = (first, y)
    return finished


def panel(name, values, image, back, depth=0.035, direction=(1, 0), fixed=0):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    length = math.hypot(*direction)
    dx, dy = (v / length for v in direction)
    nx, ny = -dy, dx
    if nx + ny < 0:
        nx, ny = -nx, -ny

    def point(px, py, offset=0):
        distance = ((ox + px - ow / 2) / (32 * scale) - fixed * (nx - ny)) / (dx - dy)
        x, y = distance * dx + nx * fixed, distance * dy + ny * fixed
        z = (oh - 16 * scale + 16 * scale * (x + y) - oy - py) / (39.191833 * scale)
        return x + nx * offset, y + ny * offset, z

    m = Mesh()
    for x0, y0, x1, y1 in rectangles(image):
        pixels = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        front = [point(x, y, depth / 2) for x, y in pixels]
        uv = [(x / w, y / h) for x, y in pixels]
        a = [front[1][j] - front[0][j] for j in range(3)]
        b = [front[2][j] - front[0][j] for j in range(3)]
        dot = (a[1] * b[2] - a[2] * b[1]) * nx + (a[2] * b[0] - a[0] * b[2]) * ny
        if dot < 0:
            pixels.reverse()
            front.reverse()
            uv.reverse()
        rear = [point(x, y, -depth / 2) for x, y in pixels]
        m.face(front, name, uv)
        m.face(rear[::-1], back)
        for i in range(4):
            j = (i + 1) % 4
            m.face([front[i], rear[i], rear[j], front[j]], back)
    return m, point, (dx, dy), (nx, ny)
