"""Three-open-bin Constown clothes rack with a raised hanging rail."""

import math
from collections import deque

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_02_48", "pineville_tiles_02_49"}
PREFIX = "constown_metal_rack_containers_"
CAM = (0.6123724357, 0.6123724357, 0.5)
K = 78.383666
BIN_CENTERS = (-0.35, 0.0, 0.35)
BIN_LENGTH = 0.30
BIN_WIDTH = 0.40
BIN_BOTTOM = 0.17
BIN_TOP = 0.50
BACK_TOP = 0.32
BASE_LENGTH = 1.04
BASE_WIDTH = 0.43
BASE_TOP = 0.17
RAIL_Z = 1.58
JOIN_EPS = 0.001


def _source(images, name, values, image):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    queue = deque()
    for y in range(canvas.height):
        for x in range(canvas.width):
            p = pixels[x, y]
            if p[3] >= 128:
                pixels[x, y] = (*p[:3], 255)
                queue.append((x, y))
    seeds = [
        pixels[x, y]
        for x in range(canvas.width)
        for y in range(canvas.height)
        if pixels[x, y][3] >= 128
    ]
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (
                0 <= nx < canvas.width
                and 0 <= ny < canvas.height
                and pixels[nx, ny][3] < 128
            ):
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))
    fallback = tuple(sorted(p[c] for p in seeds)[len(seeds) // 2] for c in range(3))
    for y in range(canvas.height):
        for x in range(canvas.width):
            if pixels[x, y][3] < 255:
                pixels[x, y] = (*fallback, 255)
    images[key] = canvas
    return key


def _solid(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*rgb, 255))
    return key


def _opaque_median(image):
    samples = [pixel[:3] for pixel in image.getdata() if pixel[3] >= 128]
    return tuple(
        sorted(pixel[channel] for pixel in samples)[len(samples) // 2]
        for channel in range(3)
    )


def _uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return max(0, min(1, (u - 0.5) / 127)), max(0, min(1, (v - 0.5) / 255))


def _mesh_box(mesh, bounds, source, matte, dark):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    ]
    for points, normal in faces:
        facing = sum(CAM[i] * normal[i] for i in range(3))
        material = source if facing > 0.1 else (dark if facing < -0.1 else matte)
        uv = [_uv(p) for p in points] if material == source else None
        mesh.face(points, material, uv)


def _tube(mesh, a, b, radius, material, sides=10):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    if length < 1e-8:
        raise ValueError("Rack frame tube has zero length")
    w = tuple(v / length for v in axis)
    ref = (1, 0, 0) if abs(w[0]) < 0.8 else (0, 1, 0)
    u = (
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    )
    norm = math.sqrt(sum(v * v for v in u))
    u = tuple(v / norm for v in u)
    v = (
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    )
    lower, upper = [], []
    for center, ring in ((a, lower), (b, upper)):
        for i in range(sides):
            theta = i * math.tau / sides
            ring.append(
                tuple(
                    center[k]
                    + radius * (u[k] * math.cos(theta) + v[k] * math.sin(theta))
                    for k in range(3)
                )
            )
    mesh.face(lower[::-1], material, [_uv(p) for p in lower[::-1]])
    mesh.face(upper, material, [_uv(p) for p in upper])
    for i in range(sides):
        j = (i + 1) % sides
        points = [lower[i], lower[j], upper[j], upper[i]]
        mesh.face(points, material, [_uv(p) for p in points])


def _coordinates(facing, s, c, z):
    return (s, c, z) if facing == "S" else (c, s, z)


def _box_local(mesh, facing, s0, s1, c0, c1, z0, z1, source, matte, dark):
    if facing == "S":
        bounds = (s0, s1, c0, c1, z0, z1)
    else:
        bounds = (c0, c1, s0, s1, z0, z1)
    _mesh_box(mesh, bounds, source, matte, dark)


def _handle_wall(mesh, facing, s0, s1, c0, c1, source, matte, dark):
    slot_width = 0.105
    slot_height = 0.033
    slot_lo_s = (s0 + s1 - slot_width) / 2
    slot_hi_s = slot_lo_s + slot_width
    slot_lo_z = BIN_TOP - 0.13
    slot_hi_z = slot_lo_z + slot_height
    _box_local(
        mesh,
        facing,
        s0,
        s1,
        c0,
        c1,
        BIN_BOTTOM,
        slot_lo_z + JOIN_EPS,
        source,
        matte,
        dark,
    )
    _box_local(
        mesh, facing, s0, s1, c0, c1, slot_hi_z - JOIN_EPS, BIN_TOP, source, matte, dark
    )
    _box_local(
        mesh,
        facing,
        s0,
        slot_lo_s + JOIN_EPS,
        c0,
        c1,
        slot_lo_z,
        slot_hi_z,
        source,
        matte,
        dark,
    )
    _box_local(
        mesh,
        facing,
        slot_hi_s - JOIN_EPS,
        s1,
        c0,
        c1,
        slot_lo_z,
        slot_hi_z,
        source,
        matte,
        dark,
    )


def _tapered_end(
    mesh, facing, s0, s1, c0, c1, bottom, back_top, front_top, source, matte, dark
):
    local = [(c0, bottom), (c1, bottom), (c1, front_top), (c0, back_top)]
    faces = []
    faces.append([_coordinates(facing, s0, c, z) for c, z in local])
    faces.append([_coordinates(facing, s1, c, z) for c, z in reversed(local)])
    for i in range(len(local)):
        j = (i + 1) % len(local)
        faces.append(
            [
                _coordinates(facing, s0, *local[i]),
                _coordinates(facing, s0, *local[j]),
                _coordinates(facing, s1, *local[j]),
                _coordinates(facing, s1, *local[i]),
            ]
        )
    center = _coordinates(
        facing, (s0 + s1) / 2, (c0 + c1) / 2, (bottom + back_top + front_top) / 3
    )
    for points in faces:
        a, b, c = points[:3]
        v0 = tuple(b[i] - a[i] for i in range(3))
        v1 = tuple(c[i] - a[i] for i in range(3))
        normal = (
            v0[1] * v1[2] - v0[2] * v1[1],
            v0[2] * v1[0] - v0[0] * v1[2],
            v0[0] * v1[1] - v0[1] * v1[0],
        )
        face_center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
        if sum(normal[i] * (face_center[i] - center[i]) for i in range(3)) < 0:
            points.reverse()
        mesh.face(points, source, [_uv(p) for p in points])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ("S", "E"):
        raise ValueError(f"Unexpected rack facing: {facing}")
    source = _source(images, name, values, image)
    metal = _solid(images, PREFIX + "matte_" + name, _opaque_median(image))
    inner = _solid(images, PREFIX + "interior_" + name, (62, 58, 56))
    mesh = Mesh()

    def box(s0, s1, c0, c1, z0, z1, inside=False):
        _box_local(
            mesh,
            facing,
            s0,
            s1,
            c0,
            c1,
            z0,
            z1,
            source,
            metal,
            inner if inside else metal,
        )

    length_half = BASE_LENGTH / 2
    width_half = BASE_WIDTH / 2
    rail_z0, rail_z1 = 0.105, BASE_TOP
    rail_width = 0.055
    for c in (-width_half + rail_width / 2, width_half - rail_width / 2):
        box(
            -length_half,
            length_half,
            c - rail_width / 2,
            c + rail_width / 2,
            rail_z0,
            rail_z1,
        )
    corner_overlap = 0.002
    _cross_s0, _cross_s1 = -length_half - corner_overlap, length_half + corner_overlap
    cross_c0 = -width_half + rail_width / 2 - corner_overlap
    cross_c1 = width_half - rail_width / 2 + corner_overlap
    for s in (-length_half + rail_width / 2, length_half - rail_width / 2):
        box(
            s - rail_width / 2, s + rail_width / 2, cross_c0, cross_c1, rail_z0, rail_z1
        )
    leg_w = 0.035
    for s in (-length_half + 0.07, length_half - 0.07):
        for c in (-width_half + 0.035, width_half - 0.035):
            box(
                s - leg_w / 2, s + leg_w / 2, c - leg_w / 2, c + leg_w / 2, 0.0, rail_z0
            )

    for center in BIN_CENTERS:
        s0, s1 = center - BIN_LENGTH / 2, center + BIN_LENGTH / 2
        c0, c1 = -BIN_WIDTH / 2, BIN_WIDTH / 2
        wall = 0.015
        bottom_z0, bottom_z1 = BIN_BOTTOM, BIN_BOTTOM + wall
        box(
            s0 + wall - JOIN_EPS,
            s1 - wall + JOIN_EPS,
            c0 + wall - JOIN_EPS,
            c1 - wall + JOIN_EPS,
            bottom_z0,
            bottom_z1 + JOIN_EPS,
        )
        # Closed bottom plate and separate finite walls leave a real open top.
        box(
            s0,
            s1,
            c0,
            c0 + wall,
            bottom_z1 - JOIN_EPS,
            BACK_TOP,
        )
        _tapered_end(
            mesh,
            facing,
            s0 - JOIN_EPS,
            s0 + wall + JOIN_EPS,
            c0 + wall - JOIN_EPS,
            c1 - wall + JOIN_EPS,
            bottom_z1 - JOIN_EPS,
            BACK_TOP,
            BIN_TOP,
            source,
            metal,
            inner,
        )
        _tapered_end(
            mesh,
            facing,
            s1 - wall - JOIN_EPS,
            s1 + JOIN_EPS,
            c0 + wall - JOIN_EPS,
            c1 - wall + JOIN_EPS,
            bottom_z1 - JOIN_EPS,
            BACK_TOP,
            BIN_TOP,
            source,
            metal,
            inner,
        )
        _handle_wall(
            mesh,
            facing,
            s0 + wall - JOIN_EPS,
            s1 - wall + JOIN_EPS,
            c1,
            c1 + wall,
            source,
            metal,
            inner,
        )
        rim = 0.014
        # Raised front and lowered rear lips leave the access opening clear.
        box(s0 - 0.004, s1 + 0.004, c0 - 0.004, c0 + rim, BACK_TOP - rim, BACK_TOP)
        box(s0 - 0.004, s1 + 0.004, c1 - rim, c1 + 0.004, BIN_TOP - rim, BIN_TOP)

    # A single rear-corner upright supports the long cantilever rail shown in both source facings.
    frame_s = -0.27
    frame_c = width_half - 0.015
    upright_base = _coordinates(facing, frame_s, frame_c, rail_z1 - 0.005)
    upright_top = _coordinates(facing, frame_s, frame_c, RAIL_Z)
    rail_end = _coordinates(facing, 0.67, frame_c, RAIL_Z)
    far_post_base = _coordinates(facing, 0.67, frame_c, rail_z1 - 0.005)
    far_foot = _coordinates(facing, 0.56, 0.09, 0.075)
    _tube(mesh, upright_base, upright_top, 0.019, source)
    _tube(mesh, far_post_base, rail_end, 0.019, source)
    _tube(mesh, upright_top, rail_end, 0.014, source)
    _tube(mesh, far_post_base, far_foot, 0.014, source)
    _box_local(mesh, facing, 0.535, 0.585, 0.065, 0.115, 0, 0.08, source, metal, inner)

    if mesh.triangles() > 5000:
        raise ValueError(f"{name}: rack with containers exceeds triangle budget")
    return mesh, (
        f"Three empty open-top metal clothes bins on a four-legged rectangular base with a raised cantilever hanging rail; {facing} facing; three real interior cavities and paired through-handle slots; no visible garments or hangers"
    )
