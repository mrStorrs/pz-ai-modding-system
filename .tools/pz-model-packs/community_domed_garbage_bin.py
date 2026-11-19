"""Domed steel refuse bin reconstructed from its single Community source view."""

import math
from statistics import median

from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAME = "trash_containers_tk_01_10"
PREFIX = "community_domed_bin_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
PROFILE = [
    (0.211, 0.000),
    (0.222, 0.030),
    (0.222, 0.615),
    (0.228, 0.660),
    (0.232, 0.700),
    (0.232, 0.760),
    (0.228, 0.810),
    (0.220, 0.850),
    (0.190, 0.906),
    (0.166, 0.970),
    (0.110, 1.005),
    (0.060, 1.030),
]
N = 24


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def uv_source(p):
    u, v = project(p)
    # Source projection coordinates mark pixel edges; Atlas.uv maps local 0..1
    # to texel centers, so subtract the half-pixel before normalizing.
    return max(0.0, min(1.0, (u - 0.5) / 127.0)), max(0.0, min(1.0, (v - 0.5) / 255.0))


def point(r, a, z):
    return (r * math.cos(a), r * math.sin(a), z)


def radius(z):
    for (r0, z0), (r1, z1) in zip(PROFILE, PROFILE[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * t
    return PROFILE[-1][0]


def nearest_opaque(image):
    from nearest_pixels import nearest_pixels

    result = image.convert("RGBA").copy()
    width, height = result.size
    samples = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if result.getpixel((x, y))[3] >= 128
    ]
    nearest = nearest_pixels(samples, width, height)
    for y in range(height):
        for x in range(width):
            result.putpixel((x, y), image.getpixel(nearest[y * width + x])[:3] + (255,))
    return result


def orient_face(mesh, points, key, uv=None):
    if uv is None:
        uv = [uv_source(p) for p in points]
    mesh.face(points, key, uv)


def orient_components(mesh):
    edges = {}
    for index, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            a = tuple(round(value, 7) for value in a)
            b = tuple(round(value, 7) for value in b)
            key = tuple(sorted((a, b)))
            edges.setdefault(key, []).append((index, a < b))
    adjacency = [[] for _ in mesh.faces]
    for uses in edges.values():
        if len(uses) > 2:
            raise ValueError(f"Non-manifold edge has {len(uses)} incident faces")
        if len(uses) == 2:
            (a, da), (b, db) = uses
            same = da == db
            adjacency[a].append((b, same))
            adjacency[b].append((a, same))
    flipped = {}
    components = []
    for start in range(len(mesh.faces)):
        if start in flipped:
            continue
        flipped[start] = False
        stack = [start]
        component = []
        while stack:
            face = stack.pop()
            component.append(face)
            for neighbor, same in adjacency[face]:
                required = flipped[face] ^ same
                if neighbor in flipped:
                    if flipped[neighbor] != required:
                        raise ValueError(
                            "Mesh component cannot be consistently oriented"
                        )
                else:
                    flipped[neighbor] = required
                    stack.append(neighbor)
        components.append(component)
    for index, reverse in flipped.items():
        if reverse:
            points, material, uv = mesh.faces[index]
            mesh.faces[index] = (points[::-1], material, uv[::-1])
            if index in mesh.face_normals:
                mesh.face_normals[index].reverse()
    for component in components:
        volume = 0.0
        for index in component:
            points = mesh.faces[index][0]
            for corner in range(1, len(points) - 1):
                a, b, c = points[0], points[corner], points[corner + 1]
                volume += (
                    sum(
                        a[k]
                        * (
                            b[(k + 1) % 3] * c[(k + 2) % 3]
                            - b[(k + 2) % 3] * c[(k + 1) % 3]
                        )
                        for k in range(3)
                    )
                    / 6
                )
        if volume < 0:
            for index in component:
                points, material, uv = mesh.faces[index]
                mesh.faces[index] = (points[::-1], material, uv[::-1])
                if index in mesh.face_normals:
                    mesh.face_normals[index].reverse()


def make_source_field(images, source, values):
    key = PREFIX + "front_source"
    if key in images:
        return
    ox, oy, width, height = values[4], values[5], values[6], values[7]
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(source.convert("RGBA"), (ox, oy))
    source = canvas
    field = nearest_opaque(source)
    images[key] = field
    body = [
        canvas.getpixel((x, y))
        for y in range(178, 220)
        for x in range(48, 81)
        if canvas.getpixel((x, y))[3] >= 192
    ]
    rgb = tuple(median([p[c] for p in body]) for c in range(3))
    for suffix, factor in [
        ("rear_steel", 1 / (0.65 + 0.35 * 0.7 / math.sqrt(2))),
        ("inner_dark", 0.25),
        ("hinge", 0.5),
    ]:
        images[PREFIX + suffix] = Image.new(
            "RGBA", (1, 1), tuple(min(255, round(c * factor)) for c in rgb) + (255,)
        )


def bake_source_exposure(mesh, field, source_key):
    if field.info.get("source_exposure_baked"):
        return
    width, height = field.size
    depth = [-1e9] * (width * height)
    shade = [None] * (width * height)
    for fi, (points, material, uvs) in enumerate(mesh.faces):
        if material != source_key:
            continue
        ab = tuple(points[1][i] - points[0][i] for i in range(3))
        ac = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        if length < 1e-10:
            continue
        normal = tuple(v / length for v in normal)
        if sum(a * b for a, b in zip(normal, CAMERA)) <= 0:
            continue
        normals = mesh.face_normals.get(fi, [normal] * len(points))
        lights = [
            0.65 + 0.35 * max(0, sum(a * b for a, b in zip(n, LIGHT))) for n in normals
        ]
        projected = [
            project(p) + (sum(a * b for a, b in zip(p, CAMERA)),) for p in points
        ]
        for corner in range(1, len(projected) - 1):
            a, b, c = projected[0], projected[corner], projected[corner + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            denominator = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(denominator) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(ay, by, cy))),
                min(height, math.ceil(max(ay, by, cy)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(ax, bx, cx))),
                    min(width, math.ceil(max(ax, bx, cx)) + 1),
                ):
                    sx, sy = x + 0.5, y + 0.5
                    wa = ((by - cy) * (sx - cx) + (cx - bx) * (sy - cy)) / denominator
                    wb = ((cy - ay) * (sx - cx) + (ax - cx) * (sy - cy)) / denominator
                    wc = 1 - wa - wb
                    if min(wa, wb, wc) < 0:
                        continue
                    current_depth = wa * az + wb * bz + wc * cz
                    index = y * width + x
                    if current_depth > depth[index]:
                        depth[index] = current_depth
                        shade[index] = (
                            wa * lights[0]
                            + wb * lights[corner]
                            + wc * lights[corner + 1]
                        )
    pixels = list(field.getdata())
    for index, light in enumerate(shade):
        if light is None:
            continue
        r, g, b, alpha = pixels[index]
        pixels[index] = (
            min(255, round(r / light)),
            min(255, round(g / light)),
            min(255, round(b / light)),
            alpha,
        )
    field.putdata(pixels)
    field.info["source_exposure_baked"] = True


