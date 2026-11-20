"""Finite mounted ram anatomy, curved horns and source-derived own-surface finishes."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "directors_wall_sheep_"
NAMES = {"shisan_rpd4_54", "shisan_rpd4_55"}
K = 78.383666
EY = 0.03125
EZ = -0.006379
FIT = {
    "wool": [1.1, 1.05, 1.05, 0.0078125, -0.006379],
    "head": [1.0, 1, 0.95, 0.0078125, -0.006379],
    "horn_near": [1, 1, 1, -0.0234375, -0.019137],
    "horn_far": [1, 1, 1, -0.0078125, -0.019137],
    "ear_near": [1, 1, 1, -0.0078125, -0.006379],
    "ear_far": [1, 1, 1, -0.0078125, -0.012758],
}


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


def pose(p, n):
    return (p[1], p[0] + EY, p[2] + EZ) if n.endswith("55") else p


def normal_pose(p, n):
    return (p[1], p[0], p[2]) if n.endswith("55") else p


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def build():
    m = Mesh()
    parts = {}

    def loft(rings, key):
        if key == "wool":
            rings = [
                [
                    (
                        -0.03 + p[0],
                        -0.5 + (p[1] + 0.5) * 0.90,
                        1.828 + (p[2] - 1.82) * 0.91,
                    )
                    for p in ring
                ]
                for ring in rings
            ]
        if key == "head":
            rings = [
                [
                    (
                        p[0] * 0.90,
                        p[1] - (max(0, j - 4) * 0.01),
                        2.0 + (p[2] - 2.0) * 0.90 - 0.0075 - max(0, j - 4) * 0.00625,
                    )
                    for p in ring
                ]
                for j, ring in enumerate(rings)
            ]
        if key == "horn_near":
            rings = [[add(p, (-0.02, 0.01, -0.025)) for p in ring] for ring in rings]
        if key == "horn_far":
            rings = [[add(p, (0.03, 0, -0.015)) for p in ring] for ring in rings]
        if key.startswith("eye"):
            rings = [[add(p, (0, -0.015, 0.010)) for p in ring] for ring in rings]
        if key.startswith("nostril"):
            rings = [[add(p, (0, -0.04, -0.040)) for p in ring] for ring in rings]
        if key == "mouth":
            rings = [[add(p, (0, -0.04, -0.033)) for p in ring] for ring in rings]
        tag = "head" if key.startswith(("eye", "nostril")) or key == "mouth" else key
        if tag in FIT:
            sx, sy, sz, dx, dz = FIT[tag]
            oy = -0.5 if tag == "wool" else -0.4
            oz = 1.82 if tag == "wool" else 2.05
            rings = [
                [
                    (p[0] * sx + dx, oy + (p[1] - oy) * sy, oz + (p[2] - oz) * sz + dz)
                    for p in ring
                ]
                for ring in rings
            ]
        nr = len(rings)
        ns = len(rings[0])
        normals = [[None] * ns for _ in rings]
        sums = [[(0, 0, 0) for _ in range(ns)] for _ in rings]
        for j in range(nr - 1):
            for i in range(ns):
                k = (i + 1) % ns
                ps = [rings[j][i], rings[j + 1][i], rings[j + 1][k], rings[j][k]]
                n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
                for jj, ii in ((j, i), (j + 1, i), (j + 1, k), (j, k)):
                    sums[jj][ii] = add(sums[jj][ii], n)
        for j in range(nr):
            for i in range(ns):
                normals[j][i] = unit(sums[j][i])
        for j in range(nr - 1):
            for i in range(ns):
                k = (i + 1) % ns
                m.face(
                    [rings[j][i], rings[j + 1][i], rings[j + 1][k], rings[j][k]],
                    key,
                    [
                        (i / ns, j / (nr - 1)),
                        (i / ns, (j + 1) / (nr - 1)),
                        ((i + 1) / ns, (j + 1) / (nr - 1)),
                        ((i + 1) / ns, j / (nr - 1)),
                    ],
                    [
                        normals[j][i],
                        normals[j + 1][i],
                        normals[j + 1][k],
                        normals[j][k],
                    ],
                )
        for idx, reverse in ((0, False), (nr - 1, True)):
            ps = rings[idx][::-1] if reverse else rings[idx]
            m.face(
                ps,
                key + "_cap",
                [
                    (
                        0.5 + 0.48 * math.cos(i * math.tau / ns),
                        0.5 + 0.48 * math.sin(i * math.tau / ns),
                    )
                    for i in range(ns)
                ],
            )
        parts[key] = {"rings": rings, "normals": normals}

    def along_y(rows, key, ns=16):
        rings = []
        for y, cx, cz, rx, rz in rows:
            rings.append(
                [
                    (
                        cx + rx * math.cos(i * math.tau / ns),
                        y,
                        cz + rz * math.sin(i * math.tau / ns),
                    )
                    for i in range(ns)
                ]
            )
        loft(rings, key)

    def tube(centers, radii, key, ns=10, flatten=1):
        rings = []
        previous = None
        for j, c in enumerate(centers):
            axis = unit(
                sub(centers[min(j + 1, len(centers) - 1)], centers[max(0, j - 1)])
            )
            ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            ref = previous if previous is not None else ref
            u = unit(sub(ref, mul(axis, dot(ref, axis))))
            previous = u
            v = cross(u, axis)
            rings.append(
                [
                    add(
                        c,
                        add(
                            mul(u, radii[j] * math.cos(i * math.tau / ns)),
                            mul(v, radii[j] * flatten * math.sin(i * math.tau / ns)),
                        ),
                    )
                    for i in range(ns)
                ]
            )
        loft(rings, key)

    along_y(
        [
            (-0.5, 0, 1.805, 0.095, 0.175),
            (-0.485, 0, 1.81, 0.12, 0.215),
            (-0.45, 0, 1.815, 0.135, 0.235),
            (-0.40, 0, 1.835, 0.13, 0.21),
            (-0.355, 0, 1.865, 0.09, 0.16),
            (-0.335, 0, 1.885, 0.060, 0.12),
            (-0.31, 0, 1.90, 0.04, 0.11),
            (-0.285, 0, 1.925, 0.02, 0.06),
        ],
        "wool",
    )
    along_y(
        [
            (-0.42, 0, 2.055, 0.035, 0.045),
            (-0.385, 0, 2.065, 0.066, 0.07),
            (-0.335, 0, 2.075, 0.095, 0.085),
            (-0.295, 0, 2.075, 0.095, 0.085),
            (-0.25, 0, 2.06, 0.080, 0.075),
            (-0.21, 0, 2.035, 0.065, 0.055),
            (-0.17, 0, 2.01, 0.050, 0.037),
            (-0.13, 0, 1.99, 0.036, 0.025),
            (-0.11, 0, 1.985, 0.027, 0.019),
        ],
        "head",
    )
    near = [
        (0.070, -0.320, 2.130),
        (0.12, -0.335, 2.145),
        (0.18, -0.345, 2.135),
        (0.225, -0.345, 2.110),
        (0.248, -0.330, 2.070),
        (0.240, -0.300, 2.030),
        (0.205, -0.265, 2.012),
        (0.165, -0.225, 2.018),
        (0.14, -0.19, 2.035),
    ]
    # Continuous raised rings give the horn real relief without separate floating bands.
    centers = []
    radii = []
    base = [0.046, 0.047, 0.044, 0.040, 0.034, 0.029, 0.023, 0.016, 0.004]
    for j in range(len(near) - 1):
        for t, gain in ((0, 1), (0.38, 1.08), (0.62, 1)):
            centers.append(add(near[j], mul(sub(near[j + 1], near[j]), t)))
            radii.append((base[j] + (base[j + 1] - base[j]) * t) * gain)
    centers.append(near[-1])
    radii.append(base[-1])
    tube(centers, radii, "horn_near", 12)
    tube(
        [
            (-0.075, -0.315, 2.048),
            (-0.125, -0.285, 2.033),
            (-0.175, -0.265, 2.047),
            (-0.215, -0.25, 2.070),
            (-0.250, -0.24, 2.097),
            (-0.275, -0.235, 2.1175),
        ],
        [0.030, 0.027, 0.022, 0.015, 0.009, 0.0025],
        "horn_far",
        10,
    )
    tube(
        [
            (0.045, -0.40, 1.985),
            (0.13, -0.38, 1.995),
            (0.20, -0.35, 2.01),
            (0.27, -0.33, 2.015),
        ],
        [0.018, 0.034, 0.025, 0.002],
        "ear_near",
        10,
        0.42,
    )
    tube(
        [
            (-0.025, -0.35, 2.045),
            (-0.06, -0.37, 2.055),
            (-0.155, -0.40, 2.045),
            (-0.22, -0.43, 2.053),
        ],
        [0.020, 0.018, 0.032, 0.022],
        "ear_far",
        10,
        0.65,
    )
    for side in (-1, 1):
        x = side * 0.048
        along_y(
            [
                (-0.245, x, 2.072, 0.003, 0.003),
                (-0.237, x, 2.073, 0.009, 0.008),
                (-0.225, x, 2.073, 0.009, 0.008),
                (-0.217, x, 2.072, 0.003, 0.003),
            ],
            "eye" + str(side),
            10,
        )
        along_y(
            [
                (-0.13, side * 0.023, 1.987, 0.004, 0.004),
                (-0.119, side * 0.023, 1.986, 0.006, 0.005),
                (-0.1085, side * 0.023, 1.985, 0.003, 0.003),
            ],
            "nostril" + str(side),
            8,
        )
    tube(
        [
            (-0.029, -0.133, 1.971),
            (-0.018, -0.116, 1.970),
            (0, -0.110, 1.970),
            (0.018, -0.116, 1.970),
            (0.029, -0.133, 1.971),
        ],
        [0.0025] * 5,
        "mouth",
        8,
    )
    return m, parts


def posed_mesh(base, n):
    m = Mesh()
    mirror = n.endswith("55")
    for i, (ps, key, uv) in enumerate(base.faces):
        ps = [pose(p, n) for p in ps]
        nn = (
            [normal_pose(v, n) for v in base.face_normals[i]]
            if i in base.face_normals
            else None
        )
        if mirror:
            ps = ps[::-1]
            uv = uv[::-1]
            nn = nn[::-1] if nn else None
        m.face(ps, key, uv, nn)
    return m


def owner_map(mesh):
    depth = [-1e9] * 32768
    owners = [None] * 32768
    cam = (0.612372, 0.612372, 0.5)
    for ps, key, uv in mesh.faces:
        if dot(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])), cam) <= 0:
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


def sample(part, u, v):
    rings = part["rings"]
    normals = part["normals"]
    ns = len(rings[0])
    nr = len(rings)
    uu = u * ns
    vv = v * (nr - 1)
    i = min(ns - 1, int(uu))
    j = min(nr - 2, int(vv))
    du = uu - i
    dv = vv - j
    k = (i + 1) % ns
    if dv >= du:
        indices = ((j, i), (j + 1, i), (j + 1, k))
        weights = (1 - dv, dv - du, du)
    else:
        indices = ((j, i), (j + 1, k), (j, k))
        weights = (1 - du, dv, du - dv)
    p = tuple(
        sum(rings[a][b][c] * w for (a, b), w in zip(indices, weights)) for c in range(3)
    )
    n = unit(
        tuple(
            sum(normals[a][b][c] * w for (a, b), w in zip(indices, weights))
            for c in range(3)
        )
    )
    return p, n


def prepare(images, art):
    if P + "ready" in images:
        return
    base, parts = build()
    fields = {}
    for name in sorted(NAMES):
        v, im = art[name]
        src = Image.new("RGBA", (128, 256))
        src.alpha_composite(im, (v[4], v[5]))
        owners = owner_map(posed_mesh(base, name))
        fields[name] = {}
        for key, part in parts.items():
            size = (
                (96, 64)
                if key in ("wool", "head", "horn_near", "horn_far")
                else ((48, 32) if key.startswith("ear") else (16, 16))
            )
            ww, hh = size
            known = {}
            for y in range(hh):
                for x in range(ww):
                    p, n = sample(part, x / (ww - 1), y / (hh - 1))
                    sx, sy = project(pose(p, name))
                    ix, iy = math.floor(sx), math.floor(sy)
                    if (
                        not (0 <= ix < 128 and 0 <= iy < 256)
                        or owners[iy * 128 + ix] != key
                    ):
                        continue
                    r, g, b, a = src.getpixel((ix, iy))
                    if a < 24:
                        continue
                    shade = 0.65 + 0.35 * max(
                        0, dot(normal_pose(n, name), (0.3, 0.4, 0.8660254))
                    )
                    known[(x, y)] = tuple(
                        min(255, round(c / shade)) for c in (r, g, b)
                    ) + (255,)
            fields[name][key] = (size, known)
    for name in sorted(NAMES):
        other = next(n for n in sorted(NAMES) if n != name)
        suffix = name.rsplit("_", 1)[1]
        for key, (size, own) in fields[name].items():
            ww, hh = size
            known = dict(fields[other][key][1])
            known.update(own)
            if key == "eye-1":
                known = {}
            if not known:
                paired = key.replace("-1", "1").replace("ear_far", "ear_near")
                known = (
                    fields[name].get(paired, (None, {}))[1]
                    or fields[other].get(paired, (None, {}))[1]
                )
            if not known:
                raise ValueError("No own-surface finish evidence for " + key)
            im = Image.new("RGBA", size)
            queue = deque(known)
            seen = set(known)
            distance = {q: 0 for q in known}
            for q, c in known.items():
                im.putpixel(q, c)
            while queue:
                x, y = queue.popleft()
                c = im.getpixel((x, y))
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= q[0] < ww and 0 <= q[1] < hh and q not in seen:
                        im.putpixel(q, c)
                        seen.add(q)
                        distance[q] = distance[(x, y)] + 1
                        queue.append(q)
            pool = list(known.values())
            mean = tuple(
                round(sum(c[i] for c in pool) / len(pool)) for i in range(3)
            ) + (255,)
            for q, dist in distance.items():
                if q in known or dist <= 5:
                    continue
                t = min(0.75, (dist - 5) / 24)
                c = im.getpixel(q)
                im.putpixel(
                    q,
                    tuple(round(c[i] * (1 - t) + mean[i] * t) for i in range(3))
                    + (255,),
                )
            images[P + suffix + "_" + key] = im
            images[P + suffix + "_" + key + "_cap"] = Image.new("RGBA", (1, 1), mean)
    images[P + "ready"] = Image.new("RGBA", (1, 1), (255, 255, 255, 255))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original ram trophy facings are required")
    prepare(images, source_art)
    base, parts = build()
    out = posed_mesh(base, name)
    suffix = name.rsplit("_", 1)[1]
    out.faces = [(ps, P + suffix + "_" + key, uv) for ps, key, uv in out.faces]
    return (
        out,
        "Finite wall-mounted ram trophy with flat true wall contact, shaped wool neck, elongated muzzle, tapered ridged curved horns, pointed ears, inset eyes/nostrils and original own-surface finishes; exact mirrored source variants",
    )
