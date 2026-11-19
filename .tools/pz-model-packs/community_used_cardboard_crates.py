"""Source-projected finite cardboard carton stack with hollow folded top crate."""

import hashlib
import colorsys
import math
import random

from PIL import Image

from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(f"DylansGardenStuff01_{i}" for i in (8, 9, 10, 11))
PREFIX = "community_used_cardboard_crates_"
PROPS = {
    "DylansGardenStuff01_8": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "Low",
        "CustomName": "Used Cardboard Crates",
        "Facing": "S",
        "IsMoveAble": "",
        "PickUpWeight": "45",
        "container": "smallbox",
        "solidtrans": "",
    },
    "DylansGardenStuff01_9": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "Low",
        "CustomName": "Used Cardboard Crates",
        "Facing": "E",
        "IsMoveAble": "",
        "PickUpWeight": "45",
        "container": "smallbox",
        "solidtrans": "",
    },
    "DylansGardenStuff01_10": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "Low",
        "CustomName": "Used Cardboard Crates",
        "Facing": "N",
        "IsMoveAble": "",
        "PickUpWeight": "45",
        "container": "smallbox",
        "solidtrans": "",
    },
    "DylansGardenStuff01_11": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "Low",
        "CustomName": "Used Cardboard Crates",
        "Facing": "E",
        "IsMoveAble": "",
        "PickUpWeight": "45",
        "container": "smallbox",
        "solidtrans": "",
    },
}
CAMERA = (0.64, 0.64, 0.52)
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
# Source-pixel corner fits, expressed as XY scale, anchor offset and height scale.
PROFILE = {
    "DylansGardenStuff01_8": (0.962, -0.125, -0.180, 0.925),
    "DylansGardenStuff01_9": (0.962, -0.164, -0.141, 0.937),
    "DylansGardenStuff01_10": (0.923, -0.125, -0.156, 0.894),
    "DylansGardenStuff01_11": (0.897, -0.086, -0.180, 0.919),
}
UPPER_PROFILE = {
    "DylansGardenStuff01_8": (1.08, 0.012, -0.012, 0.024),
    "DylansGardenStuff01_9": (1.07, -0.024, -0.024, 0.025),
    "DylansGardenStuff01_10": (1.11, -0.016, 0.016, 0.012),
    "DylansGardenStuff01_11": (1.13, 0.004, 0.004, 0.024),
}


def _rgb_median(image):
    pixels = []
    for r, g, b, a in image.getdata():
        if a < 128:
            continue
        h, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if 0.035 < h < 0.16 and sat > 0.22 and val > 0.35:
            pixels.append((r, g, b))
    if not pixels:
        raise ValueError("No cardboard source pixels found")
    pixels.sort()
    mid = len(pixels) // 2
    return tuple(sorted(channel[i] for channel in pixels)[mid] for i in range(3))


def _materials(name, source_art, images):
    source_key = PREFIX + "source_" + name.lower()
    neutral_key = PREFIX + "neutral_" + name.lower()
    if source_key not in images:
        values, cropped = source_art[name]
        expected_pack = {
            "DylansGardenStuff01_8": (77, 107, 29, 126, 128, 256),
            "DylansGardenStuff01_9": (78, 108, 23, 125, 128, 256),
            "DylansGardenStuff01_10": (74, 104, 29, 129, 128, 256),
            "DylansGardenStuff01_11": (72, 106, 33, 128, 128, 256),
        }
        if tuple(values[2:]) != expected_pack[name]:
            raise ValueError(f"Unexpected source packing for {name}: {values}")
        if tuple(values[6:8]) != (128, 256):
            raise ValueError(f"Unexpected source canvas for {name}: {values}")
        canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        canvas.alpha_composite(cropped.convert("RGBA"), (values[4], values[5]))
        base = _rgb_median(canvas)
        opaque = Image.new("RGBA", canvas.size, base + (255,))
        opaque.alpha_composite(canvas)
        images[source_key] = opaque
    if neutral_key not in images:
        base = _rgb_median(images[source_key])
        images[neutral_key] = Image.new("RGBA", (16, 16), base + (255,))
    tape_key = PREFIX + "tape_" + name.lower()
    if tape_key not in images:
        candidates = []
        for r, g, b, a in images[source_key].getdata():
            if (
                r > 145
                and g > 132
                and b > 112
                and r - b < 82
                and max(r, g, b) - min(r, g, b) < 82
            ):
                candidates.append((r, g, b))
        if not candidates:
            raise ValueError(f"Could not sample source packing tape for {name}")
        rng = random.Random(tape_key)
        tile = Image.new("RGBA", (8, 8))
        for y in range(8):
            for x in range(8):
                r, g, b = candidates[rng.randrange(len(candidates))]
                tile.putpixel((x, y), (r, g, b, 255))
        images[tape_key] = tile
    return source_key, neutral_key, tape_key


