"""Source-fitted yellow-striped fabric awnings for Constown."""

import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_03_13", "pineville_tiles_03_19"}
PREFIX = "constown_yellow_striped_canopy_"
ROOF_CORNERS = {
    "pineville_tiles_03_13": ((60, 1), (127, 41), (65, 81), (0, 41)),
    "pineville_tiles_03_19": ((67, 1), (0, 40), (65, 80), (127, 41)),
}
VALANCE_CONTOUR = {
    "pineville_tiles_03_13": (
        (0, 45),
        (4, 68),
        (8, 73),
        (12, 77),
        (16, 80),
        (20, 82),
        (24, 82),
        (28, 81),
        (32, 82),
        (36, 84),
        (40, 88),
        (44, 93),
        (48, 96),
        (52, 98),
        (56, 98),
        (60, 98),
        (64, 98),
        (65, 98),
    ),
    "pineville_tiles_03_19": (
        (127, 51),
        (124, 67),
        (120, 72),
        (116, 77),
        (112, 80),
        (108, 82),
        (104, 82),
        (100, 81),
        (96, 81),
        (92, 84),
        (88, 87),
        (84, 92),
        (80, 96),
        (76, 98),
        (72, 98),
        (68, 98),
        (65, 98),
    ),
}
BODY_OUTLINE = {
    name: tuple(ROOF_CORNERS[name][:3])
    + tuple(reversed(VALANCE_CONTOUR[name]))
    + (ROOF_CORNERS[name][3],)
    for name in NAMES
}
WALL = {"pineville_tiles_03_13": ("y", -0.5), "pineville_tiles_03_19": ("x", -0.5)}
FRONT_DEPTH = {"pineville_tiles_03_13": 0.45, "pineville_tiles_03_19": 0.45}
GRID_U, GRID_V = 8, 5


def inside_polygon(x, y, polygon):
    inside = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            inside = not inside
    return inside


def fabric_field(image, name):
    source = image.convert("RGBA").crop((0, 0, 128, 110))
    polygon = BODY_OUTLINE[name]
    samples = [
        (x, y)
        for y in range(source.height)
        for x in range(source.width)
        if inside_polygon(x + 0.5, y + 0.5, polygon)
        and source.getpixel((x, y))[3] >= 16
    ]
    if not samples:
        raise ValueError("No source fabric pixels inside canopy footprint")
    src_rgb = source.convert("RGB")
    field = Image.new("RGBA", source.size)
    dst = field.load()
    for y in range(source.height):
        for x in range(source.width):
            pix = source.getpixel((x, y))
            if inside_polygon(x + 0.5, y + 0.5, polygon):
                if pix[3] >= 16:
                    color = pix[:3]
                else:
                    sx, sy = min(
                        samples, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2
                    )
                    color = src_rgb.getpixel((sx, sy))
            else:
                color = (51, 45, 30)
            dst[x, y] = color + (255,)
    return field


def source_uv(point):
    return point[0] / 127, point[1] / 109


