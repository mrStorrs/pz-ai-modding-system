"""Source-fitted finite pedestal urn and planted leaves for shisan_rpd7_71."""

import math
from PIL import Image
from model_geometry import Mesh


KEY = "flowerpot2_source"


def _pixel_uv(sx, sy):
    return ((sx - 0.5) / 127, (sy - 0.5) / 255)


def _flat_triangle(mesh, points, uvs):
    a, b, c = points
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    if length < 1e-10:
        return
    normal = tuple(v / length for v in n)
    mesh.face(points, KEY, uvs, [normal] * 3)


def _closed_quad(mesh, a, b, c, d):
    pa = [_projected_uv(p) for p in (a, b, c, d)]
    _flat_triangle(mesh, [a, b, c], pa[:3])
    _flat_triangle(mesh, [a, c, d], [pa[0], pa[2], pa[3]])


def _orient_closed_components(mesh):
    triangles = []
    for points, material, uvs in mesh.faces:
        for j in range(1, len(points) - 1):
            triangles.append(
                (
                    [points[0], points[j], points[j + 1]],
                    material,
                    [uvs[0], uvs[j], uvs[j + 1]],
                )
            )

    def key(p):
        return tuple(round(v, 7) for v in p)

    edges = {}
    for i, (points, _, _) in enumerate(triangles):
        for a, b in zip(points, points[1:] + points[:1]):
            ka, kb = key(a), key(b)
            edge = tuple(sorted((ka, kb)))
            edges.setdefault(edge, []).append((i, ka < kb))
    if any(len(uses) != 2 for uses in edges.values()):
        raise ValueError("Every shell edge must have exactly two incident triangles")
    adjacency = [[] for _ in triangles]
    for uses in edges.values():
        (a, da), (b, db) = uses
        adjacency[a].append((b, da == db))
        adjacency[b].append((a, da == db))
    flips = {}
    components = []
    for seed in range(len(triangles)):
        if seed in flips:
            continue
        flips[seed] = False
        stack, component = [seed], []
        while stack:
            current = stack.pop()
            component.append(current)
            for other, must_differ in adjacency[current]:
                desired = flips[current] ^ must_differ
                if other in flips:
                    if flips[other] != desired:
                        raise ValueError(
                            "Shell cannot be consistently outward oriented"
                        )
                else:
                    flips[other] = desired
                    stack.append(other)
        components.append(component)
    oriented = []
    for component in components:
        volume = 0.0
        for index in component:
            points, material, uvs = triangles[index]
            if flips[index]:
                points, uvs = points[::-1], uvs[::-1]
            a, b, c = points
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
            triangles[index] = (points, material, uvs)
        invert = volume < 0
        for index in component:
            points, material, uvs = triangles[index]
            if invert:
                points, uvs = points[::-1], uvs[::-1]
            p0, p1, p2 = points
            ab = [p1[i] - p0[i] for i in range(3)]
            ac = [p2[i] - p0[i] for i in range(3)]
            n = (
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            )
            length = math.sqrt(sum(v * v for v in n))
            if length < 1e-10:
                raise ValueError("Degenerate shell triangle")
            normal = tuple(v / length for v in n)
            oriented.append((points, material, uvs, [normal] * 3))
    mesh.faces = [(p, m, uv) for p, m, uv, _ in oriented]
    mesh.face_normals = {i: n for i, (_, _, _, n) in enumerate(oriented)}


def _point(sx, sy, depth, floor_base=0):
    # Invert the source camera while retaining chosen depth and exact pixel centers.
    u = (sx - 64) / 64
    d = depth
    x = (d + u) / 2
    y = (d - u) / 2
    z = (224 + 32 * d - sy) / 78.383666
    return x, y, max(floor_base, z)


def _projected_uv(p):
    sx = 64 + 64 * (p[0] - p[1])
    sy = 224 + 32 * (p[0] + p[1]) - 78.383666 * p[2]
    return _pixel_uv(sx, sy)


