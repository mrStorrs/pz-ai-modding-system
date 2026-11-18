"""Source-shaped curved police reception counter and its original desk equipment."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_crane import triangulate, area

P = "police_reception_desk_"
NAMES = {f"shisan_rpd_{i}" for i in range(96, 100)}
K = 78.383666
TOP = 73 / K
XC = -0.3125
LEFT = 2.46875
RIGHT = 0.609375
REAR = -0.5
CAP_SHIFT = 0.171875


def project(p):
    x, y, z = p
    return 256 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def point(px, py, z):
    d = (px - 256) / 64
    s = (py - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x * s for x in a)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def unit(a):
    return mul(a, 1 / math.sqrt(dot(a, a)))


def lerp(a, b, t):
    return add(a, mul(sub(b, a), t))


def outline(ro, ri, steps=18, right=RIGHT, innerfront=None, rear=REAR):
    ao = math.acos((rear - XC) / ro)
    ai = math.acos((rear - XC) / ri)
    po = [
        (
            XC + ro * math.cos(ao * (1 - i / steps)),
            LEFT + ro * math.sin(ao * (1 - i / steps)),
        )
        for i in range(steps + 1)
    ]
    po += [
        (XC + ro * math.cos(ao * i / steps), right - ro * math.sin(ao * i / steps))
        for i in range(steps + 1)
    ]
    po += [
        (
            XC + ri * math.cos(ai * (1 - i / steps)),
            right - ri * math.sin(ai * (1 - i / steps)),
        )
        for i in range(steps + 1)
    ]
    po += [
        (XC + ri * math.cos(ai * i / steps), LEFT + ri * math.sin(ai * i / steps))
        for i in range(steps + 1)
    ]
    if innerfront is not None:
        n = 2 * (steps + 1)
        po = po[:n] + [
            (rear + (x - rear) * (innerfront - rear) / (XC + ri - rear), y)
            for x, y in po[n:]
        ]
    return po if area(po) > 0 else po[::-1]


def ribbon(m, profile, key, topkey=None, right=RIGHT, innerfront=None, rear=REAR):
    rows = [
        [
            (x, y, z)
            for x, y in outline(ro, ri, right=right, innerfront=innerfront, rear=rear)
        ]
        for ro, ri, z in profile
    ]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j], b[i]], P + key)
    for row, rev, mat in ((rows[0], True, key), (rows[-1], False, topkey or key)):
        poly, ts = triangulate([(p[0], p[1]) for p in row], [])
        for ids in ts:
            ps = [(poly[i][0], poly[i][1], row[0][2]) for i in ids]
            m.face(ps[::-1] if rev else ps, P + mat)


def tube(m, points, radii, key, sides=8, closed=False):
    rows = []
    for i, p in enumerate(points):
        prev = points[(i - 1) % len(points)] if closed else points[max(0, i - 1)]
        nxt = (
            points[(i + 1) % len(points)]
            if closed
            else points[min(len(points) - 1, i + 1)]
        )
        t = unit(sub(nxt, prev))
        ref = (1, 0, 0) if abs(t[0]) < 0.8 else (0, 1, 0)
        u = unit(cross(t, ref))
        v = cross(t, u)
        r = radii[i] if isinstance(radii, list) else radii
        rows.append(
            [
                add(
                    p,
                    mul(
                        add(
                            mul(u, math.cos(j * math.tau / sides)),
                            mul(v, math.sin(j * math.tau / sides)),
                        ),
                        r,
                    ),
                )
                for j in range(sides)
            ]
        )
    for k in range(len(rows) if closed else len(rows) - 1):
        a, b = rows[k], rows[(k + 1) % len(rows)]
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], P + key)
    if not closed:
        m.face(rows[0][::-1], P + key)
        m.face(rows[-1], P + key)


def lathe(m, c, profile, key, sides=16):
    rows = [
        [
            (
                c[0] + r * math.cos(i * math.tau / sides),
                c[1] + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for k, a in enumerate(rows):
        b = rows[(k + 1) % len(rows)]
        r0 = profile[k][0]
        r1 = profile[(k + 1) % len(rows)][0]
        if r0 == r1 == 0:
            continue
        for i in range(sides):
            j = (i + 1) % sides
            if r0 == 0:
                m.face([a[i], b[j], b[i]], P + key)
            elif r1 == 0:
                m.face([a[i], a[j], b[i]], P + key)
            else:
                m.face([a[i], a[j], b[j], b[i]], P + key)


def box(m, a, b, key):
    m.box(a[0], b[0], a[1], b[1], a[2], b[2], P + key)


def pilaster(m, cy, angle):
    row = []
    for r in (0.735, 0.779):
        row.append(
            [
                (XC + r * math.cos(angle + da), cy + r * math.sin(angle + da), z)
                for da, z in (
                    (-0.035, 0.16),
                    (0.035, 0.16),
                    (0.035, TOP - 0.09),
                    (-0.035, TOP - 0.09),
                )
            ]
        )
    m.face(row[1], P + "mould")
    m.face(row[0][::-1], P + "mould")
    for i in range(4):
        j = (i + 1) % 4
        m.face([row[0][j], row[1][j], row[1][i], row[0][i]], P + "mould")


def fixture(m, base, screen, key):
    x, y = base
    lathe(
        m,
        base,
        [
            (0, TOP - 0.002),
            (0.096, TOP - 0.002),
            (0.096, TOP + 0.018),
            (0.079, TOP + 0.035),
            (0.078, TOP + 0.052),
            (0.054, TOP + 0.069),
            (0, TOP + 0.069),
        ],
        key + "base",
    )
    head = [point(px, py, TOP + 0.38) for px, py in screen]
    center = tuple(sum(p[i] for p in head) / 4 for i in range(3))
    tip = lerp(head[2], head[3], 0.5)
    points = [
        (x, y, TOP + 0.055),
        (x, y, TOP + 0.13),
        lerp((x, y, TOP + 0.15), tip, 0.35),
        lerp((x, y, TOP + 0.15), tip, 0.75),
        tip,
    ]
    tube(m, points, [0.013, 0.012, 0.010, 0.009, 0.008], key + "stem", 8)
    tube(m, head, 0.007, key + "loop", 8, True)
    a, b = lerp(head[0], head[1], 0.28), lerp(head[0], head[1], 0.68)
    tube(m, [a, b], 0.016, key + "black", 10)
    return {
        "base": base,
        "stem": points,
        "head": head,
        "head_center": center,
        "tip": tip,
    }


def build():
    m = Mesh()
    ribbon(
        m,
        [
            (0.795, 0.610, 0),
            (0.805, 0.610, 0.025),
            (0.805, 0.610, 0.075),
            (0.77, 0.615, 0.13),
            (0.77, 0.615, 0.185),
        ],
        "mould",
        right=0.39,
        rear=-0.632,
    )
    ribbon(
        m,
        [(0.75, 0.625, 0.145), (0.75, 0.625, TOP - 0.06)],
        "panel",
        right=0.39,
        rear=-0.623,
    )
    ribbon(
        m,
        [(0.776, 0.735, 0.17), (0.776, 0.735, 0.225)],
        "mould",
        right=0.39,
        rear=-0.628,
    )
    ribbon(
        m,
        [(0.776, 0.735, TOP - 0.17), (0.776, 0.735, TOP - 0.065)],
        "mould",
        right=0.39,
        rear=-0.627,
    )
    ribbon(
        m,
        [
            (0.97, 0.405, TOP - 0.075),
            (1, 0.390625, TOP - 0.057),
            (1, 0.390625, TOP - 0.012),
            (0.99, 0.400625, TOP),
        ],
        "cap_edge",
        "top",
        innerfront=0,
    )
    for y in (0.39, 1.55, LEFT):
        box(
            m,
            (XC + 0.727, y - 0.035, 0.16),
            (XC + 0.779, y + 0.035, TOP - 0.09),
            "mould",
        )
    for cy, sgn in ((LEFT, 1), (0.39, -1)):
        for angle in (0.40, 0.95, 1.65):
            pilaster(m, cy, angle * sgn)
    # A finite wood collar and post carry the original front-facing desk sign.
    box(m, (0.069, 2.319, TOP - 0.002), (0.149, 2.399, TOP + 0.105), "postwood")
    box(m, (0.087, 2.337, TOP + 0.08), (0.131, 2.381, 1.87), "postwood")
    sign = Mesh()
    sign.box(0.105, 0.137, 1.88, 2.34, 1.70, 1.83, P + "sign_rear")
    for ps, key, uv in sign.faces:
        m.face(ps, P + "sign" if all(abs(p[0] - 0.137) < 1e-9 for p in ps) else key, uv)
    # Source-visible black hanging panel and its two finite bright suspension bars.
    box(m, (0.40, 2.16, TOP + 0.13), (0.46, 2.46, TOP + 0.22), "case")
    for yy in (2.20, 2.42):
        tube(
            m,
            [(0.43, yy, TOP + 0.215), (0.497, yy, TOP + 0.38)],
            0.008,
            "case_handle",
            8,
        )
    fixtures = [
        fixture(
            m,
            (0.4375, 2.1875),
            [(132, 215), (148, 207), (154, 210), (138, 218)],
            "fixture0_",
        ),
        fixture(
            m,
            (0.4140625, 0.4609375),
            [(249, 155), (257, 147), (263, 150), (255, 158)],
            "fixture1_",
        ),
    ]
    # Inclined typewriter body, actual carriage/roller, spool cups and staff-side keys.
    x0, x1 = -0.42, -0.14
    y0, y1 = -0.25, 0
    z = TOP - 0.002
    low = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    high = [
        (x0, y0, TOP + 0.06),
        (x1, y0, TOP + 0.16),
        (x1, y1, TOP + 0.16),
        (x0, y1, TOP + 0.06),
    ]
    m.face(low[::-1], P + "typewriter")
    m.face(high, P + "typewriter")
    for i in range(4):
        j = (i + 1) % 4
        m.face([low[i], low[j], high[j], high[i]], P + "typewriter")
    for yy in (-0.215, -0.035):
        lathe(
            m,
            (-0.28, yy),
            [
                (0, TOP + 0.085),
                (0.039, TOP + 0.085),
                (0.039, TOP + 0.142),
                (0.032, TOP + 0.166),
                (0, TOP + 0.166),
            ],
            "spool",
            16,
        )
    for yy in (y0 + 0.008, y1 - 0.008):
        box(
            m,
            (-0.198, yy - 0.009, TOP + 0.125),
            (-0.15, yy + 0.009, TOP + 0.225),
            "mechanism",
        )
    tube(
        m,
        [(-0.174, y0 - 0.018, TOP + 0.212), (-0.174, y1 + 0.018, TOP + 0.212)],
        0.021,
        "roller",
        12,
    )
    box(m, (-0.157, y0 - 0.01, TOP + 0.205), (-0.153, y1 + 0.01, TOP + 0.226), "paper")
    tube(
        m,
        [(-0.143, y0 - 0.02, TOP + 0.181), (-0.143, y1 + 0.02, TOP + 0.181)],
        0.006,
        "mechanism",
        8,
    )
    for row in range(3):
        xx = -0.403 + row * 0.025
        deck = TOP + 0.06 + (xx - x0) / (x1 - x0) * 0.10
        for col in range(6):
            yy = -0.225 + col * 0.039
            lathe(
                m,
                (xx, yy),
                [
                    (0, deck - 0.002),
                    (0.009, deck - 0.002),
                    (0.009, deck + 0.014),
                    (0, deck + 0.014),
                ],
                "keys",
                8,
            )
    # Fit this source machine's low carriage and original desktop footprint.
    for i, (ps, key, uv) in enumerate(m.faces):
        if key in {
            P + k
            for k in ("typewriter", "spool", "mechanism", "roller", "paper", "keys")
        }:
            dz = (
                -0.025
                if key == P + "spool"
                else (
                    -0.06
                    if key in {P + "mechanism", P + "roller"}
                    else -0.05 if key == P + "paper" else 0
                )
            )
            m.faces[i] = ([add(p, (0.04, 0.08, dz)) for p in ps], key, uv)
    out = Mesh()
    for ps, key, uv in m.faces:
        if (
            key in {P + k for k in ("mould", "panel", "cap_edge", "postwood")}
            and dot(
                cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])), (0.612372, 0.612372, 0.5)
            )
            < 0
        ):
            key = P + ("wood_back_cap" if key == P + "cap_edge" else "wood_back")
        for i in range(1, len(ps) - 1):
            out.face([ps[0], ps[i], ps[i + 1]], key, [(0, 0)] * 3)
    out.smooth(
        {
            P + k
            for k in (
                "cap_edge",
                "panel",
                "mould",
                "fixture0_base",
                "fixture1_base",
                "spool",
                "roller",
            )
        }
    )
    return out, fixtures


def ranges(mesh):
    result = {}
    for ps, key, uv in mesh.faces:
        q = [project(p) for p in ps]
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


def prepare(images, source_art, mesh):
    if P + "top" in images:
        return
    source = Image.new("RGBA", (384, 384))
    for name in sorted(NAMES, reverse=True):
        values, image = source_art[name]
        gy = 99 - int(name.rsplit("_", 1)[1])
        source.alpha_composite(image, (192 - 64 * gy + values[4], 32 * gy + values[5]))
    depth = [-1e9] * (384 * 384)
    owners = [None] * (384 * 384)
    shades = [1.0] * (384 * 384)
    cam = (0.612372, 0.612372, 0.5)
    for face_index, (ps, key, uv) in enumerate(mesh.faces):
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        if dot(n, cam) <= 0:
            continue
        (ax, ay), (bx, by), (cx, cy) = [project(p) for p in ps]
        den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(den) < 1e-10:
            continue
        dz = [dot(p, cam) for p in ps]
        nn = unit(n)
        lights = [
            0.65 + 0.35 * max(0, dot(q, (0.3, 0.4, 0.8660254)))
            for q in mesh.face_normals.get(face_index, [nn] * 3)
        ]
        for y in range(
            max(0, math.floor(min(ay, by, cy))),
            min(384, math.ceil(max(ay, by, cy)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(ax, bx, cx))),
                min(384, math.ceil(max(ax, bx, cx)) + 1),
            ):
                dx, dy = x + 0.5 - ax, y + 0.5 - ay
                v = (dx * (cy - ay) - dy * (cx - ax)) / den
                w = ((bx - ax) * dy - (by - ay) * dx) / den
                u = 1 - v - w
                if min(u, v, w) < -1e-8:
                    continue
                z = u * dz[0] + v * dz[1] + w * dz[2]
                j = y * 384 + x
                if z > depth[j]:
                    depth[j] = z
                    owners[j] = key
                    shades[j] = u * lights[0] + v * lights[1] + w * lights[2]
    pools = {"wood": [], "black": [], "metal": [], "paper": []}
    for y in range(120, 333):
        for x in range(300):
            r, g, b, a = source.getpixel((x, y))
            if a < 180:
                continue
            c = (r, g, b, 255)
            if r > g * 1.45 and g > b * 1.2 and r > 25:
                pools["wood"].append((x, y, c))
            if (
                max(r, g, b) < 80
                and max(r, g, b) - min(r, g, b) < 35
                and (
                    (120 < x < 158 and 205 < y < 240)
                    or (220 < x < 270 and 120 < y < 155)
                )
            ):
                pools["black"].append((x, y, c))
            if (
                min(r, g, b) > 120
                and abs(r - g) < 70
                and (
                    (120 < x < 158 and 205 < y < 240)
                    or (243 < x < 267 and 145 < y < 185)
                    or (224 < x < 266 and 125 < y < 151)
                )
            ):
                pools["metal"].append((x, y, c))
            if min(r, g, b) > 150 and 125 < y < 145 and 225 < x < 264:
                pools["paper"].append((x, y, c))
    for key, (x0, y0, x1, y1) in ranges(mesh).items():
        if key.startswith(P + "wood_back"):
            field = source.transform(
                (64, 128),
                Image.Transform.AFFINE,
                (0.4, -0.4, 195.2, 0.2, 0.2, 191),
                Image.Resampling.BICUBIC,
            )
            assert min(field.getchannel("A").getdata()) >= 200
            field = field.point(
                lambda c: min(255, round(c / (0.65 + 0.35 * 0.8660254)))
            )
            field.putalpha(255)
            images[key] = field
            continue
        if key == P + "sign_rear":
            navy = [
                source.getpixel((x, y))[:3]
                for y in range(145, 171)
                for x in range(115, 145)
                if source.getpixel((x, y))[3] >= 200
                and (lambda r, g, b: r < 40 and g < 50 and b < 85 and b > r)(
                    *source.getpixel((x, y))[:3]
                )
            ]
            navy.sort(key=sum)
            images[key] = Image.new("RGBA", (4, 4), navy[len(navy) // 2] + (255,))
            continue
        wood = key in {
            P + k
            for k in (
                "top",
                "cap_edge",
                "panel",
                "mould",
                "postwood",
                "fixture0_base",
                "fixture1_base",
            )
        }
        kind = (
            "wood"
            if wood
            else (
                "paper"
                if key == P + "paper"
                else (
                    "metal"
                    if any(t in key for t in ("stem", "loop", "handle", "mechanism"))
                    else "black"
                )
            )
        )
        samples = []
        for y in range(max(0, y0), min(384, y1)):
            for x in range(max(0, x0), min(384, x1)):
                if owners[y * 384 + x] != key:
                    continue
                r, g, b, a = source.getpixel((x, y))
                if a < 160:
                    continue
                okay = (
                    (r > g * 1.3 and g > b * 1.15 and r > 20)
                    if wood
                    else (
                        (min(r, g, b) > 100)
                        if kind in ("metal", "paper")
                        else max(r, g, b) < 110
                        and max(r, g, b) - min(r, g, b) < 40
                        and r < g * 1.5 + 5
                    )
                )
                if okay or key == P + "sign":
                    shade = shades[y * 384 + x] if wood else 1
                    samples.append(
                        (
                            x,
                            y,
                            tuple(min(255, round(c / shade)) for c in (r, g, b))
                            + (255,),
                        )
                    )
        if not samples:
            samples = pools[kind]
        if not samples:
            raise ValueError("Missing physical original finish " + key)
        im = Image.new("RGBA", (x1 - x0, y1 - y0))
        queue = deque()
        seen = set()
        for x, y, c in samples:
            xx = min(max(x - x0, 0), im.width - 1)
            yy = min(max(y - y0, 0), im.height - 1)
            q = (xx, yy)
            if q not in seen:
                im.putpixel(q, c)
                seen.add(q)
                queue.append(q)
        while queue:
            x, y = queue.popleft()
            c = im.getpixel((x, y))
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= q[0] < im.width and 0 <= q[1] < im.height and q not in seen:
                    im.putpixel(q, c)
                    seen.add(q)
                    queue.append(q)
        images[key] = im


def clip_y(vertices, limit, sign):
    if not vertices:
        return []
    out = []
    prev = vertices[-1]
    before = sign * (prev[0][1] - limit)
    for cur in vertices:
        now = sign * (cur[0][1] - limit)
        if (before <= 0) != (now <= 0):
            t = before / (before - now)
            out.append(
                (
                    lerp(prev[0], cur[0], t),
                    lerp(prev[1], cur[1], t),
                    lerp(prev[2], cur[2], t),
                )
            )
        if now <= 0:
            out.append(cur)
        prev = cur
        before = now
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    mesh, fixtures = build()
    prepare(images, source_art, mesh)
    bboxes = ranges(mesh)
    for i, (ps, key, uv) in enumerate(mesh.faces):
        x0, y0, x1, y1 = bboxes[key]
        coords = (
            [((p[1] + 0.5) / 4, p[2] / 1.9) for p in ps]
            if key.startswith(P + "wood_back")
            else [
                ((x - x0 - 0.5) / (x1 - x0 - 1), (y - y0 - 0.5) / (y1 - y0 - 1))
                for x, y in map(project, ps)
            ]
        )
        mesh.faces[i] = (ps, key, coords)
    gy = int(props["SpriteGridPos"].split(",")[1])
    mesh = mesh.transformed(dy=-gy)
    out = Mesh()
    for i, (ps, key, uv) in enumerate(mesh.faces):
        normal = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        nn = mesh.face_normals.get(i, [normal] * len(ps))
        # The original right end owns its complete overhanging desktop fixture.
        if key.startswith(P + "fixture1_"):
            if gy == 0:
                out.face(ps, key, uv, nn)
            continue
        vertices = list(zip(ps, uv, nn))
        shift = (
            CAP_SHIFT if key in {P + "cap_edge", P + "top", P + "wood_back_cap"} else 0
        )
        if gy > 0:
            if all(abs(p[1] + 0.5 - shift) < 1e-12 for p in ps):
                continue
            vertices = clip_y(vertices, -0.5 + shift, -1)
        if gy < 3:
            vertices = clip_y(vertices, 0.5 + shift, 1)
        clean = []
        for q in vertices:
            if not clean or math.dist(q[0], clean[-1][0]) > 1e-8:
                clean.append(q)
        if len(clean) > 1 and math.dist(clean[0][0], clean[-1][0]) < 1e-8:
            clean.pop()
        if len(clean) >= 3:
            out.face(
                [q[0] for q in clean],
                key,
                [q[1] for q in clean],
                [unit(q[2]) for q in clean],
            )
    return (
        out,
        "Curved police reception counter, original molded wood panels/open staff side, supported desk sign, hanging black panel, two open-head metal fixtures and finite typewriter carriage/spools/keys; exclusive four-cell assembly with source-owned right fixture",
    )