def mix(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


def point_on_source(point, name, side):
    u, v = point
    axis, fixed = WALL[name]
    if side == "back":
        if axis == "y":
            y = fixed
            x = (u - 64) / 64 + y
        else:
            x = fixed
            y = x - (u - 64) / 64
    else:
        depth = FRONT_DEPTH[name]
        if axis == "y":
            y = depth
            x = (u - 64) / 64 + y
        else:
            x = depth
            y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / 78.383666
    return x, y, z


def roof_grid(name):
    c = ROOF_CORNERS[name]
    grid = []
    for j in range(GRID_V + 1):
        t = j / GRID_V
        row = []
        for i in range(GRID_U + 1):
            s = i / GRID_U
            # The depth interpolation is explicitly fitted between the four real corners.
            back_world = mix(
                point_on_source(c[0], name, "back"),
                point_on_source(c[1], name, "back"),
                s,
            )
            front_world = mix(
                point_on_source(c[3], name, "front"),
                point_on_source(c[2], name, "front"),
                s,
            )
            p = mix(back_world, front_world, t)
            sag = 0.012 * math.sin(math.pi * s) * math.sin(math.pi * t)
            row.append((p[0], p[1], p[2] - sag))
        grid.append(row)
    return grid


def roof_shell(mesh, name, material, underside):
    grid = roof_grid(name)
    corners = [grid[0][0], grid[0][-1], grid[-1][-1], grid[-1][0]]
    area = sum(
        a[0] * b[1] - b[0] * a[1] for a, b in zip(corners, corners[1:] + corners[:1])
    )
    top_up = area > 0
    src = ROOF_CORNERS[name]
    for j in range(GRID_V):
        for i in range(GRID_U):
            ps = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            u0, u1 = i / GRID_U, (i + 1) / GRID_U
            v0, v1 = j / GRID_V, (j + 1) / GRID_V
            uv = []
            for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
                b = mix(src[0], src[1], u)
                f = mix(src[3], src[2], u)
                uv.append(source_uv(mix(b, f, v)))
            if not top_up:
                ps.reverse()
                uv.reverse()
            mesh.face(ps, material, uv)
    bottom = [[(p[0], p[1], p[2] - 0.018) for p in row] for row in grid]
    for j in range(GRID_V):
        for i in range(GRID_U):
            ps = [
                bottom[j][i],
                bottom[j + 1][i],
                bottom[j + 1][i + 1],
                bottom[j][i + 1],
            ]
            if not top_up:
                ps.reverse()
            mesh.face(ps, underside)
    perimeter = [grid[0][i] for i in range(GRID_U + 1)] + [
        grid[j][-1] for j in range(1, GRID_V + 1)
    ]
    perimeter += [grid[-1][i] for i in range(GRID_U - 1, -1, -1)] + [
        grid[j][0] for j in range(GRID_V - 1, 0, -1)
    ]
    if not top_up:
        perimeter.reverse()
    lower = [(p[0], p[1], p[2] - 0.018) for p in perimeter]
    for i in range(len(perimeter)):
        k = (i + 1) % len(perimeter)
        mesh.face((perimeter[i], lower[i], lower[k], perimeter[k]), underside)
    return grid


def add_box_beam(mesh, a, b, half_width, half_depth, material):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(c * c for c in axis))
    if length <= 1e-9:
        raise ValueError("zero-length canopy brace")
    direction = tuple(c / length for c in axis)
    ref = (0, 0, 1) if abs(direction[2]) < 0.9 else (0, 1, 0)
    side = (
        direction[1] * ref[2] - direction[2] * ref[1],
        direction[2] * ref[0] - direction[0] * ref[2],
        direction[0] * ref[1] - direction[1] * ref[0],
    )
    side_len = math.sqrt(sum(c * c for c in side))
    side = tuple(c / side_len for c in side)
    normal = (
        direction[1] * side[2] - direction[2] * side[1],
        direction[2] * side[0] - direction[0] * side[2],
        direction[0] * side[1] - direction[1] * side[0],
    )
    center = tuple((a[i] + b[i]) / 2 for i in range(3))
    ends = [
        tuple(center[i] - direction[i] * length / 2 for i in range(3)),
        tuple(center[i] + direction[i] * length / 2 for i in range(3)),
    ]
    vertices = []
    for p in ends:
        for s, n in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vertices.append(
                tuple(
                    p[i] + side[i] * half_width * s + normal[i] * half_depth * n
                    for i in range(3)
                )
            )
    a, b, c, d, e, f, g, h = vertices
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        mesh.face(face, material)


def face_outward(mesh, points, material, desired, uv=None):
    a, b, c = points[:3]
    ab, ac = tuple(b[i] - a[i] for i in range(3)), tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * desired[i] for i in range(3)) < 0:
        points = tuple(reversed(points))
        if uv is not None:
            uv = tuple(reversed(uv))
    mesh.face(points, material, uv)


def valance_bottom_v(name, source_u):
    contour = sorted(VALANCE_CONTOUR[name])
    if source_u <= contour[0][0]:
        return contour[0][1]
    if source_u >= contour[-1][0]:
        return contour[-1][1]
    for (x0, y0), (x1, y1) in zip(contour, contour[1:]):
        if x0 <= source_u <= x1:
            t = (source_u - x0) / (x1 - x0)
            return y0 * (1 - t) + y1 * t
    raise ValueError("Unable to fit valance edge")


