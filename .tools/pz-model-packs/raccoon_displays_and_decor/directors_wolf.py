"""Source-shaped walking taxidermy wolf on its original two-cell terrain plinth."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clean_polygon

NAMES = {f"shisan_rpd4_{i}" for i in range(64, 68)}
GROUPS = {
    "S": ["shisan_rpd4_66", "shisan_rpd4_67"],
    "E": ["shisan_rpd4_65", "shisan_rpd4_64"],
}
PREFIX = "directors_wolf_"
K = 78.383666
TOP = 0.025
U = (2**-0.5, -(2**-0.5), 0)
V = (0.3535533906, 0.3535533906, -0.8660254038)
CAM = (0.6123724357, 0.6123724357, 0.5)


def project(p, origin=64):
    x, y, z = p
    return origin + 64 * (x - y), 224 + 32 * (x + y) - K * z


def point(px, py, z, origin):
    d = (px - origin) / 64
    s = (py - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def outward_normals(ps, ns):
    crosses = []
    for i in range(1, len(ps) - 1):
        a = [ps[i][j] - ps[0][j] for j in range(3)]
        b = [ps[i + 1][j] - ps[0][j] for j in range(3)]
        c = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        le = math.sqrt(sum(v * v for v in c))
        crosses.append(tuple(v / le for v in c))
    mean = tuple(sum(c[j] for c in crosses) for j in range(3))
    le = math.sqrt(sum(v * v for v in mean))
    fallback = tuple(v / le for v in mean)
    return [
        n if all(sum(a * b for a, b in zip(n, c)) > 1e-7 for c in crosses) else fallback
        for n in ns
    ]


def build_whole(f, images, art):
    origin = 64 if f == "S" else 128
    source = Image.new("RGBA", (256, 320))
    for i, n in enumerate(GROUPS[f]):
        v, im = art[n]
        gx, gy = (i, 0) if f == "S" else (0, i)
        source.alpha_composite(
            im, (origin - 64 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
        )
    m = Mesh()
    parts = []
    material_bounds = {}

    def inside(x, y, poly):
        flag = False
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
                b[1] - a[1]
            ) + a[0]:
                flag = not flag
        return flag

    def texture(label, bounds, accept):
        key = PREFIX + f + "_" + label
        material_bounds[key] = bounds
        if key in images:
            return key
        x0, y0, x1, y1 = bounds
        w, h = x1 - x0 + 1, y1 - y0 + 1
        seeds = {}
        for j in range(h):
            for i in range(w):
                c = source.getpixel((x0 + i, y0 + j))
                if c[3] >= 210 and accept(x0 + i, y0 + j, c):
                    seeds[i, j] = c[:3]
        if not seeds:
            raise ValueError(label)
        pending = deque(seeds)
        while pending:
            i, j = pending.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = i + dx, j + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in seeds:
                    seeds[p] = seeds[i, j]
                    pending.append(p)
        im = Image.new("RGBA", (w, h))
        for p, c in seeds.items():
            im.putpixel(p, (*c, 255))
        images[key] = im
        return key

    if f == "S":
        poly = [
            (70, 160),
            (94, 165),
            (122, 184),
            (143, 196),
            (145, 220),
            (136, 230),
            (118, 216),
            (102, 211),
            (90, 202),
            (72, 199),
            (67, 181),
        ]
        bounds = (52, 153, 151, 270)
        base = [
            (46, 208),
            (59, 198),
            (76, 195),
            (145, 248),
            (148, 260),
            (140, 274),
            (122, 279),
            (48, 226),
        ]
        basebounds = (44, 192, 150, 280)
        torso = [(77, 181, 0.89), (88, 183, 0.90), (108, 194, 0.85)]
        neck = [(106, 196, 0.84), (119, 203, 0.78), (131, 210, 0.72)]
        muzzle = [(132, 214, 0.70), (136, 221, 0.64), (138, 225, 0.62)]
        legs = [
            (
                "hind_near",
                [(76, 193, 0.60), (68, 208, 0.29), (64, 222, TOP)],
                [5.8, 2.5, 2.8],
            ),
            (
                "hind_far",
                [(83, 195, 0.58), (88, 213, 0.23), (90, 225, TOP)],
                [5, 2.3, 2.5],
            ),
            (
                "fore_far",
                [(108, 201, 0.69), (98, 218, 0.29), (101, 231, TOP)],
                [4.8, 2.6, 2.9],
            ),
            (
                "fore_near",
                [(114, 207, 0.66), (116, 235, 0.31), (126, 263, TOP)],
                [5, 2.6, 3.2],
            ),
        ]
        tail = [(77, 169, 1.01), (68, 170, 0.96), (61, 178, 0.78), (59, 185, 0.68)]
        ears = [
            [(136, 203, 0.77), (142, 195, 0.85), (147, 190, 0.90)],
            [(124, 201, 0.78), (120, 195, 0.85), (117, 193, 0.88)],
        ]
    else:
        poly = [
            (102, 163),
            (126, 165),
            (133, 182),
            (126, 210),
            (106, 220),
            (87, 208),
            (64, 216),
            (41, 216),
            (19, 221),
            (14, 213),
            (21, 183),
            (51, 178),
            (77, 173),
        ]
        bounds = (12, 156, 150, 258)
        base = [
            (28, 253),
            (43, 243),
            (100, 219),
            (137, 214),
            (166, 224),
            (169, 237),
            (99, 266),
            (48, 269),
            (32, 263),
        ]
        basebounds = (26, 211, 172, 271)
        torso = [(113, 179, 0.89), (94, 184, 0.90), (67, 194, 0.85)]
        neck = [(65, 194, 0.84), (43, 197, 0.79), (28, 200, 0.73)]
        muzzle = [(25, 206, 0.71), (19, 212, 0.65), (16, 215, 0.62)]
        legs = [
            (
                "hind_near",
                [(119, 191, 0.67), (122, 214, 0.31), (105, 240, TOP)],
                [6, 2.8, 3],
            ),
            (
                "hind_far",
                [(113, 192, 0.64), (114, 208, 0.31), (123, 222, TOP)],
                [5.2, 2.5, 2.6],
            ),
            (
                "fore_near",
                [(77, 204, 0.67), (78, 223, 0.30), (84, 244, TOP)],
                [5, 2.7, 3],
            ),
            (
                "fore_far",
                [(57, 207, 0.59), (47, 227, 0.27), (35, 251, TOP)],
                [4.8, 2.5, 3.2],
            ),
        ]
        tail = [(122, 173, 0.95), (135, 172, 0.91), (144, 181, 0.77), (148, 193, 0.63)]
        ears = [
            [(27, 188, 0.82), (25, 182, 0.88), (23, 176, 0.94)],
            [(43, 191, 0.82), (46, 184, 0.88), (49, 180, 0.92)],
        ]
    fur = texture("original_fur", bounds, lambda x, y, c: inside(x, y, poly))
    legskey = {}
    for label, path, radii in legs:
        # Leg finish seeds are constrained to the actual projected limb path, excluding terrain.
        def limb(x, y, c, path=path, radii=radii):
            if y > path[-1][1] - 10 and c[0] > c[1] * 1.15 and c[1] > c[2] * 1.2:
                return False
            for a, b, ra, rb in zip(path, path[1:], radii, radii[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                t = max(
                    0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))
                )
                if (
                    math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
                    < ra + (rb - ra) * t + 0.5
                ):
                    return True
            return False

        anchor = torso[0] if label.startswith("hind") else torso[-1]
        ps = [anchor] + path
        pad = math.ceil(max(radii)) + 3
        limb_bounds = (
            max(0, math.floor(min(p[0] for p in ps)) - pad),
            max(0, math.floor(min(p[1] for p in ps)) - pad),
            min(255, math.ceil(max(p[0] for p in ps)) + pad),
            min(319, math.ceil(max(p[1] for p in ps)) + pad),
        )
        legskey[label] = texture(label, limb_bounds, limb)
    grass = texture(
        "original_terrain",
        basebounds,
        lambda x, y, c: inside(x, y, base)
        and c[1] > c[0] * 0.70
        and c[1] > c[2] * 1.18
        and c[0] < 190,
    )

    def paint(start, key, bounds):
        x0, y0, x1, y1 = material_bounds[key]
        for fi in range(start, len(m.faces)):
            ps, k, uv = m.faces[fi]
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            n = [
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            ]
            length = math.sqrt(sum(v * v for v in n))
            shade = 0.65 + 0.35 * max(
                0, sum(n[j] / length * (0.3, 0.4, 0.8660254)[j] for j in range(3))
            )
            bin = round(shade * 8)
            shade = bin / 8
            target = key + "_lit" + str(bin)
            if target not in images:
                im = images[key].copy()
                im.putdata(
                    [
                        (*[min(255, round(v / shade)) for v in c[:3]], 255)
                        for c in im.getdata()
                    ]
                )
                images[target] = im
            uv = [
                (
                    max(0, min(1, (project(p, origin)[0] - x0) / (x1 - x0))),
                    max(0, min(1, (project(p, origin)[1] - y0) / (y1 - y0))),
                )
                for p in ps
            ]
            m.faces[fi] = (ps, target, uv)

    def loft(label, path, radii, depth, key):
        start = len(m.faces)
        rows = []
        sides = 12
        if label == "tail":
            values = [(*p, r, d) for p, r, d in zip(path, radii, depth)]
            curved = []
            for i in range(len(values) - 1):
                a, b, c, d = (
                    values[max(0, i - 1)],
                    values[i],
                    values[i + 1],
                    values[min(len(values) - 1, i + 2)],
                )
                for t in (0, 0.5):
                    curved.append(
                        tuple(
                            0.5
                            * (
                                (2 * b[j])
                                + (-a[j] + c[j]) * t
                                + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                            )
                            for j in range(5)
                        )
                    )
            curved.append(values[-1])
            path = [q[:3] for q in curved]
            radii = [q[3] for q in curved]
            depth = [q[4] for q in curved]
        for i, ((px, py, z), r, d) in enumerate(zip(path, radii, depth)):
            before = path[max(0, i - 1)]
            after = path[min(len(path) - 1, i + 1)]
            dx, dy = after[0] - before[0], after[1] - before[1]
            length = math.hypot(dx, dy)
            nx, ny = -dy / length, dx / length
            c = point(px, py, z, origin)
            rs = [r, r]
            if label in ("torso", "neck", "muzzle"):
                for side, sign in enumerate((1, -1)):
                    last = 0
                    for step in range(1, math.ceil(r * 1.5 * 2) + 1):
                        distance = step / 2
                        x, y = px + sign * nx * distance, py + sign * ny * distance
                        if not (
                            0 <= x < 256
                            and 0 <= y < 320
                            and inside(x, y, poly)
                            and source.getpixel((int(x), int(y)))[3] >= 128
                        ):
                            break
                        last = distance
                    if last > r * 0.4:
                        rs[side] = max(r * 0.7, min(r * 1.45, last + 0.3))
            rows.append(
                [
                    tuple(
                        c[k]
                        + (nx * U[k] + ny * V[k])
                        * (
                            rs[0 if math.cos(j * math.tau / sides) >= 0 else 1]
                            / 90.509668
                        )
                        * math.cos(j * math.tau / sides)
                        + CAM[k] * d * math.sin(j * math.tau / sides)
                        for k in range(3)
                    )
                    for j in range(sides)
                ]
            )
        m.face(rows[0][::-1], key)
        m.face(rows[-1], key)
        for aa, bb in zip(rows, rows[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                m.face([aa[j], aa[k], bb[k]], key)
                m.face([aa[j], bb[k], bb[j]], key)
        vol = sum(
            sum(
                ps[0][j]
                * (
                    ps[i][(j + 1) % 3] * ps[i + 1][(j + 2) % 3]
                    - ps[i][(j + 2) % 3] * ps[i + 1][(j + 1) % 3]
                )
                for j in range(3)
            )
            / 6
            for ps, k, u in m.faces[start:]
            for i in range(1, len(ps) - 1)
        )
        if vol < 0:
            for fi in range(start, len(m.faces)):
                ps, k, u = m.faces[fi]
                m.faces[fi] = (ps[::-1], k, u[::-1])
        parts.append((label, start, len(m.faces)))
        paint(start, key, bounds)

    # Recover the board's rounded physical contour from its own opaque terrain pixels.
    def hull(ps):
        ps = sorted(set(ps))

        def cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        lo = []
        hi = []
        for q in ps:
            while len(lo) > 1 and cross(lo[-2], lo[-1], q) <= 0:
                lo.pop()
            lo.append(q)
        for q in ps[::-1]:
            while len(hi) > 1 and cross(hi[-2], hi[-1], q) <= 0:
                hi.pop()
            hi.append(q)
        return lo[:-1] + hi[:-1]

    # Terrain board is a finite source-shaped slab with a real flat floor and top support surface.
    candidates = []
    for yy in range(basebounds[1], basebounds[3] + 1):
        for xx in range(basebounds[0], basebounds[2] + 1):
            c = source.getpixel((xx, yy))
            if (
                c[3] >= 128
                and inside(xx, yy, base)
                and c[1] > 0.72 * c[0]
                and c[2] < 0.85 * c[1]
            ):
                candidates.append((xx + 0.5, yy + 0.5))
    if len(candidates) > 20:
        base = hull(candidates)
    loop = [point(x, y - K * TOP, TOP, origin)[:2] for x, y in base]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) < 0:
        loop.reverse()
    from raccoon_bar_crane import triangulate

    start = len(m.faces)
    vertices, indices = triangulate(loop, [])
    for ids in indices:
        t = [vertices[i] for i in ids]
        m.face([(x, y, 0) for x, y in t[::-1]], grass)
        m.face([(x, y, TOP) for x, y in t], grass)
    for a, b in zip(loop, loop[1:] + loop[:1]):
        m.face(
            [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], TOP), (a[0], a[1], TOP)],
            grass,
        )
    parts.append(("terrain_plinth", start, len(m.faces)))
    paint(start, grass, basebounds)
    loft("torso", torso, [12, 18, 17], [0.16, 0.20, 0.18], fur)
    loft("neck", neck, [16, 14, 9], [0.18, 0.15, 0.10], fur)

    # Rounded skull and haunch caps close the anatomical silhouette around the loft centers.
    def roundpart(label, screen, radii, key):
        center = point(*screen, origin)
        start = len(m.faces)
        m.ellipsoid(*center, *radii, key, sides=16, rings=8)
        parts.append((label, start, len(m.faces)))
        paint(start, key, bounds)

    roundpart(
        "skull",
        (131, 209, 0.74) if f == "S" else (29, 199, 0.76),
        (0.105, 0.105, 0.11),
        fur,
    )
    roundpart("haunch", torso[0], (0.15, 0.15, 0.16), fur)
    loft("muzzle", muzzle, [7, 5, 3.0], [0.08, 0.065, 0.035], fur)
    for label, path, r in legs:
        anchor = torso[0] if label.startswith("hind") else torso[-1]
        fullpath = [anchor] + path
        loft(
            label,
            fullpath,
            [r[0] * 1.15] + r,
            [0.075, 0.065, 0.034, 0.032],
            legskey[label],
        )
        # Each paw has a flattened plantar surface supported on the terrain top.
        x, y, z = path[-1]
        c = point(x, y, TOP + 0.026, origin)
        start = len(m.faces)
        m.ellipsoid(
            c[0], c[1], c[2], 0.048, 0.035, 0.026, legskey[label], sides=12, rings=6
        )
        parts.append((label + "_paw", start, len(m.faces)))
        paint(start, legskey[label], bounds)
    loft("tail", tail, [5.3, 5.7, 4.4, 0.7], [0.055, 0.065, 0.05, 0.018], fur)
    for i, path in enumerate(ears):
        anchor = (131, 209, 0.74) if f == "S" else (29, 199, 0.76)
        loft(
            "ear_" + str(i),
            [anchor] + path,
            [3.2, 3.1, 2.5, 0.30],
            [0.045, 0.035, 0.025, 0.005],
            fur,
        )
    # Share unit normals around the finite curved anatomy even where lighting compensation changes material keys.
    totals = {}
    for fi, (ps, k, u) in enumerate(m.faces):
        if k.startswith(PREFIX + f + "_original_terrain"):
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        ]
        le = math.sqrt(sum(v * v for v in n))
        for p in ps:
            q = totals.setdefault(p, [0, 0, 0])
            for j in range(3):
                q[j] += n[j] / le
    for fi, (ps, k, u) in enumerate(m.faces):
        if k.startswith(PREFIX + f + "_original_terrain"):
            continue
        ns = []
        for p in ps:
            n = totals[p]
            le = math.sqrt(sum(v * v for v in n))
            ns.append(tuple(v / le for v in n))
        m.face_normals[fi] = outward_normals(ps, ns)
    m.authored_parts = parts
    m.footprints = base
    m.source_origin = origin
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both complete original wolf facings are required")
    f = props["Facing"]
    whole = build_whole(f, images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    local = whole.transformed(dx=-gx, dy=-gy)
    axis = 0 if f == "S" else 1
    cell = gx if f == "S" else gy
    m = Mesh()
    for fi, (ps, key, uv) in enumerate(local.faces):
        ns = local.face_normals.get(fi)
        payload = [(*u, *n) for u, n in zip(uv, ns)] if ns else uv
        vertices = list(zip(ps, payload))
        sign = 1 if cell == 0 else -1
        limit = 0.5
        if cell and all(abs(sign * p[axis] - limit) < 1e-10 for p in ps):
            continue
        output = []
        a = vertices[-1]
        da = sign * a[0][axis] - limit
        for b in vertices:
            db = sign * b[0][axis] - limit
            if (da <= 0) != (db <= 0):
                t = da / (da - db)
                output.append(
                    (
                        tuple(a[0][j] + t * (b[0][j] - a[0][j]) for j in range(3)),
                        tuple(
                            a[1][j] + t * (b[1][j] - a[1][j]) for j in range(len(a[1]))
                        ),
                    )
                )
            if db <= 0:
                output.append(b)
            a, da = b, db
        output = clean_polygon(output)
        if len(output) < 3:
            continue
        normal = None
        if ns:
            normal = []
            for p, q in output:
                le = math.sqrt(sum(v * v for v in q[2:]))
                normal.append(tuple(v / le for v in q[2:]))
        points = [p for p, q in output]
        if normal:
            normal = outward_normals(points, normal)
        m.face(points, key, [q[:2] for p, q in output], normal)
    return (
        m,
        "Original walking wolf display on source-shaped grass terrain: rounded body/neck/muzzle, four jointed legs and grounded paws, pointed ears and curved hanging tail; exclusive source cell",
    )
