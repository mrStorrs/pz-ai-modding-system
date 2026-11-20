"""Two source-fitted skateboard decks with real curved sections and wall contact."""

import math
from collections import defaultdict

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


OWNER = "Constown42"
NAME = "pineville_tiles_02_2"
PREFIX = "constown_two_skateboards_02_"
K = 78.383666
WALL_X = -0.5
THICKNESS = 0.010
CONCAVITY = 0.006
KICKTAIL = 0.003
SPECS = {
    NAME: {
        "facing": "E",
        "values": (875, 830, 40, 85, 9, 57, 128, 256),
        "props": {
            "CustomName": "skateboards 02",
            "Facing": "E",
            "GroupName": "Two",
            "IsHigh": "",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "20",
            "WallOverlay": "",
            "attachedW": "",
        },
    }
}
CONTACTS = {}


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def alpha_components(image, threshold=16):
    alpha = image.getchannel("A")
    pending = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= threshold
    }
    groups = []
    while pending:
        start = pending.pop()
        group, stack = {start}, [start]
        while stack:
            x, y = stack.pop()
            for yy in range(max(0, y - 1), min(image.height, y + 2)):
                for xx in range(max(0, x - 1), min(image.width, x + 2)):
                    p = (xx, yy)
                    if p in pending:
                        pending.remove(p)
                        group.add(p)
                        stack.append(p)
        groups.append(group)
    return sorted(groups, key=lambda g: min(x for x, _ in g))


def uv(point, image):
    return (
        max(0.0, min(1.0, (point[0] - 0.5) / max(image.width - 1, 1))),
        max(0.0, min(1.0, (point[1] - 0.5) / max(image.height - 1, 1))),
    )


def map_screen(u, v, depth):
    x = depth
    y = depth - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return x, y, z


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normalize(v):
    length = math.sqrt(dot(v, v))
    if length <= 1e-10:
        return (1.0, 0.0, 0.0)
    return tuple(x / length for x in v)


def oriented(mesh, points, material, texcoords, desired, normals=None):
    if (
        dot(
            cross(
                tuple(points[1][i] - points[0][i] for i in range(3)),
                tuple(points[2][i] - points[0][i] for i in range(3)),
            ),
            desired,
        )
        < 0
    ):
        points, texcoords = list(reversed(points)), list(reversed(texcoords))
        if normals is not None:
            normals = list(reversed(normals))
    mesh.face(points, material, texcoords, normals)


def row_extents(component):
    by_y = defaultdict(list)
    for x, y in component:
        by_y[y].append(x)
    ymin, ymax = min(by_y), max(by_y)
    rows = []
    for y in range(ymin, ymax + 2):
        source_y = min(max(y, ymin), ymax)
        xs = by_y[source_y]
        rows.append((float(min(xs)), float(y), float(max(xs) + 1)))
    return rows


def cross_section_depth(t, s):
    edge_curve = CONCAVITY * (2 * s - 1) ** 2
    end_distance = min(t, 1 - t)
    kick = KICKTAIL * max(0.0, 1.0 - end_distance / 0.12) ** 2
    return WALL_X + THICKNESS + edge_curve + kick