def add_valance(mesh, name, fabric, underside):
    corners = ROOF_CORNERS[name]
    # Fit the hem to the sampled source silhouette at several points per stripe.
    front_a, front_b = corners[3], corners[2]
    n = 32
    top, bottom, back_top, back_bottom, uv_top, uv_bottom = [], [], [], [], [], []
    axis, _ = WALL[name]
    for i in range(n + 1):
        s = i / n
        src = mix(front_a, front_b, s)
        p = point_on_source(src, name, "front")
        bottom_v = valance_bottom_v(name, src[0])
        drop = max(0.02, (bottom_v - src[1]) / 78.383666)
        drop += 0.001 * math.sin(math.pi * 7 * s)
        front = list(p)
        rear = list(p)
        if axis == "y":
            front[1] += 0.008
            rear[1] -= 0.008
        else:
            front[0] += 0.008
            rear[0] -= 0.008
        q, qb = front.copy(), rear.copy()
        q[2] -= drop
        qb[2] -= drop
        top.append(tuple(front))
        bottom.append(tuple(q))
        back_top.append(tuple(rear))
        back_bottom.append(tuple(qb))
        uv_top.append(source_uv(src))
        uv_bottom.append(source_uv((src[0], bottom_v)))
    front_normal = (0, 1, 0) if axis == "y" else (1, 0, 0)
    back_normal = tuple(-v for v in front_normal)
    width_axis = tuple(top[-1][i] - top[0][i] for i in range(3))
    width_len = math.sqrt(sum(v * v for v in width_axis))
    width_axis = tuple(v / width_len for v in width_axis)
    left_normal = tuple(-v for v in width_axis)
    for i in range(n):
        front_ps = (top[i], top[i + 1], bottom[i + 1], bottom[i])
        front_uv = (uv_top[i], uv_top[i + 1], uv_bottom[i + 1], uv_bottom[i])
        back_ps = (back_top[i], back_bottom[i], back_bottom[i + 1], back_top[i + 1])
        back_uv = (uv_top[i], uv_bottom[i], uv_bottom[i + 1], uv_top[i + 1])
        face_outward(mesh, front_ps, fabric, front_normal, front_uv)
        face_outward(mesh, back_ps, fabric, back_normal, back_uv)
        face_outward(
            mesh,
            (top[i], top[i + 1], back_top[i + 1], back_top[i]),
            underside,
            (0, 0, 1),
        )
        face_outward(
            mesh,
            (bottom[i], back_bottom[i], back_bottom[i + 1], bottom[i + 1]),
            underside,
            (0, 0, -1),
        )
    right_normal = width_axis
    face_outward(
        mesh, (top[0], bottom[0], back_bottom[0], back_top[0]), underside, left_normal
    )
    face_outward(
        mesh,
        (top[-1], back_top[-1], back_bottom[-1], bottom[-1]),
        underside,
        right_normal,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = "S" if name.endswith("_13") else "E"
    if props.get("Facing") != expected:
        raise ValueError(f"Facing mismatch on {name}")
    key = PREFIX + name
    fabric_key, metal_key, underside_key = (
        key + "_fabric",
        key + "_metal",
        key + "_underside",
    )
    full = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    if fabric_key not in images:
        images[fabric_key] = fabric_field(full, name)
    if metal_key not in images:
        polygon = BODY_OUTLINE[name]
        metal = [
            full.getpixel((x, y))[:3]
            for y in range(110)
            for x in range(128)
            if full.getpixel((x, y))[3] > 32
            and not inside_polygon(x + 0.5, y + 0.5, polygon)
            and full.getpixel((x, y))[0] > 80
            and abs(full.getpixel((x, y))[0] - full.getpixel((x, y))[1]) < 30
            and abs(full.getpixel((x, y))[1] - full.getpixel((x, y))[2]) < 30
        ]
        metal_rgb = (
            tuple(round(sum(p[i] for p in metal) / len(metal)) for i in range(3))
            if metal
            else (154, 157, 151)
        )
        images[metal_key] = Image.new("RGBA", (8, 8), metal_rgb + (255,))
    if underside_key not in images:
        roof = ROOF_CORNERS[name]
        dark_fabric = [
            full.getpixel((x, y))[:3]
            for y in range(110)
            for x in range(128)
            if full.getpixel((x, y))[3] >= 128
            and inside_polygon(x + 0.5, y + 0.5, roof)
            and full.getpixel((x, y))[0]
            > full.getpixel((x, y))[1]
            > full.getpixel((x, y))[2]
            and 45 <= sum(full.getpixel((x, y))[:3]) / 3 <= 135
        ]
        underside_rgb = (
            tuple(
                round(sum(p[i] for p in dark_fabric) / len(dark_fabric))
                for i in range(3)
            )
            if dark_fabric
            else (74, 66, 43)
        )
        images[underside_key] = Image.new("RGBA", (8, 8), underside_rgb + (255,))

    mesh = Mesh()
    roof_shell(mesh, name, fabric_key, underside_key)
    add_valance(mesh, name, fabric_key, underside_key)

    # A source-sized pale seam/rail anchors the awning along the indicated wall.
    c = ROOF_CORNERS[name]
    back_a = point_on_source(c[0], name, "back")
    back_b = point_on_source(c[1], name, "back")
    rail_a, rail_b = list(back_a), list(back_b)
    axis, wall = WALL[name]
    if axis == "y":
        rail_a[1] = rail_b[1] = wall + 0.012
    else:
        rail_a[0] = rail_b[0] = wall + 0.012
    add_box_beam(mesh, tuple(rail_a), tuple(rail_b), 0.010, 0.008, metal_key)

    # The source reveals one near-side pair of slim metal arms below the roof.
    edge = 1
    back = point_on_source(c[edge], name, "back")
    front_src = c[2]
    front = point_on_source(front_src, name, "front")
    wall_low = list(back)
    wall_low[2] = 1.78
    attach = tuple(back[i] * 0.18 + front[i] * 0.82 for i in range(3))
    attach = (attach[0], attach[1], attach[2] - 0.014)
    upper = list(back)
    upper[2] = 1.98
    add_box_beam(mesh, tuple(wall_low), attach, 0.012, 0.009, metal_key)
    add_box_beam(mesh, tuple(upper), attach, 0.010, 0.008, metal_key)
    mount = list(back)
    mount[2] = 1.78
    add_box_beam(mesh, tuple(mount), tuple(upper), 0.015, 0.010, metal_key)
    description = "Source-fitted striped cloth canopy with physically thick sloped roof, hanging striped valance, wall rail, and near-side metal wall-bracket arms"
    return mesh, description
