"""Source-matched, finite wall-hung toilet assembly for HavenFall."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {
    "HavenFall-bathroom-01_16": ("S", 0, 0.031, 0.000, 0.000),
    "HavenFall-bathroom-01_17": ("E", -90, 0.000, 0.055, 0.015),
    "HavenFall-bathroom-01_18": ("W", 90, 0.000, 0.876, 0.438),
    "HavenFall-bathroom-01_19": ("N", 180, 0.824, 0.000, 0.430),
}
K = 78.383666
SIDES = 20


def _median_color(canvas, predicate, fallback):
    pixels = [p[:3] for p in canvas.getdata() if p[3] >= 96 and predicate(p)]
    if not pixels:
        return fallback
    return tuple(int(statistics.median(p[c] for p in pixels)) for c in range(3))


def _source_canvas(values, image):
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Unexpected HavenFall source packing or canvas scale")
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image.convert("RGBA"), tuple(values[4:6]))
    return canvas


def _finish_images(name, canvas, images):
    if name in images:
        return

    def region(box, pred, fallback):
        crop = canvas.crop(box)
        return _median_color(crop, pred, fallback)

    # Source colors are baked with a bright tile light; undo the mean diffuse
    # factor so the native renderer does not wash out the observed ceramic.
    def lifted(rgb):
        return tuple(min(255, round(c / 0.82)) for c in rgb) + (255,)

    samples = {
        "porcelain": region(
            (18, 72, 120, 204),
            lambda p: min(p[:3]) > 148 and max(p[:3]) - min(p[:3]) < 60,
            (207, 209, 205),
        ),
        "inner": region(
            (40, 112, 111, 182),
            lambda p: 92 < sum(p[:3]) / 3 < 183 and max(p[:3]) - min(p[:3]) < 64,
            (150, 158, 153),
        ),
        "chrome": region(
            (24, 72, 112, 132),
            lambda p: 55 < sum(p[:3]) / 3 < 188 and max(p[:3]) - min(p[:3]) < 36,
            (126, 132, 130),
        ),
        "hose": region(
            (28, 85, 115, 191),
            lambda p: max(p[:3]) < 95 and max(p[:3]) - min(p[:3]) < 65,
            (56, 61, 59),
        ),
        "green": region(
            (26, 126, 111, 196),
            lambda p: 15 < p[1] < 125 and p[1] > p[0] * 1.25 and p[1] > p[2] * 0.9,
            (44, 100, 39),
        ),
        "orange": region(
            (2, 83, 85, 147),
            lambda p: p[0] > p[1] * 1.22 and p[1] > p[2] * 1.15 and p[0] > 85,
            (191, 93, 37),
        ),
        "debris": region((30, 145, 107, 199), lambda p: max(p[:3]) < 118, (70, 49, 35)),
    }
    # Keep the own-source finish per sprite so opposite-side color differences
    # stay tied to the exact observed facing.
    for key, rgb in samples.items():
        images[f"toilet_{name}_{key}"] = Image.new("RGBA", (8, 8), lifted(rgb))


def _body_texture(name, facing, canvas, images, side):
    key = f"toilet_{name}_source_{side}"
    if key in images:
        return key
    regions = {
        ("S", "front"): (61, 87, 117, 164),
        ("E", "front"): (7, 88, 99, 165),
        ("W", "back"): (12, 117, 65, 204),
        ("N", "back"): (58, 117, 114, 204),
    }
    box = regions[(facing, side)]
    selected = [
        p[:3]
        for y in range(box[1], box[3])
        for x in range(box[0], box[2])
        if (p := canvas.getpixel((x, y)))[3] >= 96 and max(p[:3]) - min(p[:3]) < 65
    ]
    base = (
        tuple(int(statistics.median(p[c] for p in selected)) for c in range(3))
        if selected
        else (190, 193, 188)
    )
    tex = Image.new("RGBA", (128, 256), base + (255,))
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            pixel = canvas.getpixel((x, y))
            if pixel[3] >= 96 and max(pixel[:3]) - min(pixel[:3]) < 65:
                tex.putpixel(
                    (x, y),
                    tuple(min(255, round(c / 0.83)) for c in pixel[:3]) + (255,),
                )
    images[key] = tex
    return key


def _ring(cx, cy, z, rx, ry, count=SIDES):
    return [
        (
            cx + rx * math.cos(math.tau * i / count),
            cy + ry * math.sin(math.tau * i / count),
            z,
        )
        for i in range(count)
    ]


def _bowl(mesh, porcelain, inner):
    cx, cy = 0.0, -0.02
    outer_profile = [
        (0.225, 0.245, 0.338),
        (0.272, 0.322, 0.372),
        (0.306, 0.367, 0.438),
        (0.331, 0.395, 0.525),
        (0.338, 0.401, 0.558),
    ]
    rows = [_ring(cx, cy, z, rx, ry) for rx, ry, z in outer_profile]
    mesh.face(rows[0][::-1], porcelain)
    for low, high in zip(rows, rows[1:]):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mesh.face([low[i], low[j], high[j], high[i]], porcelain)

    # The top annulus and tapered inner basin are a real open cavity.
    rim_inner = _ring(cx, cy, 0.558, 0.245, 0.305)
    rim_outer = rows[-1]
    for i in range(SIDES):
        j = (i + 1) % SIDES
        mesh.face([rim_outer[i], rim_outer[j], rim_inner[j], rim_inner[i]], porcelain)
    inner_top = rim_inner
    inner_mid = _ring(cx, cy, 0.465, 0.176, 0.224)
    inner_floor = _ring(cx, cy, 0.405, 0.104, 0.136)
    for upper, lower in ((inner_top, inner_mid), (inner_mid, inner_floor)):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mesh.face([upper[i], upper[j], lower[j], lower[i]], inner)
    mesh.face(inner_floor, inner)


def _tube(mesh, a, b, radius, material, sides=8):
    _tube_path(mesh, (a, b), (radius, radius), material, sides=sides)


def _tube_path(mesh, points, radii, material, sides=8):
    if len(points) < 2 or len(points) != len(radii):
        raise ValueError("A tube needs matching path points and radii")
    rings = []
    for i, point in enumerate(points):
        if i == 0:
            tangent = [points[1][j] - point[j] for j in range(3)]
        elif i == len(points) - 1:
            tangent = [point[j] - points[i - 1][j] for j in range(3)]
        else:
            tangent = [points[i + 1][j] - points[i - 1][j] for j in range(3)]
        length = math.sqrt(sum(q * q for q in tangent))
        tangent = [q / length for q in tangent]
        reference = (0.0, 0.0, 1.0) if abs(tangent[2]) < 0.82 else (1.0, 0.0, 0.0)
        u = (
            tangent[1] * reference[2] - tangent[2] * reference[1],
            tangent[2] * reference[0] - tangent[0] * reference[2],
            tangent[0] * reference[1] - tangent[1] * reference[0],
        )
        ulen = math.sqrt(sum(q * q for q in u))
        u = tuple(q / ulen for q in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rings.append(
            [
                tuple(
                    point[j]
                    + radii[i]
                    * (
                        u[j] * math.cos(math.tau * k / sides)
                        + v[j] * math.sin(math.tau * k / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j]], material)
            mesh.face([lower[i], upper[j], upper[i]], material)
    mesh.face(rings[-1], material)


def _tank(mesh, material, z0):
    x0, x1, front0, front1, y0, y1, z1 = -0.58, 0.58, -0.45, 0.45, -0.50, -0.35, 1.315
    rows = []
    for z, inset in (
        (z0, 0.028),
        (z0 + 0.045, 0.0),
        (z1 - 0.045, 0.0),
        (z1, 0.028),
        (z1 + 0.040, 0.028),
    ):
        xlo, xhi = x0 + inset, x1 - inset
        flo, fhi = front0 + inset, front1 - inset
        ylo, yhi = y0, y1
        r = 0.035
        rows.append(
            [
                (xlo + r, ylo, z),
                (xhi - r, ylo, z),
                (xhi, ylo + r, z),
                (fhi + r, yhi - r, z),
                (fhi - r, yhi, z),
                (flo + r, yhi, z),
                (flo - r, yhi - r, z),
                (xlo, ylo + r, z),
            ]
        )
    mesh.face(rows[0][::-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            face_material = (
                "tankfront" if i == 4 else "tankback" if i == 0 else material
            )
            mesh.face([lower[i], lower[j], upper[j], upper[i]], face_material)
    mesh.face(rows[-1], material)


def _ellipsoid_between(mesh, a, b, width, height, material, sides=12):
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mesh.ellipsoid(
        (a[0] + b[0]) / 2,
        (a[1] + b[1]) / 2,
        (a[2] + b[2]) / 2,
        length / 2,
        width,
        height,
        material,
        sides=sides,
        rings=5,
    )


def _scaled_normals(normals):
    if normals is None:
        return None
    out = []
    for nx, ny, nz in normals:
        q = (nx / 0.57, ny / 0.57, nz / 0.90)
        length = math.sqrt(sum(v * v for v in q))
        out.append(tuple(v / length for v in q))
    return out


def _fixture(name, facing, canvas, images):
    keys = {
        k: f"toilet_{name}_{k}"
        for k in ("porcelain", "inner", "chrome", "hose", "green", "orange", "debris")
    }
    _finish_images(name, canvas, images)
    m = Mesh()
    white, dark, metal, hose = (
        keys["porcelain"],
        keys["inner"],
        keys["chrome"],
        keys["hose"],
    )

    # Wall-supported ceramic tank/backplate. Its rear plane sits exactly on the
    # cardinal wall plane after the per-facing rotation below.
    tank_bottom = 0.31
    _tank(m, white, tank_bottom)

    if facing in ("S", "E"):
        _bowl(m, white, keys["inner"])
        m.ellipsoid(0.0, -0.37, 0.50, 0.16, 0.075, 0.12, white, sides=12, rings=5)
    # Drain/trap stub under the bowl meets the bowl underside and backplate.
    if facing in ("S", "E"):
        trap_bottom = {"S": 0.16, "E": 0.10}[facing]
        _tube_path(
            m,
            (
                (0.0, -0.065, trap_bottom),
                (0.0, -0.065, trap_bottom + 0.160),
                (0.0, -0.02, 0.360),
            ),
            (0.104, 0.089, 0.075),
            white,
            sides=12,
        )
    else:
        m.frustum(0.0, -0.40, 0.27, 0.104, 0.089, 0.160, white, sides=12)

    # Source-visible green bottle lying in the actual bowl cavity, with neck.
    if facing in ("S", "E"):
        _tube(
            m,
            (-0.140, -0.02, 0.570),
            (0.120, -0.02, 0.455),
            0.058,
            keys["green"],
            sides=12,
        )
        m.ellipsoid(
            -0.140, -0.02, 0.570, 0.060, 0.060, 0.052, keys["green"], sides=12, rings=5
        )
        m.ellipsoid(
            0.120, -0.02, 0.455, 0.058, 0.058, 0.050, keys["green"], sides=12, rings=5
        )
        _tube(
            m,
            (-0.140, -0.02, 0.570),
            (-0.205, -0.02, 0.612),
            0.024,
            keys["green"],
            sides=10,
        )
        m.ellipsoid(
            -0.205, -0.02, 0.612, 0.029, 0.029, 0.029, keys["green"], sides=10, rings=4
        )
        for cx, cy, z, rx, ry, rz in (
            (-0.075, 0.045, 0.426, 0.075, 0.034, 0.026),
            (0.110, -0.135, 0.424, 0.048, 0.042, 0.025),
            (-0.010, 0.105, 0.427, 0.043, 0.030, 0.022),
        ):
            m.ellipsoid(cx, cy, z, rx, ry, rz, keys["debris"], sides=10, rings=4)

    # Chrome flush valve: riser, escutcheon, cap, cross-bar and two end knobs.
    m.frustum(0.0, -0.305, 1.350, 0.082, 0.068, 0.028, metal, sides=12)
    _tube(m, (0.0, -0.305, 1.375), (0.0, -0.305, 1.595), 0.034, metal, sides=12)
    m.frustum(0.0, -0.305, 1.574, 0.076, 0.076, 0.026, metal, sides=14)
    _tube(m, (0.0, -0.305, 1.460), (0.0, -0.420, 1.460), 0.018, metal, sides=8)
    _tube(m, (-0.250, -0.420, 1.460), (0.250, -0.420, 1.460), 0.022, metal, sides=10)
    for x in (-0.255, 0.255):
        m.ellipsoid(x, -0.420, 1.460, 0.043, 0.043, 0.043, metal, sides=10, rings=5)

    # Flexible supply line follows the front edge into the bowl and is anchored
    # at both endpoints. Short overlapping capped pieces avoid open tube ends.
    path = [
        (0.420, -0.328, 1.205),
        (0.420, -0.315, 0.980),
        (0.400, -0.270, 0.780),
        (0.330, -0.210, 0.630),
        (0.260, -0.060, 0.555),
    ]
    if facing in ("S", "E"):
        _tube_path(m, path, (0.010, 0.010, 0.010, 0.010, 0.010), hose, sides=7)

    # Rear visible orange can, cap and small retaining foot. These are carried
    # by the tank lid and appear in the two observed rear-facing sprites.
    _ellipsoid_between(
        m, (0.170, -0.530, 1.270), (0.430, -0.530, 1.270), 0.052, 0.052, keys["orange"]
    )
    _tube(m, (0.155, -0.530, 1.270), (0.170, -0.530, 1.270), 0.044, metal, sides=10)
    for x in (0.170, 0.430):
        m.box(x - 0.022, x + 0.022, -0.548, -0.482, 1.245, 1.395, metal)

    # Rear-side hose run attached to the back of the ceramic tank.
    rear_path = [
        (0.460, -0.495, 1.235),
        (0.500, -0.495, 1.060),
        (0.520, -0.495, 0.835),
        (0.470, -0.495, 0.665),
    ]
    _tube_path(m, rear_path, (0.010, 0.010, 0.010, 0.010), hose, sides=7)

    # Fit the compact, shallow source profile while keeping the tank's rear
    # contact plane fixed to the cardinal wall.
    scaled = Mesh()
    xy_scale = 0.66 if facing in ("W", "N") else 0.57
    z_scale = 0.82 if facing in ("W", "N") else 0.90
    for face_index, (points, material, uv) in enumerate(m.faces):
        scaled.face(
            [
                (
                    xy_scale * x,
                    -0.50 + xy_scale * (y + 0.50),
                    1.355 + z_scale * (z - 1.355),
                )
                for x, y, z in points
            ],
            material,
            uv,
            _scaled_normals(m.face_normals.get(face_index)),
        )
    m = scaled

    # Trim any accidental unconnected tiny fittings out of the source budget.
    if m.triangles() > 5000:
        raise ValueError("Toilet exceeds 5,000 triangles")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing, degrees, dx, dy, dz = NAMES[name]
    expected_wall = {
        "S": "attachedN",
        "E": "attachedW",
        "W": "attachedE",
        "N": "attachedS",
    }[facing]
    if (
        props.get("Facing") != facing
        or props.get("GroupName") != "ESHF_flower_hanging"
        or props.get("CustomName") != "Toilet"
        or props.get("MoveType") != "WallObject"
        or expected_wall not in props
    ):
        raise ValueError("Toilet source identity or attachment properties changed")
    canvas = _source_canvas(values, image)
    mesh = _fixture(name, facing, canvas, images).transformed(
        degrees=degrees, dx=dx, dy=dy, dz=dz
    )
    white = f"toilet_{name}_porcelain"
    front = (
        _body_texture(name, facing, canvas, images, "front")
        if facing in ("S", "E")
        else white
    )
    back = (
        _body_texture(name, facing, canvas, images, "back")
        if facing in ("W", "N")
        else white
    )
    replaced = []
    for points, material, previous_uv in mesh.faces:
        if material == "tankfront":
            target = front
        elif material == "tankback":
            target = back
        else:
            replaced.append((points, material, previous_uv))
            continue
        uv = []
        for x, y, z in points:
            u = (64 + 64 * (x - y) - 0.5) / 127
            v = (224 + 32 * (x + y) - K * z - 0.5) / 255
            uv.append((min(1, max(0, u)), min(1, max(0, v))))
        replaced.append((points, target, uv))
    mesh.faces = replaced
    return (
        mesh,
        "HavenFall source-shaped wall toilet: closed ceramic tank and open bowl, mounted flush hardware, hose, bowl bottle/debris, rear can and supported trap",
    )
