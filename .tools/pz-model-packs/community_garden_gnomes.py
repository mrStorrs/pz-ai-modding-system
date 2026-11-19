"""Sculpt two mirrored, source-painted garden gnome ornaments."""

import math
import hashlib
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels

PREFIX = "community_garden_gnomes_finished_"

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = ("DylansGardenStuff01_34", "DylansGardenStuff01_35")
SOURCE = {
    "DylansGardenStuff01_34": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Garden Gnome",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "5",
        },
        "sha256": "e2b530da76b5d651d9f891a65db7a6c9ddc15e7341d420432b9e309ee5ff1225",
        "values": (341, 459, 16, 37, 53, 188, 128, 256),
    },
    "DylansGardenStuff01_35": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Garden Gnome",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "5",
        },
        "sha256": "ae7517a4d7752ef3ff24741d9422da5bbef37ed0252014bb07e786b552fed2e3",
        "values": (629, 657, 16, 37, 51, 188, 128, 256),
    },
}
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)


def _palette(image):
    groups = {"hat": [], "beard": [], "boot": []}
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a < 128:
                continue
            if y < 15 and r > 1.3 * g and r > 1.3 * b:
                groups["hat"].append((r, g, b))
            if 12 <= y < 25 and min(r, g, b) > 130 and max(r, g, b) - min(r, g, b) < 45:
                groups["beard"].append((r, g, b))
            if y >= 29:
                groups["boot"].append((r, g, b))
    if any(not pixels for pixels in groups.values()):
        raise ValueError("Original gnome finish samples missing")
    return {
        key: tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))
        for key, pixels in groups.items()
    }


def _solid(images, name, color):
    key = "community_garden_gnome_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _uv_project(point, values, image):
    x, y, z = point
    px = 64 + 64 * (x - y) - values[4]
    py = 224 + 32 * (x + y) - K * z - values[5]
    return (
        max(0, min(1, (px - 0.5) / max(1, image.width - 1))),
        max(0, min(1, (py - 0.5) / max(1, image.height - 1))),
    )


