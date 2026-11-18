"""Source-shaped molded folding chairs with finite crossed tubular frames."""

import math
from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {f"furniture_seating_indoor_erika_03_{i}" for i in range(16, 24)}
ROT = {"S": 0, "E": -90, "N": 180, "W": 90}


def rounded(rx, ry, r, steps=5):
    out = []
    for cx, cy, start in [
        (rx - r, ry - r, 0),
        (-rx + r, ry - r, 90),
        (-rx + r, -ry + r, 180),
        (rx - r, -ry + r, 270),
    ]:
        for j in range(steps + 1):
            a = math.radians(start + j * 90 / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def shell(m, rows, key):
    start = len(m.faces)
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rows[-1], key)
    return start, len(m.faces) - 1


def unit(v):
    l = math.sqrt(sum(x * x for x in v))
    return tuple(x / l for x in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def bent_frame(m, path, material, radius=0.025):
    curve = [path[0]]
    for i in range(1, len(path) - 1):
        a, b, c = path[i - 1 : i + 2]
        u = unit(tuple(a[j] - b[j] for j in range(3)))
        v = unit(tuple(c[j] - b[j] for j in range(3)))
        q = [tuple(b[j] + 0.075 * t[j] for j in range(3)) for t in (u, v)]
        for k in range(5):
            t = k / 4
            curve.append(
                tuple(
                    (1 - t) ** 2 * q[0][j] + 2 * t * (1 - t) * b[j] + t * t * q[1][j]
                    for j in range(3)
                )
            )
    curve.append(path[-1])
    rows = []
    previous = None
    for i, p in enumerate(curve):
        lo = curve[max(0, i - 1)]
        hi = curve[min(len(curve) - 1, i + 1)]
        tangent = unit(tuple(hi[j] - lo[j] for j in range(3)))
        if previous is None:
            u = unit(cross(tangent, (1, 0, 0)))
        else:
            d = sum(a * b for a, b in zip(previous, tangent))
            u = unit(tuple(previous[j] - d * tangent[j] for j in range(3)))
        v = cross(tangent, u)
        previous = u
        rows.append(
            [
                tuple(
                    p[j]
                    + radius
                    * (
                        math.cos(math.tau * k / 10) * u[j]
                        + math.sin(math.tau * k / 10) * v[j]
                    )
                    for j in range(3)
                )
                for k in range(10)
            ]
        )
    shell(m, rows, material)


def full(art, name):
    v, im = art[name]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    return c


def finish(images, art, black):
    base = 20 if black else 16
    source = full(art, f"furniture_seating_indoor_erika_03_{base}")
    prefix = "erikas_chair_parent_" + ("black_" if black else "grey_")
    metal = "erikas_chair_parent_steel"
    seat = prefix + "seat"
    back = prefix + "back"
    foot = "erikas_chair_parent_feet"
    if seat not in images:
        for key, box, shade in [
            (seat, (49, 187, 63, 198), 0.953108891),
            (back, (62, 150, 73, 162), 0.88),
        ]:
            q = [p[:3] for p in source.crop(box).getdata() if p[3] >= 200]
            if not q:
                raise ValueError("Missing observed plastic finish")
            rgb = tuple(
                min(255, round(median(p[i] for p in q) / shade)) for i in range(3)
            )
            images[key] = Image.new("RGBA", (2, 2), rgb + (255,))
    if metal not in images:
        c = full(art, "furniture_seating_indoor_erika_03_16")
        q = [
            p[:3]
            for p in c.crop((49, 143, 57, 167)).getdata()
            if p[3] >= 200 and min(p[:3]) >= 90 and max(p[:3]) - min(p[:3]) < 35
        ]
        if not q:
            raise ValueError("Missing observed coated steel")
        rgb = tuple(min(255, round(median(p[i] for p in q) / 0.94)) for i in range(3))
        images[metal] = Image.new("RGBA", (2, 2), rgb + (255,))
        images[foot] = Image.new("RGBA", (2, 2), (24, 26, 28, 255))
    rim = prefix + "rim"
    backrim = prefix + "back_rim"
    if rim not in images:
        for key, poly in [
            (rim, [(53, 180), (84, 193), (83, 199), (62, 210), (31, 194), (31, 190)]),
            (backrim, [(58, 138), (88, 152), (84, 175), (49, 161)]),
        ]:
            mask = Image.new("1", source.size)
            ImageDraw.Draw(mask).polygon(poly, fill=1)
            q = [
                source.getpixel((x, y))[:3]
                for y in range(134, 212)
                for x in range(26, 105)
                if mask.getpixel((x, y))
                and source.getpixel((x, y))[3] >= 200
                and 25 < max(source.getpixel((x, y))[:3]) < (90 if black else 130)
            ]
            if not q:
                raise ValueError("No observed molding edge paint")
            q.sort(key=sum)
            rgb = q[len(q) // 5]
            images[key] = Image.new(
                "RGBA", (2, 2), tuple(min(255, round(c / 0.90)) for c in rgb) + (255,)
            )
    return seat, back, metal, foot, rim, backrim


def chair(seat, back, metal, foot, rim, backrim, rear):
    m = Mesh()
    b = -0.414 if rear else -0.164
    seat_y = 0.02 if rear else 0.10
    upper_width = 0.235 if rear else 0.25
    h = 0.940 if rear else 0.963
    seat_dz = 0
    support_z = 0.425 + seat_dz
    front = 0.265 if rear else 0.150
    floorz = 0.028
    backfoot = -0.140 if rear else -0.220
    support = seat_y - 0.05
    hinge_z = floorz + (front - backfoot) / (
        (support - backfoot) / (support_z - floorz) - (b - front) / (h - floorz)
    )
    hinge_y = front + (b - front) * (hinge_z - floorz) / (h - floorz)
    foot_width = 0.145 if rear else 0.25
    bent_frame(
        m,
        [
            (-upper_width, b, h),
            (-foot_width, front, floorz),
            (foot_width, front, floorz),
            (upper_width, b, h),
        ],
        metal,
    )
    bent_frame(
        m,
        [
            (-0.25, support, support_z),
            (-0.25, backfoot, floorz),
            (0.25, backfoot, floorz),
            (0.25, support, support_z),
        ],
        metal,
    )
    for side in (-1, 1):
        x = side * 0.25
        main_x = foot_width + (upper_width - foot_width) * (hinge_z - floorz) / (
            h - floorz
        )
        m.segment(
            (side * (main_x - 0.023), hinge_y, hinge_z),
            (side * (0.25 + 0.023), hinge_y, hinge_z),
            0.027,
            metal,
            sides=10,
        )
        m.segment(
            (side * 0.240, seat_y - 0.13, 0.388 + seat_dz),
            (side * 0.240, seat_y + 0.13, 0.388 + seat_dz),
            0.010,
            metal,
            sides=8,
        )
        for xx, y in [(side * foot_width, front), (x, backfoot)]:
            m.segment((xx, y, 0), (xx, y, 0.050), 0.027, foot, sides=10)
    for y in (seat_y - 0.12, seat_y + 0.12):
        m.segment(
            (-0.242, y, 0.388 + seat_dz),
            (0.242, y, 0.388 + seat_dz),
            0.010,
            metal,
            sides=8,
        )
    flat = []
    outline = rounded(0.280, 0.230, 0.10)
    rows = [
        [(x * scale, seat_y + y * scale, z + seat_dz) for x, y in outline]
        for scale, z in [
            (0.93, 0.385),
            (1, 0.397),
            (1, 0.418),
            (0.87, 0.425),
            (0.80, 0.410),
        ]
    ]
    flat.extend(shell(m, rows, rim))
    pad = rounded(0.232, 0.180, 0.120)
    shell(
        m,
        [
            [(x * scale, seat_y + y * scale, z + seat_dz) for x, y in pad]
            for scale, z in [
                (0.96, 0.408),
                (1, 0.420),
                (0.95, 0.444),
                (0.78, 0.465),
                (0.35, 0.475),
            ]
        ],
        seat,
    )
    z0, z1 = 0.680, 0.935
    zc = (z0 + z1) / 2
    poly = rounded(0.220, (z1 - z0) / 2, 0.035)[::-1]
    slope = (b - front) / (h - floorz)
    n = (0, 1, -slope)
    ll = math.sqrt(sum(q * q for q in n))
    n = tuple(q / ll for q in n)
    rows = []
    for scale, depth in [(0.94, -0.022), (1, -0.018), (1, 0.003), (0.94, 0.010)]:
        rows.append(
            [
                (
                    x * scale + n[0] * depth,
                    front + slope * ((zc + dz * scale) - floorz) + n[1] * depth,
                    zc + dz * scale + n[2] * depth,
                )
                for x, dz in poly
            ]
        )
    for side in (-1, 1):
        for z in (0.705, 0.915):
            yy = front + slope * (z - floorz) - 0.010
            m.segment(
                (side * 0.250, yy, z), (side * 0.210, yy, z), 0.010, metal, sides=8
            )
    flat.extend(shell(m, rows, backrim))
    poly2 = rounded(0.180, 0.085, 0.045)[::-1]
    zc2 = 0.805
    inset = []
    for scale, depth in [(0.96, 0.008), (1, 0.011), (0.95, 0.017)]:
        inset.append(
            [
                (
                    x * scale + n[0] * depth,
                    front + slope * ((zc2 + dz * scale) - floorz) + n[1] * depth,
                    zc2 + dz * scale + n[2] * depth,
                )
                for x, dz in poly2
            ]
        )
    flat.extend(shell(m, inset, back))
    m.smooth({seat, back, metal, rim, backrim})
    for index in flat:
        ps, key, uv = m.faces[index]
        n = unit(
            cross(
                tuple(ps[1][j] - ps[0][j] for j in range(3)),
                tuple(ps[2][j] - ps[0][j] for j in range(3)),
            )
        )
        m.face_normals[index] = [n] * len(ps)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Erikas_Tiles" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All eight original chair facings required")
    index = int(name.rsplit("_", 1)[1])
    black = index >= 20
    facing = props.get("Facing")
    expected = ["S", "E", "N", "W"][(index - 16) % 4]
    if (
        facing != expected
        or props.get("CustomName") != "Chair"
        or props.get("GroupName") != ("Black Folding" if black else "Grey Folding")
    ):
        raise ValueError("Chair source identity changed")
    keys = finish(images, source_art, black)
    m = chair(*keys, facing in ("N", "W")).transformed(degrees=ROT[facing])
    return (
        m,
        "Finite molded folding chair, raised rounded pan, beveled back shell, bent folding frames, hinges and grounded feet; separate rear-art frame stance and hidden joinery inferred",
    )