def _transform(point, degrees, profile):
    x, y, z = point
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    xy, tx, ty, zs = profile
    return (xy * (x * c - y * s) + tx, xy * (x * s + y * c) + ty, zs * z)


def _screen_uv(point, size):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0, min(size[0] - 1, u)) / (size[0] - 1),
        max(0, min(size[1] - 1, v)) / (size[1] - 1),
    )


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, degrees, profile, source_key, neutral_key, size):
    world = [_transform(p, degrees, profile) for p in points]
    n = _normal(world)
    source_visible = sum(n[i] * CAMERA[i] for i in range(3)) > 1e-8
    material = source_key if source_visible else neutral_key
    mesh.face(world, material, [_screen_uv(p, size) for p in world])


def _box(mesh, bounds, degrees, profile, source_key, neutral_key, size):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, degrees, profile, source_key, neutral_key, size)


def _strap_xz(
    mesh,
    x0,
    x1,
    z0,
    z1,
    center_y,
    width,
    thickness,
    degrees,
    profile,
    source_key,
    tape_key,
    size,
):
    outer = [
        (x0 - thickness, z0 - thickness),
        (x1 + thickness, z0 - thickness),
        (x1 + thickness, z1 + thickness),
        (x0 - thickness, z1 + thickness),
    ]
    inner = [
        (x0 + 0.001, z0 + 0.001),
        (x1 - 0.001, z0 + 0.001),
        (x1 - 0.001, z1 - 0.001),
        (x0 + 0.001, z1 - 0.001),
    ]
    yf, yb = center_y - width / 2, center_y + width / 2
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        _face(
            mesh,
            [(a[0], yf, a[1]), (a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], yf, b[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        a, b = inner[i], inner[j]
        _face(
            mesh,
            [(a[0], yf, a[1]), (b[0], yf, b[1]), (b[0], yb, b[1]), (a[0], yb, a[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        _face(
            mesh,
            [(a[0], yf, a[1]), (b[0], yf, b[1]), (d[0], yf, d[1]), (c[0], yf, c[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        _face(
            mesh,
            [(b[0], yb, b[1]), (a[0], yb, a[1]), (c[0], yb, c[1]), (d[0], yb, d[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )


def _strap_yz(
    mesh,
    y0,
    y1,
    z0,
    z1,
    center_x,
    width,
    thickness,
    degrees,
    profile,
    source_key,
    tape_key,
    size,
):
    outer = [
        (y0 - thickness, z0 - thickness),
        (y1 + thickness, z0 - thickness),
        (y1 + thickness, z1 + thickness),
        (y0 - thickness, z1 + thickness),
    ]
    inner = [
        (y0 + 0.001, z0 + 0.001),
        (y1 - 0.001, z0 + 0.001),
        (y1 - 0.001, z1 - 0.001),
        (y0 + 0.001, z1 - 0.001),
    ]
    xf, xb = center_x - width / 2, center_x + width / 2
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        _face(
            mesh,
            [(xf, a[0], a[1]), (xf, b[0], b[1]), (xb, b[0], b[1]), (xb, a[0], a[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        a, b = inner[i], inner[j]
        _face(
            mesh,
            [(xf, a[0], a[1]), (xb, a[0], a[1]), (xb, b[0], b[1]), (xf, b[0], b[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        _face(
            mesh,
            [(xf, b[0], b[1]), (xf, a[0], a[1]), (xf, c[0], c[1]), (xf, d[0], d[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )
        _face(
            mesh,
            [(xb, a[0], a[1]), (xb, b[0], b[1]), (xb, d[0], d[1]), (xb, c[0], c[1])],
            degrees,
            profile,
            source_key,
            tape_key,
            size,
        )


def _carton_shell(
    mesh, x0, x1, y0, y1, z0, z1, t, degrees, profile, source_key, neutral_key, size
):
    # Shared rings keep each cardboard crease finite and the opening watertight.
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    outline = []
    for side in range(4):
        a, b = corners[side], corners[(side + 1) % 4]
        for i in range(4):
            f = i / 4
            outline.append((a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def ring(h, inner=False):
        points = []
        for j, (x, y) in enumerate(outline):
            side = j // 4
            phase = j % 4
            # Broad compressed panels and displaced corners follow the worn carton.
            dent = (
                (0.008 if phase == 0 else 0.035)
                * math.sin(math.pi * h)
                * (0.55 + 0.45 * math.cos(h * math.tau * 2 + side * 1.7 + phase))
            )
            inset = t if inner else 0
            xx = x + (1 if x < cx else -1) * (dent + inset)
            yy = y + (1 if y < cy else -1) * (dent + inset)
            points.append((xx, yy, z0 + (z1 - z0) * h))
        return points

    levels = (0, 0.17, 0.34, 0.52, 0.72, 0.88, 1)
    outer = [ring(h) for h in levels]
    inner = [ring(h, True) for h in (t / (z1 - z0), *levels[1:])]

    def face(ps):
        _face(mesh, ps, degrees, profile, source_key, neutral_key, size)

    for low, high in zip(outer, outer[1:]):
        for i in range(16):
            j = (i + 1) % 16
            face([low[i], low[j], high[j]])
            face([low[i], high[j], high[i]])
    for i in range(16):
        j = (i + 1) % 16
        face([outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i]])
    for low, high in zip(inner, inner[1:]):
        for i in range(16):
            j = (i + 1) % 16
            face([low[j], low[i], high[i]])
            face([low[j], high[i], high[j]])
    # Center fans retain every perimeter boundary vertex without T junctions.
    bottom = (cx, cy, z0)
    floor = (cx, cy, z0 + t)
    for i in range(16):
        j = (i + 1) % 16
        face([bottom, outer[0][j], outer[0][i]])
        face([floor, inner[0][i], inner[0][j]])


def _worn_lower(mesh, bounds, degrees, profile, source_key, neutral_key, size):
    x0, x1, y0, y1, z0, z1 = bounds
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    rings = []
    for h in (0, 0.23, 0.48, 0.73, 1):
        row = []
        for side in range(4):
            a, b = corners[side], corners[(side + 1) % 4]
            for j in range(4):
                f = j / 4
                x = a[0] * (1 - f) + b[0] * f
                y = a[1] * (1 - f) + b[1] * f
                dent = (
                    (0.005 if j == 0 else 0.022)
                    * math.sin(math.pi * h)
                    * (0.6 + 0.4 * math.cos(h * math.tau * 2 + side * 1.7 + j))
                )
                row.append(
                    (
                        x + (1 if x < 0 else -1) * dent,
                        y + (1 if y < 0 else -1) * dent,
                        z0 + h * (z1 - z0),
                    )
                )
        rings.append(row)

    def face(ps):
        _face(mesh, ps, degrees, profile, source_key, neutral_key, size)

    for low, high in zip(rings, rings[1:]):
        for i in range(16):
            j = (i + 1) % 16
            face([low[i], low[j], high[j]])
            face([low[i], high[j], high[i]])
    for i in range(16):
        j = (i + 1) % 16
        face([(0, 0, z0), rings[0][j], rings[0][i]])
        face([(0, 0, z1), rings[-1][i], rings[-1][j]])


def _stack(
    source_key, neutral_key, tape_key, size, degrees, profile, upper_profile, lower_worn
):
    mesh = Mesh()
    # The lower carton supports the smaller upper carton without a floating gap.
    lower = (-0.36, 0.36, -0.25, 0.25, 0.006, 0.36)
    (_worn_lower if lower_worn else _box)(
        mesh, lower, degrees, profile, source_key, neutral_key, size
    )

    # The upper carton is open, thick-walled and seated directly on the lower lid.
    x0, x1, y0, y1, z0, z1 = -0.29, 0.29, -0.23, 0.23, 0.36, 1.0
    upper_scale, upper_dx, upper_dy, top_drop = upper_profile
    ux = lambda x: upper_scale * x + upper_dx
    uy = lambda y: upper_scale * y + upper_dy
    z1 -= top_drop / profile[3]
    x0, x1, y0, y1 = ux(x0), ux(x1), uy(y0), uy(y1)
    _carton_shell(
        mesh,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        0.018,
        degrees,
        profile,
        source_key,
        neutral_key,
        size,
    )

    # Two broad top flaps leave a narrow real opening into the empty carton.
    _box(
        mesh,
        (x0, x1, y0, uy(-0.035), z1, z1 + 0.010),
        degrees,
        profile,
        source_key,
        neutral_key,
        size,
    )
    _box(
        mesh,
        (x0, x1, uy(0.035), y1, z1, z1 + 0.010),
        degrees,
        profile,
        source_key,
        neutral_key,
        size,
    )

    # Each paper strap is a continuous closed band wrapped around its carton.
    _strap_xz(
        mesh,
        -0.36,
        0.36,
        0.006,
        0.36,
        0,
        0.065,
        0.006,
        degrees,
        profile,
        source_key,
        tape_key,
        size,
    )
    _strap_yz(
        mesh,
        y0,
        y1,
        z0,
        z1,
        upper_dx,
        0.065,
        0.006,
        degrees,
        profile,
        source_key,
        tape_key,
        size,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPS[name]:
        raise ValueError(f"Audited cardboard-crate metadata changed: {name}: {props}")
    if source_art is None or name not in source_art:
        raise ValueError(f"Original source image required for {name}")
    entry = SOURCE[name]
    if (
        tuple(values) != entry["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != entry["sha256"]
    ):
        raise ValueError("Original cardboard packing/pixels changed")
    source_key, neutral_key, tape_key = _materials(name, source_art, images)
    size = images[source_key].size
    facing = props["Facing"]
    mesh = _stack(
        source_key,
        neutral_key,
        tape_key,
        size,
        ROTATION[facing],
        PROFILE[name],
        UPPER_PROFILE[name],
        name in ("DylansGardenStuff01_10", "DylansGardenStuff01_11"),
    )
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    _finish(
        mesh,
        canvas,
        images,
        {source_key, neutral_key, tape_key},
        PREFIX + name + "_finish_",
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "two stacked source-finished cardboard cartons, grounded lower carton, seated open-top upper carton with interior walls/floor and two folded flaps, two intersecting paper straps; facing="
        + facing,
    )


K = 78.383666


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
        if pixel[3] >= 128 and True:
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


SOURCE = {
    "DylansGardenStuff01_8": {
        "values": (934, 372, 77, 107, 29, 126, 128, 256),
        "sha256": "ec19293b6c9eac79c891ed0c5af0e2fb2b82ed7bbed89ca7deb2aa63635e5ebd",
    },
    "DylansGardenStuff01_9": {
        "values": (650, 591, 78, 108, 23, 125, 128, 256),
        "sha256": "ba556a8228319257e9352550539da8ac15cd2d228e7013890ba14b3ffbd9baa8",
    },
    "DylansGardenStuff01_10": {
        "values": (832, 549, 74, 104, 29, 129, 128, 256),
        "sha256": "716a48dd306ba0eb57ae72ad9a8f68d2dac3a85623f1cd6de249a3fe7fb8e008",
    },
    "DylansGardenStuff01_11": {
        "values": (613, 809, 72, 106, 33, 128, 128, 256),
        "sha256": "ccd6e7e543d3144a553ae67e83700a0c027d4edb25d4dc1bf59dd15f9d1b1e86",
    },
}
