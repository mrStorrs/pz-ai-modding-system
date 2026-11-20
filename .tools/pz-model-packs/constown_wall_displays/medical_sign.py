"""Two-cell, finite wall plaque for Constown Medical."""

import math
import statistics
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_signs_03_58", "pineville_signs_03_59")
GRID = {NAMES[0]: (0, 0), NAMES[1]: (1, 0)}
DEPTH = 0.02

# Shared source outline is built once as one six-corner plaque, then split at
# its authored tile boundary. The two source halves differ by a few pixels.
SCREEN_CORNERS = {
    "left_top": (57.0, 147.0),
    "joint_top": (121.0, 178.0),
    "right_top": (180.0, 206.0),
    "right_bottom": (180.0, 241.0),
    "joint_bottom": (121.0, 210.0),
    "left_bottom": (57.0, 179.0),
}
TEXTURE_QUADS = {
    NAMES[0]: (0, 0, 0, 32, 64, 64, 64, 32),
    NAMES[1]: (0, 0, 0, 32, 59, 64, 59, 29),
}


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(a):
    n = math.sqrt(_dot(a, a))
    if n < 1e-12:
        raise ValueError("degenerate sign surface")
    return tuple(x / n for x in a)


def _face(mesh, points, expected, material, uv=None):
    points = list(points)
    normal = _unit(
        _cross(
            tuple(points[1][k] - points[0][k] for k in range(3)),
            tuple(points[2][k] - points[0][k] for k in range(3)),
        )
    )
    if _dot(normal, expected) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    normal = _unit(
        _cross(
            tuple(points[1][k] - points[0][k] for k in range(3)),
            tuple(points[2][k] - points[0][k] for k in range(3)),
        )
    )
    mesh.face(points, material, uv, [normal] * len(points))


def _palette(image):
    pix = image.convert("RGBA").load()
    w, h = image.size
    opaque = []
    rail = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a < 180:
                continue
            rgb = (r, g, b)
            opaque.append(rgb)
            if x < 5 or x >= w - 5 or y < 5 or y >= h - 5:
                rail.append(rgb)
    if len(opaque) < 100 or len(rail) < 10:
        raise ValueError("source sign has too few visible pixels")
    median = lambda pts: tuple(
        round(statistics.median(p[i] for p in pts)) for i in range(3)
    )
    ordered = sorted(opaque, key=lambda p: sum(p) / 3)
    dark = ordered[round((len(ordered) - 1) * 0.10)]
    rail_sorted = sorted(rail, key=lambda p: sum(p) / 3)
    warm = rail_sorted[round((len(rail_sorted) - 1) * 0.78)]
    return median(opaque), dark, warm


def _surface_texture(image, name, images):
    key = "constown_medical_sign_" + name.rsplit("_", 1)[-1] + "_face"
    if key not in images:
        width = 256
        height = 104 if name == NAMES[0] else 113
        rectified = image.convert("RGBA").transform(
            (width, height),
            Image.Transform.QUAD,
            TEXTURE_QUADS[name],
            resample=Image.Resampling.NEAREST,
        )
        backing = Image.new("RGBA", rectified.size, (24, 23, 23, 255))
        backing.alpha_composite(rectified)
        backing.putalpha(255)
        images[key] = backing
    return key


