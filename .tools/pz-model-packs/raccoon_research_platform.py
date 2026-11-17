"""Occupied research platform, with independently observed articulated poses."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "research_platform_"
NAMES = {f"shisan_otherfurniture_{i}" for i in (*range(32, 38), *range(40, 46))}


def flat(m, pts, key, uv=None):
    m.face(pts, key, uv or [(0.5, 0.5)] * len(pts))


def roundrect(x0, x1, y0, y1, r, n=4):
    out = []
    for x, y, t in (
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
        (x1 - r, y0 + r, 270),
    ):
        out.extend(
            (
                x + r * math.cos(math.radians(t + j * 90 / n)),
                y + r * math.sin(math.radians(t + j * 90 / n)),
            )
            for j in range(n + 1)
        )
    return out


def shell(m, rows, key, cap=True):
    if cap:
        flat(m, rows[0][::-1], key)
        flat(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            flat(m, [a[i], a[j], b[j], b[i]], key)


def slab(m, bounds, z0, z1, r, key):
    p = roundrect(*bounds, r)
    shell(m, [[(x, y, z0) for x, y in p], [(x, y, z1) for x, y in p]], key)


def tube_path(m, points, r, key, sides=6):
    for a, b in zip(points, points[1:]):
        m.segment(a, b, r, key, sides)


def rectrail(m, bounds, z, r, key):
    points = [(x, y, z) for x, y in roundrect(*bounds, 0.18)]
    tube_path(m, points + [points[0]], r, key, 6)


def ringbody(m, b0, b1, inner, z0, z1, key, inside):
    a = roundrect(*b0, 0.18)
    b = roundrect(*b1, 0.20)
    c = roundrect(*inner, 0.15)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        flat(
            m,
            [
                (a[i][0], a[i][1], z0),
                (a[j][0], a[j][1], z0),
                (b[j][0], b[j][1], z1),
                (b[i][0], b[i][1], z1),
            ],
            key,
        )
        flat(
            m,
            [
                (b[i][0], b[i][1], z1),
                (b[j][0], b[j][1], z1),
                (c[j][0], c[j][1], z1),
                (c[i][0], c[i][1], z1),
            ],
            key,
        )
        flat(
            m,
            [
                (c[i][0], c[i][1], z0),
                (c[i][0], c[i][1], z1),
                (c[j][0], c[j][1], z1),
                (c[j][0], c[j][1], z0),
            ],
            inside,
        )
        flat(
            m,
            [
                (a[i][0], a[i][1], z0),
                (c[i][0], c[i][1], z0),
                (c[j][0], c[j][1], z0),
                (a[j][0], a[j][1], z0),
            ],
            inside,
        )


def ell(m, p, r, key, sides=10, rings=6):
    m.ellipsoid(*p, *r, key, sides, rings)


def loft_y(m, rows, key, n=12):
    # Rows run foot-to-head along Y; reverse sections to keep outward surfaces.
    rings = [
        [
            (
                x + rx * math.cos(i * math.tau / n),
                y,
                z - rz * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        for x, y, z, rx, rz in rows
    ]
    shell(m, rings, key)


def uvimage(images, key, canvas, quad, size):
    if key not in images:
        tl, tr, br, bl = quad
        images[key] = canvas.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in (tl, bl, br, tr) for v in (p[0] + 220, p[1])),
            Image.Resampling.BICUBIC,
        )
        images[key].putalpha(255)
    return key


def source_canvas(source_art, nums):
    out = Image.new("RGBA", (600, 600))
    for i in nums:
        name = f"shisan_otherfurniture_{i}"
        v, im = source_art[name]
        j = i - nums[0]
        gx, gy = (j // 3, j % 3) if nums[0] == 32 else ((j // 2, j % 2))
        out.alpha_composite(im, (220 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5]))
    return out


def base(m, k):
    white, olive, black, metal, gray = (
        k["white"],
        k["olive"],
        k["black"],
        k["metal"],
        k["gray"],
    )
    outer = (-0.26, 1.11, -0.76, 2.56)
    inner = (-0.065, 0.915, -0.565, 2.365)
    slab(m, (-0.25, 1.10, -0.75, 2.55), 0, 0.135, 0.18, white)
    ringbody(
        m, (-0.25, 1.10, -0.75, 2.55), outer, inner, 0.06, 0.395, k["shellwhite"], gray
    )
    slab(m, inner, 0.135, 0.185, 0.145, black)
    slab(m, (0.205, 0.915, -0.565, 2.365), 0.185, 0.295, 0.14, gray)
    rectrail(m, (-0.11, 0.96, -0.61, 2.41), 0.406, 0.012, metal)
    rectrail(m, (-0.075, 0.925, -0.575, 2.375), 0.425, 0.012, olive)
    for y in (-0.41, 2.19):
        m.segment((-0.04, y, 0.335), (0.19, y, 0.335), 0.014, metal, 8)
    # Recessed longitudinal channel remains physically empty above its dark floor.
    m.box(0.15, 0.205, -0.50, 2.30, 0.185, 0.278, white)
    # Raised rounded bed shell and finite padded mattress.
    slab(m, (-0.105, 0.895, -0.12, 1.91), 0.727, 0.873, 0.14, white)
    slab(m, (-0.065, 0.855, -0.08, 1.87), 0.873, 0.918, 0.12, olive)
    slab(m, (-0.015, 0.805, -0.025, 1.815), 0.918, 0.947, 0.095, black)
    for x in (-0.11, 0.90):
        m.segment((x, 0.03, 0.902), (x, 1.70, 0.902), 0.018, metal, 8)
    # Source cantilever brackets, connecting bed to the low walkway.
    for y in (0.43, 1.15):
        a = [(0.38, y, 0.730), (0.57, y, 0.730), (0.93, y, 0.297), (0.77, y, 0.297)]
        b = [(x, yy + 0.085, z) for x, yy, z in a]
        flat(m, a[::-1], metal)
        flat(m, b, metal)
        for i in range(4):
            j = (i + 1) % 4
            flat(m, [a[i], a[j], b[j], b[i]], metal)
    m.box(0.10, 0.27, 0.05, 1.65, 0.58, 0.70, olive)
    for y in (0.08, 1.62):
        m.box(0.04, 0.37, y, y + 0.075, 0.57, 0.75, metal)
    # Head and foot casings differ: the head carries the long blank panel.
    for y0, y1 in ((-0.19, -0.07), (1.80, 1.96)):
        slab(m, (-0.12, 0.91, y0, y1), 0.72 if y0 < 0 else 0.83, 0.94, 0.055, white)
        if y0 > 0:
            for x in (-0.08, 0.77):
                m.box(x, x + 0.11, y0 + 0.015, y1, 0.65, 0.83, olive)
            m.box(0.035, 0.77, y0 + 0.05, y1 - 0.015, 0.70, 0.78, black)
        for x in (0.035, 0.72):
            m.box(x, x + 0.035, y0 - 0.006, y1 + 0.006, 0.70, 0.95, olive)
    m.box(-0.045, 0.81, -0.202, -0.188, 0.74, 0.845, white)
    tube_path(
        m,
        [
            (-0.105, -0.205, 0.73),
            (-0.105, -0.205, 0.97),
            (0.895, -0.205, 0.97),
            (0.895, -0.205, 0.73),
        ],
        0.016,
        olive,
        8,
    )
    # Two large turbine ports and the smaller white outer sockets at the foot.
    for x, r, key in (
        (0.085, 0.071, white),
        (0.37, 0.101, metal),
        (0.60, 0.101, metal),
        (0.95, 0.072, white),
    ):
        m.segment((x, 2.555, 0.245), (x, 2.625, 0.245), r, key, 16)
        m.segment((x, 2.625, 0.245), (x, 2.632, 0.245), r * 0.72, gray, 16)
        if r > 0.09:
            m.segment((x, 2.634, 0.245), (x, 2.64, 0.245), r * 0.40, metal, 12)
            for ang in (0, math.tau / 3, 2 * math.tau / 3):
                a = (x + 0.023 * math.cos(ang), 2.642, 0.245 + 0.023 * math.sin(ang))
                b = (
                    x + 0.079 * math.cos(ang + 0.5),
                    2.642,
                    0.245 + 0.079 * math.sin(ang + 0.5),
                )
                m.segment(a, b, 0.007, olive, 4)
    m.box(0.12, 0.65, 2.375, 2.49, 0.30, 0.427, olive)
    m.box(0.29, 0.47, 2.407, 2.477, 0.429, 0.436, white)


def patient(m, k, images, canvas, east=False):
    p = Mesh()
    skin = k["skin"]
    teal = k["teal"]
    cloth = k["cloth"]
    dark = k["darkskin"]
    # Anatomical contour sections preserve shoulders, rib cage, waist and pelvis.
    loft_y(
        p,
        [
            (0.49, 0.29, 1.010, 0.071, 0.042),
            (0.49, 0.38, 1.018, 0.159, 0.063),
            (0.49, 0.48, 1.021, 0.154, 0.071),
            (0.49, 0.63, 1.014, 0.124, 0.058),
            (0.49, 0.75, 1.008, 0.111, 0.051),
            (0.49, 0.87, 1.014, 0.145, 0.061),
            (0.49, 0.96, 1.002, 0.128, 0.048),
        ],
        skin,
    )
    loft_y(
        p,
        [
            (0.49, 0.365, 1.020, 0.163, 0.067),
            (0.49, 0.45, 1.025, 0.156, 0.074),
            (0.49, 0.54, 1.020, 0.143, 0.069),
        ],
        teal,
    )
    loft_y(
        p,
        [
            (0.49, 0.782, 1.017, 0.125, 0.058),
            (0.49, 0.88, 1.020, 0.149, 0.068),
            (0.49, 0.975, 1.004, 0.130, 0.055),
        ],
        teal,
    )
    ell(p, (0.49, 0.286, 1.026), (0.046, 0.057, 0.044), skin)
    # Elongated skull, chin, eyes and a source dark clinical mask.
    ell(p, (0.49, 0.194, 1.049), (0.080, 0.109, 0.072), skin, 12, 8)
    ell(p, (0.49, 0.132, 1.055), (0.068, 0.052, 0.058), skin)
    ell(p, (0.49, 0.247, 1.076), (0.058, 0.045, 0.041), skin)
    for x in (0.412, 0.568):
        ell(p, (x, 0.203, 1.047), (0.014, 0.022, 0.025), skin, 8, 4)
    ell(p, (0.49, 0.205, 1.112), (0.016, 0.024, 0.018), skin, 8, 4)
    ell(p, (0.49, 0.158, 1.101), (0.067, 0.047, 0.020), dark, 10, 4)
    for x in (0.46, 0.52):
        p.segment((x, 0.201, 1.112), (x, 0.216, 1.114), 0.004, k["black"], 4)
    # Arms angle outward at the elbows and return toward the hips.
    for sign in (-1, 1):
        x = 0.49 + sign * 0.145
        a = (x, 0.41, 1.020)
        b = (0.49 + sign * 0.205, 0.61, 0.998)
        c = (0.49 + sign * 0.185, 0.79, 0.985)

        def limb(a, b, r0, r1, key):
            dx, dy, dz = [b[i] - a[i] for i in range(3)]
            ll = math.sqrt(dx * dx + dy * dy + dz * dz)
            u = (dy / ll, -dx / ll, 0)
            u0 = math.sqrt(u[0] ** 2 + u[1] ** 2)
            u = tuple(v / u0 for v in u)
            v = (-dz * u[1] / ll, dz * u[0] / ll, (dx * u[1] - dy * u[0]) / ll)
            rows = []
            for t, r in ((0, r0), (0.18, r0 * 1.08), (0.70, (r0 + r1) * 0.5), (1, r1)):
                q = tuple(a[j] + t * (b[j] - a[j]) for j in range(3))
                rows.append(
                    [
                        tuple(
                            q[j]
                            + r
                            * (
                                u[j] * math.cos(i * math.tau / 10)
                                + v[j] * math.sin(i * math.tau / 10)
                            )
                            for j in range(3)
                        )
                        for i in range(10)
                    ]
                )
            # The chosen basis has u cross v pointing opposite the axis.
            shell(p, [r[::-1] for r in rows], key)

        limb(a, b, 0.039, 0.029, skin)
        ell(p, b, (0.031, 0.036, 0.027), skin, 8, 4)
        limb(b, c, 0.031, 0.020, skin)
        ell(p, (c[0], 0.815, 0.985), (0.027, 0.052, 0.018), skin, 8, 4)
        for j in range(3):
            p.segment(
                (c[0] + (j - 1) * 0.011, 0.840, 0.988),
                (c[0] + (j - 1) * 0.010, 0.872, 0.984),
                0.005,
                skin,
                5,
            )
        # Thigh, patella, calf and ankle retain the source narrowing and separation.
        x = 0.49 + sign * 0.079
        loft_y(
            p,
            [
                (x, 0.92, 1.010, 0.070, 0.055),
                (x, 0.99, 1.014, 0.075, 0.060),
                (x, 1.09, 1.014, 0.061, 0.052),
                (x, 1.18, 1.007, 0.045, 0.038),
                (x, 1.25, 1.003, 0.043, 0.033),
                (x, 1.34, 0.993, 0.051, 0.039),
                (x, 1.47, 0.984, 0.031, 0.026),
                (x, 1.54, 0.981, 0.026, 0.022),
            ],
            skin,
            10,
        )
        ell(p, (x, 1.18, 1.034), (0.043, 0.045, 0.029), skin, 8, 4)
        ell(p, (x, 1.55, 1.000), (0.034, 0.046, 0.038), skin, 10, 6)
        # Heel-to-toe loft lifts the toes above the pad rather than a standing foot.
        loft_y(
            p,
            [
                (x, 1.53, 0.980, 0.028, 0.025),
                (x, 1.58, 1.015, 0.036, 0.046),
                (x, 1.61, 1.063, 0.045, 0.035),
                (x, 1.63, 1.091, 0.046, 0.018),
            ],
            skin,
            10,
        )
        for j in range(4):
            ell(
                p,
                (x + (j - 1.5) * 0.019, 1.636, 1.097),
                (0.011, 0.015, 0.012),
                skin,
                6,
                4,
            )
        # Small original teal electrode patches on the upper calves.
        ell(p, (x, 1.27, 1.037), (0.036, 0.038, 0.004), cloth, 8, 4)
    # Harness straps are finite rails, following the torso rather than printed bones.
    for y in (0.435, 0.855):
        tube_path(
            p,
            [
                (0.34, y, 1.047),
                (0.40, y, 1.089),
                (0.49, y, 1.097),
                (0.58, y, 1.089),
                (0.64, y, 1.047),
            ],
            0.012,
            cloth,
            4,
        )
    for x in (0.40, 0.58):
        p.segment((x, 0.39, 1.073), (x, 0.54, 1.072), 0.009, cloth, 4)
    for aa, bb, cc in (
        ((0.31, 0.38, 1.035), (0.46, 0.52, 1.103), (0.66, 0.72, 1.035)),
        ((0.67, 0.38, 1.035), (0.52, 0.52, 1.103), (0.32, 0.72, 1.035)),
    ):
        tube_path(p, [aa, bb, cc], 0.009, cloth, 4)
    p.smooth({skin, dark, teal, cloth})
    if east:
        p = p.transformed(90, dx=1.74, dy=0.08)
    # Match the original clinical harness and skin finish on the finite anatomy.
    finish_patient(p, k, images, canvas, east)
    m.add(p)


def finish_patient(m, k, images, canvas, east):
    box = (22, 152, 146, 222) if east else (-17, 152, 102, 220)
    x0, y0, x1, y1 = box
    base = canvas.crop((x0 + 220, y0, x1 + 220, y1)).convert("RGB")
    keys = {k[a]: a for a in ("skin", "teal", "cloth", "darkskin")}
    newkeys = {}
    for old, a in keys.items():
        key = PREFIX + ("E" if east else "S") + "_patient_" + a
        if key not in images:
            im = base.copy()
            fallback = images[old].getpixel((0, 0))[:3]
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b = im.getpixel((x, y))
                    is_skin = r > 82 and r > g * 1.025 and r > b * 1.08
                    is_teal = g > 45 and g >= r * 0.98 and b > 45 and g < b * 1.6
                    keep = (
                        is_skin
                        if a == "skin"
                        else (is_teal if a in ("teal", "cloth") else max(r, g, b) < 100)
                    )
                    if not keep:
                        im.putpixel((x, y), fallback)
            images[key] = im.convert("RGBA")
        newkeys[old] = key
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat not in newkeys:
            continue
        uv = [
            (
                max(0, min(1, (64 * (x - y) + 64 - x0) / (x1 - x0 - 1))),
                max(
                    0, min(1, (224 + 32 * (x + y) - 78.383666 * z - y0) / (y1 - y0 - 1))
                ),
            )
            for x, y, z in ps
        ]
        m.faces[i] = (ps, newkeys[mat], uv)


def world(px, py, z):
    return (
        (py + px / 2 - 256 + 78.383666 * z) / 64,
        (py - px / 2 - 192 + 78.383666 * z) / 64,
        z,
    )


def panel(m, quad, z, key, frame, back, tilt=0.0):
    # Source-space corners are lifted into a finite planar display housing.
    tl, tr, br, bl = quad
    a = world(*tl, z)
    b = world(*tr, z)
    # Plane is determined by its horizontal top and the source lower-left corner.
    dx = tilt
    dy = dx - (bl[0] - tl[0]) / 64
    dz = (32 * (dx + dy) - (bl[1] - tl[1])) / 78.383666
    d = tuple(a[i] + (dx, dy, dz)[i] for i in range(3))
    c = tuple(b[i] + d[i] - a[i] for i in range(3))
    pts = [a, b, c, d]
    u = [b[i] - a[i] for i in range(3)]
    v = [d[i] - a[i] for i in range(3)]
    n = [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    ]
    nl = math.sqrt(sum(q * q for q in n))
    n = [q / nl for q in n]
    if n[0] + n[1] + n[2] * 0.816 < 0:
        pts = pts[::-1]
        n = [-q for q in n]
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    else:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    backs = [tuple(p[i] - 0.055 * n[i] for i in range(3)) for p in pts]
    flat(m, backs[::-1], back)
    flat(m, pts, key, uv)
    for i in range(4):
        j = (i + 1) % 4
        flat(m, [backs[i], backs[j], pts[j], pts[i]], frame)
        m.segment(pts[i], pts[j], 0.018, frame, 6)
    return tuple(sum(p[i] for p in pts) / 4 for i in range(3))


def nozzle(m, a, b, white, black):
    axis = [b[j] - a[j] for j in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = [
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    ]
    ll = math.sqrt(sum(q * q for q in u))
    u = [q / ll for q in u]
    v = [
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    ]
    depth = min(0.11, length * 0.75)
    bottom = [b[j] - depth * axis[j] for j in range(3)]

    def ring(p, r):
        return [
            tuple(
                p[j]
                + r
                * (
                    u[j] * math.cos(i * math.tau / 12)
                    + v[j] * math.sin(i * math.tau / 12)
                )
                for j in range(3)
            )
            for i in range(12)
        ]

    start = ring(a, 0.034)
    end = ring(b, 0.034)
    inner = ring(b, 0.024)
    base = ring(bottom, 0.024)
    flat(m, start[::-1], white)
    flat(m, base, black)
    for i in range(12):
        j = (i + 1) % 12
        flat(m, [start[i], start[j], end[j], end[i]], white)
        flat(m, [end[i], end[j], inner[j], inner[i]], white)
        flat(m, [inner[i], inner[j], base[j], base[i]], black)


def device(m, k, screen_pts, kind):
    white, black, metal = k["white"], k["black"], k["metal"]
    pts = [world(x, y, z) for x, y, z in screen_pts]
    # White armor sleeves alternate with exposed black shafts and ball joints.
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        key = white if j % 2 == 0 else black
        if kind == "nozzle" and j == len(pts) - 2:
            nozzle(m, a, b, white, black)
        else:
            m.segment(a, b, 0.023 if j < 2 else 0.034, key, 10)
        ell(m, a, (0.036, 0.036, 0.036), metal, 8, 4)
        if j < 3:
            length = math.dist(a, b)
            for t0, t1 in ((0.02, 0.12), (0.80, 0.91)):
                aa = tuple(a[i] + t0 * (b[i] - a[i]) for i in range(3))
                bb = tuple(a[i] + t1 * (b[i] - a[i]) for i in range(3))
                m.segment(aa, bb, 0.035, white, 8)
    tip = pts[-1]
    if kind != "nozzle":
        ell(m, tip, (0.042, 0.040, 0.042), white, 8, 4)
    return pts


def hardware(m, k, east, images, canvas, opposite=None):
    white, black, metal, olive = k["white"], k["black"], k["metal"], k["olive"]
    if not east:
        panels = [
            ([(-67, 184), (-19, 136), (-28, 177), (-76, 225)], 1.79, "foot"),
            ([(9, 138), (65, 110), (59, 132), (3, 160)], 1.774, "main"),
        ]
    else:
        panels = [
            ([(-32, 106), (60, 96), (55, 136), (-37, 146)], 1.99, "foot"),
            ([(65, 119), (132, 134), (136, 156), (69, 141)], 1.92, "main"),
        ]
    for quad, z, label in panels:
        key = PREFIX + ("E" if east else "S") + "_" + label
        if east and label == "main":
            uvimage(
                images,
                key,
                opposite,
                [(9, 138), (65, 110), (59, 132), (3, 160)],
                (96, 48),
            )
        else:
            uvimage(images, key, canvas, quad, (112 if label == "foot" else 96, 48))
        if east and label == "foot":
            replacement = uvimage(
                images,
                PREFIX + "S_recovered_foot",
                opposite,
                [(-67, 184), (-19, 136), (-28, 177), (-76, 225)],
                (112, 48),
            )
            im = images[key]
            for yy in range(48):
                v = yy / 47
                for xx in range(112):
                    u = xx / 111
                    px = (1 - v) * ((1 - u) * quad[0][0] + u * quad[1][0]) + v * (
                        (1 - u) * quad[3][0] + u * quad[2][0]
                    )
                    py = (1 - v) * ((1 - u) * quad[0][1] + u * quad[1][1]) + v * (
                        (1 - u) * quad[3][1] + u * quad[2][1]
                    )
                    if 23 < px < 46 and 108 < py < 144:
                        im.putpixel((xx, yy), images[replacement].getpixel((xx, yy)))
        center = panel(m, quad, z, key, olive, metal, tilt=-0.025)
        # The back of each housing carries a real yoke and depth-bearing socket.
        a = (center[0] - 0.06, center[1] - 0.06, center[2])
        b = (a[0], a[1], a[2] - 0.17)
        m.segment(a, b, 0.026, metal, 8)
    if not east:
        device(
            m,
            k,
            [
                (-51, 70, 2.74),
                (-51, 91, 2.472),
                (-51, 123, 2.064),
                (-51, 140, 1.847),
                (-62, 169, 1.62),
            ],
            "nozzle",
        )
        device(
            m,
            k,
            [
                (30, 11, 3.15),
                (30, 38, 2.805),
                (30, 75, 2.333),
                (30, 95, 2.078),
                (21, 110, 1.90),
                (13, 124, 1.79),
            ],
            "nozzle",
        )
        foot = world(68, 105, 2.001)
        top = world(68, 11, 3.20)
        arm = [
            (93, 25, 3.00),
            (100, 43, 2.79),
            (100, 58, 2.60),
            (92, 69, 2.47),
            (95, 88, 2.24),
            (99, 105, 2.02),
        ]
        ringbase = (134, 164, 1.48)
        ringtop = (157, 83, 2.48)
        ringchain = [
            (157, 83, 2.48),
            (151, 101, 2.25),
            (154, 119, 2.02),
            (149, 141, 1.76),
            (148, 156, 1.55),
        ]
    else:
        device(
            m,
            k,
            [
                (7, 8, 3.20),
                (7, 30, 2.919),
                (7, 61, 2.524),
                (7, 81, 2.268),
                (0, 90, 2.10),
                (-1, 99, 2.035),
            ],
            "nozzle",
        )
        device(
            m,
            k,
            [
                (103, 10, 3.26),
                (103, 36, 2.928),
                (103, 73, 2.456),
                (103, 93, 2.201),
                (97, 96, 2.10),
                (99, 111, 1.98),
            ],
            "nozzle",
        )
        top = world(112, 8, 3.32)
        foot = world(112, 131, 1.75)
        arm = [
            (189, 77, 2.81),
            (183, 91, 2.65),
            (183, 112, 2.38),
            (187, 126, 2.20),
            (181, 145, 1.98),
            (177, 156, 1.84),
        ]
        ringbase = (45, 192, 1.38)
        ringchain = [
            (33, 123, 2.24),
            (37, 137, 2.05),
            (32, 157, 1.80),
            (35, 171, 1.60),
            (45, 192, 1.38),
        ]
    m.segment(top, foot, 0.030, white, 12)
    m.segment(
        (foot[0], foot[1], foot[2] + 0.07),
        (foot[0], foot[1], foot[2] - 0.07),
        0.063,
        white,
        12,
    )
    ell(m, foot, (0.085, 0.07, 0.065), black, 12, 6)
    collar = Mesh()
    slab(collar, (-0.10, 0.10, -0.08, 0.08), -0.07, 0.075, 0.025, white)
    collar = collar.transformed(dx=foot[0], dy=foot[1], dz=foot[2])
    source_finish(
        collar,
        canvas,
        images,
        PREFIX + ("E" if east else "S") + "_gripperhead",
        (101, 123, 125, 147) if east else (57, 94, 80, 116),
        white,
    )
    m.add(collar)
    # Two distinct prongs form the central manipulator, with an open gap.
    for sign in (-1, 1):
        a = (foot[0] + sign * 0.045, foot[1], foot[2] - 0.04)
        b = (
            foot[0] + sign * 0.115,
            foot[1] + 0.015,
            foot[2] - (0.35 if east else 0.27),
        )
        c = (foot[0] + sign * 0.16, foot[1] + 0.03, foot[2] - (0.57 if east else 0.42))
        m.segment(a, b, 0.025, white, 8)
        ell(m, b, (0.034, 0.034, 0.034), metal, 8, 4)
        mid = tuple(b[j] + 0.65 * (c[j] - b[j]) for j in range(3))
        m.segment(b, mid, 0.021, white, 8)
        m.segment(mid, c, 0.012, black, 6)
    # Source horizontal boom links the central pole to the foreground scanner.
    r = world(*ringchain[2])
    a = (foot[0], foot[1], foot[2] - 0.09)
    mid = ((a[0] + r[0]) * 0.5, (a[1] + r[1]) * 0.5, max(a[2], r[2]) + 0.06)
    for aa, bb in ((a, mid), (mid, r)):
        m.segment(aa, bb, 0.035, white, 10)
    ell(m, mid, (0.06, 0.05, 0.025), metal, 10, 4)
    device(m, k, arm, "blade")
    q = world(*arm[-1])
    head = world(*arm[0])
    housing = Mesh()
    slab(housing, (-0.082, 0.082, -0.065, 0.065), -0.075, 0.10, 0.020, white)
    for xx in (-0.05, 0.015):
        housing.box(xx, xx + 0.032, -0.07, -0.064, -0.025, 0.055, metal)
    housing = housing.transformed(0, dx=head[0], dy=head[1], dz=head[2])
    source_finish(
        housing,
        canvas,
        images,
        PREFIX + ("E" if east else "S") + "_bladehead",
        (174, 68, 199, 102) if east else (82, 14, 106, 43),
        white,
    )
    m.add(housing)
    for aa, bb in zip(arm[1:], arm[2:]):
        a = world(*aa)
        b = world(*bb)
        for side in (-1, 1):
            m.segment(
                (a[0] + side * 0.025, a[1], a[2]),
                (b[0] + side * 0.025, b[1], b[2]),
                0.009,
                metal,
                6,
            )
    # Flattened scanning blade has a real tapered cross-section.
    blade = Mesh()
    loft_y(
        blade,
        [
            (0, -0.50, 0, 0.008, 0.004),
            (0, -0.25, 0.018, 0.075, 0.014),
            (0, 0.05, 0.025, 0.11, 0.019),
            (0, 0.53, 0.005, 0.018, 0.006),
        ],
        white,
        8,
    )
    blade = blade.transformed(-90 if east else -115, dx=q[0], dy=q[1], dz=q[2] - 0.035)
    m.add(blade)
    device(m, k, ringchain, "ring")
    # Angular scanner housing and alternating black bearing drums match the art.
    tiptop = world(*ringchain[0])
    body = Mesh()
    slab(body, (-0.10, 0.10, -0.09, 0.09), -0.15, 0.12, 0.025, white)
    body.box(-0.045, 0.045, -0.072, -0.066, -0.06, 0.06, metal)
    body = body.transformed(0, dx=tiptop[0], dy=tiptop[1], dz=tiptop[2])
    source_finish(
        body,
        canvas,
        images,
        PREFIX + ("E" if east else "S") + "_scannerhead",
        (21, 108, 51, 145) if east else (140, 72, 169, 109),
        white,
    )
    m.add(body)
    for item in (ringchain[1], ringchain[3]):
        a = world(*item)
        axis0 = (a[0] - 0.046, a[1], a[2])
        axis1 = (a[0] + 0.046, a[1], a[2])
        m.segment(axis0, axis1, 0.065, black, 12)
        m.segment(
            (a[0] - 0.051, a[1], a[2]), (a[0] - 0.047, a[1], a[2]), 0.045, metal, 12
        )
    for aa, bb in zip(ringchain[1:], ringchain[2:]):
        a = world(*aa)
        b = world(*bb)
        for side in (-1, 1):
            m.segment(
                (a[0] + side * 0.026, a[1], a[2]),
                (b[0] + side * 0.026, b[1], b[2]),
                0.008,
                metal,
                6,
            )
    center = world(*ringbase)
    axis = (1, 0, 0) if not east else (2**-0.5, 2**-0.5, 0)
    end = world(*ringchain[-1])
    if not east:
        m.segment(end, center, 0.042, metal, 10)
    # Scanner ring is an actual annulus with three broad radial white fins.
    rr = 0.175 if not east else 0.13
    tt = 0.031
    u = (0, 1, 0) if not east else (2**-0.5, -(2**-0.5), 0)
    v = (0, 0, 1)
    rows = []
    for i in range(20):
        t = i * math.tau / 20
        rows.append(
            [
                tuple(
                    center[j]
                    + (rr + tt * math.cos(a)) * math.cos(t) * u[j]
                    + (rr + tt * math.cos(a)) * math.sin(t) * v[j]
                    + tt * math.sin(a) * axis[j]
                    for j in range(3)
                )
                for a in [k0 * math.tau / 6 for k0 in range(6)]
            ]
        )
    for i in range(20):
        for j in range(6):
            flat(
                m,
                [
                    rows[i][j],
                    rows[(i + 1) % 20][j],
                    rows[(i + 1) % 20][(j + 1) % 6],
                    rows[i][(j + 1) % 6],
                ],
                metal,
            )
    m.segment(
        tuple(center[j] - 0.045 * axis[j] for j in range(3)),
        tuple(center[j] + 0.080 * axis[j] for j in range(3)),
        0.115,
        k["darkmetal"],
        20,
    )
    m.segment(
        tuple(center[j] + 0.081 * axis[j] for j in range(3)),
        tuple(center[j] + 0.105 * axis[j] for j in range(3)),
        0.036,
        metal,
        12,
    )
    for theta in (0.2, 2.3, 4.4):
        p = tuple(
            center[j]
            + 0.081 * math.cos(theta) * u[j]
            + 0.081 * math.sin(theta) * v[j]
            + 0.083 * axis[j]
            for j in range(3)
        )
        m.segment(p, tuple(p[j] + 0.010 * axis[j] for j in range(3)), 0.012, metal, 8)
    for fi, angle in enumerate((0.10, 1.28, 4.24) if not east else (0.68, 2.43, 4.71)):
        reach = (0.42, 0.52, 0.49)[fi] if not east else (0.50 if fi == 2 else 0.46)
        section = [
            (0.08, -0.058),
            (reach - 0.15, -0.073),
            (reach, -0.035),
            (reach - 0.01, 0.035),
            (0.11, 0.060),
        ]
        inner = [
            (0.17, -0.014),
            (reach - 0.14, -0.021),
            (reach - 0.07, -0.010),
            (reach - 0.08, 0.015),
            (0.18, 0.018),
        ]

        def polygon(points, depth):
            result = []
            for distance, width in points:
                radial = distance * math.cos(angle) - width * math.sin(angle)
                vertical = distance * math.sin(angle) + width * math.cos(angle)
                result.append(
                    tuple(
                        center[j] + radial * u[j] + vertical * v[j] + depth * axis[j]
                        for j in range(3)
                    )
                )
            return result

        outer_front = polygon(section, 0.028)
        outer_back = polygon(section, -0.028)
        inner_front = polygon(inner, 0.028)
        inner_back = polygon(inner, -0.028)
        # Each white fin surrounds an actual open slot with dark recessed walls.
        for i in range(5):
            j = (i + 1) % 5
            flat(
                m,
                [outer_front[i], outer_front[j], inner_front[j], inner_front[i]],
                white,
            )
            flat(m, [outer_back[j], outer_back[i], inner_back[i], inner_back[j]], white)
            flat(
                m, [outer_back[i], outer_back[j], outer_front[j], outer_front[i]], white
            )
            flat(
                m, [inner_back[j], inner_back[i], inner_front[i], inner_front[j]], black
            )


def source_finish(m, canvas, images, key, box, fallback):
    x0, y0, x1, y1 = box
    if key not in images:
        im = canvas.crop((x0 + 220, y0, x1 + 220, y1)).convert("RGBA")
        rgb = images[fallback].getpixel((0, 0))
        for y in range(im.height):
            for x in range(im.width):
                if im.getpixel((x, y))[3] < 128:
                    im.putpixel((x, y), rgb)
        im.putalpha(255)
        images[key] = im
    for i, (ps, mat, uv) in enumerate(m.faces):
        m.faces[i] = (
            ps,
            key,
            [
                (
                    max(0, min(1, (64 * (x - y) + 64 - x0) / (x1 - x0 - 1))),
                    max(
                        0,
                        min(
                            1, (224 + 32 * (x + y) - 78.383666 * z - y0) / (y1 - y0 - 1)
                        ),
                    ),
                )
                for x, y, z in ps
            ],
        )


def decal(m, points, key, edge):
    a, b, c = points[:3]
    u = [b[j] - a[j] for j in range(3)]
    v = [c[j] - a[j] for j in range(3)]
    n = [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    ]
    ll = math.sqrt(sum(q * q for q in n))
    n = [q / ll for q in n]
    back = [tuple(p[j] - 0.002 * n[j] for j in range(3)) for p in points]
    flat(m, points, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    flat(m, back[::-1], edge)
    for i in range(4):
        j = (i + 1) % 4
        flat(m, [back[i], back[j], points[j], points[i]], edge)


def affine_east(m):
    out = Mesh()
    for ps, key, uv in m.faces:
        out.face(
            [(1.6364375 - 0.969375 * y, -0.02892 + 1.0904 * x, z) for x, y, z in ps],
            key,
            uv,
        )
    return out


def console(m, k, images, canvas, east=False):
    white, olive, metal, black = k["white"], k["olive"], k["metal"], k["black"]
    if not east:
        slab(m, (0.86, 1.08, -0.065, 0.24), 0.45, 0.94, 0.035, white)
        m.box(1.0, 1.08, -0.15, -0.04, 0.29, 0.65, white)
        m.box(0.89, 1.06, 0.19, 0.24, 0.63, 0.82, olive)
        front = [
            (1.081, 0.15, 0.85),
            (1.081, -0.03, 0.85),
            (1.081, -0.03, 0.48),
            (1.081, 0.15, 0.48),
        ]
        quad = [(123, 196), (135, 190), (135, 219), (123, 225)]
        for y in (0.20, 0.25, 0.30):
            m.segment((0.95, y, 0.865), (0.95, y, 0.91), 0.013, k["orange"], 6)
        m.box(0.93, 1.00, 0.16, 0.34, 0.815, 0.865, olive)
    else:
        slab(m, (1.42, 1.76, 0.86, 1.06), 0.41, 0.91, 0.03, white)
        m.box(1.43, 1.55, 1.0, 1.10, 0.29, 0.65, white)
        m.box(1.33, 1.48, 0.90, 0.98, 0.61, 0.80, olive)
        front = [
            (1.47, 1.061, 0.84),
            (1.67, 1.061, 0.84),
            (1.67, 1.061, 0.49),
            (1.47, 1.061, 0.49),
        ]
        quad = [(91, 239), (104, 245), (104, 272), (91, 266)]
        for x in (1.23, 1.28, 1.33):
            m.segment((x, 0.89, 0.83), (x, 0.89, 0.89), 0.013, k["orange"], 6)
        m.box(1.19, 1.37, 0.865, 0.93, 0.78, 0.83, olive)
        led = uvimage(
            images,
            PREFIX + "head_led",
            canvas,
            [(111, 238), (135, 248), (133, 263), (110, 253)],
            (40, 16),
        )
        # The source readout faces the long foreground side, beside the head frame.
        m.box(1.70, 2.08, 0.94, 1.00, 0.76, 0.95, olive)
        decal(
            m,
            [
                (1.70, 1.001, 0.94),
                (2.08, 1.001, 0.94),
                (2.08, 1.001, 0.76),
                (1.70, 1.001, 0.76),
            ],
            led,
            olive,
        )
    key = uvimage(
        images, PREFIX + ("E" if east else "S") + "_console", canvas, quad, (16, 32)
    )
    decal(m, front, key, white)


def fix_outward(mesh):
    # Orient each independently modeled closed component by shared-edge adjacency.
    edge_faces = {}
    adj = [set() for _ in mesh.faces]

    def pt(p):
        return tuple(round(q, 7) for q in p)

    for i, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            edge_faces.setdefault(tuple(sorted((pt(a), pt(b)))), []).append(i)
    for ids in edge_faces.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(mesh.faces)):
        if start in seen:
            continue
        ids = []
        stack = [start]
        seen.add(start)
        while stack:
            i = stack.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    stack.append(j)
        volume = 0
        for i in ids:
            ps, _, _ = mesh.faces[i]
            for j in range(1, len(ps) - 1):
                a, b, c = ps[0], ps[j], ps[j + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if volume < 0:
            for i in ids:
                ps, key, uv = mesh.faces[i]
                mesh.faces[i] = (ps[::-1], key, uv[::-1])
    return mesh


def whole(east, images, source_art):
    palettes = {
        "white": (223, 225, 210),
        "olive": (138, 153, 119),
        "black": (9, 12, 13),
        "metal": (155, 164, 160),
        "gray": (112, 122, 128),
        "skin": (212, 186, 160),
        "darkskin": (65, 78, 71),
        "teal": (66, 117, 111),
        "cloth": (129, 165, 154),
        "orange": (240, 143, 32),
        "shellwhite": (232, 234, 219),
        "darkmetal": (63, 73, 73),
    }
    k = {a: PREFIX + a for a in palettes}
    for a, rgb in palettes.items():
        if k[a] not in images:
            images[k[a]] = Image.new("RGBA", (4, 4), rgb + (255,))
    m = Mesh()
    base(m, k)
    if east:
        m = affine_east(m)
    canvas = source_canvas(
        source_art, list(range(40, 46)) if east else list(range(32, 38))
    )
    patient(m, k, images, canvas, east)
    hardware(
        m,
        k,
        east,
        images,
        canvas,
        source_canvas(source_art, list(range(32, 38))) if east else None,
    )
    console(m, k, images, canvas, east)
    fix_outward(m)
    m.face_normals = {}
    m.smooth(
        {key for ps, key, uv in m.faces if "_patient_" in key or key == k["shellwhite"]}
    )
    # Clip planar triangles, preserving the exact authored curved-surface tessellation.
    triangulated = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        ns = m.face_normals.get(fi)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            triangulated.face(
                [ps[i] for i in ids],
                key,
                [uv[i] for i in ids],
                None if ns is None else [ns[i] for i in ids],
            )
    return triangulated


def partition_normals(mesh, gx, gy, cells):
    out = Mesh()
    for fi, (points, key, uv) in enumerate(mesh.faces):
        ns = mesh.face_normals.get(fi)
        vertices = [
            (p, t, None if ns is None else ns[i])
            for i, (p, t) in enumerate(zip(points, uv))
        ]
        for x, y in cells:
            dx, dy = x - gx, y - gy
            if not (dx or dy) or not vertices:
                continue
            lim = (dx * dx + dy * dy) / 2
            if (x, y) < (gx, gy) and all(
                abs(dx * (p[0] - gx) + dy * (p[1] - gy) - lim) < 1e-10
                for p, t, n in vertices
            ):
                vertices = []
                break
            result = []
            prev = vertices[-1]
            before = dx * (prev[0][0] - gx) + dy * (prev[0][1] - gy) - lim
            for current in vertices:
                d = dx * (current[0][0] - gx) + dy * (current[0][1] - gy) - lim
                if (before <= 0) != (d <= 0):
                    t = before / (before - d)
                    p = tuple(
                        prev[0][j] + t * (current[0][j] - prev[0][j]) for j in range(3)
                    )
                    uv0 = tuple(
                        prev[1][j] + t * (current[1][j] - prev[1][j]) for j in range(2)
                    )
                    normal = None
                    if ns is not None:
                        normal = tuple(
                            prev[2][j] + t * (current[2][j] - prev[2][j])
                            for j in range(3)
                        )
                        length = math.sqrt(sum(q * q for q in normal))
                        normal = tuple(q / length for q in normal)
                    result.append((p, uv0, normal))
                if d <= 0:
                    result.append(current)
                prev, before = current, d
            vertices = result
        cleaned = []
        for p, u, n in vertices:
            p = tuple(round(q, 7) for q in p)
            if not cleaned or math.dist(p, cleaned[-1][0]) > 1e-7:
                cleaned.append((p, u, n))
        if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) < 1e-7:
            cleaned.pop()
        if len(cleaned) < 3:
            continue
        # Convex source faces may acquire collinear cut points; remove them.
        changed = True
        while changed and len(cleaned) >= 3:
            changed = False
            for i, (p, u, n) in enumerate(cleaned):
                a = cleaned[i - 1][0]
                b = cleaned[(i + 1) % len(cleaned)][0]
                v = [p[j] - a[j] for j in range(3)]
                w = [b[j] - p[j] for j in range(3)]
                cr = [
                    v[1] * w[2] - v[2] * w[1],
                    v[2] * w[0] - v[0] * w[2],
                    v[0] * w[1] - v[1] * w[0],
                ]
                if sum(q * q for q in cr) < 1e-18:
                    cleaned.pop(i)
                    changed = True
                    break
        if len(cleaned) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in cleaned],
                key,
                [u for p, u, n in cleaned],
                None if ns is None else [n for p, u, n in cleaned],
            )
    return out


_CACHE = {}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All twelve research platform source sections are required")
    east = props["Facing"] == "E"
    key = PREFIX + ("E" if east else "S") + "_console"
    # Material presence scopes the whole cache to a texture collection without id reuse.
    if key not in images:
        _CACHE[east] = whole(east, images, source_art)
    cells = [(x, y) for x in range(3 if east else 2) for y in range(2 if east else 3)]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = partition_normals(_CACHE[east], gx, gy, cells)
    return (
        mesh,
        "Occupied rounded research bed and recessed channel, anatomical restrained patient, articulated probes/scanner/gripper, original medical displays and finite console",
    )
