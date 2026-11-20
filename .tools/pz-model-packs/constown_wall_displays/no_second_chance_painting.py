"""Finite framed paintings for Constown's No Second Chance wall art."""

import statistics

from PIL import Image

from model_geometry import Mesh


PREFIX = "constown_no_second_chance_painting_"
K = 78.383666
S_SPRITE = "pineville_tiles_02_23"
E_SPRITE = "pineville_tiles_02_22"


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(color) + (255,))
    return key


def _opaque_front(image):
    """Extend edge colors through transparent texels without changing visible art."""
    tex = image.convert("RGBA").copy()
    px = tex.load()
    known = {
        (x, y) for y in range(tex.height) for x in range(tex.width) if px[x, y][3] > 0
    }
    for _ in range(4):
        updates = []
        for y in range(tex.height):
            for x in range(tex.width):
                if px[x, y][3] != 0:
                    continue
                neighbor = next(
                    (
                        (nx, ny)
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                        if (nx, ny) in known
                    ),
                    None,
                )
                if neighbor is not None:
                    updates.append(((x, y), px[neighbor[0], neighbor[1]][:3] + (255,)))
        if not updates:
            break
        for (x, y), color in updates:
            px[x, y] = color
            known.add((x, y))
    for y in range(tex.height):
        for x in range(tex.width):
            if px[x, y][3] == 0:
                px[x, y] = (72, 72, 72, 255)
            elif px[x, y][3] < 255:
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255)
    return tex


def _edge_color(image, facing):
    image = image.convert("RGBA")
    if facing == "S":
        candidates = [image.getpixel((68, y))[:3] for y in range(45, 128)]
    else:
        candidates = [image.getpixel((x, 64))[:3] for x in range(12, 55)]
    candidates = [c for c in candidates if max(c) - min(c) < 35]
    if not candidates:
        return (70, 70, 68)
    return tuple(round(statistics.median(c[i] for c in candidates)) for i in range(3))


def _restore_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _source_corners(facing):
    if facing == "S":
        return ((68.0, 38.0), (116.0, 62.0), (116.0, 154.0), (68.0, 130.0))
    return ((8.0, 62.0), (56.0, 38.0), (56.0, 130.0), (8.0, 154.0))


def _world(u, v, depth, facing):
    if facing == "S":
        y = depth
        x = y + (u - 64.0) / 64.0
    else:
        x = depth
        y = x - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return (x, y, z)


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _front_uv(points):
    # The OBJ sampler places texel centers at half-pixel offsets from projected pixel centers.
    return [
        ((u - 0.5) / 127.0, v / 255.0) for u, v in (_project(point) for point in points)
    ]


def _screen_ring(corners, inset):
    tl, tr, br, bl = corners
    return (
        (tl[0] + inset, tl[1] + inset),
        (tr[0] - inset, tr[1] + inset),
        (br[0] - inset, br[1] - inset),
        (bl[0] + inset, bl[1] - inset),
    )


def _orient_closed(mesh):
    faces = [list(points) for points, _, _ in mesh.faces]
    edge_users = {}
    for fi, points in enumerate(faces):
        for a, b in zip(points, points[1:] + points[:1]):
            key = tuple(sorted((a, b)))
            edge_users.setdefault(key, []).append((fi, a, b))
    if any(len(users) != 2 for users in edge_users.values()):
        bad = sum(len(users) != 2 for users in edge_users.values())
        raise ValueError(f"Frame shell has {bad} non-two-valent edges")
    flip = {}
    for start in range(len(faces)):
        if start in flip:
            continue
        flip[start] = False
        stack = [start]
        while stack:
            fi = stack.pop()
            points = faces[fi]
            for a, b in zip(points, points[1:] + points[:1]):
                users = edge_users[tuple(sorted((a, b)))]
                other = users[0] if users[1][0] == fi else users[1]
                oi, oa, ob = other
                same = a == oa and b == ob
                needed = flip[fi] ^ same
                if oi in flip:
                    if flip[oi] != needed:
                        raise ValueError(
                            "Frame shell has inconsistent edge orientation"
                        )
                else:
                    flip[oi] = needed
                    stack.append(oi)
    mesh.faces = [
        (points[::-1], material, uv[::-1]) if flip[i] else (points, material, uv)
        for i, (points, material, uv) in enumerate(mesh.faces)
    ]
    volume = 0.0
    for points, _, _ in mesh.faces:
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6.0
    if volume < 0:
        mesh.faces = [(p[::-1], m, uv[::-1]) for p, m, uv in mesh.faces]
        volume = -volume
    if volume <= 1e-8:
        raise ValueError("Frame has no positive volume")
    return volume


def _build(facing, image, images):
    key = PREFIX + ("s" if facing == "S" else "e")
    art_key = key + "_source_print"
    if art_key not in images:
        images[art_key] = _opaque_front(image)
    edge_key = _material(images, key + "_frame_edge", _edge_color(image, facing))
    corners = _source_corners(facing)
    rim_corners = _screen_ring(corners, 2.0)
    back_depth, rim_depth, inset_depth = -0.50, -0.482, -0.472
    outer_back = [_world(u, v, back_depth, facing) for u, v in corners]
    outer_front = [_world(u, v, rim_depth, facing) for u, v in corners]
    inner_rim = [_world(u, v, rim_depth, facing) for u, v in rim_corners]
    inner_face = [_world(u, v, inset_depth, facing) for u, v in rim_corners]

    mesh = Mesh()

    def face(points, material, source_uv=False):
        mesh.face(points, material, _front_uv(points) if source_uv else None)

    for i in range(4):
        j = (i + 1) % 4
        face([outer_back[i], outer_back[j], outer_front[j], outer_front[i]], edge_key)
    face(outer_back, edge_key)
    strips = (
        (outer_front[0], outer_front[1], inner_rim[1], inner_rim[0]),
        (outer_front[1], outer_front[2], inner_rim[2], inner_rim[1]),
        (outer_front[2], outer_front[3], inner_rim[3], inner_rim[2]),
        (outer_front[3], outer_front[0], inner_rim[0], inner_rim[3]),
    )
    for points in strips:
        face(points, art_key, True)
    for i in range(4):
        j = (i + 1) % 4
        face([inner_rim[i], inner_rim[j], inner_face[j], inner_face[i]], edge_key)
    face(inner_face, art_key, True)
    _orient_closed(mesh)
    return (
        mesh,
        "thin closed wall frame with a shallow raised four-sided rim and source-mapped opaque print; rear plane at -0.50, face at -0.472",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in (S_SPRITE, E_SPRITE):
        return None
    facing = "S" if name == S_SPRITE else "E"
    if props.get("Facing") != facing:
        raise ValueError(f"Unexpected facing metadata for {name}")
    if tuple(values[2:]) != (48, 122, 8, 32, 128, 256) and facing == "E":
        raise ValueError(f"Unexpected packed source dimensions for {name}: {values}")
    if tuple(values[2:]) != (104, 150, 13, 4, 128, 256) and facing == "S":
        raise ValueError(f"Unexpected packed source dimensions for {name}: {values}")
    return _build(facing, _restore_canvas(values, image), images)