def deck_surface(
    component,
    values,
    image,
    mesh,
    material,
    back_material,
    edge_material,
    images,
    deck_index,
):
    detailed_rows = row_extents(component)
    rows = detailed_rows[::3]
    if rows[-1] != detailed_rows[-1]:
        rows.append(detailed_rows[-1])
    ymin, ymax = rows[0][1], rows[-1][1]
    length = max(1.0, ymax - ymin)
    columns = 4
    coords = []
    for left, v, right in rows:
        row = []
        for j in range(columns):
            s = j / (columns - 1)
            u = left + (right - left) * s
            t = (v - ymin) / length
            depth = cross_section_depth(t, s)
            row.append((u, v, depth))
        coords.append(row)

    front = [
        [map_screen(values[4] + u, values[5] + v, d) for u, v, d in row]
        for row in coords
    ]
    # The visible deck has crosswise concavity and kicked ends, while its rear
    # remains a broad planar bearing surface against the declared wall.
    back = [[(WALL_X, p[1], p[2]) for p in row] for row in front]
    f_normals = []
    for i, row in enumerate(front):
        normal_row = []
        for j, point in enumerate(row):
            before_j, after_j = max(0, j - 1), min(columns - 1, j + 1)
            before_i, after_i = max(0, i - 1), min(len(rows) - 1, i + 1)
            dw = tuple(front[i][after_j][k] - front[i][before_j][k] for k in range(3))
            dl = tuple(front[after_i][j][k] - front[before_i][j][k] for k in range(3))
            n = normalize(cross(dw, dl))
            if n[0] < 0:
                n = tuple(-v for v in n)
            normal_row.append(n)
        f_normals.append(normal_row)

    for i in range(len(rows) - 1):
        for j in range(columns - 1):
            cells = (
                ((i, j), (i, j + 1), (i + 1, j + 1)),
                ((i, j), (i + 1, j + 1), (i + 1, j)),
            )
            for indices in cells:
                points = [front[a][b] for a, b in indices]
                texcoords = [
                    uv((coords[a][b][0], coords[a][b][1]), image) for a, b in indices
                ]
                normals = [f_normals[a][b] for a, b in indices]
                oriented(mesh, points, material, texcoords, (1, 0, 0), normals)
                points = [back[a][b] for a, b in reversed(indices)]
                texcoords = [
                    uv((coords[a][b][0], coords[a][b][1]), image)
                    for a, b in reversed(indices)
                ]
                normals = [
                    tuple(-v for v in f_normals[a][b]) for a, b in reversed(indices)
                ]
                oriented(mesh, points, back_material, texcoords, (-1, 0, 0), normals)

    boundary = []
    boundary.extend((i, 0) for i in range(len(rows)))
    boundary.extend((len(rows) - 1, j) for j in range(1, columns))
    boundary.extend((i, columns - 1) for i in range(len(rows) - 2, -1, -1))
    boundary.extend((0, j) for j in range(columns - 2, 0, -1))
    boundary = [
        p
        for i, p in enumerate(boundary)
        if i == 0
        or coords[p[0]][p[1]] != coords[boundary[i - 1][0]][boundary[i - 1][1]]
    ]
    screen_poly = [
        (values[4] + coords[i][j][0], values[5] + coords[i][j][1]) for i, j in boundary
    ]
    centroid = (
        sum(p[0] for p in screen_poly) / len(screen_poly),
        sum(p[1] for p in screen_poly) / len(screen_poly),
    )
    if area(screen_poly) < 0:
        screen_poly = list(reversed(screen_poly))
        boundary = list(reversed(boundary))
    for k, (i, j) in enumerate(boundary):
        next_i, next_j = boundary[(k + 1) % len(boundary)]
        a, b = front[i][j], front[next_i][next_j]
        ba, bb = back[i][j], back[next_i][next_j]
        quad = [a, b, bb, ba]
        quv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        midpoint = (
            (screen_poly[k][0] + screen_poly[(k + 1) % len(screen_poly)][0]) / 2,
            (screen_poly[k][1] + screen_poly[(k + 1) % len(screen_poly)][1]) / 2,
        )
        outward2 = (midpoint[0] - centroid[0], midpoint[1] - centroid[1])
        center = map_screen(midpoint[0], midpoint[1], WALL_X + THICKNESS)
        outside = map_screen(
            midpoint[0] + outward2[0], midpoint[1] + outward2[1], WALL_X + THICKNESS
        )
        desired = tuple(outside[q] - center[q] for q in range(3))
        oriented(mesh, quad, edge_material, quv, desired)

    contacts = [
        {
            "source_local": [coords[i][j][0], coords[i][j][1]],
            "wall_x": back[i][j][0],
            "world_back": list(back[i][j]),
        }
        for i in range(len(rows))
        for j in range(columns)
    ]
    return {
        "rows": len(rows),
        "columns": columns,
        "contour_points": len(screen_poly),
        "contacts": contacts,
    }


def deck_texture(image, component, rows):
    texture = Image.new("RGBA", image.size, (0, 0, 0, 0))
    colors = [image.getpixel(p) for p in component]
    base = tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))
    nearest = lambda x, y: image.getpixel(
        min(component, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
    )[:3]
    extents = {int(v): (int(left), int(right)) for left, v, right in rows}
    for y, (left, right) in extents.items():
        for x in range(max(0, left), min(image.width, right)):
            pixel = image.getpixel((x, min(y, image.height - 1)))
            if pixel[3] > 0:
                rgb = tuple(
                    round((pixel[i] * pixel[3] + base[i] * (255 - pixel[3])) / 255)
                    for i in range(3)
                )
            else:
                rgb = nearest(x, y)
            texture.putpixel((x, y), rgb + (255,))
    return texture


def median_patch(image, pixels, factor=1.0):
    channels = [sorted(image.getpixel(p)[i] for p in pixels) for i in range(3)]
    rgb = tuple(
        max(0, min(255, round(values[len(values) // 2] * factor)))
        for values in channels
    )
    return Image.new("RGBA", (4, 4), rgb + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    spec = SPECS[name]
    if (
        props != spec["props"]
        or tuple(values) != spec["values"]
        or image.size != tuple(values[2:4])
    ):
        raise ValueError(
            f"Unexpected source metadata, atlas rectangle or trim for {name}"
        )
    masks = alpha_components(image, 16)
    if len(masks) != 2:
        raise ValueError(
            f"Expected two separate source deck silhouettes, found {len(masks)}"
        )
    # Preserve source order by left edge; the boards remain separate components.
    prefix = PREFIX + name + "_"
    mesh = Mesh()
    contact_info = []
    for index, mask in enumerate(masks):
        rows = row_extents(mask)
        key = prefix + f"deck{index}_"
        front_key, back_key, edge_key = key + "front", key + "back", key + "edge"
        if front_key not in images:
            images[front_key] = deck_texture(image, mask, rows)
            images[back_key] = median_patch(image, mask, 0.62)
            images[edge_key] = median_patch(image, mask, 0.72)
        info = deck_surface(
            mask, values, image, mesh, front_key, back_key, edge_key, images, index
        )
        contact_info.append(info)
    if mesh.triangles() > 5000:
        raise ValueError(
            f"Two skateboard decks exceed the triangle budget: {mesh.triangles()}"
        )
    CONTACTS[name] = contact_info
    rows_text = ", ".join(
        f"{entry['rows']} source-length stations, {len(entry['contacts'])} exact rear wall-contact vertices"
        for entry in contact_info
    )
    mesh.face_normals.clear()
    orient_components(mesh)
    return mesh, (
        f"Two separate source-derived skateboard decks with opaque printed tops, curved cross-sections and raised noses/tails; "
        f"each broad planar rear contacts the Facing E wall plane X={WALL_X:.1f}. "
        f"Deck meshes: {rows_text}. No through-holes or truck/wheel assembly are supported by the visible source."
    )
