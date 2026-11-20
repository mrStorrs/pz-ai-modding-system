"""Source-fitted, finite wall-mounted G131 guitar models."""

import math

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


PREFIX = "ananez_g131_"
WALL = -0.5
BACK = WALL
THRESHOLD = 32


def boundary(mask):
    """Trace the outer edge of the 4-connected opaque source silhouette."""
    w, h = mask.size
    px = mask.load()
    edges = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] < THRESHOLD:
                continue
            if y == 0 or px[x, y - 1] < THRESHOLD:
                edges.add(((x, y), (x + 1, y)))
            if x == w - 1 or px[x + 1, y] < THRESHOLD:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or px[x, y + 1] < THRESHOLD:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or px[x - 1, y] < THRESHOLD:
                edges.add(((x, y + 1), (x, y)))
    outgoing = {}
    for a, b in edges:
        outgoing.setdefault(a, []).append(b)
    loops = []
    while edges:
        a, b = next(iter(edges))
        edges.remove((a, b))
        loop = [a, b]
        while loop[-1] != loop[0]:
            choices = [q for q in outgoing[loop[-1]] if (loop[-1], q) in edges]
            if not choices:
                raise ValueError("open source silhouette boundary")
            old = loop[-2]
            dx0, dy0 = loop[-1][0] - old[0], loop[-1][1] - old[1]
            d0 = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[(dx0, dy0)]

            def turn(q):
                dx, dy = q[0] - loop[-1][0], q[1] - loop[-1][1]
                d1 = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[(dx, dy)]
                return {1: 0, 0: 1, 3: 2, 2: 3}[(d1 - d0) % 4]

            q = min(choices, key=turn)
            edges.remove((loop[-1], q))
            loop.append(q)
        if len(loop) > 4:
            loops.append(loop[:-1])
    if not loops:
        raise ValueError("source silhouette is empty")
    # Ignore only detached source pixels, never a smaller connected object part.
    exterior = max(loops, key=lambda loop: abs(signed_area(loop)))
    exterior = simplify(exterior, 0.24)
    start = min(range(len(exterior)), key=lambda i: exterior[i])
    return exterior[start:] + exterior[:start]


def simplify(points, epsilon):
    """Remove subpixel contour bends without changing loop order or topology."""
    out = list(points)
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i, b in enumerate(out):
            a, c = out[i - 1], out[(i + 1) % len(out)]
            dx, dy = c[0] - a[0], c[1] - a[1]
            den = max(dx * dx + dy * dy, 1e-12)
            t = max(0.0, min(1.0, ((b[0] - a[0]) * dx + (b[1] - a[1]) * dy) / den))
            distance = math.hypot(b[0] - a[0] - t * dx, b[1] - a[1] - t * dy)
            if distance <= epsilon:
                del out[i]
                changed = True
                break
    return out


def signed_area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def triangulate(poly):
    """Ear-clip a simple polygon; source outlines are concave and non-self-crossing."""
    if signed_area(poly) < 0:
        ids = list(reversed(range(len(poly))))
    else:
        ids = list(range(len(poly)))
    result = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        x, y, z = cross(a, b, p), cross(b, c, p), cross(c, a, p)
        return x >= -1e-8 and y >= -1e-8 and z >= -1e-8

    while len(ids) > 3:
        found = False
        for q in range(len(ids)):
            ia, ib, ic = ids[q - 1], ids[q], ids[(q + 1) % len(ids)]
            a, b, c = poly[ia], poly[ib], poly[ic]
            if cross(a, b, c) <= 1e-8:
                continue
            if any(inside(poly[k], a, b, c) for k in ids if k not in (ia, ib, ic)):
                continue
            result.append((ia, ib, ic))
            ids.pop(q)
            found = True
            break
        if not found:
            raise ValueError("could not triangulate traced source silhouette")
    result.append(tuple(ids))
    return result


def sample_finish(image):
    """Preserve the observed surface colors while making the physical cutout opaque."""
    out = image.convert("RGBA").copy()
    a = out.getchannel("A")
    out.putalpha(a.point(lambda p: 255 if p >= THRESHOLD else 0))
    return out


