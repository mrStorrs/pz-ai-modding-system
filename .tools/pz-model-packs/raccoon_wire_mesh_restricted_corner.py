"""Finite two-arm security fence at the actual north/west wall corner."""

from pathlib import Path
import sys, math
from collections import deque
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

NAMES = {"shisan_metalfence_4"}
P = "wire_mesh_restricted_corner_"
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][k] - ps[0][k] for k in range(3)]
    b = [ps[2][k] - ps[0][k] for k in range(3)]
    n = [
        a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
        for k in range(3)
    ]
    l = math.sqrt(dot(n, n))
    return tuple(v / l for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def geometry():
    m = Mesh()
    # Both convex arms share a miter plane; there is no overlapping concrete corner.
    for mirror in [False, True]:
        a = Mesh()
        base = [(-0.5, -0.5), (0.5, -0.5), (0.5, -0.15625), (-0.15625, -0.15625)]
        top = [(-0.5, -0.5), (0.5, -0.5), (0.5, -0.265625), (-0.265625, -0.265625)]
        low = [(x, y, 0) for x, y in base]
        high = [(x, y, 0.36) for x, y in top]
        a.face(low[::-1], "concrete")
        a.face(high, "concrete")
        for i in range(4):
            j = (i + 1) % 4
            if i == 3:
                continue
            a.face([low[i], low[j], high[j], high[i]], "concrete")
        a.box(-0.50, 0.49, -0.509, -0.491, 0.345, 0.665, "hazard")
        # Thin round mesh cross-sections stay in the physical wall planes.
        lo, hi = -0.49, (0.34375 if mirror else 0.40625)
        wall = -0.50
        for za, zb, kind, radii in [
            (0.60, 1.90, "wire", (0.008, 0.0055)),
            (1.96, 2.325, "barbed", (0.008, 0.008)),
        ]:
            for family, slope in enumerate([-96 / K, 96 / K]):
                for j in range(-35, 45):
                    offset = ([24.4, 298.2] if mirror else [9.9, 297.5])[family]
                    intercept = offset / K - j * 9 / K
                    ends = []
                    for x in [lo, hi]:
                        z = slope * x + intercept
                        if za <= z <= zb:
                            ends.append((x, wall, z))
                    for z in [za, zb]:
                        x = (z - intercept) / slope
                        if lo < x < hi:
                            ends.append((x, wall, z))
                    if len(ends) == 2:
                        if kind == "wire" and family == 0:
                            start, end = sorted(ends)
                            steps = max(1, math.ceil(math.dist(start, end) / 0.22))
                            axis = [end[k] - start[k] for k in range(3)]
                            length = math.sqrt(dot(axis, axis))
                            axis = [v / length for v in axis]
                            u = (0, 1, 0)
                            v = (-axis[2], 0, axis[0])
                            rows = []
                            for k in range(steps + 1):
                                c = [
                                    start[t] + (end[t] - start[t]) * k / steps
                                    for t in range(3)
                                ]
                                if k not in [0, steps]:
                                    c[1] += 0.008 * (-1 if k % 2 else 1)
                                rows.append(
                                    [
                                        tuple(
                                            c[t]
                                            + radii[family]
                                            * (
                                                u[t] * math.cos(j * math.tau / 4)
                                                + v[t] * math.sin(j * math.tau / 4)
                                            )
                                            for t in range(3)
                                        )
                                        for j in range(4)
                                    ]
                                )
                            a.face(rows[0][::-1], kind)
                            a.face(rows[-1], kind)
                            for before, after in zip(rows, rows[1:]):
                                for j in range(4):
                                    h = (j + 1) % 4
                                    a.face(
                                        [before[j], before[h], after[h], after[j]], kind
                                    )
                        else:
                            a.segment(*ends, radii[family], kind, 4)
            for z in [za, zb]:
                a.segment((lo, wall, z), (hi, wall, z), 0.0035, "wire", 4)
        offsets = [24.4, 298.2] if mirror else [9.9, 297.5]
        for n in range(-30, 50):
            for j in range(-30, 50):
                b0 = (offsets[0] - 9 * n) / K
                b1 = (offsets[1] - 9 * j) / K
                x = (b0 - b1) / (192 / K)
                z = -96 / K * x + b0
                if lo + 0.02 < x < hi - 0.02 and 1.98 < z < 2.30:
                    a.segment(
                        (x, wall, z - 0.017), (x, wall, z + 0.017), 0.004, "barbed", 4
                    )
                    # One finite upright barb retains each source-visible knot within the mesh budget.
        a.segment((-0.50, wall, 1.96), (0.375, wall, 1.96), 0.012, "rust", 6)
        for x in [-0.48, -0.10, hi - 0.015]:
            a.segment((x, wall, 0.655), (x, wall, 0.595), 0.004, "wire", 4)
            a.segment((x, wall, 1.895), (x, wall, 1.965), 0.004, "wire", 4)
        # Observed short upright pins are fixed into the concrete, in front of the plate.
        a.segment((0.035, -0.35, 0.30), (0.035, -0.35, 0.94), 0.010, "rust", 6)
        if mirror:
            for i, (ps, key, uv) in enumerate(a.faces):
                a.faces[i] = ([(y, x, z) for x, y, z in ps[::-1]], key, uv[::-1])
        m.add(a)
    m.segment((-0.5, -0.5, 0.32), (-0.5, -0.5, 2.325), 0.025, "post", 8)
    # Miter-adjacent coplanar boundaries are edges, not double faces.
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    out.smooth({"wire", "barbed", "rust"})
    return out


def raster(m):
    depth = [-1e9] * 32768
    labels = [""] * 32768
    shades = [1.0] * 32768
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if dot(nn, CAM) <= 0:
            continue
        lighting = [
            0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254)))
            for n in m.face_normals.get(fi, [nn] * 3)
        ]
        pts = [project(p) + (dot(p, CAM),) for p in ps]
        a, b, c = pts
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        for y in range(
            max(0, int(min(ay, by, cy))), min(256, int(max(ay, by, cy)) + 1)
        ):
            for x in range(
                max(0, int(min(ax, bx, cx))), min(128, int(max(ax, bx, cx)) + 1)
            ):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                w = 1 - u - v
                if min(u, v, w) < 0:
                    continue
                z = u * az + v * bz + w * cz
                ix = y * 128 + x
                if z > depth[ix]:
                    depth[ix] = z
                    labels[ix] = key
                    shades[ix] = sum(a * b for a, b in zip((u, v, w), lighting))
    return labels, shades


