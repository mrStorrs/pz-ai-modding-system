"""Source-fitted finite MD-SKS stands and displayed swords."""

import math

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels


P = "mdsks_"
SURFACE_RISE = 34 * 2.4494896 / 96
SWORD_EXPOSURE = 1.10
NAMES = tuple(f"robin_decoration01_{i}" for i in range(4))

# Full-canvas pixel-center landmarks measured from the four restored 128x256 views.
SPECS = {
    NAMES[0]: {
        "corners": [(52.5, 138.5), (72.5, 130.5), (97.5, 139.5), (77.5, 149.5)],
        "axis": "E",
        "z": (1.43, 1.12),
        "upper": ((18.5, 121.5), (77.5, 94.5), 0.54),
        "lower": ((18.5, 141.5), (77.5, 116.5), 0.55),
        "post_u": 67.0,
        "post_top_v": 93.5,
        "backrail": False,
    },
    NAMES[1]: {
        "corners": [(10.5, 155.5), (39.5, 145.5), (69.5, 157.5), (39.5, 169.5)],
        "axis": "E",
        "z": (1.60, 1.22),
        "upper": ((8.5, 125.5), (68.5, 99.5), 0.57),
        "lower": ((8.5, 147.5), (91.5, 107.5), 0.58),
        "post_u": 45.0,
        "post_top_v": 92.5,
        "backrail": True,
        "rail_t": (0.0, 0.70),
    },
    NAMES[2]: {
        "corners": [(29.5, 140.5), (59.5, 130.5), (90.5, 139.5), (60.5, 151.5)],
        "axis": "S",
        "z": (1.43, 1.12),
        "upper": ((52.5, 93.5), (108.0, 126.5), 0.37),
        "lower": ((48.5, 115.5), (108.0, 146.5), 0.51),
        "post_u": 59.0,
        "post_top_v": 93.5,
        "backrail": False,
    },
    NAMES[3]: {
        "corners": [(58.5, 155.5), (87.5, 145.5), (116.5, 157.5), (86.5, 169.5)],
        "axis": "S",
        "z": (1.60, 1.22),
        "upper": ((56.5, 94.5), (117.5, 129.5), 0.48),
        "lower": ((32.5, 109.5), (118.5, 148.5), 0.49),
        "post_u": 77.0,
        "post_top_v": 92.5,
        "backrail": True,
        "rail_t": (0.28, 1.0),
    },
}


def _restore(values, image):
    full = Image.new("RGBA", (values[6], values[7]))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def _point(u, v, z):
    d = (u - 64.0) / 64.0
    s = (v - 224.0 + 78.383666 * z) / 32.0
    return ((s + d) * 0.5, (s - d) * 0.5, z)


