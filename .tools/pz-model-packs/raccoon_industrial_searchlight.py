"""Finite frosted industrial work-light tower on a jointed three-leg yellow stand."""

import math
from PIL import Image
from model_geometry import Mesh

P = "industrial_searchlight_"
NAME = "shisan_bar_117"
CX = 0.0234375
CY = 0.1015625
LIFT = 4 / 78.383666
R = 0.105
LOW = 1.12
HIGH = 2.02
TUBES = [
    (CX - 0.04296875, CY + 0.04296875, 0.0195),
    (CX + 0.0640625, CY - 0.0140625, 0.039),
]
FEET = [
    (-0.421875, 0.296875, 0.028),
    (0.0234375, -0.4296875, 0.028),
    (0.4375, 0.3125, 0.028),
]


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def point(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def lathe(mesh, profile, key, sides=16):
    rows = [
        [
            (
                CX
                + r * math.cos(i * math.tau / sides)
                + (
                    0.012
                    if key in ("neck", "red_neck", "mount")
                    else 0.008 if key == "hub" else 0.0078125 if key == "mast" else 0
                ),
                CY
                + r * math.sin(i * math.tau / sides)
                - (
                    0.012
                    if key in ("neck", "red_neck", "mount")
                    else 0.008 if key == "hub" else 0.0078125 if key == "mast" else 0
                ),
                z + LIFT - (0.03 if key in ("neck", "red_neck", "mount") else 0),
            )
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(sides):
            n = (i + 1) % sides
            if profile[j][0] == 0:
                mesh.face([a[i], b[n], b[i]], P + key, [(0.5, 0), (1, 1), (0, 1)])
            elif profile[k][0] == 0:
                mesh.face([a[i], a[n], b[i]], P + key, [(0, 1), (1, 1), (0.5, 0)])
            else:
                mesh.face(
                    [a[i], a[n], b[n], b[i]],
                    P + key,
                    [
                        (i / sides, 1 - j / (len(rows) - 1)),
                        ((i + 1) / sides, 1 - j / (len(rows) - 1)),
                        ((i + 1) / sides, 1 - k / (len(rows) - 1)),
                        (i / sides, 1 - k / (len(rows) - 1)),
                    ],
                )


def header(mesh, profile, key):
    offsets = [
        (-0.08984375, 0.05859375),
        (0.01953125, -0.11328125),
        (0.08984375, -0.05859375),
        (-0.01953125, 0.11328125),
    ]
    rows = [
        [
            (
                CX - 0.00390625 + x * scale + 0.03 * max(0, min(1, (2.06 - z) / 0.095)),
                CY + 0.00390625 + y * scale + 0.03 * max(0, min(1, (2.06 - z) / 0.095)),
                z + LIFT + 0.0131,
            )
            for x, y in offsets
        ]
        for scale, z in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(4):
            n = (i + 1) % 4
            if profile[j][0] == 0:
                mesh.face([a[i], b[n], b[i]], P + key, [(0.5, 0), (1, 1), (0, 1)])
            elif profile[k][0] == 0:
                mesh.face([a[i], a[n], b[i]], P + key, [(0, 1), (1, 1), (0.5, 0)])
            else:
                mesh.face([a[i], a[n], b[n], b[i]], P + key)


def legs():
    result = []
    for i, foot in enumerate(FEET):
        dx, dy = foot[0] - CX, foot[1] - CY
        l = math.hypot(dx, dy)
        result.append(
            (
                (
                    CX + dx / l * 0.055 + (0.016 if i == 2 else 0),
                    CY + dy / l * 0.055 - (0.016 if i == 2 else 0),
                    (0.56 if i < 2 else 0.52) + LIFT,
                ),
                foot,
            )
        )
    return result


def build():
    m = Mesh()
    lathe(m, [(0, 0.105), (0.023, 0.105), (0.023, 0.94), (0, 0.94)], "mast", 12)
    lathe(
        m,
        [
            (0, 0.53),
            (0.055, 0.53),
            (0.102, 0.565),
            (0.102, 0.585),
            (0.07, 0.61),
            (0.025, 0.64),
            (0, 0.64),
        ],
        "hub",
        16,
    )
    lathe(
        m,
        [
            (0, 0.765),
            (0.035, 0.765),
            (0.035, 0.78),
            (0.035, 0.815),
            (0.03, 0.84),
            (0, 0.84),
        ],
        "neck",
        12,
    )
    lathe(m, [(0, 0.835), (0.032, 0.835), (0.032, 0.87), (0, 0.87)], "red_neck", 12)
    lathe(m, [(0, 0.865), (0.028, 0.865), (0.028, 1.03), (0, 1.03)], "mount", 12)
    # Two independent sealed luminous columns leave the source's genuine longitudinal gaps open.
    for i, (x, y, r) in enumerate(TUBES):
        tube = Mesh()
        lathe(tube, [(0, LOW), (r, LOW), (r, HIGH), (0, HIGH)], "diffuser" + str(i), 16)
        m.add(tube.transformed(dx=x - CX, dy=y - CY))
        cup = Mesh()
        lathe(
            cup,
            [(0, 1.00), (r + 0.007, 1.00), (r + 0.009, 1.11), (r, 1.14), (0, 1.14)],
            "bottomcap",
            12,
        )
        m.add(cup.transformed(dx=x - CX, dy=y - CY))
        m.segment(
            (x, y, 1.015 + LIFT),
            (CX + 0.012, CY - 0.012, 0.87 + LIFT),
            0.014,
            P + "bottomcap",
            10,
        )
    for z in (0.94, 1.015, 1.09):
        m.torus(CX, CY, z + LIFT, 0.103, 0.007, P + "bottomcap", 20, 4)
    for angle in (135, 315):
        t = math.radians(angle)
        m.segment(
            (CX + 0.103 * math.cos(t), CY + 0.103 * math.sin(t), 0.95 + LIFT),
            (CX + 0.012, CY - 0.012, 0.87 + LIFT),
            0.009,
            P + "bottomcap",
            10,
        )
    header(m, [(0, 1.965), (0.87, 1.965), (1, 2.08), (1, 2.10), (0, 2.10)], "topcap")
    header(m, [(0, 2.088), (0.985, 2.088), (0.985, 2.105), (0, 2.105)], "topmetal")
    for z in (1.99, 2.04, 2.085):
        scale = 0.87 + 0.13 * min(1, (z - 1.965) / 0.115)
        header(
            m,
            [
                (0, z - 0.005),
                (scale + 0.015, z - 0.005),
                (scale + 0.015, z + 0.005),
                (0, z + 0.005),
            ],
            "bottomcap",
        )
    t = math.radians(45)
    x = CX + 0.109 * math.cos(t)
    y = CY + 0.109 * math.sin(t)
    m.segment((x, y, 0.94 + LIFT), (x, y, 2.09 + LIFT), 0.012, P + "guard0", 10)
    for z in (1.015, 2.065):
        m.ellipsoid(x, y, z + LIFT, 0.014, 0.014, 0.017, P + "bolt", 10, 4)
    cable = [
        (CX + 0.035, CY - 0.035, 0.75 + LIFT),
        (CX + 0.07, CY - 0.045, 0.70 + LIFT),
        (CX + 0.085, CY - 0.04, 0.65 + LIFT),
        (CX + 0.075, CY - 0.01, 0.61 + LIFT),
        (CX + 0.06, CY + 0.01, 0.60 + LIFT),
    ]
    for a, b in zip(cable, cable[1:]):
        m.segment(a, b, 0.006, P + "cable", 8)
    for p in cable[1:-1]:
        m.ellipsoid(*p, 0.0065, 0.0065, 0.0065, P + "cable", 8, 4)
    for i, (a, b) in enumerate(legs()):
        radius = 0.023 if i < 2 else 0.035
        m.segment(a, b, radius, P + "leg" + str(i) + "_yellow", 12)
        for t in (0.10, 0.55, 0.86) if i < 2 else (0.16, 0.57, 0.82):
            m.segment(
                point(a, b, t - 0.027),
                point(a, b, t + 0.027),
                (0.049 if i == 2 and t > 0.5 else radius + 0.006),
                P + "leg" + str(i) + "_collar",
                12,
            )
            m.segment(
                point(a, b, t - 0.011),
                point(a, b, t + 0.011),
                (0.050 if i == 2 and t > 0.5 else radius + 0.007),
                P + "leg" + str(i) + "_red",
                12,
            )
        m.ellipsoid(*b, 0.035, 0.035, 0.028, P + "foot" + str(i), 12, 6)
        m.ellipsoid(*a, 0.051, 0.051, 0.047, P + "hinge" + str(i), 12, 6)
        m.segment((CX, CY, 0.58 + LIFT), a, 0.037, P + "hubarm" + str(i), 12)
    brace_points = [
        point(*legs()[0], 0.56),
        point(*legs()[1], 0.58),
        point(*legs()[2], 0.35),
    ]
    brace_points[2] = tuple(v + d for v, d in zip(brace_points[2], (-0.015, 0.015, 0)))
    for i, j in ((0, 2), (2, 1)):
        m.segment(brace_points[i], brace_points[j], 0.015, P + "brace" + str(i), 10)
    for endpoint in brace_points:
        m.ellipsoid(*endpoint, 0.022, 0.022, 0.022, P + "bracebolt", 10, 4)
    out = Mesh()
    for ps, key, uv in m.faces:
        if key.startswith(P + "diffuser") and len(ps) == 4:
            tx, ty, tr = TUBES[int(key[-1])]
            uv = []
            for x, y, z in ps:
                t = (math.atan2(y - ty, x - tx) / math.tau) % 1
                uv.append((t, (HIGH + LIFT - z) / (HIGH - LOW)))
            if max(u for u, v in uv) - min(u for u, v in uv) > 0.5:
                uv = [(1 if u < 0.1 else u, v) for u, v in uv]
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    out.smooth(
        {
            key
            for ps, key, uv in out.faces
            if not key.endswith(("topmetal", "topcap", "bottomcap"))
        }
    )
    return out


def finishes(images, image, values):
    if P + "diffuser0" in images:
        return
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    samples = {
        "mast": (58, 202),
        "hub": (56, 180),
        "neck": (59, 165),
        "red_neck": (59, 159),
        "mount": (59, 170),
        "bottomcap": (54, 146),
        "topcap": (54, 60),
        "topmetal": (58, 58),
        "bolt": (60, 58),
        "bracebolt": (35, 203),
        "cable": (66, 172),
    }
    for key, pos in samples.items():
        images[P + key] = Image.new("RGBA", (8, 8), source.getpixel(pos)[:3] + (255,))
    for i in range(3):
        for key, pos in [
            ("yellow", (65, 200) if i == 2 else (35, 198)),
            ("collar", (67, 218)),
            ("red", (67, 219)),
        ]:
            images[P + "leg" + str(i) + "_" + key] = Image.new(
                "RGBA", (8, 8), source.getpixel(pos)[:3] + (255,)
            )
        images[P + "foot" + str(i)] = Image.new(
            "RGBA", (8, 8), source.getpixel((18, 219))[:3] + (255,)
        )
        for key in ("hinge", "hubarm"):
            images[P + key + str(i)] = images[P + "hub"]
        images[P + "guard" + str(i)] = Image.new(
            "RGBA", (8, 8), source.getpixel((59, 100))[:3] + (255,)
        )
    for i in (0, 2):
        images[P + "brace" + str(i)] = images[P + "leg0_yellow"]
    for index, (tx, ty, radius) in enumerate(TUBES):
        texture = Image.new("RGBA", (64, 128))
        for v in range(128):
            z = LOW + LIFT + (HIGH - LOW) * (1 - (v + 0.5) / 128)
            row = []
            for a in range(0, 181, 5):
                t = math.radians(a)
                px, py = map(
                    round,
                    project((tx + radius * math.cos(t), ty + radius * math.sin(t), z)),
                )
                c = source.getpixel((px, py))
                if c[3] > 128 and c[0] > 170 and c[1] > 150 and c[2] > 120:
                    row.append(c[:3])
            fallback = (
                tuple(round(sum(c[i] for c in row) / len(row)) for i in range(3))
                if row
                else (224, 215, 190)
            )
            for u in range(64):
                t = (u + 0.5) / 64 * math.tau
                px, py = map(
                    round,
                    project((tx + radius * math.cos(t), ty + radius * math.sin(t), z)),
                )
                c = source.getpixel((px, py))
                visible = math.cos(t) + math.sin(t) > 0
                rgb = (
                    c[:3]
                    if visible
                    and c[3] > 128
                    and c[0] > 170
                    and c[1] > 150
                    and c[2] > 120
                    else fallback
                )
                texture.putpixel((u, v), rgb + (255,))
        images[P + "diffuser" + str(index)] = texture
    projected_finishes(images, source, build())


def surface_bounds(mesh):
    result = {}
    for ps, key, uv in mesh.faces:
        if key.startswith(P + "diffuser"):
            continue
        points = [project(p) for p in ps]
        xs, ys = zip(*points)
        b = (
            math.floor(min(xs)),
            math.floor(min(ys)),
            math.ceil(max(xs)) + 1,
            math.ceil(max(ys)) + 1,
        )
        if key in result:
            a = result[key]
            b = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
        result[key] = b
    return result


def projected_finishes(images, source, mesh):
    depth = [-1e9] * (128 * 256)
    owners = [None] * (128 * 256)
    for ps, key, uv in mesh.faces:
        a, b, c = ps
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if n[0] * 0.612372 + n[1] * 0.612372 + n[2] * 0.5 <= 0:
            continue
        q = [project(p) for p in ps]
        (ax, ay), (bx, by), (cx, cy) = q
        den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(den) < 1e-10:
            continue
        zs = [p[0] * 0.612372 + p[1] * 0.612372 + p[2] * 0.5 for p in ps]
        for y in range(
            max(0, math.floor(min(p[1] for p in q))),
            min(256, math.ceil(max(p[1] for p in q)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(p[0] for p in q))),
                min(128, math.ceil(max(p[0] for p in q)) + 1),
            ):
                dx, dy = x + 0.5 - ax, y + 0.5 - ay
                v = (dx * (cy - ay) - dy * (cx - ax)) / den
                w = ((bx - ax) * dy - (by - ay) * dx) / den
                u = 1 - v - w
                if min(u, v, w) < -1e-8:
                    continue
                z = u * zs[0] + v * zs[1] + w * zs[2]
                i = y * 128 + x
                if z > depth[i]:
                    depth[i] = z
                    owners[i] = key
    for key, (x0, y0, x1, y1) in surface_bounds(mesh).items():
        samples = []
        for y in range(max(0, y0), min(256, y1)):
            for x in range(max(0, x0), min(128, x1)):
                if owners[y * 128 + x] != key:
                    continue
                c = source.getpixel((x, y))
                r, g, b, a = c
                if a < 220 or max(r, g, b) < 25:
                    continue
                if key.endswith("_red") or key.endswith("red_neck"):
                    if r < g * 1.12:
                        continue
                elif key.endswith("_yellow") or key.startswith(P + "brace"):
                    if r < 110 or g < 90 or b > g * 0.93:
                        continue
                elif key.endswith("topcap") or key.endswith("bottomcap"):
                    if b > r * 0.9:
                        continue
                samples.append((x, y, (r, g, b, 255)))
        if not samples:
            continue
        patch = Image.new("RGBA", (x1 - x0, y1 - y0))
        for y in range(y0, y1):
            for x in range(x0, x1):
                _, _, c = min(samples, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                patch.putpixel((x - x0, y - y0), c)
        images[key] = patch


def projected_uv(mesh):
    bounds = surface_bounds(mesh)
    for i, (ps, key, uv) in enumerate(mesh.faces):
        if key not in bounds:
            continue
        x0, y0, x1, y1 = bounds[key]
        uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in map(project, ps)]
        mesh.faces[i] = (ps, key, uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    finishes(images, image, values)
    return (
        projected_uv(build()),
        "Industrial vertical frosted work-light tower with closed end housings, protective central rail, open end supports, continuous mast, three jointed yellow legs with red collars and two attached lower braces; original lighting metadata retained",
    )