def _profile(
    mesh, center, rings, sides=16, angle0=math.pi / 8, cap_bottom=True, cap_top=True
):
    rows = []
    for z, radius in rings:
        rows.append(
            [
                (
                    center[0] + radius * math.cos(angle0 + j * math.tau / sides),
                    center[1] + radius * math.sin(angle0 + j * math.tau / sides),
                    z,
                )
                for j in range(sides)
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            # Each band is a finite, closed-outward shell segment.
            quad = [a[j], a[k], b[k], b[j]]
            mesh.face(quad, KEY, [_projected_uv(p) for p in quad])
    if cap_bottom:
        mesh.face(rows[0][::-1], KEY, [_projected_uv(p) for p in rows[0][::-1]])
    if cap_top:
        mesh.face(rows[-1], KEY, [_projected_uv(p) for p in rows[-1]])
    return rows


def _blade(mesh, base_s, tip_s, base_width, tip_width, depth0, depth1, lean=0):
    # Three folded longitudinal ribs keep the blades volumetric and tapered.
    (bx, by), (tx, ty) = base_s, tip_s
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy) or 1
    nx, _ny = -dy / length, dx / length
    levels = (0, 0.28, 0.65, 1)
    widths = (base_width, base_width * 0.8, base_width * 0.44, 0.1)
    tip_depth = -0.42 + depth1
    rows = []
    root_shift = depth0 * 2.5
    for t, width in zip(levels, widths):
        sx, sy = bx + dx * t + root_shift * (1 - t), by + dy * t
        blend = t**1.25
        edge_sy = sy
        edge_root_depth = (edge_sy - 224 + 78.383666 * 0.57) / 32
        edge_depth = edge_root_depth * (1 - blend) + tip_depth * blend
        ridge_sy = sy - 1.1
        ridge_root_depth = (ridge_sy - 224 + 78.383666 * 0.57) / 32
        ridge_depth = ridge_root_depth * (1 - blend) + tip_depth * blend + lean * t
        rows.append(
            [
                _point(sx - nx * width, edge_sy, edge_depth),
                _point(sx, ridge_sy, ridge_depth),
                _point(sx + nx * width, edge_sy, edge_depth),
            ]
        )
    back = [
        [(p[0] + 0.002, p[1] + 0.002, p[2] + 0.001634) for p in row] for row in rows
    ]
    for j in range(len(rows) - 1):
        for wing in range(2):
            ps = [
                rows[j][wing],
                rows[j + 1][wing],
                rows[j + 1][wing + 1],
                rows[j][wing + 1],
            ]
            # Pixel-center camera projection preserves the source's own blade color.
            uvs = [_projected_uv(p) for p in ps]
            _flat_triangle(mesh, [ps[0], ps[1], ps[2]], [uvs[0], uvs[1], uvs[2]])
            _flat_triangle(mesh, [ps[0], ps[2], ps[3]], [uvs[0], uvs[2], uvs[3]])
            bp = [
                back[j][wing],
                back[j + 1][wing],
                back[j + 1][wing + 1],
                back[j][wing + 1],
            ]
            buv = [_projected_uv(p) for p in bp]
            _flat_triangle(mesh, [bp[2], bp[1], bp[0]], [buv[2], buv[1], buv[0]])
            _flat_triangle(mesh, [bp[3], bp[2], bp[0]], [buv[3], buv[2], buv[0]])
    # Close both long sides and the root/tip edges; this is a thin folded leaf shell.
    for j in range(len(rows) - 1):
        _closed_quad(mesh, rows[j + 1][0], rows[j][0], back[j][0], back[j + 1][0])
        _closed_quad(mesh, rows[j][2], rows[j + 1][2], back[j + 1][2], back[j][2])
    for wing in range(2):
        _closed_quad(
            mesh, rows[0][wing], rows[0][wing + 1], back[0][wing + 1], back[0][wing]
        )
        _closed_quad(
            mesh, rows[-1][wing], rows[-1][wing + 1], back[-1][wing + 1], back[-1][wing]
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_rpd7_71":
        return None
    # The sampled original atlas is retained at native resolution; all source
    # mapped UVs refer to its unshifted 128x256 grid.
    source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    wood = Image.new("RGBA", source.size, (96, 54, 29, 255))
    leaves = Image.new("RGBA", source.size, (67, 87, 47, 255))
    wood.alpha_composite(source)
    leaves.alpha_composite(source)
    images[KEY] = wood
    images[KEY + "_leaf"] = leaves
    mesh = Mesh()
    center = (-0.3865, -0.0895)
    # Wood stand and its projecting octagonal foot, fluted square-rounded shaft,
    # collar, broad rolled lip, real inner wall and soil surface.
    _profile(
        mesh,
        center,
        [
            (0, 0.16),
            (0.025, 0.18),
            (0.12, 0.165),
            (0.15, 0.14),
            (0.17, 0.14),
            (0.52, 0.14),
            (0.555, 0.15),
        ],
        12,
        cap_top=False,
    )
    lip = [
        (0.555, 0.15),
        (0.58, 0.18),
        (0.62, 0.18),
        (0.65, 0.15),
        (0.65, 0.12),
        (0.57, 0.112),
    ]
    _profile(mesh, center, lip, 12, cap_bottom=False, cap_top=False)
    # Soil/gravel forms the supported floor inside the open throat.
    soil = [
        (
            center[0] + 0.112 * math.cos(math.pi / 8 + j * math.tau / 12),
            center[1] + 0.112 * math.sin(math.pi / 8 + j * math.tau / 12),
            0.57,
        )
        for j in range(12)
    ]
    mesh.face(soil, KEY, [_projected_uv(p) for p in soil])
    # Source silhouette traces the distinct left, central spear and right blades.
    blades = [
        ((37, 162), (29, 125), 2.5, 1.0, -0.07, 0.02),
        ((39, 162), (34, 128), 2.8, 1.0, 0.02, 0.06),
        ((40, 161), (39, 118), 2.9, 0.8, 0.07, -0.02),
        ((42, 160), (48, 123), 3.2, 1.0, -0.04, 0.03),
        ((43, 160), (52, 115), 3.0, 0.9, 0.03, -0.02),
        ((44, 160), (55, 124), 2.7, 0.9, 0.06, -0.04),
        ((45, 161), (60, 128), 2.6, 0.7, -0.03, 0.05),
        ((39, 162), (32, 140), 2.0, 0.6, -0.08, 0.01),
        ((44, 160), (57, 140), 2.0, 0.5, 0.04, -0.06),
        ((40, 160), (30, 152), 2.4, 0.8, -0.02, 0.04),
        ((45, 160), (58, 150), 2.3, 0.7, 0.02, -0.05),
    ]
    first_leaf = len(mesh.faces)
    for b, t, bw, tw, d0, d1 in blades:
        _blade(mesh, b, t, bw * 1.45, tw * 1.35, d0, d1)
    for index in range(first_leaf, len(mesh.faces)):
        points, _, uvs = mesh.faces[index]
        mesh.faces[index] = points, KEY + "_leaf", uvs
    _orient_closed_components(mesh)
    return (
        mesh,
        "fluted open pedestal urn with gravel and eleven source-shaped folded leaf blades",
    )