def _color(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _front_point(screen):
    u, v = screen
    # S-facing print surface sits 0.04 in front of the authored Y=-0.5 wall.
    x = (u - 96 + 64 * DEPTH) / 64
    z = (208 + 32 * DEPTH + 32 * x - v) / 78.383666
    return (x, -0.5 + DEPTH, z)


def _local(points, gx, gy):
    return [(x - gx, y - gy, z) for x, y, z in points]


def _section_meshes(images, material_sets):
    front = {k: _front_point(v) for k, v in SCREEN_CORNERS.items()}
    back = {k: (p[0], -0.5, p[2]) for k, p in front.items()}
    sections = {NAMES[0]: [], NAMES[1]: []}
    front0, back0, front1, back1, edge0, edge1 = material_sets
    uvq = [(0, 0), (1, 0), (1, 1), (0, 1)]

    def add(name, points, normal, material, uv=None):
        gx, gy = GRID[name]
        sections[name].append((_local(points, gx, gy), normal, material, uv))

    # Main printable face is split into its two authored grid cells. The joint
    # has one shared edge; no duplicate overlap/cap is introduced there.
    add(
        NAMES[0],
        [
            front["left_top"],
            front["joint_top"],
            front["joint_bottom"],
            front["left_bottom"],
        ],
        (0, 1, 0),
        front0,
        uvq,
    )
    add(
        NAMES[1],
        [
            front["joint_top"],
            front["right_top"],
            front["right_bottom"],
            front["joint_bottom"],
        ],
        (0, 1, 0),
        front1,
        uvq,
    )
    add(
        NAMES[0],
        [
            back["left_bottom"],
            back["joint_bottom"],
            back["joint_top"],
            back["left_top"],
        ],
        (0, -1, 0),
        back0,
    )
    add(
        NAMES[1],
        [
            back["joint_bottom"],
            back["right_bottom"],
            back["right_top"],
            back["joint_top"],
        ],
        (0, -1, 0),
        back1,
    )

    # Finite top and bottom thickness, split only at the source-owned cell seam.
    add(
        NAMES[0],
        [front["joint_top"], front["left_top"], back["left_top"], back["joint_top"]],
        (0, 0, 1),
        edge0,
    )
    add(
        NAMES[1],
        [front["right_top"], front["joint_top"], back["joint_top"], back["right_top"]],
        (0, 0, 1),
        edge1,
    )
    add(
        NAMES[0],
        [
            front["left_bottom"],
            front["joint_bottom"],
            back["joint_bottom"],
            back["left_bottom"],
        ],
        (0, 0, -1),
        edge0,
    )
    add(
        NAMES[1],
        [
            front["joint_bottom"],
            front["right_bottom"],
            back["right_bottom"],
            back["joint_bottom"],
        ],
        (0, 0, -1),
        edge1,
    )
    # Only the true outer ends are capped. The internal grid boundary remains
    # open so the two exported sections assemble as a single continuous shell.
    add(
        NAMES[0],
        [
            front["left_top"],
            front["left_bottom"],
            back["left_bottom"],
            back["left_top"],
        ],
        (-1, 0, 0),
        edge0,
    )
    add(
        NAMES[1],
        [
            front["right_bottom"],
            front["right_top"],
            back["right_top"],
            back["right_bottom"],
        ],
        (1, 0, 0),
        edge1,
    )

    result = {}
    for name in NAMES:
        mesh = Mesh()
        for points, expected, material, uv in sections[name]:
            _face(mesh, points, expected, material, uv)
        result[name] = mesh
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas: " + name)
    if props.get("Facing") != "S" or props.get("MoveType") != "WallObject":
        raise ValueError("unexpected sign metadata: " + name)
    if props.get("SpriteGridPos") != ("0,0" if name == NAMES[0] else "1,0"):
        raise ValueError("unexpected grid position: " + name)
    if image.size != ((64, 66) if name == NAMES[0] else (59, 64)):
        raise ValueError("packed sign artwork changed: " + name)
    front_key = _surface_texture(image, name, images)
    _, dark, warm = _palette(image)
    prefix = "constown_medical_sign_" + name.rsplit("_", 1)[-1]
    back_key = _color(
        images, prefix + "_back", tuple(max(0, int(c * 0.62)) for c in dark)
    )
    edge_key = _color(images, prefix + "_edge", warm)
    meshes = _section_meshes(
        images, (front_key, back_key, front_key, back_key, edge_key, edge_key)
    )
    mesh = meshes[name]
    shape = (
        "South-facing two-cell Constown Medical plaque section: source-faithful painted lettering, "
        "closed finite sign-board thickness and wall-contacting rear; geometry partitioned at authored grid edge"
    )
    return mesh, shape
