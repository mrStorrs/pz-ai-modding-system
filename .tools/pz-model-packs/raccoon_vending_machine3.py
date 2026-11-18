"""Red dotted drink vending machine with real stocked display and pickup recess."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "vending_machine3_"
NAMES = {"shisan_furniture_3_20", "shisan_furniture_3_21"}
X0 = -0.578125
X1 = 0.453125
Y0 = -0.484375
Y1 = 0.046875
H = 142 / 78.383666
DX0 = -0.505
DX1 = 0.271
DZ0 = 0.956
DZ1 = 1.725
PX0 = -0.405
PX1 = 0.205
PZ0 = 0.345
PZ1 = 0.520
DEPTH = 0.024
ROWBASE = (1.479, 1.198, 1.023)
FIT = (1.015, 1.05, 1.005, 0.01171875, 0)
ANCHORS = {"S": (-0.00390625, -0.01171875), "E": (0.00390625, -0.00390625)}
HEIGHTS = (
    (0.195, 0.205, 0.190, 0.165, 0.195, 0.150, 0.135, 0.140, 0.125),
    (0.155, 0.150, 0.165, 0.140, 0.140, 0.145, 0.150, 0.140, 0.145),
    (0.135, 0.130, 0.130, 0.140, 0.130, 0.130, 0.130, 0.125, 0.130),
)
BOTTLES = (
    (True, True, True, True, True, True, False, False, False),
    (True, False, True, False, False, False, False, False, True),
    (False,) * 9,
)
COLS = ((35, 55, 75, 95, 115, 135, 155, 175, 195),) * 3


def fitted(p):
    x, y, z = p
    sx, sy, sz, ox, oy = FIT
    mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2
    return (mx + (x - mx) * sx + ox, my + (y - my) * sy + oy, z * sz)


def orient(p, facing):
    x, y, z = fitted(p)
    if facing == "E":
        x, y = y, -x - 0.09375
    dx, dy = ANCHORS[facing]
    return x + dx, y + dy, z


def project(p, facing):
    x, y, z = orient(p, facing)
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def face(m, ps, key, uv=None):
    m.face(ps, P + key, uv or [(0, 0)] * len(ps))


def box(m, x0, x1, y0, y1, z0, z1, key):
    part = Mesh()
    part.box(x0, x1, y0, y1, z0, z1, P + key)
    for ps, k, uv in part.faces:
        m.face(ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def frontrect(x0, x1, y, z0, z1):
    return [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]


def body(m, facing):
    z0 = 0.033
    z1 = H - 0.025
    holes = [
        (DX0, DX1, DZ0, DZ1, Y1 - 0.055, "backing_" + facing),
        (PX0, PX1, PZ0, PZ1, Y1 - 0.105, "inside"),
    ]
    xs = sorted({X0, X1, DX0, DX1, PX0, PX1})
    zs = sorted({z0, z1, DZ0, DZ1, PZ0, PZ1})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if any(
                x0 < (a + b) / 2 < x1 and low < (c + d) / 2 < high
                for x0, x1, low, high, y, key in holes
            ):
                continue
            face(
                m,
                frontrect(a, b, Y1, c, d),
                "front_" + facing,
                [
                    ((x - X0) / (X1 - X0), (H - z) / H)
                    for x, y, z in frontrect(a, b, Y1, c, d)
                ],
            )
    face(m, [(X0, Y0, z0), (X1, Y0, z0), (X1, Y0, z1), (X0, Y0, z1)], "rear")
    for x, key in [(X0, "left"), (X1, "right")]:
        ps = [(x, Y0, z0), (x, Y1, z0), (x, Y1, z1), (x, Y0, z1)]
        if x == X0:
            ps = ps[::-1]
        face(m, ps, key, [((y - Y0) / (Y1 - Y0), (H - z) / H) for xx, y, z in ps])
    face(m, [(X0, Y0, z1), (X1, Y0, z1), (X1, Y1, z1), (X0, Y1, z1)], "roof")
    face(m, [(X0, Y1, z0), (X1, Y1, z0), (X1, Y0, z0), (X0, Y0, z0)], "base")
    for x0, x1, lo, hi, back, key in holes:
        flare = 0.04 if key.startswith("backing") else 0
        bx0, bx1 = x0 - flare, x1 + flare
        ps = frontrect(bx0, bx1, back, lo, hi)
        face(
            m,
            ps,
            key,
            (
                [((x - bx0) / (bx1 - bx0), (DZ1 - z) / (DZ1 - DZ0)) for x, y, z in ps]
                if key.startswith("backing")
                else None
            ),
        )
        face(
            m,
            [(bx0, back, lo), (x0, Y1, lo), (x0, Y1, hi), (bx0, back, hi)],
            "white" if key.startswith("backing") else "inside",
        )
        face(
            m,
            [(bx1, back, hi), (x1, Y1, hi), (x1, Y1, lo), (bx1, back, lo)],
            "white" if key.startswith("backing") else "inside",
        )
        face(
            m,
            [(bx0, back, lo), (bx1, back, lo), (x1, Y1, lo), (x0, Y1, lo)],
            "white" if key.startswith("backing") else "inside",
        )
        face(
            m,
            [(x0, Y1, hi), (x1, Y1, hi), (bx1, back, hi), (bx0, back, hi)],
            "white" if key.startswith("backing") else "inside",
        )


def ring(m, x0, x1, z0, z1, rear, front, rail, key):
    outer = frontrect(x0, x1, front, z0, z1)
    inner = frontrect(x0 + rail, x1 - rail, front, z0 + rail, z1 - rail)
    back = frontrect(x0, x1, rear, z0, z1)
    bi = frontrect(x0 + rail, x1 - rail, rear, z0 + rail, z1 - rail)
    for i in range(4):
        j = (i + 1) % 4
        for ps in (
            [outer[i], outer[j], inner[j], inner[i]],
            [back[j], back[i], bi[i], bi[j]],
            [outer[j], outer[i], back[i], back[j]],
            [inner[i], inner[j], bi[j], bi[i]],
        ):
            face(m, ps, key)


def lathe(m, x, y, z, h, r, key, bottle=False):
    profile = (
        [
            (0, 0),
            (r * 0.88, 0),
            (r, 0.008),
            (r, h * 0.70),
            (r * 0.55, h * 0.84),
            (r * 0.40, h * 0.86),
            (r * 0.40, h),
            (0, h),
        ]
        if bottle
        else [(0, 0), (r * 0.87, 0), (r, 0.007), (r, h - 0.007), (r * 0.87, h), (0, h)]
    )
    rows = [
        [
            (
                x + rr * math.cos(i * math.tau / 8),
                y + rr * math.sin(i * math.tau / 8),
                z + zz,
            )
            for i in range(8)
        ]
        for rr, zz in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(8):
            n = (i + 1) % 8
            if profile[j][0] == 0:
                face(m, [a[i], b[n], b[i]], key, [(0.5, 1), (1, 0), (0, 0)])
            elif profile[k][0] == 0:
                face(m, [a[i], a[n], b[i]], key, [(0, 1), (1, 1), (0.5, 0)])
            else:
                face(
                    m,
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (i / 8, 1 - profile[j][1] / h),
                        ((i + 1) / 8, 1 - profile[j][1] / h),
                        ((i + 1) / 8, 1 - profile[k][1] / h),
                        (i / 8, 1 - profile[k][1] / h),
                    ],
                )


def stock():
    result = []
    for row, cols in enumerate(COLS):
        for col, u in enumerate(cols):
            x = X0 + u / 256 * (X1 - X0) - DEPTH
            z = ROWBASE[row] - 64 * DEPTH / 78.383666 - 0.001
            h = HEIGHTS[row][col]
            result.append((row, col, x, Y1 - DEPTH, z, h, 0.021 if row < 2 else 0.023))
    return result


def geometry(facing, world=True):
    m = Mesh()
    body(m, facing)
    box(m, X0 + 0.002, X1 - 0.002, Y0 + 0.002, Y1 - 0.002, 0, 0.035, "base")
    for y in (Y0 + 0.05, Y1 - 0.16):
        box(m, X0 + 0.001, X1 - 0.001, y, y + 0.105, H - 0.027, H, "silver")
    ring(
        m,
        DX0 - 0.008,
        DX1 + 0.008,
        DZ0 - 0.008,
        DZ1 + 0.008,
        Y1 - 0.017,
        Y1 + 0.009,
        0.010,
        "white",
    )
    for i, base in enumerate(ROWBASE):
        lo = base - 64 * DEPTH / 78.383666 + 0.002
        hi = DZ1 - 0.001 if i == 0 else ROWBASE[i - 1] - 64 * DEPTH / 78.383666 - 0.034
        box(m, DX0 + 0.001, DX1 - 0.001, Y1 + 0.002, Y1 + 0.004, lo, hi, "glass")
    for row, base in enumerate(ROWBASE):
        z = base - 64 * DEPTH / 78.383666
        footprint = [
            (DX0 - 0.045, Y1 - 0.058),
            (DX1 + 0.045, Y1 - 0.058),
            (DX1 + 0.004, Y1 - 0.003),
            (DX0 - 0.004, Y1 - 0.003),
        ]
        lower = [(x, y, z - 0.032) for x, y in footprint]
        upper = [(x, y, z) for x, y in footprint]
        face(m, lower[::-1], "shelf")
        face(m, upper, "shelf")
        for i in range(4):
            j = (i + 1) % 4
            face(
                m,
                [lower[i], lower[j], upper[j], upper[i]],
                "price_" + facing + "_" + str(row) if i == 2 else "shelf",
            )
    for row, col, x, y, z, h, r in stock():
        lathe(
            m,
            x,
            y,
            z,
            h,
            r,
            "drink_" + facing + "_" + str(row) + "_" + str(col),
            BOTTLES[row][col],
        )
        m.ellipsoid(
            x + DEPTH, Y1 + 0.0005, z - 0.009, 0.025, 0.006, 0.010, P + "button", 8, 4
        )
    # A real pickup pocket remains open beneath the inward-tilted printed flap.
    flap = Mesh()
    box(
        flap,
        PX0 + 0.012,
        PX1 - 0.012,
        Y1 - 0.004,
        Y1 + 0.004,
        PZ0 + 0.052,
        PZ1 - 0.009,
        "flap_" + facing,
    )
    for ps, key, uv in flap.faces:
        shifted = [(x, y - 0.12 * (PZ1 - z), z) for x, y, z in ps]
        face(
            m,
            shifted,
            (
                key[len(P) :]
                if all(abs(y - (Y1 + 0.004)) < 1e-9 for x, y, z in ps)
                else "inside"
            ),
        )
    m.segment(
        (PX0 + 0.002, Y1 - 0.002, PZ1 - 0.008),
        (PX1 - 0.002, Y1 - 0.002, PZ1 - 0.008),
        0.006,
        P + "hinge",
        10,
    )
    ring(
        m,
        PX0 - 0.008,
        PX1 + 0.008,
        PZ0 - 0.008,
        PZ1 + 0.008,
        Y1 - 0.015,
        Y1 + 0.006,
        0.012,
        "black",
    )
    box(m, 0.236, 0.353, Y1 - 0.004, Y1 + 0.012, 0.650, 0.744, "reader_" + facing)
    box(m, 0.376, 0.408, Y1 - 0.003, Y1 + 0.014, 0.737, 0.819, "black")
    box(m, 0.125, 0.195, Y1 - 0.003, Y1 + 0.014, 0.764, 0.807, "return_" + facing)
    box(m, 0.120, 0.205, Y1 - 0.001, Y1 + 0.009, 0.895, 0.921, "small_" + facing)
    # The low service grille has finite horizontal louvers over a dark inset backing.
    box(m, 0.295, 0.368, Y1 - 0.006, Y1 + 0.002, 0.12, 0.235, "black")
    for i in range(5):
        box(
            m,
            0.296,
            0.367,
            Y1 + 0.001,
            Y1 + 0.009,
            0.13 + i * 0.020,
            0.138 + i * 0.020,
            "silver",
        )
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    out.smooth(
        {
            key
            for ps, key, uv in out.faces
            if key.startswith(P + "drink_") or key == P + "button"
        }
    )
    projected_uv(out, facing)
    if not world:
        return out
    fitted_mesh = Mesh()
    for i, (ps, key, uv) in enumerate(out.faces):
        normals = out.face_normals.get(i)
        if normals:
            nn = []
            for normal in normals:
                n = [normal[j] / FIT[j] for j in range(3)]
                length = math.sqrt(sum(v * v for v in n))
                nn.append(tuple(v / length for v in n))
            normals = nn
        fitted_mesh.face([fitted(p) for p in ps], key, uv, normals)
    if facing == "E":
        fitted_mesh = fitted_mesh.transformed(270, dy=-0.09375)
    dx, dy = ANCHORS[facing]
    return fitted_mesh.transformed(dx=dx, dy=dy)


def rectify(source, size, fn):
    out = Image.new("RGBA", size)
    valid = []
    for v in range(size[1]):
        for u in range(size[0]):
            px, py = fn((u + 0.5) / size[0], (v + 0.5) / size[1])
            x, y = round(px), round(py)
            c = (
                source.getpixel((x, y))
                if 0 <= x < 128 and 0 <= y < 256
                else (0, 0, 0, 0)
            )
            if c[3] > 128:
                out.putpixel((u, v), c[:3] + (255,))
                valid.append((u, v, c[:3] + (255,)))
    if not valid:
        raise ValueError("Source surface contains no covered pixels")
    for v in range(size[1]):
        for u in range(size[0]):
            if out.getpixel((u, v))[3] == 0:
                _, _, c = min(valid, key=lambda q: (q[0] - u) ** 2 + (q[1] - v) ** 2)
                out.putpixel((u, v), c)
    return out


def textures(images, art):
    if P + "front_S" in images:
        return
    canvases = {}
    for f, n in [("S", "shisan_furniture_3_20"), ("E", "shisan_furniture_3_21")]:
        values, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (values[4], values[5]))
        canvases[f] = c
    colors = {
        "rear": (152, 7, 11),
        "base": (24, 18, 19),
        "roof": (161, 5, 10),
        "silver": (173, 182, 183),
        "white": (215, 215, 205),
        "inside": (22, 24, 24),
        "black": (17, 18, 18),
        "shelf": (190, 200, 192),
        "button": (130, 168, 179),
        "hinge": (51, 53, 51),
    }
    for key, rgb in colors.items():
        images[P + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    images[P + "glass"] = Image.new("RGBA", (8, 8), (195, 215, 220, 35))
    images[P + "right"] = rectify(
        canvases["S"],
        (64, 256),
        lambda u, v: project((X1, Y0 + u * (Y1 - Y0), H * (1 - v)), "S"),
    )
    images[P + "left"] = rectify(
        canvases["E"],
        (64, 256),
        lambda u, v: project((X0, Y0 + u * (Y1 - Y0), H * (1 - v)), "E"),
    )
    for f, c in canvases.items():
        front = rectify(
            c,
            (128, 288),
            lambda u, v: project((X0 + u * (X1 - X0), Y1, H * (1 - v)), f),
        )
        images[P + "front_" + f] = front
        clean_front(front)
        backing = rectify(
            c,
            (128, 128),
            lambda u, v: project(
                (
                    DX0 - 0.04 + u * (DX1 - DX0 + 0.08),
                    Y1 - 0.055,
                    DZ1 - v * (DZ1 - DZ0),
                ),
                f,
            ),
        )
        allowed = []
        for v in range(128):
            z = DZ1 - (v + 0.5) / 128 * (DZ1 - DZ0)
            for u in range(128):
                x = DX0 - 0.04 + (u + 0.5) / 128 * (DX1 - DX0 + 0.08)
                r, g, b, a = backing.getpixel((u, v))
                covered = any(
                    abs(x + 0.055 - (xx + DEPTH)) < rr + 0.014
                    and zz + 64 * DEPTH / 78.383666 - 0.012
                    < z + 64 * 0.055 / 78.383666
                    < zz + 64 * DEPTH / 78.383666 + hh + 0.012
                    for row, col, xx, yy, zz, hh, rr in stock()
                )
                visible = (
                    DX0 + 0.008 < x + 0.055 < DX1 - 0.008
                    and DZ0 + 0.008 < z + 64 * 0.055 / 78.383666 < DZ1 - 0.008
                )
                covered = covered or any(
                    abs(z + 64 * 0.055 / 78.383666 - (base - 0.018)) < 0.027
                    for base in ROWBASE
                )
                if (
                    visible
                    and not covered
                    and (
                        (r > 175 and g > 175 and b > 160)
                        or (r > 110 and g < 75 and b < 75)
                    )
                ):
                    allowed.append((u, v, (r, g, b, 255)))
        for v in range(128):
            for u in range(128):
                _, _, color = min(
                    allowed, key=lambda q: (q[0] - u) ** 2 + (q[1] - v) ** 2
                )
                backing.putpixel((u, v), color)
        images[P + "backing_" + f] = backing
        for row, base in enumerate(ROWBASE):
            images[P + "price_" + f + "_" + str(row)] = rectify(
                c,
                (128, 12),
                lambda u, v, base=base: project(
                    (DX0 + u * (DX1 - DX0), Y1, base - 0.005 - v * 0.035), f
                ),
            )
        for row, col, x, y, z, h, r in stock():
            images[P + "drink_" + f + "_" + str(row) + "_" + str(col)] = rectify(
                c,
                (16, 40),
                lambda u, v, x=x, z=z, h=h, r=r: project(
                    (
                        x + DEPTH + (u - 0.5) * r * 1.65,
                        Y1,
                        z + 64 * DEPTH / 78.383666 + h * (1 - v),
                    ),
                    f,
                ),
            )
        for key, rect in [
            ("flap", (PX0 + 0.012, PX1 - 0.012, PZ0 + 0.052, PZ1 - 0.009)),
            ("reader", (0.236, 0.353, 0.650, 0.744)),
            ("return", (0.125, 0.195, 0.764, 0.807)),
            ("small", (0.120, 0.205, 0.895, 0.921)),
        ]:
            x0, x1, z0, z1 = rect
            images[P + key + "_" + f] = rectify(
                c,
                (64, 32) if key == "flap" else (24, 32),
                lambda u, v, x0=x0, x1=x1, z0=z0, z1=z1: project(
                    (x0 + u * (x1 - x0), Y1, z1 - v * (z1 - z0)), f
                ),
            )
        projected_textures(images, c, f)


def hardware_key(key):
    return any(
        key.startswith(P + p)
        for p in ("drink_", "price_", "flap_", "reader_", "return_", "small_")
    )


def bounds_for(mesh, facing):
    result = {}
    for ps, key, uv in mesh.faces:
        if not hardware_key(key):
            continue
        q = [project(p, facing) for p in ps]
        xs, ys = zip(*q)
        b = (
            math.floor(min(xs)) - 1,
            math.floor(min(ys)) - 1,
            math.ceil(max(xs)) + 2,
            math.ceil(max(ys)) + 2,
        )
        if key in result:
            a = result[key]
            b = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
        result[key] = b
    return result


def projected_uv(mesh, facing):
    bounds = bounds_for(mesh, facing)
    for i, (ps, key, uv) in enumerate(mesh.faces):
        if key not in bounds:
            continue
        x0, y0, x1, y1 = bounds[key]
        mesh.faces[i] = (
            ps,
            key,
            [
                ((x - x0 - 0.5) / (x1 - x0 - 1), (y - y0 - 0.5) / (y1 - y0 - 1))
                for x, y in map(lambda p: project(p, facing), ps)
            ],
        )


def projected_textures(images, source, facing):
    mesh = geometry(facing, world=False)
    depth = [-1e9] * (128 * 256)
    owners = [None] * (128 * 256)
    for ps, key, uv in mesh.faces:
        if key == P + "glass":
            continue
        pp = [orient(p, facing) for p in ps]
        a, b, c = pp
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if n[0] * 0.612372 + n[1] * 0.612372 + n[2] * 0.5 <= 0:
            continue
        q = [project(p, facing) for p in ps]
        (ax, ay), (bx, by), (cx, cy) = q
        den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(den) < 1e-10:
            continue
        zs = [p[0] * 0.612372 + p[1] * 0.612372 + p[2] * 0.5 for p in pp]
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
    for key, bbox in bounds_for(mesh, facing).items():
        x0, y0, x1, y1 = bbox
        mask = Image.new("L", (x1 - x0, y1 - y0))
        draw = ImageDraw.Draw(mask)
        for ps, k, uv in mesh.faces:
            if k != key:
                continue
            pp = [orient(p, facing) for p in ps]
            a, b, c = pp
            ab = [b[i] - a[i] for i in range(3)]
            ac = [c[i] - a[i] for i in range(3)]
            normal = (
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            )
            if normal[0] * 0.612372 + normal[1] * 0.612372 + normal[2] * 0.5 <= 0:
                continue
            draw.polygon(
                [(x - x0, y - y0) for x, y in map(lambda p: project(p, facing), ps)],
                fill=255,
            )
        samples = []
        for y in range(y0, y1):
            for x in range(x0, x1):
                if (
                    0 <= x < 128
                    and 0 <= y < 256
                    and mask.getpixel((x - x0, y - y0))
                    and owners[y * 128 + x] == key
                ):
                    color = source.getpixel((x, y))
                    if color[3] > 128:
                        samples.append((x, y, color[:3] + (255,)))
        if not samples:
            continue
        image = Image.new("RGBA", (x1 - x0, y1 - y0))
        for y in range(y0, y1):
            for x in range(x0, x1):
                _, _, color = min(
                    samples, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2
                )
                image.putpixel((x - x0, y - y0), color)
        images[key] = image


def clean_front(image):
    rects = [
        (0.23, 0.36, 0.645, 0.75),
        (0.37, 0.415, 0.73, 0.825),
        (0.12, 0.20, 0.758, 0.814),
        (0.115, 0.21, 0.89, 0.93),
        (0.29, 0.375, 0.115, 0.24),
    ]
    samples = []
    masked = []
    for v in range(image.height):
        z = H * (1 - (v + 0.5) / image.height)
        for u in range(image.width):
            x = X0 + (u + 0.5) / image.width * (X1 - X0)
            c = image.getpixel((u, v))
            r, g, b, a = c
            covered = any(x0 < x < x1 and z0 < z < z1 for x0, x1, z0, z1 in rects)
            if covered:
                masked.append((u, v))
            elif not (
                (DX0 < x < DX1 and DZ0 < z < DZ1) or (PX0 < x < PX1 and PZ0 < z < PZ1)
            ) and ((r > 110 and g < 75 and b < 75) or min(r, g, b) > 175):
                samples.append((u, v, c))
    for u, v in masked:
        _, _, c = min(samples, key=lambda q: (q[0] - u) ** 2 + (q[1] - v) ** 2)
        image.putpixel((u, v), c)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Vending Machine3 needs both original cabinet facings")
    textures(images, source_art)
    facing = "E" if name.endswith("_21") else "S"
    return (
        geometry(facing),
        "Red/white dotted vending cabinet with original opposite-side wraps and front labels, real recessed three-row drink display, shelves/selection buttons, clear pane, payment hardware, pickup pocket/tilted flap, service louvers and grounded plinth",
    )
