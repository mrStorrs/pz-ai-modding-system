"""Finite source-derived skull-and-headphones display model."""

import math
from PIL import Image
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

NAMES = {"cathaya_furniture_03_6", "cathaya_furniture_03_7"}
P = "cathaya_skulls2_"


def sampled(images, key, source, rect, size=(24, 24), bright=1.0):
    name = P + key
    if name in images:
        return name
    crop = source.crop(rect).convert("RGBA")
    opaque = [
        crop.getpixel((x, y))
        for y in range(crop.height)
        for x in range(crop.width)
        if crop.getpixel((x, y))[3] >= 200
    ]
    if not opaque:
        raise ValueError(f"No source surface samples for {key}: {rect}")
    rgb = tuple(
        min(255, round(sorted(p[k] for p in opaque)[len(opaque) // 2] * bright))
        for k in range(3)
    )
    images[name] = Image.new("RGBA", (4, 4), rgb + (255,))
    return name


def materials(images, source_art):
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both source facings are required")
    vals, trim = source_art["cathaya_furniture_03_6"]
    if vals != [873, 1976, 51, 53, 35, 182, 128, 256]:
        raise ValueError("Unexpected E source packing")
    source = Image.new("RGBA", (128, 256))
    source.paste(trim, (vals[4], vals[5]))
    # Crops are confined to the forehead, padded ear cushion, teeth, and source eye cavity.
    return {
        "bone": sampled(images, "bone", source, (56, 191, 65, 199), (8, 8), 1.0),
        "pad": sampled(images, "pad", source, (39, 208, 43, 213), (8, 8), 1.0),
        "teeth": sampled(images, "teeth", source, (77, 225, 81, 229), (8, 8), 1.05),
        "cavity": sampled(images, "cavity", source, (61, 204, 66, 209), (4, 4), 1.0),
        "shell": sampled(images, "shell", source, (34, 208, 38, 213), (4, 4), 1.0),
    }


def ellipsoid(m, center, radii, key, segments=20, rings=12):
    cx, cy, cz = center
    rx, ry, rz = radii
    segments = min(segments, 16)
    rings = min(rings, 10)
    grid = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        row = []
        for i in range(segments):
            theta = math.tau * i / segments
            row.append(
                (
                    cx + rx * math.sin(phi) * math.cos(theta),
                    cy + ry * math.sin(phi) * math.sin(theta),
                    cz + rz * math.cos(phi),
                )
            )
        grid.append(row)

    def norm(p):
        v = ((p[0] - cx) / (rx * rx), (p[1] - cy) / (ry * ry), (p[2] - cz) / (rz * rz))
        n = math.sqrt(sum(t * t for t in v))
        return tuple(t / n for t in v)

    def tri(ps, uvs):
        a, b, c = ps
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        cross = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        mid = tuple(sum(p[k] for p in ps) / 3 for k in range(3))
        out = (mid[0] - cx, mid[1] - cy, mid[2] - cz)
        if sum(cross[k] * out[k] for k in range(3)) < 0:
            ps = list(reversed(ps))
            uvs = list(reversed(uvs))
        m.face(ps, key, uvs, [norm(p) for p in ps])

    for j in range(rings):
        for i in range(segments):
            k = (i + 1) % segments
            a, b = grid[j][i], grid[j][k]
            c, d = grid[j + 1][k], grid[j + 1][i]
            ua = (i / segments, j / rings)
            ub = ((i + 1) / segments, j / rings)
            uc = ((i + 1) / segments, (j + 1) / rings)
            ud = (i / segments, (j + 1) / rings)
            if j > 0:
                tri([a, b, c], [ua, ub, uc])
            if j < rings - 1:
                tri([a, c, d], [ua, uc, ud])


def box(m, bounds, key):
    x0, x1, y0, y1, z0, z1 = bounds
    pts = (
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    )
    for face in (
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (3, 7, 6, 2),
        (0, 4, 7, 3),
        (1, 2, 6, 5),
    ):
        m.face([pts[i] for i in face], key)


def line(m, a, b, r, key, sides=8):
    m.segment(a, b, r, key, sides)


def torus_front(m, cx, y, cz, rx, rz, tube, key, major=16, minor=6):
    rings = []
    for i in range(major):
        a = math.tau * i / major
        row = []
        for j in range(minor):
            b = math.tau * j / minor
            row.append(
                (
                    cx + (rx + tube * math.cos(b)) * math.cos(a),
                    y + tube * math.sin(b),
                    cz + (rz + tube * math.cos(b)) * math.sin(a),
                )
            )
        rings.append(row)
    for i in range(major):
        for j in range(minor):
            ps = [
                rings[i][j],
                rings[(i + 1) % major][j],
                rings[(i + 1) % major][(j + 1) % minor],
                rings[i][(j + 1) % minor],
            ]
            m.face(ps, key)


def scale_mesh(mesh, sx, sy, sz):
    out = Mesh()
    for i, (points, key, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(i)
        transformed = [(x * sx, y * sy, z * sz) for x, y, z in points]
        scaled_normals = None
        if normals is not None:
            scaled_normals = []
            for x, y, z in normals:
                v = (x / sx, y / sy, z / sz)
                length = math.sqrt(sum(q * q for q in v))
                scaled_normals.append(tuple(q / length for q in v))
        out.face(transformed, key, uv, scaled_normals)
    return out


def mandible(m, key, dy=0):
    sections = (
        (0.0, 0.085, 0.100, 0.060),
        (0.070, 0.160, 0.132, 0.105),
        (0.155, 0.165, 0.112, 0.105),
        (0.265, 0.125, 0.090, 0.095),
    )
    rings = []
    for z, rx, cy, ry in sections:
        rings.append(
            [
                (
                    rx * math.cos(math.tau * i / 12),
                    cy + dy + ry * math.sin(math.tau * i / 12),
                    z,
                )
                for i in range(12)
            ]
        )
    m.face(list(reversed(rings[0])), key)
    for j in range(len(rings) - 1):
        for i in range(12):
            k = (i + 1) % 12
            m.face([rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]], key)
    m.face(rings[-1], key)


def orbital_bowl(m, cx, z, rx, rz, key):
    outer = []
    inner = []
    for i in range(16):
        a = -math.tau * i / 16
        outer.append((cx + rx * math.cos(a), 0.146, z + rz * math.sin(a)))
        inner.append((cx + rx * 0.68 * math.cos(a), 0.177, z + rz * 0.68 * math.sin(a)))
    rear = [(x, 0.091, z) for x, _, z in outer]
    m.face(rear[::-1], key)
    for i in range(16):
        j = (i + 1) % 16
        m.face([rear[i], rear[j], outer[j], outer[i]], key)
        m.face([outer[i], outer[j], inner[j], inner[i]], key)
        center = (cx, 0.157, z)
        m.face([inner[i], inner[j], center], key)


def nose_cavity(m, key):
    front = [(-0.021, 0.205, 0.365), (0.021, 0.205, 0.365), (0, 0.207, 0.329)]
    back = [(x * 0.65, y - 0.045, z + 0.008) for x, y, z in front]
    m.face(front, key, [(0, 0), (1, 0), (0.5, 1)])
    m.face(back[::-1], key, [(0, 0), (0.5, 1), (1, 0)])
    for i in range(3):
        j = (i + 1) % 3
        m.face([front[j], front[i], back[i], back[j]], key)


def skull(images):
    m = Mesh()
    bone = images["bone"]
    pad = images["pad"]
    tooth = images["teeth"]
    cavity = images["cavity"]
    shell = images["shell"]
    # Braincase and the broader facial/jaw mass share a real, overlapping bony core.
    ellipsoid(m, (0, -0.018, 0.414), (0.145, 0.153, 0.170), bone, 24, 14)
    ellipsoid(m, (0, 0.075, 0.302), (0.112, 0.108, 0.112), bone, 20, 12)
    # Cheek arches and brow ridges define the paired orbit openings in profile.
    ellipsoid(m, (0, 0.176, 0.285), (0.069, 0.012, 0.031), cavity, 12, 8)
    for side in (-1, 1):
        # Padded ear cups straddle the temporal bones; layered shells meet the band.
        ellipsoid(
            m, (side * 0.170, -0.012, 0.300), (0.070, 0.114, 0.118), shell, 20, 12
        )
        ellipsoid(m, (side * 0.204, -0.005, 0.300), (0.040, 0.092, 0.130), pad, 20, 12)
        ellipsoid(
            m, (side * 0.230, -0.002, 0.300), (0.017, 0.066, 0.094), shell, 16, 10
        )
        # Deep, dark orbital bowls are recessed into raised bony rims.
        orbital_bowl(m, side * 0.064, 0.423, 0.045, 0.054, cavity)
        # Upper and lower teeth sit on the maxilla and jaw, with individual gaps.
        for i in range(5):
            tx = side * (0.018 + i * 0.023)
            box(m, (tx - 0.006, tx + 0.006, 0.147, 0.201, 0.296, 0.318), tooth)
            box(m, (tx - 0.006, tx + 0.006, 0.151, 0.199, 0.255, 0.275), tooth)
    box(m, (-0.116, 0.116, 0.109, 0.176, 0.287, 0.303), bone)
    box(m, (-0.116, 0.116, 0.112, 0.178, 0.239, 0.265), bone)
    # Triangular nasal cavity and its sloped bridge are visible between the orbits.
    nose_cavity(m, cavity)
    line(m, (0, 0.128, 0.475), (0, 0.194, 0.386), 0.012, bone, 8)
    # The lower jaw is finite, rounded and contacts the support plane at its chin.
    mandible(m, bone)
    # Headband arcs above the skull and terminates inside both ear cups.
    pts = []
    for i in range(9):
        t = math.pi * i / 8
        pts.append((-0.205 + 0.410 * i / 8, -0.025, 0.394 + 0.242 * math.sin(t)))
    for a, b in zip(pts, pts[1:]):
        line(m, a, b, 0.019, pad, 8)
    # Small hinge pivots tie the arch ends into the outer cup shells.
    for s in (-1, 1):
        ellipsoid(m, (s * 0.197, -0.025, 0.401), (0.031, 0.038, 0.039), shell, 12, 8)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if name not in NAMES:
        return None
    mat = materials(images, source_art)
    mesh = scale_mesh(skull(mat), 1.18, 1.18, 0.84)
    if props.get("Facing") == "E":
        mesh = mesh.transformed(270).transformed(dx=0.031, dy=0.078)
    elif props.get("Facing") == "S":
        mesh = mesh.transformed(dx=0.148, dy=-0.039)
    else:
        raise ValueError("Unexpected source facing")
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "compact human skull with paired inset orbital cavities, nasal opening, individual teeth, and supported over-ear headset",
    )
