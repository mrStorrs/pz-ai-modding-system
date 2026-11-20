"""Source-fitted closed wooden shipping crate for HavenFall-Storage-02_32."""

import math

from PIL import Image

from model_geometry import Mesh


NAME = "HavenFall-Storage-02_32"
SLUG = "h32_"
LIGHT = (0.3, 0.4, 0.8660254)
CAMERA_K = 78.383666
BOUNDS = (-0.4106, 0.4720, -0.3799, 0.4581, 0.0, 0.901)


def _source_materials(image, values, images):
    canvas = Image.new("RGBA", (values[6], values[7]), (113, 105, 88, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    for key, normal in (
        (SLUG + "face_x", (1.0, 0.0, 0.0)),
        (SLUG + "face_y", (0.0, 1.0, 0.0)),
        (SLUG + "face_z", (0.0, 0.0, 1.0)),
    ):
        factor = 0.65 + 0.35 * max(0.0, sum(a * b for a, b in zip(normal, LIGHT)))
        baked = canvas.copy()
        out = baked.load()
        for y in range(baked.height):
            for x in range(baked.width):
                r, g, b, _ = pixels[x, y]
                out[x, y] = (
                    min(255, round(r / factor)),
                    min(255, round(g / factor)),
                    min(255, round(b / factor)),
                    255,
                )
        images[key] = baked
    hidden = Image.new("RGBA", (24, 24))
    hidden.putdata(
        [
            tuple(
                round(c * (0.87 + 0.018 * ((x * 7 + y * 13 + x * y) % 15)))
                for c in (105, 96, 80)
            )
            + (255,)
            for y in range(24)
            for x in range(24)
        ]
    )
    images[SLUG + "hidden"] = hidden
    peg = Image.new("RGBA", (8, 8), (58, 48, 38, 255))
    images[SLUG + "peg"] = peg


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_K * z


def _uv(p):
    u, v = _project(p)
    return (u - 0.5) / 127.0, (v - 0.5) / 255.0


def _face(mesh, points, material, center):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    midpoint = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    if sum(normal[i] * (midpoint[i] - center[i]) for i in range(3)) < 0:
        points = list(reversed(points))
    if material == SLUG + "hidden":
        axis = 0 if abs(normal[0]) < abs(normal[1]) else 1
        lo, hi = min(p[axis] for p in points), max(p[axis] for p in points)
        z0, z1 = min(p[2] for p in points), max(p[2] for p in points)
        uv = [
            (
                (p[axis] - lo) / max(1e-10, hi - lo),
                1 - (p[2] - z0) / max(1e-10, z1 - z0),
            )
            for p in points
        ]
    else:
        uv = [_uv(p) for p in points]
    mesh.face(points, material, uv)


def _axis_material(normal):
    if normal == (1, 0, 0):
        return SLUG + "face_x"
    if normal == (0, 1, 0):
        return SLUG + "face_y"
    if normal == (0, 0, 1):
        return SLUG + "face_z"
    return SLUG + "hidden"


def _box(mesh, x0, x1, y0, y1, z0, z1):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    )
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    for points, normal in faces:
        _face(mesh, list(points), _axis_material(normal), center)


def _beam(mesh, start, end, width, thickness, axis, side=1):
    """Make a closed diagonal brace prism with its outer face on one side."""
    a = list(start)
    b = list(end)
    if axis == "y":
        dx, dz = b[0] - a[0], b[2] - a[2]
        length = math.hypot(dx, dz)
        px, pz = -dz / length * width / 2, dx / length * width / 2
        front = max(a[1], b[1]) if side > 0 else min(a[1], b[1])
        back = front - thickness if side > 0 else front + thickness
        verts = [
            (a[0] + px, front, a[2] + pz),
            (b[0] + px, front, b[2] + pz),
            (b[0] - px, front, b[2] - pz),
            (a[0] - px, front, a[2] - pz),
            (a[0] + px, back, a[2] + pz),
            (b[0] + px, back, b[2] + pz),
            (b[0] - px, back, b[2] - pz),
            (a[0] - px, back, a[2] - pz),
        ]
    else:
        dy, dz = b[1] - a[1], b[2] - a[2]
        length = math.hypot(dy, dz)
        py, pz = dz / length * width / 2, -dy / length * width / 2
        front = max(a[0], b[0]) if side > 0 else min(a[0], b[0])
        back = front - thickness if side > 0 else front + thickness
        verts = [
            (front, a[1] + py, a[2] + pz),
            (front, b[1] + py, b[2] + pz),
            (front, b[1] - py, b[2] - pz),
            (front, a[1] - py, a[2] - pz),
            (back, a[1] + py, a[2] + pz),
            (back, b[1] + py, b[2] + pz),
            (back, b[1] - py, b[2] - pz),
            (back, a[1] - py, a[2] - pz),
        ]
    faces = (
        (verts[:4], (0, 1, 2, 3)),
        (verts[4:], (4, 7, 6, 5)),
        ([verts[i] for i in (0, 4, 5, 1)], (0, 4, 5, 1)),
        ([verts[i] for i in (1, 5, 6, 2)], (1, 5, 6, 2)),
        ([verts[i] for i in (2, 6, 7, 3)], (2, 6, 7, 3)),
        ([verts[i] for i in (3, 7, 4, 0)], (3, 7, 4, 0)),
    )
    center = tuple(sum(v[i] for v in verts) / len(verts) for i in range(3))
    for points, _ in faces:
        if axis == "y" and all(abs(p[1] - front) < 1e-8 for p in points):
            material = SLUG + "face_y"
        elif axis == "x" and all(abs(p[0] - front) < 1e-8 for p in points):
            material = SLUG + "face_x"
        else:
            material = SLUG + "hidden"
        _face(mesh, list(points), material, center)


def _nail(mesh, center, axis):
    """Add a small finite dark peg head embedded in a visible rail."""
    x, y, z = center
    r, depth, sides = 0.007, 0.004, 8
    if axis == "y":
        outer, inner = y, y - depth
        ring0 = [
            (
                x + r * math.cos(i * math.tau / sides),
                outer,
                z + r * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        ring1 = [(px, inner, pz) for px, _, pz in ring0]
    else:
        outer, inner = x, x - depth
        ring0 = [
            (
                outer,
                y + r * math.cos(i * math.tau / sides),
                z + r * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        ring1 = [(inner, py, pz) for _, py, pz in ring0]
    centroid = (x, outer - depth / 2 if axis == "y" else y, z)
    _face(mesh, ring0, SLUG + "peg", centroid)
    _face(mesh, list(reversed(ring1)), SLUG + "hidden", centroid)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [ring0[i], ring0[j], ring1[j], ring1[i]], SLUG + "hidden", centroid)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    if values[6:] != [128, 256]:
        raise ValueError(f"Unexpected source canvas for {name}: {values}")
    _source_materials(image, values, images)
    mesh = Mesh()
    x0, x1, y0, y1, z0, z1 = BOUNDS
    post = 0.095
    lower, upper = 0.035, 0.105
    top_rail_bottom = 0.800

    # The crate has a closed, solid interior; exterior frame and slats remain
    # separate finite solids so their real seams and brace joints are retained.
    _box(
        mesh,
        x0 + post * 0.52,
        x1 - post * 0.52,
        y0 + post * 0.52,
        y1 - post * 0.52,
        0.055,
        z1 - 0.055,
    )
    for xa in (x0, x1 - post):
        for ya in (y0, y1 - post):
            _box(mesh, xa, xa + post, ya, ya + post, z0, z1)

    # Perimeter rails meet the posts and define the crate's top and foot bands.
    for ya in (y0, y1 - post):
        _box(
            mesh,
            x0 + post * 0.65,
            x1 - post * 0.65,
            ya,
            ya + post,
            lower,
            lower + 0.085,
        )
        _box(
            mesh,
            x0 + post * 0.65,
            x1 - post * 0.65,
            ya,
            ya + post,
            top_rail_bottom,
            z1 - 0.010,
        )
    for xa in (x0, x1 - post):
        _box(
            mesh,
            xa,
            xa + post,
            y0 + post * 0.65,
            y1 - post * 0.65,
            lower,
            lower + 0.085,
        )
        _box(
            mesh,
            xa,
            xa + post,
            y0 + post * 0.65,
            y1 - post * 0.65,
            top_rail_bottom,
            z1 - 0.010,
        )

    # Five horizontal boards on each wall give the source's visible plank rhythm.
    board_lo, board_hi = lower + 0.086, top_rail_bottom - 0.006
    gap = 0.010
    board_h = (board_hi - board_lo - 4 * gap) / 5
    for i in range(5):
        za = board_lo + i * (board_h + gap)
        zb = za + board_h
        _box(mesh, x0 + post * 0.88, x1 - post * 0.88, y1 - 0.038, y1 - 0.008, za, zb)
        _box(mesh, x0 + post * 0.88, x1 - post * 0.88, y0 + 0.008, y0 + 0.038, za, zb)
        _box(mesh, x1 - 0.038, x1 - 0.008, y0 + post * 0.88, y1 - post * 0.88, za, zb)
        _box(mesh, x0 + 0.008, x0 + 0.038, y0 + post * 0.88, y1 - post * 0.88, za, zb)

    # Top frame and four deck planks span the full crate depth.
    for ya in (y0, y1 - post):
        _box(mesh, x0 + post * 0.45, x1 - post * 0.45, ya, ya + post, z1 - 0.065, z1)
    for xa in (x0, x1 - post):
        _box(mesh, xa, xa + post, y0 + post * 0.45, y1 - post * 0.45, z1 - 0.065, z1)
    deck_y0, deck_y1 = y0 + post * 0.60, y1 - post * 0.60
    deck_gap = 0.008
    deck_w = (deck_y1 - deck_y0 - 3 * deck_gap) / 4
    for i in range(4):
        ya = deck_y0 + i * (deck_w + deck_gap)
        _box(
            mesh,
            x0 + post * 0.62,
            x1 - post * 0.62,
            ya,
            ya + deck_w,
            z1 - 0.070,
            z1 - 0.008,
        )
    _box(
        mesh,
        x0 + post * 0.62,
        x1 - post * 0.62,
        deck_y0,
        deck_y1,
        z1 - 0.022,
        z1 - 0.009,
    )

    # The two visible braces meet at the common front corner and the lower side rails.
    _beam(
        mesh,
        (x0 + post * 0.80, y1 - 0.004, lower + 0.045),
        (x1 - post * 0.80, y1 - 0.004, 0.585),
        0.105,
        0.045,
        "y",
    )
    _beam(
        mesh,
        (x1 - 0.004, y1 - post * 0.80, 0.585),
        (x1 - 0.004, y0 + post * 0.80, lower + 0.045),
        0.105,
        0.045,
        "x",
    )
    # The matching hidden-side braces are inferred from the observed framed sides.
    _beam(
        mesh,
        (x0 + post * 0.80, y0 + 0.004, lower + 0.045),
        (x1 - post * 0.80, y0 + 0.004, 0.585),
        0.105,
        0.045,
        "y",
        -1,
    )
    _beam(
        mesh,
        (x0 + 0.004, y1 - post * 0.80, 0.585),
        (x0 + 0.004, y0 + post * 0.80, lower + 0.045),
        0.105,
        0.045,
        "x",
        -1,
    )

    # Dark round peg heads sit on rail faces, as visible at source board joints.
    for xx in (x0 + post * 0.48, x1 - post * 0.48):
        for zz in (lower + 0.043, top_rail_bottom + 0.035):
            _nail(mesh, (xx, y1 - 0.004, zz), "y")
    for yy in (y0 + post * 0.48, y1 - post * 0.48):
        for zz in (lower + 0.043, top_rail_bottom + 0.035):
            _nail(mesh, (x1 - 0.004, yy, zz), "x")

    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Triangle budget exceeded: {triangles}")
    return mesh, (
        "closed solid slatted shipping crate; four corner posts, perimeter rails, "
        "five horizontal wall boards per side, framed four-plank cap, two observed "
        "visible diagonal braces and source-positioned pegs"
    )
