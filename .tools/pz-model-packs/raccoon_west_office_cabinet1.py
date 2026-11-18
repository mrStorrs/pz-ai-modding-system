"""Source-corner metal cabinet shells with supported open receptacles."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd6_97"
K = 78.383666
SPECS = {
    "shisan_rpd6_97": {
        "foot": [(26, 207), (89, 240), (64, 255), (1, 222)],
        "cap": 1.52,
        "bin_low": [(53, 108), (75, 123), (52, 130), (30, 115)],
        "bin_top": [(53, 80), (79, 98), (55, 104), (29, 86)],
    },
    "shisan_rpd6_98": {
        "foot": [(43, 204), (94, 241), (62, 254), (11, 217)],
        "cap": 1.50,
        "bin_low": [(65, 109), (89, 124), (68, 132), (44, 117)],
        "bin_top": [(62, 81), (92, 99), (68, 109), (38, 91)],
    },
}


def source_point(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def inset(points, factor):
    center = tuple(sum(p[i] for p in points) / len(points) for i in range(2))
    return [
        (center[0] + factor * (x - center[0]), center[1] + factor * (y - center[1]), z)
        for x, y, z in points
    ]


def prism(mesh, ring, low, high, key):
    a = [(x, y, low) for x, y, z in ring]
    b = [(x, y, high) for x, y, z in ring]
    mesh.face(a[::-1], key)
    mesh.face(b, key)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        mesh.face([a[i], a[j], b[j], b[i]], key)


def receptacle(mesh, spec, keys):
    base = spec["cap"] - 0.001
    top = spec["cap"] + 0.29
    floor = spec["cap"] + 0.17
    low = [source_point(u, v, base) for u, v in spec["bin_low"]]
    high = [source_point(u, v, top) for u, v in spec["bin_top"]]
    t = (floor - base) / (top - base)
    inner_low = inset(
        [
            (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), floor)
            for a, b in zip(low, high)
        ],
        0.85,
    )
    inner_high = inset(high, 0.85)
    mesh.face(low[::-1], keys["inner"])
    mesh.face(inner_low, keys["floor"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([low[i], low[j], high[j], high[i]], keys["carton"])
        mesh.face(
            [inner_low[j], inner_low[i], inner_high[i], inner_high[j]], keys["inner"]
        )
        mesh.face([high[i], high[j], inner_high[j], inner_high[i]], keys["carton"])
    return inner_low


def cabinet_mesh(name, images, source, values):
    spec = SPECS[name]
    prefix = "office_cabinet_" + name + "_"
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(source, (values[4], values[5]))

    def samples(test):
        pts = [p[:3] for p in source.getdata() if p[3] > 128 and test(p)]
        if not pts:
            raise ValueError("Missing original cabinet finish")
        return tuple(round(median(p[i] for p in pts)) for i in range(3))

    metal = samples(lambda p: max(p[:3]) - min(p[:3]) < 25 and min(p[:3]) > 40)
    carton = samples(lambda p: p[0] > p[1] * 1.05 and p[1] > p[2] * 1.05 and p[0] > 55)
    colors = {
        "metal": tuple(min(255, round(c / 0.80)) for c in metal),
        "carton": tuple(min(255, round(c / 0.86)) for c in carton),
        "inner": tuple(min(255, round(c * 1.08)) for c in carton),
        "floor": tuple(round(c * 0.68) for c in carton),
    }
    keys = {k: prefix + k for k in colors}
    for kind, color in colors.items():
        images.setdefault(keys[kind], Image.new("RGBA", (1, 1), color + (255,)))
    ring = [source_point(u, v, 0) for u, v in spec["foot"]]
    mesh = Mesh()
    prism(mesh, inset(ring, 0.992), 0.045, spec["cap"] - 0.02, keys["metal"])
    prism(mesh, ring, 0, 0.08, keys["metal"])
    prism(mesh, ring, spec["cap"] - 0.04, spec["cap"], keys["metal"])
    floor_points = receptacle(mesh, spec, keys)
    center = tuple(sum(p[i] for p in floor_points) / 4 for i in range(3))
    u, v = project(center)
    floor_sample = canvas.crop((round(u) - 2, round(v) - 2, round(u) + 3, round(v) + 3))
    floor_pixels = [
        p[:3]
        for p in floor_sample.getdata()
        if p[3] > 128 and p[0] > p[1] and p[1] > p[2]
    ]
    if floor_pixels:
        rgb = tuple(
            round(median(p[c] for p in floor_pixels) / (0.65 + 0.35 * 0.8660254))
            for c in range(3)
        )
        images[keys["floor"]] = Image.new(
            "RGBA", (1, 1), tuple(min(255, c) for c in rgb) + (255,)
        )
    for i, (points, key, uv) in enumerate(mesh.faces):
        if key not in (keys["metal"], keys["carton"]):
            continue
        a, b, c = points[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        if n[0] * 0.6123724357 + n[1] * 0.6123724357 + n[2] * 0.5 <= 0:
            continue
        shade = 0.65 + 0.35 * max(0, n[0] * 0.3 + n[1] * 0.4 + n[2] * 0.8660254)
        coords = [project(p) for p in points]
        box = (
            math.floor(min(p[0] for p in coords)) - 1,
            math.floor(min(p[1] for p in coords)) - 1,
            math.ceil(max(p[0] for p in coords)) + 1,
            math.ceil(max(p[1] for p in coords)) + 1,
        )
        material = prefix + f"observed_{i}"
        if material not in images:
            patch = canvas.crop(box)
            fallback = carton if key == keys["carton"] else metal
            data = []
            for r, g, b, a in patch.getdata():
                own = (
                    (r > g * 1.05 and g > b * 1.05 and r > 55)
                    if key == keys["carton"]
                    else (
                        (max(r, g, b) - min(r, g, b) < 25 and min(r, g, b) > 40)
                        or (
                            abs(n[2]) < 0.1
                            and r > g * 1.1
                            and g > b * 1.1
                            and 20 < r < 210
                        )
                    )
                )
                if key == keys["carton"] and n[2] > 0.5:
                    own = own and r > 130 and g > 110 and b > 70
                rgb = (r, g, b) if a >= 128 and own else fallback
                gain = min(1 / shade, 255 / max(*rgb, 1))
                data.append(tuple(round(c * gain) for c in rgb) + (255,))
            patch.putdata(data)
            images[material] = patch
        mesh.faces[i] = (
            points,
            material,
            [
                (
                    (u - box[0] - 0.5) / (box[2] - box[0] - 1),
                    (v - box[1] - 0.5) / (box[3] - box[1] - 1),
                )
                for u, v in coords
            ],
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Verified cabinet source required")
    if props.get("Facing") != "S":
        raise ValueError("Unexpected cabinet facing")
    return (
        cabinet_mesh(name, images, image, values),
        "source-corner metal cabinet with a real supported open receptacle",
    )
