"""Source-fitted wall-supported sections for the Ro-Miku Singer painting."""

import numpy as np
from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
PREFIX = "estate_robin_singer_painting_"
FRONT = -0.455
BACK = -0.5
K = 78.383666
NAMES = tuple(f"robin_{i}" for i in range(8, 14))
EXPECTED = {
    "robin_8": ("E", (0, 2), "attachedW"),
    "robin_9": ("E", (0, 1), "attachedW"),
    "robin_10": ("E", (0, 0), "attachedW"),
    "robin_11": ("S", (0, 0), "attachedN"),
    "robin_12": ("S", (1, 0), "attachedN"),
    "robin_13": ("S", (2, 0), "attachedN"),
}


def _mask_edge_rows(image):
    alpha = np.asarray(image.convert("RGBA"))[:, :, 3]
    rows = []
    for x in (0, image.width - 1):
        valid = np.flatnonzero(alpha[:, x] >= 128)
        if not len(valid):
            raise ValueError("Painting art has no supported edge pixels")
        rows.append((int(valid[0]), int(valid[-1]) + 1))
    return rows[0], rows[1]


def _outline(values, image):
    (left_top, left_bottom), (right_top, right_bottom) = _mask_edge_rows(image)
    ox, oy = values[4], values[5]
    return [
        (ox, oy + left_top),
        (ox + image.width, oy + right_top),
        (ox + image.width, oy + right_bottom),
        (ox, oy + left_bottom),
    ]


def _aligned_outlines(source_art):
    outlines = {name: _outline(*source_art[name]) for name in NAMES}
    global_points = {}
    for name, outline in outlines.items():
        gx, gy = EXPECTED[name][1]
        offset = (64 * (gx - gy), 32 * (gx + gy))
        global_points[name] = [(u + offset[0], v + offset[1]) for u, v in outline]

    def align(a, ia, b, ib):
        for i, j in zip(ia, ib):
            shared = tuple(
                (global_points[a][i][axis] + global_points[b][j][axis]) / 2
                for axis in (0, 1)
            )
            global_points[a][i] = shared
            global_points[b][j] = shared

    align("robin_10", (0, 3), "robin_9", (1, 2))
    align("robin_9", (0, 3), "robin_8", (1, 2))
    align("robin_11", (1, 2), "robin_12", (0, 3))
    align("robin_12", (1, 2), "robin_13", (0, 3))
    for name, points in global_points.items():
        gx, gy = EXPECTED[name][1]
        offset = (64 * (gx - gy), 32 * (gx + gy))
        outlines[name] = [(u - offset[0], v - offset[1]) for u, v in points]
    return outlines


def _point(screen, facing, normal):
    u, v = screen
    if facing == "E":
        x = normal
        y = 1 + x - u / 64
    else:
        y = normal
        x = u / 64 + y - 1
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(screen):
    return (screen[0] / 127, screen[1] / 255)


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    if uv is not None:
        uv = list(uv)
    a, b, c = map(np.asarray, points[:3])
    if np.cross(b - a, c - a) @ np.asarray(expected) < 0:
        points.reverse()
        if uv is not None:
            uv.reverse()
    mesh.face(points, material, uv)


def _opaque_print(name, values, image, facing):
    key = PREFIX + name + "_print"
    source = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    alpha = source[:, :, 3:4].astype(np.float32) / 255
    opaque = source[:, :, 3] >= 200
    if not np.any(opaque):
        raise ValueError("Painting source has no opaque print pixels")
    base = np.median(source[opaque, :3], axis=0)
    gain = 1 / (0.755 if facing == "E" else 0.79)
    full = np.empty((256, 128, 4), dtype=np.uint8)
    full[:, :, :3] = np.clip(np.rint(base * gain), 0, 255).astype(np.uint8)
    full[:, :, 3] = 255
    composite = source[:, :, :3].astype(np.float32) * alpha + base * (1 - alpha)
    full[
        values[5] : values[5] + image.height, values[4] : values[4] + image.width, :3
    ] = np.clip(np.rint(composite * gain), 0, 255).astype(np.uint8)
    return key, Image.fromarray(full, "RGBA")


