"""Standing masked clinician adjusting cyan gloves, observed in four directions."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_otherfurniture_{i}" for i in range(48, 52)}
PREFIX = "institute_doctor_"
POSES = {
    48: (0, 0, 0),
    49: (270, 0.0546875, 0.1015625),
    50: (180, 0.040625, 0.046875),
    51: (90, 0.0171875, -0.0171875),
}
PALETTE = {
    "scrub": (155, 65, 122),
    "skin": (193, 141, 100),
    "glove": (104, 203, 216),
    "shoe": (226, 225, 209),
    "sole": (183, 181, 151),
    "mask": (197, 220, 216),
    "cap": (92, 175, 198),
    "tie": (144, 195, 203),
    "dark": (72, 55, 48),
    "stitch": (130, 57, 104),
    "cord": (214, 216, 195),
}


def face(m, ps, key, uv=None):
    m.face(ps, key, uv or [(0.5, 0.5)] * len(ps))


def shell(m, rows, key, cap=True):
    if cap:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def zloft(m, rows, key, n=12, phase=0, fold=False, cap=True):
    rings = []
    for row, (x, y, z, rx, ry) in enumerate(rows):
        ring = []
        for i in range(n):
            a = phase + i * math.tau / n
            factor = 1 + (0.025 * math.sin(i * 2.73 + row * 1.8) if fold else 0)
            ring.append(
                (x + rx * math.cos(a) * factor, y + ry * math.sin(a) * factor, z)
            )
        rings.append(ring)
    shell(m, rings, key, cap is True)
    if cap == "bottom":
        face(m, rings[0][::-1], key)


def pathloft(m, rows, key, n=10):
    rings = []
    previous_u = None
    for i, (p, rx, ry) in enumerate(rows):
        before = rows[max(0, i - 1)][0]
        after = rows[min(len(rows) - 1, i + 1)][0]
        axis = norm(tuple(after[j] - before[j] for j in range(3)))
        if previous_u is None:
            ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            u = norm(cross(axis, ref))
        else:
            dot = sum(previous_u[j] * axis[j] for j in range(3))
            u = norm(tuple(previous_u[j] - dot * axis[j] for j in range(3)))
        previous_u = u
        v = cross(axis, u)
        rings.append(
            [
                tuple(
                    p[j] + rx * math.cos(a) * u[j] + ry * math.sin(a) * v[j]
                    for j in range(3)
                )
                for a in [ii * math.tau / n for ii in range(n)]
            ]
        )
    shell(m, rings, key)


def body(m, k):
    # The shirt stays behind the crossing forearm, preserving its separate contour.
    zloft(
        m,
        [
            (0.012, -0.045, 0.805, 0.215, 0.115),
            (0.012, -0.048, 0.86, 0.223, 0.12),
            (0.008, -0.052, 1.00, 0.207, 0.107),
            (0.006, -0.052, 1.15, 0.215, 0.113),
            (0.006, -0.045, 1.31, 0.23, 0.125),
            (0.006, -0.035, 1.41, 0.228, 0.113),
        ],
        k["scrub"],
        12,
        fold=False,
        cap="bottom",
    )
    outer = []
    inner = []
    for i in range(12):
        a = i * math.tau / 12
        outer.append((0.006 + 0.228 * math.cos(a), -0.035 + 0.113 * math.sin(a), 1.41))
        # The front collar drops into a true V around the exposed throat.
        z = 1.475 - 0.105 * max(0, math.sin(a)) ** 4
        inner.append((0.045 + 0.077 * math.cos(a), -0.005 + 0.065 * math.sin(a), z))
    for i in range(12):
        j = (i + 1) % 12
        face(m, [outer[i], outer[j], inner[j], inner[i]], k["scrub"])
    # Close the garment inside the skin-covered collar rather than across the V.
    bottom = [(x, y, 1.365) for x, y, z in inner]
    for i in range(12):
        j = (i + 1) % 12
        face(m, [inner[i], inner[j], bottom[j], bottom[i]], k["scrub"])
    face(m, bottom, k["scrub"])
    zloft(
        m,
        [
            (0.042, -0.005, 1.36, 0.055, 0.045),
            (0.020, -0.008, 1.42, 0.046, 0.040),
            (0, -0.015, 1.475, 0.040, 0.035),
        ],
        k["skin"],
        10,
    )
    # Finite seam follows the V edge, leaving skin visible in its actual opening.
    for a, b in zip(inner, inner[1:] + inner[:1]):
        m.segment(a, b, 0.004, k["stitch"], 4)


def pants(m, k):
    # Each leg narrows separately below the anatomical crotch; no joined lap hull.
    zloft(
        m,
        [
            (0.01, -0.04, 0.72, 0.185, 0.112),
            (0.01, -0.04, 0.86, 0.20, 0.122),
            (0.01, -0.04, 0.885, 0.19, 0.11),
        ],
        k["scrub"],
        12,
        fold=True,
    )
    legs = [
        (
            -1,
            [
                (-0.205, 0.014, 0.080, 0.078, 0.083),
                (-0.21, 0.015, 0.13, 0.086, 0.089),
                (-0.195, 0.015, 0.19, 0.085, 0.092),
                (-0.208, 0.005, 0.28, 0.078, 0.085),
                (-0.18, -0.004, 0.39, 0.083, 0.091),
                (-0.169, -0.015, 0.48, 0.094, 0.097),
                (-0.145, -0.025, 0.60, 0.113, 0.115),
                (-0.115, -0.032, 0.73, 0.124, 0.120),
                (-0.105, -0.04, 0.81, 0.13, 0.12),
            ],
        ),
        (
            1,
            [
                (0.235, -0.052, 0.081, 0.077, 0.082),
                (0.235, -0.046, 0.14, 0.085, 0.09),
                (0.221, -0.042, 0.22, 0.082, 0.088),
                (0.224, -0.035, 0.32, 0.078, 0.088),
                (0.204, -0.029, 0.43, 0.090, 0.098),
                (0.183, -0.024, 0.54, 0.105, 0.108),
                (0.155, -0.022, 0.65, 0.118, 0.116),
                (0.135, -0.030, 0.75, 0.126, 0.12),
                (0.125, -0.04, 0.81, 0.129, 0.12),
            ],
        ),
    ]
    for sign, rows in legs:
        rows = [(x - sign * 0.03, y, z, rx, ry) for x, y, z, rx, ry in rows]
        # Loose rear hems drape over the shoe heels, as seen in the back views.
        rings = []
        for ri, (x, y, z, rx, ry) in enumerate(rows):
            ring = []
            for i in range(12):
                a = 0.11 + i * math.tau / 12
                factor = 1 + 0.020 * math.sin(i * 2.73 + ri * 1.8)
                zz = z - (0.057 * max(0, -math.sin(a)) ** 2 if ri == 0 else 0)
                ring.append(
                    (x + rx * math.cos(a) * factor, y + ry * math.sin(a) * factor, zz)
                )
            rings.append(ring)
        shell(m, rings, k["scrub"])
        # Folded cuff is a separate narrow cloth band on each ankle.
        x, y, z, rx, ry = rows[0]
        cuffbottom = [
            (
                x + 0.079 * math.cos(a),
                y + 0.084 * math.sin(a),
                z - 0.058 * max(0, -math.sin(a)) ** 2,
            )
            for a in [0.11 + i * math.tau / 12 for i in range(12)]
        ]
        cufftop = [
            (x + 0.085 * math.cos(a), y + 0.091 * math.sin(a), z + 0.035)
            for a in [0.11 + i * math.tau / 12 for i in range(12)]
        ]
        shell(m, [cuffbottom, cufftop], k["scrub"])
    # Source drawstring at the front waist, with two thin hanging ends.
    for dx in (-0.012, 0.012):
        points = [
            (dx, 0.082, 0.853),
            (dx * 0.8, 0.095, 0.815),
            (dx + 0.009, 0.092, 0.783),
        ]
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.003, k["cord"], 4)


def shoes(m, k):
    for x, y, angle, factor in ((-0.175, 0.008, 0, 0.78), (0.205, -0.052, -10, 0.72)):
        shoe = Mesh()
        points = [
            (-0.055, -0.055),
            (0.050, -0.055),
            (0.065, -0.025),
            (0.067, 0.105 * factor),
            (0.042, 0.166 * factor),
            (-0.013, 0.180 * factor),
            (-0.060, 0.142 * factor),
            (-0.070, 0.025),
        ]
        # Rounded horizontal toe outline, flat sole, high narrow heel/instep.
        bottom = [(xx, yy, 0) for xx, yy in points]
        sole = [(xx, yy, 0.023) for xx, yy in points]
        shell(shoe, [bottom, sole], k["sole"])
        rings = [
            [(xx, yy, 0.024) for xx, yy in points],
            [
                (xx * 0.94, yy * 0.96, 0.054 if yy > 0.06 else 0.092)
                for xx, yy in points
            ],
            [(xx * 0.78, yy * 0.72, 0.078 if yy > 0.06 else 0.11) for xx, yy in points],
        ]
        shell(shoe, rings, k["shoe"])
        # The visible upper is a continuous low dome, not a rectangular shoe cap.
        m.add(shoe.transformed(angle, dx=x, dy=y))


def arms(m, k, view):
    # Raised hand: elbow outside the torso, forearm bending forward and upward.
    raised = [
        ((-0.185, -0.035, 1.365), 0.072, 0.069),
        ((-0.254, -0.014, 1.345), 0.076, 0.072),
        ((-0.322, 0.004, 1.235), 0.061, 0.059),
        ((-0.337, 0.014, 1.205), 0.057, 0.054),
        ((-0.285, 0.078, 1.232), 0.053, 0.050),
        ((-0.211, 0.154, 1.278), 0.043, 0.042),
        ((-0.180, 0.190, 1.300), 0.033, 0.033),
    ]
    across = [
        ((0.195, -0.035, 1.37), 0.072, 0.069),
        ((0.244, -0.018, 1.33), 0.077, 0.075),
        ((0.253, 0.008, 1.235), 0.063, 0.061),
        ((0.224, 0.044, 1.150), 0.060, 0.057),
        ((0.169, 0.078, 1.137), 0.058, 0.052),
        ((0.070, 0.128, 1.133), 0.049, 0.046),
        ((0.010, 0.155, 1.130), 0.034, 0.033),
    ]
    for arm in (raised, across):
        # A closed cloth sleeve ends on the exposed upper arm, well before the elbow.
        if arm is raised and view in (48, 50):
            sleeve = [
                (arm[0][0], 0.078, 0.075),
                ((-0.221, -0.025, 1.345), 0.076, 0.072),
                ((-0.240, 0.005, 1.315), 0.067, 0.065),
            ]
        else:
            sleeve = [
                (arm[0][0], 0.078, 0.075),
                (arm[1][0], 0.080, 0.077),
                (
                    tuple(
                        arm[1][0][j] + 0.48 * (arm[2][0][j] - arm[1][0][j])
                        for j in range(3)
                    ),
                    0.083,
                    0.080,
                ),
            ]
        # Only exposed arm skin extends from a root contained inside the sleeve opening.
        root = (sleeve[-1][0], sleeve[-1][1] * 0.72, sleeve[-1][2] * 0.72)
        pathloft(m, [root] + arm[2:], k["skin"], 10)
        pathloft(m, sleeve, k["scrub"], 12)
        pathloft(
            m,
            [
                (sleeve[-1][0], 0.087, 0.084),
                (
                    tuple(
                        sleeve[-1][0][j] + 0.012 * (arm[2][0][j] - arm[1][0][j])
                        for j in range(3)
                    ),
                    0.086,
                    0.083,
                ),
            ],
            k["stitch"],
            12,
        )
    # Glove cuff, palm, individual fingers and opposing thumb retain real gaps.
    glove(
        m,
        k,
        (-0.180, 0.190, 1.300),
        (-0.139, 0.237, 1.260),
        (-0.13, 0.290, 1.220),
        True,
    )
    glove(
        m,
        k,
        (0.010, 0.155, 1.130),
        (-0.025, 0.220, 1.128),
        (-0.015, 0.265, 1.080),
        False,
    )


def glove(m, k, wrist, palm, tip, raised):
    axis = norm(tuple(tip[j] - wrist[j] for j in range(3)))
    u = norm(cross(axis, (0, 0, 1)))
    v = cross(axis, u)
    cuff = tuple(wrist[j] - 0.018 * axis[j] for j in range(3))
    front = tuple(palm[j] + 0.030 * axis[j] for j in range(3))
    pathloft(
        m,
        [
            (cuff, 0.038, 0.034),
            (wrist, 0.040, 0.035),
            (palm, 0.044, 0.026),
            (front, 0.040, 0.022),
        ],
        k["glove"],
        10,
    )
    # Finger roots lie across the palm; separated tips bend naturally downward.
    for i in range(4):
        off = (i - 1.5) * 0.020
        length = (0.045, 0.059, 0.055, 0.043)[i]
        a = tuple(palm[j] + off * u[j] + 0.012 * axis[j] for j in range(3))
        b = tuple(
            a[j] + length * 0.55 * axis[j] + (0.005 if raised else 0.010) * (j == 2)
            for j in range(3)
        )
        c = tuple(a[j] + length * axis[j] - 0.012 * (j == 2) for j in range(3))
        pathloft(
            m, [(a, 0.010, 0.010), (b, 0.0105, 0.010), (c, 0.007, 0.007)], k["glove"], 6
        )
    a = tuple(palm[j] - 0.032 * u[j] - 0.013 * axis[j] for j in range(3))
    b = tuple(
        a[j] - 0.018 * u[j] + 0.012 * axis[j] - 0.012 * (j == 2) for j in range(3)
    )
    c = tuple(
        b[j] - 0.006 * u[j] + 0.023 * axis[j] - 0.012 * (j == 2) for j in range(3)
    )
    pathloft(
        m, [(a, 0.015, 0.015), (b, 0.013, 0.012), (c, 0.008, 0.008)], k["glove"], 6
    )


def head(m, k):
    # Head pitches toward the hands; the cap is a separate rounded cloth volume.
    zloft(
        m,
        [
            (0.035, 0.025, 1.535, 0.035, 0.035),
            (0.040, 0.030, 1.57, 0.047, 0.042),
            (0.055, 0.040, 1.63, 0.060, 0.055),
            (0.065, 0.045, 1.70, 0.078, 0.077),
            (0.068, 0.045, 1.76, 0.081, 0.088),
            (0.066, 0.045, 1.80, 0.048, 0.055),
        ],
        k["skin"],
        12,
    )
    for x in (-0.007, 0.132):
        m.ellipsoid(x, 0.035, 1.675, 0.012, 0.018, 0.025, k["skin"], 8, 4)
    # Nose bridge and two brows remain actual forms above the fitted surgical mask.
    m.ellipsoid(0.035, 0.110, 1.68, 0.018, 0.020, 0.021, k["skin"], 8, 4)
    for x in (0.009, 0.075):
        m.segment(
            (x - 0.011, 0.102, 1.690), (x + 0.008, 0.105, 1.689), 0.003, k["dark"], 4
        )
    caprows = [
        (0.067, 0.054, 1.716, 0.086, 0.094),
        (0.067, 0.053, 1.738, 0.112, 0.117),
        (0.067, 0.049, 1.807, 0.118, 0.119),
        (0.066, 0.047, 1.858, 0.091, 0.098),
        (0.066, 0.045, 1.884, 0.041, 0.047),
    ]
    zloft(m, caprows, k["cap"], 14, phase=0.05, fold=True)
    zloft(
        m,
        [(0.067, 0.054, 1.714, 0.086, 0.094), (0.067, 0.053, 1.732, 0.112, 0.117)],
        k["cap"],
        14,
        phase=0.05,
    )
    # Curved mask has a nose ridge, cheek edges, chin and finite wall thickness.
    xs = (-0.03375, -0.00225, 0.030, 0.06225, 0.09375)
    rows = []
    for z, y in ((1.674, 0.084), (1.650, 0.110), (1.620, 0.110), (1.595, 0.075)):
        rows.append(
            [
                (
                    x,
                    y - 0.020 * abs((x - 0.030) / 0.064),
                    z - 0.008 * abs((x - 0.030) / 0.064),
                )
                for x in xs
            ]
        )
    front = []
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            face(m, [a[i], b[i], b[i + 1], a[i + 1]], k["mask"])
    perimeter = (
        rows[0]
        + [r[-1] for r in rows[1:]]
        + rows[-1][-2::-1]
        + [r[0] for r in rows[-2:0:-1]]
    )
    back = [(x, y - 0.009, z) for x, y, z in perimeter]
    # Back is triangulated around a center to close the same perimeter.
    center = tuple(sum(p[j] for p in back) / len(back) for j in range(3))
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        face(m, [perimeter[i], perimeter[j], back[j], back[i]], k["mask"])
        face(m, [center, back[i], back[j]], k["mask"])
    for sign in (-1, 1):
        x = 0.030 + sign * 0.064
        points = [
            (x, 0.075, 1.664),
            (0.060 + sign * 0.084, 0.035, 1.69),
            (0.060 + sign * 0.083, 0.015, 1.65),
            (x, 0.070, 1.610),
        ]
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.0025, k["tie"], 4)
    # Source cap ties hang behind both ears and remain attached to the lower rim.
    for x in (0.015, 0.116):
        points = [
            (x, -0.041, 1.735),
            (x + 0.01, -0.075, 1.674),
            (x + 0.015, -0.083, 1.583),
        ]
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.003, k["tie"], 4)


def rotate_point(p, degrees, dx=0, dy=0):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, y, z = p
    return (x * c - y * s + dx, x * s + y * c + dy, z)


def source_finish(mesh, images, art):
    rois = {
        "scrub": (30, 97, 98, 237),
        "skin": (33, 96, 92, 148),
        "glove": (32, 118, 90, 159),
        "shoe": (32, 207, 96, 244),
        "cap": (49, 80, 79, 108),
        "mask": (50, 98, 80, 116),
    }
    # Every category has its own source crop and color guard; no photographed limbs
    # or background can turn into false garment markings.
    for cat, box in rois.items():
        x0, y0, x1, y1 = box
        for idx in range(48, 52):
            key = PREFIX + cat + "_" + str(idx)
            if key in images:
                continue
            vals, pic = art[f"shisan_otherfurniture_{idx}"]
            canvas = Image.new("RGBA", (128, 256))
            canvas.alpha_composite(pic, (vals[4], vals[5]))
            im = canvas.crop(box)
            fallback = PALETTE[cat]
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = im.getpixel((x, y))
                    keep = a >= 128
                    if cat == "scrub":
                        keep &= r > g * 1.16 and b > g * 1.08 and r > b * 0.80
                    elif cat == "skin":
                        keep &= r > g * 1.07 and r > b * 1.17
                    elif cat == "glove":
                        keep &= g > r * 1.13 and b > r * 1.14 and r < 205
                    elif cat == "shoe":
                        keep &= (
                            min(r, g, b) > 105 and abs(r - g) < 40 and abs(g - b) < 55
                        )
                    elif cat == "mask":
                        keep &= (
                            min(r, g, b) > 100 and abs(r - g) < 45 and abs(g - b) < 45
                        )
                    elif cat == "cap":
                        keep &= b >= r * 0.95
                    # Cap crops contain the original multicolor pattern and no body.
                    if not keep:
                        im.putpixel((x, y), fallback + (255,))
                    else:
                        im.putpixel((x, y), (r, g, b, 255))
            images[key] = im
    categories = {PREFIX + cat: cat for cat in rois}
    camera = (0.6123724357, 0.6123724357, 0.5)
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if key not in categories:
            continue
        cat = categories[key]
        a, b, c = ps[:3]
        normal = norm(
            cross(
                tuple(b[j] - a[j] for j in range(3)),
                tuple(c[j] - a[j] for j in range(3)),
            )
        )
        # Use the original view most directly facing this physical surface.
        selected = max(
            range(48, 52),
            key=lambda i: sum(
                rotate_point(normal, POSES[i][0])[j] * camera[j] for j in range(3)
            ),
        )
        degrees, dx, dy = POSES[selected]
        x0, y0, x1, y1 = rois[cat]
        uv = []
        for p in ps:
            x, y, z = rotate_point(p, degrees, dx, dy)
            px = 64 * (x - y) + 64
            py = 224 + 32 * (x + y) - 78.383666 * z
            uv.append(
                (
                    max(0, min(1, (px - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (py - y0) / (y1 - y0 - 1))),
                )
            )
        mesh.faces[fi] = (ps, PREFIX + cat + "_" + str(selected), uv)


def outward(mesh):
    # Closed volumes retain consistent component winding before smooth normals.
    edges = {}
    adj = [set() for _ in mesh.faces]
    for i, (ps, k, uv) in enumerate(mesh.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if i != j)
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
            ps, k, uv = mesh.faces[i]
            for j in range(1, len(ps) - 1):
                volume += (
                    sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
                )
        if volume < 0:
            for i in ids:
                ps, k, uv = mesh.faces[i]
                mesh.faces[i] = (ps[::-1], k, uv[::-1])


def canonical(images, art, view):
    k = {cat: PREFIX + cat for cat in PALETTE}
    for cat, rgb in PALETTE.items():
        if k[cat] not in images:
            images[k[cat]] = Image.new("RGBA", (4, 4), rgb + (255,))
    m = Mesh()
    body(m, k)
    pants(m, k)
    shoes(m, k)
    arms(m, k, view)
    hshift = {
        48: (-0.043, -0.043, -0.10),
        49: (-0.0195625, -0.0195625, -0.0872),
        50: (-0.058625, -0.027375, -0.10),
        51: (-0.0195625, -0.0195625, -0.0872),
    }[view]
    hm = Mesh()
    head(hm, k)
    m.add(hm.transformed(dx=hshift[0], dy=hshift[1], dz=hshift[2]))
    outward(m)
    # Normals remain category-coherent even where different source views meet.
    source_finish(m, images, art)
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        ns = m.face_normals.get(fi)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            out.face(
                [ps[i] for i in ids],
                key,
                [uv[i] for i in ids],
                None if ns is None else [ns[i] for i in ids],
            )
    crease_normals(out)
    return out


def crease_normals(mesh):
    normals = []
    shared = {}
    for i, (ps, key, uv) in enumerate(mesh.faces):
        n = norm(
            cross(
                tuple(ps[1][j] - ps[0][j] for j in range(3)),
                tuple(ps[2][j] - ps[0][j] for j in range(3)),
            )
        )
        normals.append(n)
        for p in ps:
            shared.setdefault(
                (p, key.rsplit("_", 1)[0] if key[-2:].isdigit() else key), []
            ).append(i)
    for i, (ps, key, uv) in enumerate(mesh.faces):
        ns = []
        for p in ps:
            neighbors = [
                normals[j]
                for j in shared[p, key.rsplit("_", 1)[0] if key[-2:].isdigit() else key]
                if sum(normals[i][a] * normals[j][a] for a in range(3)) > 0.45
            ]
            ns.append(norm(tuple(sum(n[a] for n in neighbors) for a in range(3))))
        mesh.face_normals[i] = ns


_CACHE = {}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original Institute Doctor views are required")
    global _CACHE
    view = int(name.rsplit("_", 1)[1])
    if PREFIX + "cap_51" not in images:
        _CACHE = {}
    if view not in _CACHE:
        _CACHE[view] = canonical(images, source_art, view)
    degrees, dx, dy = POSES[view]
    return (
        _CACHE[view].transformed(degrees, dx=dx, dy=dy),
        "Standing clinician in source-patterned cap/mask/magenta scrubs/cyan gloves/white shoes, separate articulated limbs, crotch and armpit gaps, finite fingers and clinical clothing",
    )
