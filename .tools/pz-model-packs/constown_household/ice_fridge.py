"""Source-projected finite ice chest freezer and refrigeration unit."""

import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_03_40", "pineville_tiles_03_41"}
PREFIX = "constown_ice_fridge_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def uv_source(p):
    x, y = project(p)
    return max(0, min(1, (x - 0.5) / 127)), max(0, min(1, (y - 0.5) / 255))


def rotate(p, angle):
    x, y, z = p
    c, s = math.cos(angle), math.sin(angle)
    return (x * c - y * s, x * s + y * c, z)


def orient(p, turned):
    q = rotate(p, math.pi / 2) if turned else p
    dx = 0.03125 if turned else -0.03125
    dy = -0.03125 if turned else 0.03125
    return q[0] + dx, q[1] + dy, q[2]


def source_field(image, values):
    ox, oy, width, height = values[4], values[5], values[6], values[7]
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    # The source crop contains the complete object; transparent canvas margins are
    # extended with nearby paint so no transparent alpha can punch through solids.
    rgb = canvas.convert("RGB")
    alpha = canvas.getchannel("A")
    opaque = Image.new("RGB", canvas.size, (179, 178, 173))
    opaque.paste(rgb, mask=alpha)
    return opaque.convert("RGBA")


def sampled_roof_tone(image):
    pixels = image.convert("RGBA")
    samples = []
    for y in range(min(86, pixels.height)):
        for x in range(pixels.width):
            r, g, b, a = pixels.getpixel((x, y))
            if a > 200 and 142 < r < 242 and max(r, g, b) - min(r, g, b) < 18:
                samples.append((r, g, b))
    if not samples:
        return (188, 187, 184)
    return tuple(
        round(sum(pixel[i] for pixel in samples) / len(samples)) for i in range(3)
    )


def bake_source_exposure(mesh, field, source_key):
    if field.info.get("source_exposure_baked"):
        return
    depth = [-1e9] * (128 * 256)
    shade = [None] * (128 * 256)
    for points, material, _ in mesh.faces:
        if material != source_key:
            continue
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(dot(normal, normal))
        if length < 1e-10:
            continue
        normal = tuple(v / length for v in normal)
        if dot(normal, CAMERA) <= 0:
            continue
        light = 0.65 + 0.35 * max(0, dot(normal, LIGHT))
        projected = [project(p) + (dot(p, CAMERA),) for p in points]
        for i in range(1, len(projected) - 1):
            p0, p1, p2 = projected[0], projected[i], projected[i + 1]
            x0, y0, z0 = p0
            x1, y1, z1 = p1
            x2, y2, z2 = p2
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(y0, y1, y2))),
                min(256, math.ceil(max(y0, y1, y2)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(x0, x1, x2))),
                    min(128, math.ceil(max(x0, x1, x2)) + 1),
                ):
                    sx, sy = x + 0.5, y + 0.5
                    wa = ((y1 - y2) * (sx - x2) + (x2 - x1) * (sy - y2)) / den
                    wb = ((y2 - y0) * (sx - x2) + (x0 - x2) * (sy - y2)) / den
                    wc = 1 - wa - wb
                    if min(wa, wb, wc) < 0:
                        continue
                    d = wa * z0 + wb * z1 + wc * z2
                    idx = y * 128 + x
                    if d > depth[idx]:
                        depth[idx] = d
                        shade[idx] = light
    pixels = list(field.getdata())
    for i, value in enumerate(shade):
        if value is not None:
            r, g, b, a = pixels[i]
            pixels[i] = (
                min(255, round(r / value)),
                min(255, round(g / value)),
                min(255, round(b / value)),
                a,
            )
    field.putdata(pixels)
    field.info["source_exposure_baked"] = True


def face(mesh, points, key):
    turned = key.endswith("_turn")
    p = [orient(q, turned) for q in points]
    material = key[:-5] if turned else key
    if turned and (material.endswith("_source") or material.endswith("_rear")):
        center = tuple(sum(q[k] for q in points) / len(points) for k in range(3))
        outward = (center[0], center[1], center[2] - 0.50)
        outward = rotate(outward, math.pi / 2)
        role = "source" if dot(outward, CAMERA) > 0 else "rear"
        material = material.rsplit("_", 1)[0] + "_" + role
    mesh.face(
        p,
        material,
        [uv_source(q) if material.endswith("_source") else (0.5, 0.5) for q in p],
    )