def _edge_image(images, source_art):
    key = PREFIX + "edge"
    if key not in images:
        border = []
        for name in sorted(NAMES):
            pixels = np.asarray(source_art[name][1])
            for column in pixels.transpose(1, 0, 2):
                visible = column[column[:, 3] >= 200, :3]
                if len(visible):
                    border.extend((visible[0], visible[-1]))
        # The common outer rim is dark; sampling each tile individually picks up artwork at cuts.
        dark = sorted(border, key=lambda rgb: sum(map(int, rgb)))[: len(border) // 3]
        rgb = tuple(np.median(dark, axis=0).astype(int))
        images[key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    return key


def _back_image(images):
    key = PREFIX + "back"
    images.setdefault(key, Image.new("RGBA", (1, 1), (72, 75, 82, 255)))
    return key


def _seam_edges(name):
    facing, grid, _ = EXPECTED[name]
    if facing == "E":
        gy = grid[1]
        return {3} if gy < 2 else set(), {1} if gy > 0 else set()
    gx = grid[0]
    return {3} if gx > 0 else set(), {1} if gx < 2 else set()


def _section_mesh(name, values, image, images, outline, source_art):
    facing, grid, _ = EXPECTED[name]
    front_key, texture = _opaque_print(name, values, image, facing)
    images.setdefault(front_key, texture)
    edge_key = _edge_image(images, source_art)
    back_key = _back_image(images)
    front = [_point(p, facing, FRONT) for p in outline]
    axis = 0 if facing == "E" else 1
    back = [tuple(BACK if i == axis else q for i, q in enumerate(p)) for p in front]
    art_uv = [_uv(p) for p in outline]
    normal = (1, 0, 0) if facing == "E" else (0, 1, 0)
    mesh = Mesh()
    _face(mesh, front, front_key, normal, art_uv)
    _face(mesh, back[::-1], back_key, tuple(-x for x in normal))
    omit_left, omit_right = _seam_edges(name)
    center = np.mean(np.asarray(front + back), axis=0)
    for edge in range(4):
        nxt = (edge + 1) % 4
        side = (front[edge], front[nxt], back[nxt], back[edge])
        plane_center = (np.asarray(front[edge]) + front[nxt]) / 2
        expected = plane_center - center
        expected = np.asarray(expected)
        expected[0 if facing == "E" else 1] = 0
        if edge in omit_left or edge in omit_right:
            # Recess only the middle of paired end caps to keep separate sections closed.
            inward = expected / np.linalg.norm(expected) * 0.001
            mid_a = (np.asarray(front[edge]) + back[edge]) * 0.5 - inward
            mid_b = (np.asarray(front[nxt]) + back[nxt]) * 0.5 - inward
            _face(mesh, (front[edge], front[nxt], mid_b, mid_a), edge_key, expected)
            _face(mesh, (mid_a, mid_b, back[nxt], back[edge]), edge_key, expected)
            for idx, mid in ((edge, mid_a), (nxt, mid_b)):
                outward = np.asarray(front[idx]) - center
                _face(mesh, (front[idx], back[idx], mid), edge_key, outward)
        else:
            _face(mesh, side, edge_key, expected)
    # Source projection is local to each native sprite. The runtime applies
    # SpriteGridPos once; whole-assembly QA applies the same translation.
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in EXPECTED:
        return None
    facing, grid, attachment = EXPECTED[name]
    if props.get("Facing") != facing:
        raise ValueError(f"{name} has an unexpected facing")
    if tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid:
        raise ValueError(f"{name} has unexpected world grid coordinates")
    if props.get("MoveType") != "WallObject" or attachment not in props:
        raise ValueError(f"{name} is missing its native wall attachment")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All six verified source sections are required")
    outlines = _aligned_outlines(source_art)
    mesh = _section_mesh(name, values, image, images, outlines[name], source_art)
    return (
        mesh,
        f"Opaque backed source-print section for {facing} wall; exclusive source grid cell {grid}",
    )