def shell_mesh(source_key, rear_key, inner_key):
    m = Mesh()
    rings = []
    for r, z in PROFILE:
        rings.append([point(r, i * math.tau / N, z) for i in range(N)])
    inner_profile = [(max(0.004, r - 0.025), 0.024 + 0.95 * z) for r, z in PROFILE]
    inner_rows = [
        [point(r, i * math.tau / N, z) for i in range(N)] for r, z in inner_profile
    ]

    # A real narrow service aperture is cut into the front of the dome. Its closed hatch
    # sits just above the aperture, leaving a visible lower gap into the dark interior.
    def hatch(s, z):
        return ((s - 0.040) / 0.115) ** 2 + ((z - 0.940) / 0.065) ** 2 < 1.0

    def hole(ridx, i):
        lower, upper = rings[ridx : ridx + 2]
        j = (i + 1) % N
        ps = [lower[i], lower[j], upper[j], upper[i]]
        cx = sum(p[0] for p in ps) / 4
        cy = sum(p[1] for p in ps) / 4
        cz = sum(p[2] for p in ps) / 4
        return (
            ridx >= 5
            and cx + cy > 0
            and math.hypot(cx, cy) > 0.025
            and cz < 1.015
            and hatch(cx - cy, cz)
        )

    for ridx, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(N):
            j = (i + 1) % N
            ps = [lower[i], lower[j], upper[j], upper[i]]
            if hole(ridx, i):
                continue
            mid = i * math.tau / N + math.pi / N
            key = source_key if math.cos(mid) + math.sin(mid) > 0.16 else rear_key
            orient_face(m, ps, key)

    apex = (0.0, 0.0, 1.042)
    for i in range(N):
        j = (i + 1) % N
        orient_face(m, [rings[-1][i], rings[-1][j], apex], source_key)

    # Separate outside base and recessed cavity floor close the real wall thickness.
    base = rings[0]
    for i in range(N):
        j = (i + 1) % N
        orient_face(m, [(0, 0, 0), base[j], base[i]], rear_key, [(0.5, 0.5)] * 3)
    for ridx, (row0, row1) in enumerate(zip(inner_rows, inner_rows[1:])):
        for i in range(N):
            j = (i + 1) % N
            ps = [row0[i], row1[i], row1[j], row0[j]]
            if hole(ridx, i):
                continue
            # Reverse the inside so its normals face the cavity.
            orient_face(m, ps, inner_key)
    floor = inner_rows[0]
    for i in range(N):
        j = (i + 1) % N
        orient_face(
            m, [(0, 0, floor[0][2]), floor[i], floor[j]], inner_key, [(0.5, 0.5)] * 3
        )
    inner_apex = (0.0, 0.0, inner_profile[-1][1])
    for i in range(N):
        j = (i + 1) % N
        orient_face(m, [inner_rows[-1][j], inner_rows[-1][i], inner_apex], inner_key)

    for ridx, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(N):
            if not hole(ridx, i):
                continue
            j = (i + 1) % N
            ilower, iupper = inner_rows[ridx], inner_rows[ridx + 1]
            if ridx == 0 or not hole(ridx - 1, i):
                orient_face(m, [lower[i], lower[j], ilower[j], ilower[i]], inner_key)
            if ridx == len(rings) - 2 or not hole(ridx + 1, i):
                orient_face(m, [upper[j], upper[i], iupper[i], iupper[j]], inner_key)
            if not hole(ridx, (i - 1) % N):
                orient_face(m, [upper[i], lower[i], ilower[i], iupper[i]], inner_key)
            if not hole(ridx, (i + 1) % N):
                orient_face(m, [lower[j], upper[j], iupper[j], ilower[j]], inner_key)

    return m