def _normal(points):
    a = [points[1][j] - points[0][j] for j in range(3)]
    b = [points[2][j] - points[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(_dot(n, n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _painted_face(mesh, points, images, values, image, paint, solid):
    normal = _normal(points)
    if _dot(normal, CAM) > 0:
        mesh.face(points, paint, [_uv_project(p, values, image) for p in points])
    else:
        mesh.face(points, solid)


def _ellipsoid(
    mesh, center, radii, images, values, image, paint, solid, sides=12, rings=6
):
    x, y, z = center
    rx, ry, rz = radii
    right = (0.7071067812, -0.7071067812, 0)
    up = (0.3535533906, 0.3535533906, -0.8660254038)
    depth = CAM

    def point(h, v, d):
        return tuple(
            center[k] + right[k] * h + up[k] * v + depth[k] * d for k in range(3)
        )

    levels = []
    for r in range(1, rings):
        phi = -math.pi / 2 + math.pi * r / rings
        row = []
        for i in range(sides):
            angle = i * math.tau / sides
            row.append(
                point(
                    rx * math.cos(phi) * math.cos(angle),
                    ry * math.cos(phi) * math.sin(angle),
                    rz * math.sin(phi),
                )
            )
        levels.append(row)
    bottom = point(0, 0, -rz)
    top = point(0, 0, rz)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom, levels[0][j], levels[0][i]], solid)
        mesh.face([levels[-1][i], levels[-1][j], top], solid)
    for low, high in zip(levels, levels[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _painted_face(
                mesh,
                [low[i], low[j], high[j], high[i]],
                images,
                values,
                image,
                paint,
                solid,
            )


def _profiles(image, values):
    alpha = image.getchannel("A")
    result = []
    for y in range(image.height):
        xs = [x for x in range(image.width) if alpha.getpixel((x, y)) >= 128]
        if not xs:
            continue
        width = xs[-1] - xs[0] + 1
        center_u = values[4] + (xs[0] + xs[-1] + 1) / 2
        delta = (center_u - 64) / 64
        z = max(0, (224 - values[5] - y - 0.5) / K)
        radius = width / 181.019336
        result.append((y, delta / 2, -delta / 2, z, radius))

    def simplify(lo, hi):
        if hi - lo <= 1:
            return [lo, hi]
        worst = (-1, None)
        for j in range(lo + 1, hi):
            t = (result[j][0] - result[lo][0]) / (result[hi][0] - result[lo][0])
            delta = (
                max(
                    abs(result[j][k] - (result[lo][k] * (1 - t) + result[hi][k] * t))
                    for k in (1, 2, 4)
                )
                * 181.019336
            )
            if delta > worst[0]:
                worst = (delta, j)
        if worst[0] > 0.35:
            j = worst[1]
            return simplify(lo, j)[:-1] + simplify(j, hi)
        return [lo, hi]

    return [result[j] for j in simplify(0, len(result) - 1)]


def _rear_palette(image, name, images):
    key = "community_garden_gnome_" + name + "_rear_palette"
    if key in images:
        return key
    alpha = image.getchannel("A")
    pixels = image.load()
    ap = alpha.load()
    strip = Image.new("RGBA", (8, image.height), (0, 0, 0, 255))
    out = strip.load()
    for y in range(image.height):
        row = [pixels[x, y] for x in range(image.width) if ap[x, y] >= 16]
        if not row:
            continue
        color = tuple(
            round(sum(pixel[c] for pixel in row) / len(row)) for c in range(3)
        ) + (255,)
        for x in range(strip.width):
            out[x, y] = color
    images[key] = strip
    return key


def _painted_solid(image):
    result = image.copy()
    alpha = result.getchannel("A")
    ap = alpha.load()
    rp = result.load()
    source = image.getchannel("A").load()
    for y in range(image.height):
        xs = [x for x in range(image.width) if source[x, y] >= 16]
        if xs:
            for x in range(max(0, xs[0] - 2), min(image.width, xs[-1] + 3)):
                if source[x, y] < 16:
                    rp[x, y] = image.getpixel((xs[0] if x < xs[0] else xs[-1], y))
                ap[x, y] = 255
    result.putalpha(alpha)
    return result


def _profile_shell(
    mesh, profile, images, values, image, paint, rear, palette, sides=16
):
    rows = []
    for y, cx, cy, z, r in reversed(profile):
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            x = cx + (r * math.cos(a) + r * 0.55 * math.sin(a)) * 0.7071067812
            yy = cy + (-r * math.cos(a) + r * 0.55 * math.sin(a)) * 0.7071067812
            row.append((x, yy, z))
        rows.append(row)
    mesh.face(list(reversed(rows[0])), _solid(images, "boot", palette["boot"]))
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [low[i], low[j], high[j], high[i]]
            normal = _normal(points[:3])
            if _dot(normal, CAM) > 0:
                mesh.face(
                    points, paint, [_uv_project(p, values, image) for p in points]
                )
            else:
                uv = []
                for p in points:
                    source_y = 224 - values[5] - p[2] * K
                    uv.append(
                        (
                            0.5,
                            max(0, min(1, (source_y - 0.5) / max(1, image.height - 1))),
                        )
                    )
                mesh.face(points, rear, uv)
    top = rows[-1]
    mesh.face(top, _solid(images, "hat", palette["hat"]))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = SOURCE[name]
    if (
        tuple(values) != expected["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["sha256"]
    ):
        raise ValueError("Audited gnome source packing or pixels changed")
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != expected["properties"]:
        raise ValueError("Audited gnome source properties changed")
    if props.get("CustomName") != "Garden Gnome" or props.get("PickUpWeight") != "5":
        raise ValueError(f"Unexpected gnome source properties for {name}: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(f"Unexpected gnome source packing: {values}, {image.size}")
    if not source_art or any(n not in source_art for n in NAMES):
        raise ValueError("Both mirrored gnome source images are required")
    paint = "community_garden_gnome_" + name + "_sculpt_paint"
    if paint not in images:
        images[paint] = _painted_solid(image)
    rear = _rear_palette(image, name, images)
    m = Mesh()
    profile = _profiles(image, values)
    palette = _palette(image)
    # The source-derived contour is lofted as rounded object-space cross-sections;
    # the actual figure is a closed solid, not a front-facing depth card.
    _profile_shell(m, profile, images, values, image, paint, rear, palette, sides=16)
    # The beard is a raised, tapered form embedded into the painted core.
    white = [
        (x, y)
        for y in range(12, min(25, image.height))
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
        and min(image.getpixel((x, y))[:3]) > 130
        and max(image.getpixel((x, y))[:3]) - min(image.getpixel((x, y))[:3]) < 45
    ]
    u = values[4] + sum(x + 0.5 for x, y in white) / len(white)
    v = values[5] + sum(y + 0.5 for x, y in white) / len(white)
    cx = (u - 64) / 128
    cy = -cx
    z = (224 - v) / K
    front = (CAM[0] * 0.035, CAM[1] * 0.035, CAM[2] * 0.035)
    beardpaint = "community_garden_gnome_" + name + "_beard_paint"
    if beardpaint not in images:
        images[beardpaint] = _painted_solid(image)
    _ellipsoid(
        m,
        (cx + front[0], cy + front[1], z + front[2]),
        (0.052, 0.055, 0.018),
        images,
        values,
        image,
        beardpaint,
        _solid(images, "beard", palette["beard"]),
    )
    m.smooth({material for _, material, _ in m.faces})
    if m.triangles() > 5000:
        raise ValueError(f"Gnome triangle budget exceeded: {name}: {m.triangles()}")
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    temporary = {material for _, material, _ in m.faces}
    _finish(m, canvas, images, temporary, PREFIX + name + "_")
    return (
        m,
        f"Grounded gnome sculpture with source-fitted curved cap, intersecting beard relief, green flared coat and source-painted base/foot finish; {m.triangles()} triangles",
    )


def _finish(mesh, canvas, images, temporary_keys, prefix):
    import numpy as np
    from community_large_plastic_bins import _pixels
    from nearest_pixels import nearest_pixels
    from cathaya_radioactive_barrel import padded, field_uv

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    depth = {}
    owner = {}
    colors = {}
    target = {}
    projected = []
    for fi, (points, material, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        n = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        n /= np.linalg.norm(n)
        visible = n @ camera > 0
        key = prefix + ("observed_" if visible else "inferred_") + material
        if not visible:
            field = images[material]
            out = Image.new("RGBA", field.size)
            out.putdata(
                [
                    tuple(min(255, round(c / 0.8)) for c in pixel[:3]) + (255,)
                    for pixel in field.getdata()
                ]
            )
            images[key] = out
            projected.append((points, key, uv))
            continue
        screen = np.array(
            [(64 + 64 * (x - y), 224 + 32 * (x + y) - K * z) for x, y, z in ps]
        )
        normals = np.array(mesh.face_normals.get(fi, [n] * len(ps)))
        lighting = 0.65 + 0.35 * np.maximum(0, normals @ light)
        zz = ps @ camera
        projected.append((points, key, screen))
        target.setdefault(key, {})
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            for x, y, w in _pixels(screen[ids], 128, 256):
                shade = float(w @ lighting[ids])
                d = float(w @ zz[ids])
                old = target[key].get((x, y))
                if old is None or d > old[0]:
                    target[key][x, y] = (d, shade)
                if d > depth.get((x, y), -float("inf")):
                    depth[x, y] = d
                    owner[x, y] = key
    for xy, key in owner.items():
        pixel = canvas.getpixel(xy)
        if pixel[3] >= 128:
            colors.setdefault(key, {})[xy] = pixel[:3]
    rects = {}
    for key, pixels in target.items():
        points = [q for ps, k, uv in projected if k == key for q in uv]
        left = int(math.floor(min(p[0] for p in points)))
        top = int(math.floor(min(p[1] for p in points)))
        right = int(math.ceil(max(p[0] for p in points)))
        bottom = int(math.ceil(max(p[1] for p in points)))
        w, h = right - left, bottom - top
        rects[key] = (left, top, w, h)
        seeds = colors.get(key, {})
        original = key.split("observed_", 1)[1]
        fallback = tuple(
            min(255, round(c / 0.8)) for c in images[original].getpixel((0, 0))[:3]
        )
        field = Image.new("RGBA", (w, h), fallback + (255,))
        if seeds:
            near = nearest_pixels([(x - left, y - top) for x, y in seeds], w, h)
            for fy in range(h):
                for fx in range(w):
                    x, y = fx + left, fy + top
                    sx, sy = near[fy * w + fx]
                    rgb = seeds[sx + left, sy + top]
                    shade = pixels.get(
                        (x, y), pixels.get((sx + left, sy + top), (0, 0.8))
                    )[1]
                    field.putpixel(
                        (fx, fy),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        images[key] = padded(field)
    faces = []
    for ps, key, coords in projected:
        if key in rects:
            left, top, w, h = rects[key]
            uv = [field_uv((u - left) / w, (v - top) / h, w, h) for u, v in coords]
        else:
            uv = coords
        faces.append((ps, key, uv))
    mesh.faces = faces
    for key in temporary_keys:
        images.pop(key, None)
