"""Source-shaped, closed body-bag assemblies for Cathaya furniture 03."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh
from mesh_clip import clean_polygon, clip_polygon


OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(f"cathaya_furniture_03_{i}" for i in range(32, 36))
CELLS = {
    "E": ((0, 0), (1, 0)),
    "S": ((0, 0), (0, 1)),
}
K = 78.383666


def _source_assembly(facing, source_art):
    placed = []
    for name in NAMES:
        values, image = source_art[name]
        props = None
        if name.endswith(("32", "33")):
            props = ("E", (0, 0) if name.endswith("32") else (1, 0))
        else:
            props = ("S", (0, 1) if name.endswith("34") else (0, 0))
        if props[0] != facing:
            continue
        gx, gy = props[1]
        placed.append(
            (name, values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy), image)
        )
    x0 = min(x for _, x, _, _ in placed)
    y0 = min(y for _, _, y, _ in placed)
    x1 = max(x + image.width for _, x, _, image in placed)
    y1 = max(y + image.height for _, _, y, image in placed)
    result = Image.new("RGBA", (x1 - x0, y1 - y0))
    for _, x, y, image in sorted(placed, key=lambda item: (item[2], item[1], item[0])):
        result.alpha_composite(image.convert("RGBA"), (x - x0, y - y0))
    return result, x0, y0


def _assembly_mesh(facing, art, x0, y0, texture_key, underside_key):
    width, height = art.size
    alpha = art.getchannel("A")
    step = 3
    cells = set()
    for y in range(0, height, step):
        for x in range(0, width, step):
            if (
                max(
                    alpha.getpixel((px, py))
                    for py in range(y, min(y + step, height))
                    for px in range(x, min(x + step, width))
                )
                >= 16
            ):
                cells.add((x, y))
    if not cells:
        raise ValueError("empty source alpha silhouette")

    neighbours = ((-step, 0), (step, 0), (0, -step), (0, step))
    boundary_cells = {
        cell
        for cell in cells
        if any((cell[0] + dx, cell[1] + dy) not in cells for dx, dy in neighbours)
    }
    distance = {cell: 0 for cell in boundary_cells}
    queue = deque(boundary_cells)
    while queue:
        x, y = queue.popleft()
        for dx, dy in neighbours:
            nxt = (x + dx, y + dy)
            if nxt in cells and nxt not in distance:
                distance[nxt] = distance[(x, y)] + 1
                queue.append(nxt)

    vertex_cells = {}
    for x, y in cells:
        for point in ((x, y), (x + step, y), (x + step, y + step), (x, y + step)):
            vertex_cells.setdefault(point, []).append((x, y))

    vertices = {}
    for px, py in vertex_cells:
        incident = vertex_cells[(px, py)]
        is_boundary = len(incident) < 4
        depth = min(distance[cell] for cell in incident) + 1
        # The rim rests on the floor; the source-supported center rises as a soft body.
        rise = 0.005 if is_boundary else min(0.18, depth * 0.018)
        if rise:
            along = (px + (py if facing == "E" else -py)) / max(width + height, 1)
            cross = py / max(height, 1)
            fold = 0.006 * (1.0 - abs(cross * 2 - 1)) * math.sin(along * 26.0 * math.pi)
            rise = max(0.0, rise + fold)
        screen_u = x0 + px
        screen_v = y0 + py
        difference = (screen_u - 64) / 64
        total = (screen_v - 224 + K * rise) / 32
        wx, wy = (total + difference) / 2, (total - difference) / 2
        vertices[(px, py)] = (wx, wy, rise)

    mesh = Mesh()
    for x, y in sorted(cells, key=lambda item: (item[1], item[0])):
        points = [(x, y), (x + step, y), (x + step, y + step), (x, y + step)]
        top = [vertices[p] for p in points]
        uvs = [
            (
                min(px, width - 1) / max(width - 1, 1),
                min(py, height - 1) / max(height - 1, 1),
            )
            for px, py in points
        ]
        mesh.face(top, texture_key, uvs)
        bottom = [(vx, vy, 0.0) for vx, vy, _ in top]
        mesh.face(bottom[::-1], underside_key, uvs[::-1])

        # Exposed vertical edges close the body and give the cloth real thickness.
        for index, (dx, dy) in enumerate(
            ((0, -step), (step, 0), (0, step), (-step, 0))
        ):
            if (x + dx, y + dy) in cells:
                continue
            a = points[index]
            b = points[(index + 1) % 4]
            pa, pb = vertices[a], vertices[b]
            if pa[2] <= 1e-8 and pb[2] <= 1e-8:
                continue
            mesh.face(
                [pb, pa, (pa[0], pa[1], 0.0), (pb[0], pb[1], 0.0)],
                underside_key,
            )
    return mesh


def _section(mesh, cell, facing):
    gx, gy = cell
    if facing == "E":
        plane = (1, 0, 0.5) if gx == 0 else (-1, 0, -0.5)
    else:
        plane = (0, 1, 0.5) if gy == 0 else (0, -1, -0.5)
    nx, ny, limit = plane
    result = Mesh()
    for points, material, uv in mesh.faces:
        vertices = list(zip(points, uv))
        # The shared cut surface has one owner, so the higher-index cell drops it.
        if cell != min(CELLS[facing]) and all(
            abs(nx * p[0] + ny * p[1] - limit) < 1e-8 for p, _ in vertices
        ):
            continue
        clipped = clean_polygon(clip_polygon(vertices, nx, ny, limit))
        if len(clipped) >= 3:
            result.face(
                [point for point, _ in clipped],
                material,
                [coord for _, coord in clipped],
            )
    return result.transformed(dx=-gx, dy=-gy).smooth(
        {"body_bag_E_sourcecloth", "body_bag_S_sourcecloth"}
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("all four approved source arts are required")
    facing = props.get("Facing")
    if facing not in CELLS:
        raise ValueError(f"unsupported source facing: {facing}")
    artwork, x0, y0 = _source_assembly(facing, source_art)
    texture_key = f"body_bag_{facing}_sourcecloth"
    underside_key = "body_bag_closed_undercloth"
    images.setdefault(texture_key, artwork)
    images.setdefault(
        underside_key,
        Image.new("RGBA", (8, 8), (76, 57, 52, 255)),
    )
    whole = _assembly_mesh(facing, artwork, x0, y0, texture_key, underside_key)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    section = _section(whole, (gx, gy), facing)
    return (
        section,
        "closed, source-textured two-cell body bag with a raised draped center and grounded perimeter",
    )