def edge_finish(image, outline):
    """Sample a narrow own-source edge strip around the measured perimeter."""
    opaque = [
        (x, y, image.getpixel((x, y))[:3])
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= THRESHOLD
    ]
    colors = []
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        _, _, rgb = min(
            opaque, key=lambda p: (p[0] + 0.5 - x) ** 2 + (p[1] + 0.5 - y) ** 2
        )
        colors.append(tuple(max(0, round(c * 0.84)) for c in rgb) + (255,))
    colors.append(colors[0])
    out = Image.new("RGBA", (len(colors), 2))
    out.putdata(colors + colors)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in {
        "pineville_tiles_03_32",
        "pineville_tiles_03_33",
    }:
        return None
    facing = props.get("Facing", "")
    if (
        facing not in ("S", "E")
        or props.get("MoveType") != "WallObject"
        or props.get("GroupName") != "Ananez"
        or props.get("CustomName") != "G131"
        or props.get("attachedN") != ""
    ):
        raise ValueError(f"Unexpected G131 facing/support properties: {facing} {props}")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected G131 source scale: {values} {image.size}")

    source_key = PREFIX + name.rsplit("_", 1)[-1]
    back_key = source_key + "_inferred_back"
    edge_key = source_key + "_sampled_edge"
    images[source_key] = sample_finish(image)
    source_x, source_y = values[4], values[5]
    source_poly = boundary(image.getchannel("A"))

    def depth_at(v):
        if v < 24:
            thickness = 0.027
        elif v < 68:
            thickness = 0.020
        elif v < 82:
            thickness = 0.020 + (v - 68) / 14 * 0.025
        else:
            thickness = 0.045
        return BACK + thickness

    def point(pixel):
        u, v = pixel
        U, V = source_x + u, source_y + v
        front = depth_at(v)
        if facing == "S":
            y = front
            x = (U - 64) / 64 + y
            z = (224 + 32 * (x + y) - V) / 78.383666
            return (x, z, front)
        x = front
        y = x - (U - 64) / 64
        z = (224 + 32 * (x + y) - V) / 78.383666
        return (y, z, front)

    source_points = [point(p) for p in source_poly]
    plane_poly = [(p[0], p[1]) for p in source_points]
    front_depths = [p[2] for p in source_points]
    # Facing determines the support plane; the E sprite retains its original
    # attachedN compatibility property while its modeled shell follows Facing.
    area = signed_area(plane_poly)
    if (facing == "S" and area > 0) or (facing == "E" and area < 0):
        source_poly.reverse()
        plane_poly.reverse()
        front_depths.reverse()
    images[edge_key] = edge_finish(image, source_poly)
    triangles = triangulate(plane_poly)
    mesh = Mesh()
    key = source_key
    # Use the exact alpha silhouette as the physical perimeter. Back is a single
    # opaque wood/red shell against the actual wall plane; hardware stays on the
    # source-painted front rather than adding unsupported raised plates.
    for i, j, k in triangles:
        front_ids = (i, k, j) if facing == "S" else (i, j, k)
        uv = [
            (
                max(0.0, min(1.0, (source_poly[q][0] - 0.5) / max(image.width - 1, 1))),
                max(
                    0.0, min(1.0, (source_poly[q][1] - 0.5) / max(image.height - 1, 1))
                ),
            )
            for q in front_ids
        ]
        if facing == "S":
            front_pts = [
                (plane_poly[q][0], front_depths[q], plane_poly[q][1]) for q in front_ids
            ]
            back_pts = [
                (plane_poly[q][0], BACK, plane_poly[q][1]) for q in reversed(front_ids)
            ]
        else:
            front_pts = [
                (front_depths[q], plane_poly[q][0], plane_poly[q][1]) for q in front_ids
            ]
            back_pts = [
                (BACK, plane_poly[q][0], plane_poly[q][1]) for q in reversed(front_ids)
            ]
        mesh.face(front_pts, key, uv)
        mesh.face(back_pts, back_key, list(reversed(uv)))
    for n, p in enumerate(plane_poly):
        q = (n + 1) % len(plane_poly)
        if facing == "S":
            a = (p[0], BACK, p[1])
            b = (plane_poly[q][0], BACK, plane_poly[q][1])
            c = (plane_poly[q][0], front_depths[q], plane_poly[q][1])
            d = (p[0], front_depths[n], p[1])
        else:
            a = (BACK, p[0], p[1])
            b = (BACK, plane_poly[q][0], plane_poly[q][1])
            c = (front_depths[q], plane_poly[q][0], plane_poly[q][1])
            d = (front_depths[n], p[0], p[1])
        edge_uv = (
            (n / len(plane_poly), 0.5),
            ((n + 1) / len(plane_poly), 0.5),
            ((n + 1) / len(plane_poly), 0.5),
            (n / len(plane_poly), 0.5),
        )
        mesh.face([a, b, c], edge_key, edge_uv[:3])
        mesh.face([a, c, d], edge_key, (edge_uv[0], edge_uv[2], edge_uv[3]))
    if back_key not in images:
        pixels = [p[:3] for p in image.getdata() if p[3] >= 128]
        dark_red = [
            p
            for p in pixels
            if p[0] > p[1] * 1.25 and p[0] > p[2] * 1.25 and p[0] < 150
        ]
        if dark_red:
            rear = tuple(
                sorted(p[i] for p in dark_red)[len(dark_red) // 2] for i in range(3)
            )
        else:
            rear = (75, 27, 24)
        images[back_key] = Image.new("RGBA", (8, 8), rear + (255,))
    wall_axis = "Y" if facing == "S" else "X"
    desc = f"Ananez G131 source-contoured electric guitar; facing {facing}; source crop {image.width}x{image.height}; {len(source_poly)} measured perimeter vertices; finite shell contacts wall plane {wall_axis}=-0.5; source contour-derived neck/headstock 0.020-0.027-unit thickness and thicker 0.045-unit body with tapered transition; source image owns front hardware/finish, sampled red rear shell is inferred."
    orient_components(mesh)
    return mesh, desc
