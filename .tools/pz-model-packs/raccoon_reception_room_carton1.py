"""Empty carton with real cardboard shell, folded flaps and original side strip."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "reception_room_carton1_"
NAMES = {"shisan_rpd4_110", "shisan_rpd4_111"}
K = 78.383666
W = 0.42
D = 0.265
H = 20 / K
WALL = 0.005
FLOOR = 0.008
FLARE = 0.04
DROP = 0.18
BOARD = 0.0035
CY = 0.0078125
ANGLES = {"shisan_rpd4_110": 0, "shisan_rpd4_111": 90}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x * s for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    return mul(a, 1 / math.sqrt(dot(a, a)))


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def pose(p, angle):
    a = math.radians(angle)
    x, y, z = p
    y += CY
    return (
        x * math.cos(a) - y * math.sin(a) + (0.01171875 if angle == 90 else 0.00390625),
        x * math.sin(a)
        + y * math.cos(a)
        + (0.00390625 if angle == 90 else -0.00390625),
        z,
    )


def quad_point(ps, u, v):
    if v <= u:
        return add(add(mul(ps[0], 1 - u), mul(ps[1], u - v)), mul(ps[2], v))
    return add(add(mul(ps[0], 1 - v), mul(ps[2], u)), mul(ps[3], v - u))


def build():
    m = Mesh()
    surfaces = {}
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]

    def face(ps, key):
        m.face(ps, key, uv)
        surfaces.setdefault(key, ps)

    outer = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    inner = [
        (-W / 2 + WALL, -D / 2 + WALL),
        (W / 2 - WALL, -D / 2 + WALL),
        (W / 2 - WALL, D / 2 - WALL),
        (-W / 2 + WALL, D / 2 - WALL),
    ]
    sides = ["ny", "px", "py", "nx"]
    for i, side in enumerate(sides):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        face(
            [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], H), (a[0], a[1], H)],
            "outer_" + side,
        )
        face(
            [
                (c[0], c[1], FLOOR),
                (c[0], c[1], H),
                (d[0], d[1], H),
                (d[0], d[1], FLOOR),
            ],
            "inner_" + side,
        )
        face(
            [(a[0], a[1], H), (b[0], b[1], H), (d[0], d[1], H), (c[0], c[1], H)], "rim"
        )
    face([(x, y, 0) for x, y in outer[::-1]], "bottom")
    face([(x, y, FLOOR) for x, y in inner], "floor")
    flaps = []
    for i, side in enumerate(sides):
        a, b = outer[i], outer[(i + 1) % 4]
        t = unit((b[0] - a[0], b[1] - a[1], 0))
        out = (t[1], -t[0], 0)
        ra = add((a[0], a[1], H), mul(t, 0.004))
        rb = sub((b[0], b[1], H), mul(t, 0.004))
        fa = add(add((a[0], a[1], H - DROP), mul(t, 0.009)), mul(out, FLARE))
        fb = add(sub((b[0], b[1], H - DROP), mul(t, 0.009)), mul(out, FLARE))
        ps = [rb, ra, fa, fb]
        normal = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        front = [add(p, mul(normal, BOARD / 2)) for p in ps]
        back = [sub(p, mul(normal, BOARD / 2)) for p in ps]
        face(front, "flap_" + side + "_outer")
        face(back[::-1], "flap_" + side + "_inner")
        for j in range(4):
            k = (j + 1) % 4
            face([front[k], front[j], back[j], back[k]], "edge")
        root = tuple((ra[j] + rb[j]) / 2 for j in range(3))
        free = tuple((fa[j] + fb[j]) / 2 for j in range(3))
        flaps.append(
            {"side": side, "root": root, "free": free, "normal": normal, "front": front}
        )
    return m, surfaces, flaps


def owner_map(mesh):
    depth = [-1e9] * 32768
    owners = [None] * 32768
    cam = (0.612372, 0.612372, 0.5)
    for ps, key, uv in mesh.faces:
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        if dot(n, cam) <= 0:
            continue
        q = [project(p) for p in ps]
        dd = [dot(p, cam) for p in ps]
        for j in range(1, len(ps) - 1):
            (ax, ay), (bx, by), (cx, cy) = [q[k] for k in (0, j, j + 1)]
            den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(den) < 1e-12:
                continue
            for y in range(
                max(0, math.floor(min(ay, by, cy))),
                min(256, math.ceil(max(ay, by, cy)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(ax, bx, cx))),
                    min(128, math.ceil(max(ax, bx, cx)) + 1),
                ):
                    dx, dy = x + 0.5 - ax, y + 0.5 - ay
                    v = (dx * (cy - ay) - dy * (cx - ax)) / den
                    w = ((bx - ax) * dy - (by - ay) * dx) / den
                    u = 1 - v - w
                    if min(u, v, w) < -1e-9:
                        continue
                    z = u * dd[0] + v * dd[j] + w * dd[j + 1]
                    idx = y * 128 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        owners[idx] = key
    return owners


def is_brown(c):
    return (
        c[0] > c[1] * 1.08
        and c[1] > c[2] * 1.15
        and c[0] - c[1] > 10
        and c[1] - c[2] > 15
    )


def prepare(images, art):
    marker = P + "110_outer_px"
    if marker in images and images[marker].info.get("complete"):
        return
    base, surfaces, flaps = build()
    data = {}
    pools = {}
    for name in sorted(NAMES):
        angle = ANGLES[name]
        world = Mesh()
        for ps, key, uv in base.faces:
            world.face([pose(p, angle) for p in ps], key, uv)
        owners = owner_map(world)
        v, im = art[name]
        source = Image.new("RGBA", (128, 256))
        source.alpha_composite(im, (v[4], v[5]))
        fields = {}
        pool = []
        for y in range(193, 236):
            for x in range(37, 91):
                r, g, b, a = source.getpixel((x, y))
                if a >= 180 and is_brown((r, g, b)):
                    pool.append((r, g, b, 255))
        if not pool:
            raise ValueError("Missing original cardboard surface")
        pools[name] = pool
        for key, ps in surfaces.items():
            size = (
                (96, 96)
                if key == "outer_px"
                else ((32, 32) if key not in ("rim", "edge", "bottom") else (4, 4))
            )
            ww, hh = size
            normal = unit(
                cross(
                    sub(pose(ps[1], angle), pose(ps[0], angle)),
                    sub(pose(ps[2], angle), pose(ps[0], angle)),
                )
            )
            shade = 0.65 + 0.35 * max(0, dot(normal, (0.3, 0.4, 0.8660254)))
            samples = {}
            for yy in range(hh):
                for xx in range(ww):
                    p = pose(quad_point(ps, xx / (ww - 1), yy / (hh - 1)), angle)
                    sx, sy = project(p)
                    ix, iy = math.floor(sx), math.floor(sy)
                    if (
                        not (0 <= ix < 128 and 0 <= iy < 256)
                        or owners[iy * 128 + ix] != key
                    ):
                        continue
                    r, g, b, a = source.getpixel((ix, iy))
                    if a < 160:
                        continue
                    if (
                        key != "outer_px"
                        and min(r, g, b) > 145
                        and max(r, g, b) - min(r, g, b) < 55
                    ):
                        continue
                    samples[(xx, yy)] = tuple(
                        min(255, round(c / shade)) for c in (r, g, b)
                    ) + (255,)
            fields[key] = (size, samples)
        data[name] = fields
    for name in sorted(NAMES):
        other = next(n for n in sorted(NAMES) if n != name)
        suffix = name.rsplit("_", 1)[1]
        evidence = {}
        for key, (size, own) in data[name].items():
            ww, hh = size
            known = dict(data[other][key][1])
            known.update(own)
            brown = {q: c for q, c in known.items() if is_brown(c)}
            field = Image.new("RGBA", size)
            queue = deque()
            seen = set()
            if brown:
                for q, c in brown.items():
                    field.putpixel(q, c)
                    queue.append(q)
                    seen.add(q)
                while queue:
                    x, y = queue.popleft()
                    c = field.getpixel((x, y))
                    for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= q[0] < ww and 0 <= q[1] < hh and q not in seen:
                            field.putpixel(q, c)
                            seen.add(q)
                            queue.append(q)
            else:
                pool = pools[name]
                c = pool[len(pool) // 2]
                field.paste(c, (0, 0, ww, hh))
            # Preserve observed white markings only at their actual face/UV coordinates.
            for q, c in known.items():
                field.putpixel(q, c)
            images[P + suffix + "_" + key] = field
            evidence[key] = {
                "own_surface_samples": len(own),
                "opposite_same_face_samples": len(data[other][key][1]),
                "brown_fill_seeds": len(brown),
            }
        images[P + suffix + "_outer_px"].info["surface_evidence"] = evidence
    images[marker].info["complete"] = True


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original carton facings are required")
    prepare(images, source_art)
    base, surfaces, flaps = build()
    out = Mesh()
    angle = ANGLES[name]
    suffix = name.rsplit("_", 1)[1]
    for ps, key, uv in base.faces:
        out.face([pose(p, angle) for p in ps], P + suffix + "_" + key, uv)
    return (
        out,
        "Empty original carton with finite hollow shell/floor, four attached outward-folded cardboard flaps, true open mouth and original pale side strip; source-supported S0/E90 poses and opposite-face finishes",
    )
