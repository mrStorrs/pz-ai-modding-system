from __future__ import annotations


from PIL import Image

from model_geometry import Mesh

PREFIX = "hf_hanging_counter02"
Z0, Z1 = 1.8318, 2.4495
SPECS = {
    "HavenFall-conuters-01_35": {
        "facing": "S",
        "x0": -0.5,
        "x1": 0.4335,
        "y0": -0.5,
        "y1": 0.1046,
        "z0": 1.8063,
        "front": "y",
        "wall": [("y", -0.5)],
        "wood": (102, 50, 128, 93),
        "knobs": ((50, 52), (60, 56)),
        "door_count": 2,
    },
    "HavenFall-conuters-01_36": {
        "facing": "E",
        "x0": -0.5,
        "x1": 0.084044,
        "y0": -0.499904,
        "y1": 0.5,
        "z0": 1.8446,
        "front": "x",
        "wall": [("x", -0.5)],
        "wood": (3, 47, 36, 90),
        "knobs": ((67, 55), (80, 51)),
        "door_count": 2,
    },
    "HavenFall-conuters-01_37": {
        "facing": "N",
        "z0": Z0,
        "z1": Z1,
        "points": [
            (-0.5, -0.5),
            (0.4335, -0.5),
            (0.4335, 0.1046),
            (0.0948, 0.1046),
            (0.0948, 0.5),
            (-0.5, 0.5),
        ],
        "fronts": [("y", 0.1046, -0.5, 0.0948), ("x", 0.0948, 0.1046, 0.4846)],
        "wall": [("x", -0.5), ("y", -0.5)],
        "wood": (96, 48, 121, 91),
        "knobs": ((58, 59),),
        "door_count": 2,
    },
}


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _opaque_canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (44, 30, 18, 255))
    result.alpha_composite(_canvas(values, image))
    return result


def _uv(p):
    x, y, z = p
    u, v = 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0.0, min(127.0, u - 0.5)) / 127,
        max(0.0, min(255.0, v - 0.5)) / 255,
    )


def _face(mesh, points, mat, projected=True):
    uv = (
        [_uv(p) for p in points]
        if projected
        else [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
    )
    mesh.face(points, mat, uv)


def _triangulate(points):
    remaining = list(range(len(points)))
    result = []
    while len(remaining) > 3:
        found = None
        for k, cur in enumerate(remaining):
            a, b, c = remaining[k - 1], cur, remaining[(k + 1) % len(remaining)]
            pa, pb, pc = points[a], points[b], points[c]
            area = (pb[0] - pa[0]) * (pc[1] - pb[1]) - (pb[1] - pa[1]) * (pc[0] - pb[0])
            if area > 1e-10:
                found = (a, b, c)
                break
        if found is None:
            raise ValueError("Cannot triangulate counter footprint")
        result.append(found)
        remaining.remove(found[1])
    result.append(tuple(remaining))
    return result


def _shell(mesh, points, x0, x1, y0, y1, z0, z1, source, wood, walls):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    levels = [z0, z0 + 0.04, z1 - 0.105, z1 - 0.045, z1]
    rings = []
    for z in levels:
        scale = 0.99 if z in (z0, z1) else 1.0
        ring = []
        for x, y in points:
            sx, sy = cx + (x - cx) * scale, cy + (y - cy) * scale
            for axis, plane in walls:
                if axis == "x" and abs(x - plane) < 1e-8:
                    sx = plane
                elif axis == "y" and abs(y - plane) < 1e-8:
                    sy = plane
            ring.append((sx, sy, z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(len(points)):
            j = (i + 1) % len(points)
            dx, dy = points[j][0] - points[i][0], points[j][1] - points[i][1]
            visible = dy > 1e-8 or -dx > 1e-8
            _face(mesh, [a[i], a[j], b[j], b[i]], source if visible else wood, visible)
    for tri in _triangulate([(p[0], p[1]) for p in rings[0]]):
        _face(mesh, [rings[0][i] for i in reversed(tri)], wood, False)
    for tri in _triangulate([(p[0], p[1]) for p in rings[-1]]):
        _face(mesh, [rings[-1][i] for i in tri], source)


def _door_panel(mesh, axis, fixed, lo, hi, z0, z1, source, wood):
    back, front = fixed - 0.022, fixed + 0.010
    if axis == "y":
        x0, x1, y0, y1 = lo, hi, back, front
        faces = [
            ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
            ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], source, True),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], wood, False),
            ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wood, False),
            ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], wood, False),
        ]
    else:
        x0, x1, y0, y1 = back, front, lo, hi
        faces = [
            ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wood, False),
            ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], source, True),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], wood, False),
            ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], wood, False),
            ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
        ]
    for points, mat, projected in faces:
        _face(mesh, points, mat, projected)


def _knob(mesh, point, axis, outward, material):
    x, y, z = point
    ox, oy = outward
    center = (x - ox * 0.006, y - oy * 0.006, z)
    rx, ry = (0.016, 0.012) if ox else (0.012, 0.016)
    mesh.ellipsoid(*center, rx, ry, 0.014, material, sides=8, rings=4)