def box(mesh, x0, x1, y0, y1, z0, z1, source_key, rear_key, top_key=None):
    v = {
        "000": (x0, y0, z0),
        "100": (x1, y0, z0),
        "110": (x1, y1, z0),
        "010": (x0, y1, z0),
        "001": (x0, y0, z1),
        "101": (x1, y0, z1),
        "111": (x1, y1, z1),
        "011": (x0, y1, z1),
    }
    # Face winding is corrected after all touching solids have been assembled.
    for ids, normal in [
        (("000", "010", "110", "100"), (0, 0, -1)),
        (("001", "101", "111", "011"), (0, 0, 1)),
        (("000", "100", "101", "001"), (0, -1, 0)),
        (("010", "011", "111", "110"), (0, 1, 0)),
        (("000", "001", "011", "010"), (-1, 0, 0)),
        (("100", "110", "111", "101"), (1, 0, 0)),
    ]:
        key = (
            top_key
            if normal == (0, 0, 1) and top_key
            else (source_key if dot(normal, CAMERA) > 0 else rear_key)
        )
        face(mesh, [v[i] for i in ids], key)


def body(mesh, source_key, rear_key, roof_key):
    x0, x1, y0, y1 = -0.43, 0.43, -0.41, 0.41
    back, shoulder, front = 0.90, 0.90, 0.65
    # Main closed chest: the upper profile steps from a short level compressor deck
    # into the sloped insulated access surface.
    bottom = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    top = [(x0, y0, back), (x1, y0, front), (x1, y1, front), (x0, y1, back)]
    shoulder_x = -0.10
    shoulder_front = (shoulder_x, y0, shoulder)
    shoulder_back = (shoulder_x, y1, shoulder)
    face(mesh, bottom[::-1], rear_key)
    face(mesh, [bottom[0], bottom[1], top[1], shoulder_front, top[0]], rear_key)
    face(mesh, [bottom[1], bottom[2], top[2], top[1]], source_key)
    face(mesh, [bottom[2], bottom[3], top[3], shoulder_back, top[2]], source_key)
    face(mesh, [bottom[3], bottom[0], top[0], top[3]], rear_key)
    # Top surface in two measured regions: level rear deck and sloping hatch roof.
    shoulder_v = [(x0, y0, back), shoulder_front, shoulder_back, (x0, y1, back)]
    face(mesh, shoulder_v, roof_key)
    ramp_v = [
        (shoulder_x, y0, shoulder),
        (x1, y0, front),
        (x1, y1, front),
        (shoulder_x, y1, shoulder),
    ]
    face(mesh, ramp_v, roof_key)


def sloped_lid(mesh, roof_key, gasket_key):
    def z(x):
        return 0.90 + (0.65 - 0.90) * (x + 0.10) / 0.56

    x0, x1, y0, y1 = 0.02, 0.38, -0.275, 0.275
    lift = 0.012
    top = [
        (x0, y0, z(x0) + lift),
        (x1, y0, z(x1) + lift),
        (x1, y1, z(x1) + lift),
        (x0, y1, z(x0) + lift),
    ]
    low = [(x, y, zz - 0.025) for x, y, zz in top]

    def surface(x, y, off=0):
        return x, y, z(x) + lift + off

    edge = 0.010
    ix0, ix1, iy0, iy1 = x0 + edge, x1 - edge, y0 + edge, y1 - edge
    back = [surface(x0, y0), surface(ix0, iy0), surface(ix0, iy1), surface(x0, y1)]
    front = [surface(ix1, iy0), surface(x1, y0), surface(x1, y1), surface(ix1, iy1)]
    left = [surface(ix0, iy0), surface(ix1, iy0), surface(x1, y0), surface(x0, y0)]
    right = [surface(ix1, iy1), surface(ix0, iy1), surface(x0, y1), surface(x1, y1)]
    for rail in (back, front, left, right):
        face(mesh, rail, gasket_key)
    center = [
        surface(ix0, iy0),
        surface(ix1, iy0),
        surface(ix1, iy1),
        surface(ix0, iy1),
    ]
    face(mesh, center, roof_key)
    for i in range(4):
        j = (i + 1) % 4
        face(mesh, [top[i], low[i], low[j], top[j]], gasket_key)
    face(mesh, low[::-1], gasket_key)
    # Two hinge barrels and their welded tabs overlap the rear edge of the lid/deck.
    hinge_x = x0 - 0.015
    cy = -0.19
    box(
        mesh,
        hinge_x - 0.006,
        x0 + 0.005,
        cy - 0.022,
        cy + 0.022,
        z(hinge_x) - 0.003,
        z(hinge_x) + 0.012,
        gasket_key,
        gasket_key,
    )


