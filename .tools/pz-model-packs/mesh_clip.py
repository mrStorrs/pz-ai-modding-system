"""Partition whole-object meshes between their source grid cells."""

import math
from model_geometry import Mesh


def world_geometry_key(data, position):
    gx, gy = position
    triangles = set()
    for start in range(0, len(data), 24):
        points = [
            (round(data[i] + gx, 3), round(data[i + 2] + gy, 3), round(data[i + 1], 3))
            for i in (start, start + 8, start + 16)
        ]
        if len(set(points)) == 3:
            triangles.add(tuple(sorted(points)))
    return tuple(sorted(triangles))


def clip_polygon(vertices, nx, ny, limit, nz=0):
    if not vertices:
        return []
    result = []
    previous = vertices[-1]
    before = nx * previous[0][0] + ny * previous[0][1] + nz * previous[0][2] - limit
    for vertex in vertices:
        current = nx * vertex[0][0] + ny * vertex[0][1] + nz * vertex[0][2] - limit
        if (before <= 0) != (current <= 0):
            t = before / (before - current)
            result.append(
                (
                    tuple(
                        previous[0][i] + t * (vertex[0][i] - previous[0][i])
                        for i in range(3)
                    ),
                    tuple(
                        previous[1][i] + t * (vertex[1][i] - previous[1][i])
                        for i in range(2)
                    ),
                )
            )
        if current <= 0:
            result.append(vertex)
        previous, before = vertex, current
    return result


def clean_polygon(vertices):
    result = []
    for point, uv in vertices:
        point = tuple(round(x, 7) for x in point)
        if not result or math.dist(point, result[-1][0]) > 1e-7:
            result.append((point, uv))
    if len(result) > 1 and math.dist(result[0][0], result[-1][0]) <= 1e-7:
        result.pop()
    while len(result) >= 3:
        remove = None
        for i, (point, uv) in enumerate(result):
            before = result[i - 1][0]
            after = result[(i + 1) % len(result)][0]
            a = [point[j] - before[j] for j in range(3)]
            b = [after[j] - point[j] for j in range(3)]
            cross = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            if sum(x * x for x in cross) <= 1e-18:
                remove = i
                break
        if remove is None:
            break
        result.pop(remove)
    return result


def partition(mesh, props):
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    cells = sorted(set(props.get("_GridCells", ((gx, gy),))))
    result = Mesh()
    for points, material, uv in mesh.faces:
        vertices = list(zip(points, uv))
        for x, y in cells:
            if not vertices:
                break
            dx, dy = x - gx, y - gy
            if dx or dy:
                limit = (dx * dx + dy * dy) / 2
                # A face on the shared plane belongs only to the lower-index cell.
                if (x, y) < (gx, gy) and all(
                    dx * p[0] + dy * p[1] == limit for p, u in vertices
                ):
                    vertices = []
                    break
                # Voronoi boundaries retain overhangs while assigning each surface once.
                vertices = clip_polygon(vertices, dx, dy, limit)
        vertices = clean_polygon(vertices)
        if len(vertices) >= 3:
            result.face([p for p, u in vertices], material, [u for p, u in vertices])
    return result