def _sample_hardware(source_art):
    colors = []
    if not source_art:
        return (105, 75, 28)
    for name, coords in (
        ("HavenFall-conuters-01_35", ((50, 52), (60, 56))),
        ("HavenFall-conuters-01_36", ((67, 55), (80, 51))),
        ("HavenFall-conuters-01_37", ((58, 59), (67, 62))),
    ):
        if name not in source_art:
            continue
        values, image = source_art[name]
        canvas = _canvas(values, image).convert("RGB")
        for x, y in coords:
            region = [
                canvas.getpixel((px, py))
                for py in range(max(0, y - 2), min(canvas.height, y + 3))
                for px in range(max(0, x - 2), min(canvas.width, x + 3))
            ]
            warm = [c for c in region if c[0] >= c[1] >= c[2] and c[0] - c[2] > 20]
            if warm:
                colors.append(max(warm, key=sum))
    if not colors:
        return (105, 75, 28)
    return tuple(round(sum(c[i] for c in colors) / len(colors)) for i in range(3))


def _knobs_from_source(name, spec, values, source_key, hardware_key, mesh):
    for u, v in spec["knobs"]:
        u, v = u + 0.5, v + 0.5
        if name.endswith("_35"):
            fixed = spec["y1"]
            x = u / 64 - 1 + fixed
            z = (224 + 32 * (x + fixed) - v) / 78.383666
            _knob(mesh, (x, fixed + 0.018, z), "y", (0, 1), hardware_key)
        elif name.endswith("_36"):
            fixed = spec["x1"]
            y = fixed - (u / 64 - 1)
            z = (224 + 32 * (fixed + y) - v) / 78.383666
            _knob(mesh, (fixed + 0.018, y, z), "x", (1, 0), hardware_key)
        else:
            axis = "y" if u < 63 else "x"
            if axis == "y":
                fixed = 0.1046
                x = u / 64 - 1 + fixed
                z = (224 + 32 * (x + fixed) - v) / 78.383666
                _knob(mesh, (x, fixed + 0.018, z), axis, (0, 1), hardware_key)
            else:
                fixed = 0.0948
                y = fixed - (u / 64 - 1)
                z = (224 + 32 * (fixed + y) - v) / 78.383666
                _knob(mesh, (fixed + 0.018, y, z), axis, (1, 0), hardware_key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in SPECS:
        return None
    s = SPECS[name]
    z0, z1 = s.get("z0", Z0), s.get("z1", Z1)
    source_key = f"{PREFIX}_{name}_source"
    wood_key = f"{PREFIX}_{name}_wood"
    hardware_key = f"{PREFIX}_{name}_hardware"
    if source_key not in images:
        images[source_key] = _opaque_canvas(values, image)
        crop = _canvas(values, image).crop(s["wood"]).convert("RGBA")
        fallback = Image.new("RGBA", crop.size, (44, 30, 18, 255))
        fallback.alpha_composite(crop)
        images[wood_key] = fallback.resize((64, 128), Image.Resampling.BILINEAR)
        images[hardware_key] = Image.new(
            "RGBA", (8, 8), _sample_hardware(source_art) + (255,)
        )
    mesh = Mesh()
    if "points" in s:
        poly = s["points"]
        _shell(
            mesh, poly, None, None, None, None, z0, z1, source_key, wood_key, s["wall"]
        )
        for axis, fixed, lo, hi in s["fronts"]:
            _door_panel(
                mesh,
                axis,
                fixed,
                lo + 0.025,
                hi - 0.025,
                z0 + 0.075,
                z1 - 0.105,
                source_key,
                wood_key,
            )
    else:
        x0, x1, y0, y1 = s["x0"], s["x1"], s["y0"], s["y1"]
        poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        _shell(mesh, poly, x0, x1, y0, y1, z0, z1, source_key, wood_key, s["wall"])
        if s["front"] == "y":
            middle = (x0 + x1) * 0.5
            _door_panel(
                mesh,
                "y",
                y1,
                x0 + 0.035,
                middle - 0.010,
                z0 + 0.075,
                z1 - 0.105,
                source_key,
                wood_key,
            )
            _door_panel(
                mesh,
                "y",
                y1,
                middle + 0.010,
                x1 - 0.035,
                z0 + 0.075,
                z1 - 0.105,
                source_key,
                wood_key,
            )
        else:
            middle = (y0 + y1) * 0.5
            _door_panel(
                mesh,
                "x",
                x1,
                y0 + 0.035,
                middle - 0.010,
                z0 + 0.075,
                z1 - 0.105,
                source_key,
                wood_key,
            )
            _door_panel(
                mesh,
                "x",
                x1,
                middle + 0.010,
                y1 - 0.035,
                z0 + 0.075,
                z1 - 0.105,
                source_key,
                wood_key,
            )
    _knobs_from_source(name, s, values, source_key, hardware_key, mesh)
    return (
        mesh,
        f"HavenFall high-mounted {s['facing']} facing wood counter cabinet with source-observed door leaves and wall-contact backing",
    )