def orient_components(mesh):
    edges = {}
    for fi, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            a, b = tuple(round(v, 7) for v in a), tuple(round(v, 7) for v in b)
            edge = tuple(sorted((a, b)))
            edges.setdefault(edge, []).append((fi, a < b))
    adj = [[] for _ in mesh.faces]
    for uses in edges.values():
        if len(uses) > 2:
            raise ValueError("nonmanifold edge")
        if len(uses) == 2:
            (a, da), (b, db) = uses
            same = da == db
            adj[a].append((b, same))
            adj[b].append((a, same))
    flips, components = {}, []
    for start in range(len(mesh.faces)):
        if start in flips:
            continue
        flips[start] = False
        stack = [start]
        group = []
        while stack:
            fi = stack.pop()
            group.append(fi)
            for other, same in adj[fi]:
                state = flips[fi] ^ same
                if other in flips:
                    if flips[other] != state:
                        raise ValueError("inconsistent shell")
                else:
                    flips[other] = state
                    stack.append(other)
        components.append(group)
    for fi, reverse in flips.items():
        if reverse:
            points, key, uvs = mesh.faces[fi]
            mesh.faces[fi] = points[::-1], key, uvs[::-1]
    for group in components:
        volume = 0.0
        for fi in group:
            ps = mesh.faces[fi][0]
            for i in range(1, len(ps) - 1):
                a, b, c = ps[0], ps[i], ps[i + 1]
                volume += (
                    dot(
                        a,
                        (
                            b[1] * c[2] - b[2] * c[1],
                            b[2] * c[0] - b[0] * c[2],
                            b[0] * c[1] - b[1] * c[0],
                        ),
                    )
                    / 6
                )
        if volume < 0:
            for fi in group:
                ps, key, uv = mesh.faces[fi]
                mesh.faces[fi] = ps[::-1], key, uv[::-1]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art and name in source_art:
        values, image = source_art[name]
    source_key = PREFIX + name + "_source"
    rear_key = PREFIX + name + "_rear"
    paint_key = PREFIX + name + "_paint"
    roof_key = PREFIX + name + "_roof"
    gasket_key = PREFIX + name + "_gasket"
    images.setdefault(source_key, source_field(image, values))
    images.setdefault(rear_key, Image.new("RGBA", (16, 16), (181, 180, 174, 255)))
    images.setdefault(paint_key, Image.new("RGBA", (16, 16), (218, 217, 211, 255)))
    images.setdefault(
        roof_key, Image.new("RGBA", (16, 16), sampled_roof_tone(image) + (255,))
    )
    images.setdefault(gasket_key, Image.new("RGBA", (8, 8), (84, 82, 77, 255)))
    turn_source = source_key + ("_turn" if name.endswith("_41") else "")
    turn_rear = rear_key + ("_turn" if name.endswith("_41") else "")
    turn_paint = paint_key + ("_turn" if name.endswith("_41") else "")
    turn_roof = roof_key + ("_turn" if name.endswith("_41") else "")
    turn_gasket = gasket_key + ("_turn" if name.endswith("_41") else "")
    mesh = Mesh()
    body(mesh, turn_source, turn_rear, turn_roof)
    box(mesh, -0.39, -0.10, -0.27, 0.27, 0.90, 1.06, turn_source, turn_rear, turn_paint)
    sloped_lid(mesh, turn_roof, turn_gasket)
    orient_components(mesh)
    bake_source_exposure(mesh, images[source_key], source_key)
    return (
        mesh,
        "Finite insulated chest freezer with sloping service lid, raised refrigeration unit and source-mapped ICE panels/grille",
    )