def hatch_mesh(source_key, hinge_key):
    m = Mesh()
    # Mapped elliptical panel follows the dome, with a slightly raised rolled perimeter.
    center_s, center_z = 0.040, 0.940
    rs, rz = 0.126, 0.090
    segments = 32

    def surface(s, z, off):
        r = radius(z) + off
        q = math.sqrt(max(0.00001, 2 * r * r - s * s))
        return ((q + s) / 2, (q - s) / 2, z)

    panel_center = surface(center_s, center_z, 0.008)
    for k in range(segments):
        a0, a1 = k * math.tau / segments, (k + 1) * math.tau / segments
        s0, z0 = center_s + rs * math.cos(a0), center_z + rz * math.sin(a0)
        s1, z1 = center_s + rs * math.cos(a1), center_z + rz * math.sin(a1)
        outer0, outer1 = surface(s0, z0, 0.005), surface(s1, z1, 0.005)
        inner0, inner1 = surface(
            s0 * 0.94 + center_s * 0.06, z0 * 0.94 + center_z * 0.06, 0.008
        ), surface(s1 * 0.94 + center_s * 0.06, z1 * 0.94 + center_z * 0.06, 0.008)
        orient_face(m, [outer0, outer1, inner1, inner0], source_key)
        orient_face(m, [panel_center, inner1, inner0], source_key)
        bottom_center = surface(center_s, center_z - 0.016, -0.005)
        bottom0 = surface(s0, z0 - 0.012, -0.006)
        bottom1 = surface(s1, z1 - 0.012, -0.006)
        orient_face(m, [bottom_center, bottom1, bottom0], hinge_key)
        orient_face(m, [outer1, outer0, bottom0, bottom1], source_key)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if source_art and name in source_art:
        image = source_art[name][1]
    make_source_field(images, image, values)
    source_key = PREFIX + "front_source"
    rear_key = PREFIX + "rear_steel"
    inner_key = PREFIX + "inner_dark"
    hinge_key = PREFIX + "hinge"
    mesh = shell_mesh(source_key, rear_key, inner_key)
    mesh.add(hatch_mesh(source_key, hinge_key))
    orient_components(mesh)
    original = []
    for ps, key, uv in mesh.faces:
        original.append(key)
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if key in {source_key, rear_key} and not all(abs(p[2]) < 1e-9 for p in ps):
            mesh.faces[fi] = (ps, "__smooth_coat", uv)
    mesh.smooth({"__smooth_coat"})
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        mesh.faces[fi] = (ps, original[fi], uv)
    bake_source_exposure(mesh, images[source_key], source_key)
    points = [p for ps, key, uv in mesh.faces if key == source_key for p in ps]
    projected = [project(p) for p in points]
    left = max(0, math.floor(min(p[0] for p in projected)) - 2)
    top = max(0, math.floor(min(p[1] for p in projected)) - 2)
    right = min(128, math.ceil(max(p[0] for p in projected)) + 2)
    bottom = min(256, math.ceil(max(p[1] for p in projected)) + 2)
    key = source_key + "_cropped"
    images[key] = images[source_key].crop((left, top, right, bottom))
    for fi, (ps, mat, uv) in enumerate(mesh.faces):
        if mat == source_key:
            mesh.faces[fi] = (
                ps,
                key,
                [
                    (
                        (u * 127 - left) / (right - left - 1),
                        (v * 255 - top) / (bottom - top - 1),
                    )
                    for u, v in uv
                ],
            )
    return (
        mesh,
        "Hollow cylindrical galvanized bin with a domed lid, hinged access flap and recessed interior",
    )
