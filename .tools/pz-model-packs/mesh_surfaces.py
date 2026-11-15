"""Identify disconnected thin panels without doubling closed source volumes."""

import collections, math


def planar_triangles(data):
    count = len(data) // 24
    parents = list(range(count))
    edges = {}
    triangles = []

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for i in range(count):
        points = [tuple(data[i * 24 + j * 8 + k] for k in range(3)) for j in range(3)]
        triangles.append(points)
        keys = [tuple(round(x, 5) for x in p) for p in points]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if keys[a] == keys[b]:
                continue
            edge = tuple(sorted((keys[a], keys[b])))
            if edge in edges:
                parents[root(i)] = root(edges[edge])
            else:
                edges[edge] = i
    groups = collections.defaultdict(list)
    for i in range(count):
        groups[root(i)].append(i)
    flat = set()
    for indices in groups.values():
        normal = None
        for i in indices:
            p, q, r = triangles[i]
            a = [q[j] - p[j] for j in range(3)]
            b = [r[j] - p[j] for j in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            length = math.sqrt(sum(x * x for x in n))
            if length > 1e-9:
                normal = tuple(x / length for x in n)
                origin = p
                break
        if normal and all(
            abs(sum((p[j] - origin[j]) * normal[j] for j in range(3))) <= 1e-4
            for i in indices
            for p in triangles[i]
        ):
            flat.update(indices)
    return flat
