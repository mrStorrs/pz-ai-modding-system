"""Source-faithful finite framed goat-god wall painting for Constown42."""

import math
import statistics
from PIL import Image, ImageDraw
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_artworks_16": "E", "pineville_artworks_17": "S"}
QUADS = {
    "pineville_artworks_16": (8.5, 30, 8.5, 103, 46, 84, 46, 12),
    "pineville_artworks_17": (7.5, 10, 7.5, 83, 49, 99, 49, 30),
}
DEPTH = 0.055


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
        raise ValueError("degenerate frame surface")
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


def _color(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _palette(image, name):
    w, h = image.size
    q = QUADS[name]
    inside = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(inside)
    d.polygon([(q[0], q[1]), (q[6], q[7]), (q[4], q[5]), (q[2], q[3])], fill=255)
    ip = image.convert("RGBA").load()
    mp = inside.load()
    frame = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = ip[x, y]
            if a < 180 or mp[x, y]:
                continue
            rgb = (r, g, b)
            frame.append(rgb)
    if len(frame) < 20:
        raise ValueError(f"not enough sampled frame pixels: {name}")
    ordered = sorted(frame, key=lambda p: sum(p) / 3)
    quantile = lambda f: ordered[min(len(ordered) - 1, round((len(ordered) - 1) * f))]
    median = lambda pts: tuple(
        round(statistics.median(p[i] for p in pts)) for i in range(3)
    )
    return median(frame), quantile(0.18), quantile(0.90)


def _print_texture(image, name):
    q = QUADS[name]
    # QUAD source order is upper-left, lower-left, lower-right, upper-right.
    out = image.convert("RGBA").transform(
        (128, 256), Image.Transform.QUAD, q, resample=Image.Resampling.NEAREST
    )
    # The art region is an opaque printed panel; alpha fringes belong to the cropped source edge.
    back = Image.new("RGBA", out.size, (12, 16, 15, 255))
    back.alpha_composite(out)
    return back


def _world(facing, center, u, z, d):
    if facing == "E":
        return (-0.5 + d, center - u, z)
    return (center + u, -0.5 + d, z)


def _bounds_loop(half_w, half_h, d, facing, center, zcenter):
    local = [(-half_w, half_h), (half_w, half_h), (half_w, -half_h), (-half_w, -half_h)]
    return [_world(facing, center, u, zcenter + v, d) for u, v in local]


def _ring(
    mesh,
    facing,
    center,
    zcenter,
    outer_back,
    outer_shoulder,
    outer_front,
    mid_front,
    inner_front,
    inner_back,
    materials,
):
    # Each cross-section runs around the frame perimeter in a consistent order.
    loops = [
        _bounds_loop(*spec, facing, center, zcenter)
        for spec in (
            outer_back,
            outer_shoulder,
            outer_front,
            mid_front,
            inner_front,
            inner_back,
        )
    ]
    outward = (1, 0, 0) if facing == "E" else (0, 1, 0)
    sides = ((0, 1, (0, 1)), (1, 2, (1, 0)), (2, 3, (0, -1)), (3, 0, (-1, 0)))

    def orient(n):
        if facing == "E":
            return (0, -n[0], n[1])
        return (n[0], 0, n[1])

    for level, material in ((0, materials["side"]), (1, materials["bevel"])):
        back, front = loops[level], loops[level + 1]
        for i, j, n in sides:
            _face(mesh, [back[i], back[j], front[j], front[i]], orient(n), material)
    for i, j, n in sides:
        _face(
            mesh,
            [loops[2][i], loops[2][j], loops[3][j], loops[3][i]],
            outward,
            materials["face"],
        )
    for i, j, n in sides:
        _face(
            mesh,
            [loops[3][i], loops[3][j], loops[4][j], loops[4][i]],
            outward,
            materials["inner"],
        )
    for i, j, n in sides:
        _face(
            mesh,
            [loops[4][i], loops[4][j], loops[5][j], loops[5][i]],
            orient(tuple(-v for v in n)),
            materials["inner"],
        )
    for i, j, n in sides:
        _face(
            mesh,
            [loops[5][i], loops[5][j], loops[0][j], loops[0][i]],
            tuple(-v for v in outward),
            materials["back"],
        )


def _oriented_box(
    mesh,
    facing,
    center,
    half_w,
    half_h,
    zcenter,
    d0,
    d1,
    material,
    front_material=None,
    front_uv=None,
    other_material=None,
):
    u0, u1 = -half_w, half_w
    z0, z1 = zcenter - half_h, zcenter + half_h
    p = lambda u, z, d: _world(facing, center, u, z, d)
    front = (1, 0, 0) if facing == "E" else (0, 1, 0)
    side = (0, -1, 0) if facing == "E" else (1, 0, 0)
    boxmat = other_material or material
    # Front/back, top/bottom and side faces form one closed finite shell.
    _face(
        mesh,
        [p(u0, z1, d1), p(u1, z1, d1), p(u1, z0, d1), p(u0, z0, d1)],
        front,
        front_material or material,
        front_uv,
    )
    _face(
        mesh,
        [p(u0, z0, d0), p(u1, z0, d0), p(u1, z1, d0), p(u0, z1, d0)],
        tuple(-x for x in front),
        boxmat,
    )
    _face(
        mesh,
        [p(u0, z1, d0), p(u1, z1, d0), p(u1, z1, d1), p(u0, z1, d1)],
        (0, 0, 1),
        boxmat,
    )
    _face(
        mesh,
        [p(u1, z0, d0), p(u0, z0, d0), p(u0, z0, d1), p(u1, z0, d1)],
        (0, 0, -1),
        boxmat,
    )
    _face(
        mesh, [p(u1, z1, d0), p(u1, z0, d0), p(u1, z0, d1), p(u1, z1, d1)], side, boxmat
    )
    _face(
        mesh,
        [p(u0, z0, d0), p(u0, z1, d0), p(u0, z1, d1), p(u0, z0, d1)],
        tuple(-x for x in side),
        boxmat,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values[-2:]) != (128, 256):
        raise ValueError(f"unexpected source canvas: {name}")
    facing = NAMES[name]
    values[2]
    values[3]
    if props.get("Facing") != facing or props.get("MoveType") != "WallObject":
        raise ValueError(f"wrong wall-facing metadata: {name}")
    wood, side_rgb, light_rgb = _palette(image, name)
    prefix = "constown_goat_god_" + name.rsplit("_", 1)[-1]
    artkey = f"{prefix}_print"
    if artkey not in images:
        images[artkey] = _print_texture(image, name)
    backkey = _color(
        images, f"{prefix}_back", tuple(max(0, int(c * 0.58)) for c in wood)
    )
    sidekey = _color(images, f"{prefix}_side", side_rgb)
    bevelkey = _color(
        images,
        f"{prefix}_bevel",
        tuple(round(0.7 * a + 0.3 * b) for a, b in zip(wood, light_rgb)),
    )
    facekey = _color(images, f"{prefix}_face", wood)
    innerkey = _color(images, f"{prefix}_inner", light_rgb)
    D = DEPTH
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 32 else 0).getbbox()
    if alpha is None:
        raise ValueError(f"empty source art: {name}")
    ax0, ay0, ax1, ay1 = alpha
    # Fixed-camera neutral masks are one to two pixels tighter than the alpha>=32
    # frame bounds after rasterization; recover the measured outer rail footprint.
    total_w = (ax1 - ax0 + 2) / 64
    total_h = ay1 - ay0 + 2
    # The full source silhouette includes both the wall-contact backing and frame projection.
    W = total_w - D
    H = (total_h - 32 * total_w) / 78.383666
    if facing == "E":
        source_x = values[4] + (ax0 + ax1) / 2
        source_y = values[5] + (ay0 + ay1) / 2
        center = (32 + 32 * D - source_x) / 64
        zcenter = (208 + 32 * (center + D / 2) - source_y) / 78.383666
    else:
        source_x = values[4] + (ax0 + ax1) / 2
        source_y = values[5] + (ay0 + ay1) / 2
        center = (source_x - 96 + 32 * D) / 64
        zcenter = (208 + 32 * (center + D / 2) - source_y) / 78.383666
    # The one-pixel height recovery belongs below the source top rail; shift its center
    # down by half that amount so the upper edge stays anchored to the art.
    zcenter -= 0.5 / 78.383666
    if W <= 0.2 or H <= 0.3:
        raise ValueError("frame dimensions collapsed")
    mesh = Mesh()
    # Backboard returns to the actual wall plane; all finish geometry grows into the room.
    _oriented_box(
        mesh, facing, center, W / 2 - 0.035, H / 2 - 0.035, zcenter, 0, 0.040, backkey
    )
    # Broad wood rail, outer bevel, front molding, inner bevel, then a recessed printed panel.
    frame_materials = {
        "side": sidekey,
        "bevel": bevelkey,
        "face": facekey,
        "inner": innerkey,
        "back": backkey,
    }
    outer = (W / 2, H / 2, 0.012)
    shoulder = (W / 2, H / 2, 0.027)
    front = (W / 2 - 0.025, H / 2 - 0.025, 0.060)
    innerf = (W / 2 - 0.105, H / 2 - 0.120, 0.060)
    midf = ((front[0] + innerf[0]) / 2, (front[1] + innerf[1]) / 2, 0.060)
    innerb = (W / 2 - 0.090, H / 2 - 0.105, 0.018)
    _ring(
        mesh,
        facing,
        center,
        zcenter,
        outer,
        shoulder,
        front,
        midf,
        innerf,
        innerb,
        frame_materials,
    )
    panel_w = 2 * (W / 2 - 0.111)
    panel_h = 2 * (H / 2 - 0.126)
    panel_front = 0.051
    _oriented_box(
        mesh,
        facing,
        center,
        panel_w / 2,
        panel_h / 2,
        zcenter,
        0.026,
        panel_front,
        innerkey,
        artkey,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        innerkey,
    )
    shape = (
        f"{facing}-facing Goat god wall painting: opaque rectified source print in a recessed panel, "
        "beveled closed wood frame and finite backing contacting its authored wall plane"
    )
    return mesh, shape