COLORS = {
    "concrete": (154, 154, 143),
    "hazard": (38, 34, 17),
    "rust": (66, 53, 31),
    "wire": (95, 93, 87),
    "barbed": (115, 122, 115),
    "post": (98, 93, 77),
}


def materials(images, src, m):
    if P + "concrete" in images:
        return
    labels, shades = raster(m)
    for kind, base in COLORS.items():
        tex = Image.new("RGBA", (128, 256), base + (255,))
        seeds = {}
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < (64 if kind in ["wire", "barbed"] else 220):
                continue
            if (
                kind in ["wire", "barbed"]
                and max(c[:3]) - min(c[:3]) > max(c[:3]) * 0.32
            ):
                continue
            if kind == "rust" and (max(c[:3]) > 120 or not c[0] >= c[1] >= c[2]):
                continue
            seeds[(x, y)] = tuple(
                min(255, round(v / (1 if kind == "wire" else shades[idx])))
                for v in c[:3]
            ) + (255,)
        # Recovery is restricted to each physical surface footprint; holes never become paint.
        q = deque(seeds)
        while q:
            x, y = q.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                a, b = x + dx, y + dy
                if (
                    0 <= a < 128
                    and 0 <= b < 256
                    and labels[b * 128 + a] == kind
                    and (a, b) not in seeds
                ):
                    seeds[a, b] = seeds[x, y]
                    q.append((a, b))
        for xy, c in seeds.items():
            tex.putpixel(xy, c)
        images[P + kind] = tex
        images[P + kind + "_plain"] = Image.new("RGBA", (4, 4), base + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    m = geometry()
    materials(images, src, m)
    out = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        known = dot(normal(ps), CAM) > 0
        if known:
            uv = [
                (
                    max(0, min(1, project(p)[0] / 127)),
                    max(0, min(1, project(p)[1] / 255)),
                )
                for p in ps
            ]
        else:
            key += "_plain"
            uv = [(0.5, 0.5)] * 3
        out.face(ps, P + key, uv, m.face_normals.get(i))
    return (
        out,
        "Actual NW-corner finite open security diamond mesh, upper heavy wire band, central post, short rusted pins, yellow/black plates and joined L concrete footing at the wall boundaries.",
    )
