"""Original KFC cutout wall lettering with finite, opaque, contacting relief."""

from PIL import Image
import heapq
from model_geometry import Mesh

NAMES = {"shisan_kfc_6", "shisan_kfc_7"}
PREFIX = "kfc_logo_"
THRESHOLD = 128
DEPTH = 0.004


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props["Facing"]
    width, height = image.size
    mask = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if image.getpixel((x, y))[3] >= THRESHOLD
    }
    # Opaque seed cores identify the original three letters without merging their antialias fringes.
    remaining = {p for p in mask if image.getpixel(p)[3] >= 250}
    cores = []
    while remaining:
        component = []
        queue = [remaining.pop()]
        while queue:
            p = queue.pop()
            component.append(p)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = p[0] + dx, p[1] + dy
                if q in remaining:
                    remaining.remove(q)
                    queue.append(q)
        cores.append(component)
    cores = sorted(
        sorted(cores, key=len, reverse=True)[:3],
        key=lambda c: sum(x for x, y in c) / len(c),
    )
    labels = {}
    heap = []
    for i, core in enumerate(cores):
        for x, y in core:
            heapq.heappush(heap, (0, i, x, y))
    while heap:
        distance, i, x, y = heapq.heappop(heap)
        if (x, y) in labels:
            continue
        labels[x, y] = i
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + dx, y + dy
            if q in mask and q not in labels:
                heapq.heappush(heap, (distance + 1, i, *q))
    assert set(labels) == mask
    centers = []
    for i in range(3):
        cells = [p for p in mask if labels[p] == i]
        centers.append(
            (
                sum(x + 0.5 for x, y in cells) / len(cells),
                sum(y + 0.5 for x, y in cells) / len(cells),
            )
        )
    key = PREFIX + name
    if key not in images:
        # Opaque paint prevents source-edge alpha from punching holes in solid caps.
        colors = [image.getpixel(p)[:3] for p in mask if image.getpixel(p)[3] >= 250]
        mean = tuple(round(sum(c[j] for c in colors) / len(colors)) for j in range(3))
        paint = Image.new("RGBA", image.size, (*mean, 255))
        opaque = [
            p
            for p in mask
            if image.getpixel(p)[3] >= 250
            and all(
                (p[0] + dx, p[1] + dy) in mask
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
        ]
        opaque_set = set(opaque)
        for p in mask:
            q = (
                p
                if p in opaque_set
                else min(opaque, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
            )
            paint.putpixel(p, (*image.getpixel(q)[:3], 255))
        images[key] = paint
    edge = PREFIX + name + "_edge"
    if edge not in images:
        colors = [image.getpixel(p)[:3] for p in mask if image.getpixel(p)[3] >= 250]
        mean = tuple(
            round(sum(c[j] for c in colors) / len(colors) * 0.98) for j in range(3)
        )
        images[edge] = Image.new("RGBA", (2, 2), (*mean, 255))
    mesh = Mesh()
    letter = 0

    def point(x, y, front):
        cx, cy = centers[letter]
        x, y = cx + (x - cx) * 0.99, cy + (y - cy) * 0.99
        px, py = x + values[4], y + values[5]
        normal = -0.5 + (DEPTH if front else 0)
        # Hold the source graphic on the actual front plane, with rear contact independent.
        if facing == "S":
            wx, wy = px / 64 - 1.5 + DEPTH, normal
        else:
            wx, wy = normal, 0.5 - px / 64 + DEPTH
        plane_sum = (wx + (-0.5 + DEPTH)) if facing == "S" else (wy + (-0.5 + DEPTH))
        return wx, wy, (224 + 32 * plane_sum - py) / 78.383666

    def face(coords, front, material):
        mesh.face(
            [point(x, y, front) for x, y in coords],
            material,
            [(x / width, y / height) for x, y in coords],
        )

    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        letter = labels[x, y]
        corners = [(x, y + 1), (x, y), (x + 1, y), (x + 1, y + 1)]
        coords = []

        def occupied(a, b):
            return labels.get((a, b)) == letter

        for i, (cx, cy) in enumerate(corners):
            around = [
                occupied(cx - 1, cy - 1),
                occupied(cx, cy - 1),
                occupied(cx, cy),
                occupied(cx - 1, cy),
            ]
            diagonal = (
                sum(around) == 2 and around[0] == around[2] and around[1] == around[3]
            )
            if diagonal:
                # A tiny corner bevel removes raster-only nonmanifold point contacts.
                previous = corners[(i - 1) % 4]
                following = corners[(i + 1) % 4]
                coords.extend(
                    [
                        (
                            cx + (previous[0] - cx) * 0.02,
                            cy + (previous[1] - cy) * 0.02,
                        ),
                        (
                            cx + (following[0] - cx) * 0.02,
                            cy + (following[1] - cy) * 0.02,
                        ),
                    ]
                )
            else:
                coords.append((cx, cy))
        mesh.face(
            [point(a, b, True) for a, b in coords],
            key,
            [((x + 0.5) / width, (y + 0.5) / height)] * len(coords),
        )
        face(coords[::-1], False, edge)
        for p, q in zip(coords, coords[1:] + coords[:1]):
            neighbor = None
            if p[0] == q[0] == x:
                neighbor = (x - 1, y)
            elif p[0] == q[0] == x + 1:
                neighbor = (x + 1, y)
            elif p[1] == q[1] == y:
                neighbor = (x, y - 1)
            elif p[1] == q[1] == y + 1:
                neighbor = (x, y + 1)
            if neighbor is not None and labels.get(neighbor) == letter:
                continue
            mesh.face(
                [point(*q, True), point(*p, True), point(*p, False), point(*q, False)],
                edge,
                [(0.5, 0.5)] * 4,
            )
    return (
        mesh,
        "Original ivory KFC serif cutout letters; finite shallow wall relief with three independent contacting letters",
    )