def _volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        a = points[0]
        for i in range(1, len(points) - 1):
            b, c = points[i], points[i + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6.0
    return total


def _orient(mesh):
    if _volume(mesh) < 0:
        mesh.faces = [(p[::-1], m, uv[::-1]) for p, m, uv in mesh.faces]
    return mesh


def _rgba(rgb):
    return tuple(max(0, min(255, round(x))) for x in rgb) + (255,)


def _material_field(source, pixels):
    left = min(x for x, y in pixels)
    top = min(y for x, y in pixels)
    width = max(x for x, y in pixels) - left + 1
    height = max(y for x, y in pixels) - top + 1
    points = [(x - left, y - top) for x, y in pixels]
    out = Image.new("RGBA", (width, height))
    out.putdata(
        [
            source.getpixel((x + left, y + top))[:3] + (255,)
            for x, y in nearest_pixels(points, width, height)
        ]
    )
    return out


def _inside(point, polygon):
    x, y = point
    inside = False
    j = len(polygon) - 1
    for i, (xi, yi) in enumerate(polygon):
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _sample_source(source, x, y, tangent):
    # Pixel-center coordinates are floored exactly once to source texels.
    px, py = math.floor(x), math.floor(y)
    if 0 <= px < source.width and 0 <= py < source.height:
        c = source.getpixel((px, py))
        if c[3] > 140:
            return c[:3]
    for radius in (1, 2, 3, 4):
        for direction in (-1, 1):
            sx = math.floor(x + tangent[0] * radius * direction)
            sy = math.floor(y + tangent[1] * radius * direction)
            if 0 <= sx < source.width and 0 <= sy < source.height:
                c = source.getpixel((sx, sy))
                if c[3] > 140:
                    return c[:3]
    return (80, 57, 37)


def _sampled_strip(source, start, end, height=16, halfwidth=3.0):
    du, dv = end[0] - start[0], end[1] - start[1]
    length = math.hypot(du, dv)
    normal = (-dv / length, du / length)
    out = Image.new("RGBA", (96, height))
    for x in range(out.width):
        t = (x + 0.5) / out.width
        cu, cv = start[0] + du * t, start[1] + dv * t
        for y in range(height):
            across = ((y + 0.5) / height * 2 - 1) * halfwidth
            rgb = _sample_source(
                source, cu + normal[0] * across, cv + normal[1] * across, normal
            )
            out.putpixel(
                (x, y), _rgba(tuple(channel * SWORD_EXPOSURE for channel in rgb))
            )
    return out


def _add_box(mesh, center, half, material):
    cx, cy, cz = center
    hx, hy, hz = half
    part = Mesh()
    part.box(cx - hx, cx + hx, cy - hy, cy + hy, cz - hz, cz + hz, material)
    start = len(mesh.faces)
    mesh.add(_orient(part))
    return start, len(mesh.faces)


def _add_slab(mesh, corners, z0, z1, material, edge_material):
    top = [_point(u, v, z1)[:2] for u, v in corners]
    center = (sum(p[0] for p in top) / 4, sum(p[1] for p in top) / 4)
    top.sort(key=lambda p: math.atan2(p[1] - center[1], p[0] - center[0]))
    part = Mesh()
    part.face(
        [(x, y, z0) for x, y in top[::-1]],
        edge_material,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    part.face([(x, y, z1) for x, y in top], material, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i, a in enumerate(top):
        b = top[(i + 1) % len(top)]
        part.face(
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            edge_material,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    part = _orient(part)
    mesh.add(part)


def _add_beam(mesh, a, b, width, height, material):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length <= 1e-8:
        raise ValueError("zero-length support beam")
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    x0, y0, z0 = a
    x1, y1, z1 = b
    h = height / 2
    rings = [
        [
            (x0 + nx, y0 + ny, z0 - h),
            (x0 - nx, y0 - ny, z0 - h),
            (x0 - nx, y0 - ny, z0 + h),
            (x0 + nx, y0 + ny, z0 + h),
        ],
        [
            (x1 + nx, y1 + ny, z1 - h),
            (x1 - nx, y1 - ny, z1 - h),
            (x1 - nx, y1 - ny, z1 + h),
            (x1 + nx, y1 + ny, z1 + h),
        ],
    ]
    part = Mesh()
    part.face(rings[0][::-1], material)
    part.face(rings[1], material)
    for i in range(4):
        j = (i + 1) % 4
        part.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material)
    mesh.add(_orient(part))


def _add_tube(
    mesh, a, b, side_radius, z_radius, material, sides=10, taper=0.0, taper_start=False
):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length <= 1e-8:
        raise ValueError("zero-length sword axis")
    nx, ny = -dy / length, dx / length
    start, end = a, b
    cam_side = nx * 0.6123724357 + ny * 0.6123724357
    camera_theta = math.atan2(0.5, cam_side)

    def image_v(theta):
        delta = (theta - camera_theta + math.pi) % math.tau - math.pi
        return max(0.0, min(1.0, 0.5 + delta / 2.4))

    rows = []
    for t in (0.0, 1.0):
        center = [start[j] * (1 - t) + end[j] * t for j in range(3)]
        factor = 1.0 - taper * ((1 - t) if taper_start else t)
        rows.append(
            [
                (
                    center[0]
                    + nx * side_radius * factor * math.cos(i * math.tau / sides),
                    center[1]
                    + ny * side_radius * factor * math.cos(i * math.tau / sides),
                    center[2] + z_radius * factor * math.sin(i * math.tau / sides),
                )
                for i in range(sides)
            ]
        )
    part = Mesh()
    part.face(rows[0][::-1], material)
    part.face(rows[1], material)
    for i in range(sides):
        j = (i + 1) % sides
        part.face(
            [rows[0][i], rows[0][j], rows[1][j], rows[1][i]],
            material,
            [
                (0, image_v(i * math.tau / sides)),
                (0, image_v((i + 1) * math.tau / sides)),
                (1, image_v((i + 1) * math.tau / sides)),
                (1, image_v(i * math.tau / sides)),
            ],
        )
    mesh.add(_orient(part))


def _axis_uv(spec, line, z):
    (u0, v0), (u1, v1), _ = line
    return _point(u0, v0, z), _point(u1, v1, z)


def _make(name, props, values, image, images):
    spec = SPECS[name]
    source = _restore(values, image)
    wood_key = P + name + "_wood"
    timber_key = P + name + "_timber"
    if wood_key not in images:
        polygon = spec["corners"]
        base_pixels = []
        timber_pixels = []
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                if a < 160:
                    continue
                if (
                    _inside((x + 0.5, y + 0.5), polygon)
                    and r > 100
                    and g > 66
                    and r > g * 1.08
                    and g > b * 1.08
                ):
                    base_pixels.append((x, y))
                if (
                    abs(x + 0.5 - spec["post_u"]) <= 3
                    and spec["post_top_v"] + 8 < y < sum(p[1] for p in polygon) / 4 + 3
                    and 45 < r < 160
                    and 18 < g < 130
                    and 8 < b < 90
                    and r > g * 1.1
                    and g > b * 1.02
                ):
                    timber_pixels.append((x, y))
        images[wood_key] = _material_field(source, base_pixels)
        images[timber_key] = _material_field(source, timber_pixels)
    sword_keys = []
    for index, line in enumerate((spec["upper"], spec["lower"])):
        key = P + name + f"_sword{index}"
        if key not in images:
            images[key] = _sampled_strip(source, line[0], line[1], 16, 3.0)
        sword_keys.append(key)
    gold_key = P + name + "_gold_fittings"
    if gold_key not in images:
        a, b, fraction = spec["upper"]
        center = tuple(start + (end - start) * fraction for start, end in zip(a, b))
        brass = []
        for y in range(round(center[1]) - 9, round(center[1]) + 10):
            for x in range(round(center[0]) - 9, round(center[0]) + 10):
                red, green, blue, alpha = source.getpixel((x, y))
                if (
                    alpha > 180
                    and red > 100
                    and red > green > 1.55 * blue
                    and red < green * 1.8
                ):
                    brass.append((x, y))
        images[gold_key] = _material_field(source, brass)

    mesh = Mesh()
    _add_slab(
        mesh, spec["corners"], SURFACE_RISE, SURFACE_RISE + 0.034, wood_key, timber_key
    )
    mid_u, mid_v = (sum(p[i] for p in spec["corners"]) / 4 for i in range(2))
    inset = [
        (mid_u + (u - mid_u) * 0.92, mid_v + (v - mid_v) * 0.91)
        for u, v in spec["corners"]
    ]
    _add_slab(
        mesh, inset, SURFACE_RISE + 0.031, SURFACE_RISE + 0.050, wood_key, wood_key
    )
    base_top = SURFACE_RISE + 0.050
    c_v = sum(p[1] for p in spec["corners"]) / 4
    foot_xy = _point(spec["post_u"], c_v, base_top)
    _add_box(
        mesh,
        (foot_xy[0], foot_xy[1], base_top + 0.060),
        (0.075, 0.075, 0.065),
        timber_key,
    )
    top_z = base_top + (c_v - spec["post_top_v"]) / 78.383666
    depth = -0.07
    cam = (0.6123724357, 0.6123724357, 0.5)
    post_bottom = (foot_xy[0], foot_xy[1], base_top + 0.035)
    post_upper = (
        foot_xy[0] + cam[0] * depth,
        foot_xy[1] + cam[1] * depth,
        top_z + cam[2] * depth,
    )
    _add_beam(mesh, post_bottom, post_upper, 0.054, 0.054, timber_key)

    # The compact stand has a second short cradle; the taller one has the source-visible back rail.
    for line_idx, line in enumerate((spec["upper"], spec["lower"])):
        z = spec["z"][line_idx]
        a, b = _axis_uv(spec, line, z)
        if spec["backrail"] and line_idx == 1:
            t0, t1 = spec["rail_t"]
            lo = tuple(a[j] * (1 - t0) + b[j] * t0 for j in range(3))
            hi = tuple(a[j] * (1 - t1) + b[j] * t1 for j in range(3))
            low = (
                lo[0] + cam[0] * -0.16,
                lo[1] + cam[1] * -0.16,
                lo[2] - 0.16 + cam[2] * -0.16,
            )
            high = (
                hi[0] + cam[0] * -0.16,
                hi[1] + cam[1] * -0.16,
                hi[2] - 0.16 + cam[2] * -0.16,
            )
            _add_beam(mesh, low, high, 0.05, 0.145, timber_key)
        # Each wooden saddle meets the underside and cups the scabbard from both sides.
        support_t = max(
            0.08, min(0.92, (spec["post_u"] - line[0][0]) / (line[1][0] - line[0][0]))
        )
        c = tuple(a[j] * (1 - support_t) + b[j] * support_t for j in range(3))
        post_t = max(
            0.0,
            min(
                1.0, (c[2] - 0.043 - post_bottom[2]) / (post_upper[2] - post_bottom[2])
            ),
        )
        join = tuple(lo + (hi - lo) * post_t for lo, hi in zip(post_bottom, post_upper))
        center = (c[0], c[1], c[2] - 0.048)
        if math.hypot(join[0] - center[0], join[1] - center[1]) > 1e-5:
            _add_beam(mesh, join, center, 0.044, 0.041, timber_key)
        dx, dy = b[0] - a[0], b[1] - a[1]
        span = math.hypot(dx, dy)
        for direction in (-1, 1):
            px, py = direction * -dy / span, direction * dx / span
            edge = (center[0] + px * 0.035, center[1] + py * 0.035, center[2] + 0.010)
            prong = (center[0] + px * 0.045, center[1] + py * 0.045, center[2] + 0.060)
            _add_beam(mesh, center, edge, 0.050, 0.029, timber_key)
            _add_beam(mesh, edge, prong, 0.048, 0.033, timber_key)

    for index, line in enumerate((spec["upper"], spec["lower"])):
        z = spec["z"][index]
        a, b, guard_t = line
        start, end = _axis_uv(spec, line, z)
        g = tuple(start[j] * (1 - guard_t) + end[j] * guard_t for j in range(3))
        # Continuous finite body retains source-specific painted wrapping and decoration.
        _add_tube(
            mesh,
            start,
            end,
            0.030,
            0.036,
            sword_keys[index],
            sides=12,
            taper=0.62,
            taper_start=(spec["axis"] == "S"),
        )
        # Guard is a real flattened oval centered at the source-visible cross fitting.
        gd = 0.018
        ga = (
            g[0]
            - (end[0] - start[0])
            / math.hypot(end[0] - start[0], end[1] - start[1])
            * gd,
            g[1]
            - (end[1] - start[1])
            / math.hypot(end[0] - start[0], end[1] - start[1])
            * gd,
            g[2],
        )
        gb = (
            g[0]
            + (end[0] - start[0])
            / math.hypot(end[0] - start[0], end[1] - start[1])
            * gd,
            g[1]
            + (end[1] - start[1])
            / math.hypot(end[0] - start[0], end[1] - start[1])
            * gd,
            g[2],
        )
        _add_tube(mesh, ga, gb, 0.057, 0.048, gold_key, sides=10)
        # Finite end fittings echo the visible ferrule and pommel silhouettes.
        u = (end[0] - start[0]) / math.hypot(end[0] - start[0], end[1] - start[1])
        v = (end[1] - start[1]) / math.hypot(end[0] - start[0], end[1] - start[1])
        ferrule_a = (start[0] + u * 0.018, start[1] + v * 0.018, start[2])
        ferrule_b = (start[0] + u * 0.045, start[1] + v * 0.045, start[2])
        _add_tube(mesh, ferrule_a, ferrule_b, 0.039, 0.043, gold_key, sides=8)

    # Both installed stands share the MF-MCT counter; center the feet on its slats.
    dx, dy = {
        NAMES[0]: (-0.025, 0.045),
        NAMES[1]: (-0.065, 0),
        NAMES[2]: (0.045, -0.025),
        NAMES[3]: (0, -0.065),
    }[name]
    mesh = mesh.transformed(dx=dx, dy=dy, dz=32 * math.sqrt(6) / 96 - SURFACE_RISE)
    tris = mesh.triangles()
    if tris > 5000:
        raise ValueError(f"{name}: {tris} triangles exceeds budget")
    return (
        mesh,
        f"Two source-textured swords on a finite {('back-railed' if spec['backrail'] else 'compact')} wood stand; support base local z={32 * math.sqrt(6) / 96:.9f}.",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in SPECS:
        return None
    if (
        props.get("Surface") != "34"
        or "IsTableTop" not in props
        or "IsSurfaceOffset" not in props
    ):
        raise ValueError(f"unexpected placement properties for {name}")
    return _make(name, props, values, image, images)
