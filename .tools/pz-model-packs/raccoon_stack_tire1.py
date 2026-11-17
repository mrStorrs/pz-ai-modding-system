"""Seven off-road tires with integrated broad rounded tread relief and top rusty rim."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_offroad_tire5 import project_observed_rubber

NAMES = {"shisan_furniture_4_16"}


def solid(images, key, rgb):
    key = "stack_tire1_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def textures(images, source_art):
    rubber = "stack_tire1_rubber"
    rust = "stack_tire1_rust"
    if rubber not in images:
        v, im = source_art["shisan_furniture_4_16"]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        for key, rect in ((rubber, (35, 110, 52, 119)), (rust, (58, 79, 72, 85))):
            patch = c.crop(rect)
            if patch.getextrema()[3][0] < 240:
                raise ValueError("Solid tire sample intersects alpha")
            patch.putalpha(255)
            images[key] = patch.resize((64, 32))
    return rubber, rust


def ring(m, profile, key, sides, dx=0, dy=0, base=0, rotation=0, tread=False):
    rows = []
    for r, z, relief in profile:
        row = []
        for i in range(sides):
            a = i * math.tau / sides + rotation
            if tread:
                a += 0.20 * abs(z - 0.13) / 0.13
                broad = 0 if i % 3 == 0 else 1
                rr = r + relief * broad
            else:
                rr = r
            row.append((dx + rr * math.cos(a), dy + rr * math.sin(a), base + z))
        rows.append(row)
    for j, a in enumerate(rows):
        b = rows[(j + 1) % len(rows)]
        for i in range(sides):
            k = (i + 1) % sides
            m.face(
                [a[i], a[k], b[k], b[i]],
                key,
                [
                    (i / sides, j / len(rows)),
                    ((i + 1) / sides, j / len(rows)),
                    ((i + 1) / sides, (j + 1) / len(rows)),
                    (i / sides, (j + 1) / len(rows)),
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Stack Tire1 requires original source_art")
    rubber, rust = textures(images, source_art)
    images[rubber] = Image.new("RGBA", (8, 8), (45, 47, 44, 255))
    metal = solid(images, "rim_edge", (184, 177, 163))
    dark = solid(images, "hub_holes", (43, 29, 23))
    m = Mesh()
    profile = [
        (0.18, 0.03, 0),
        (0.34, 0, 0),
        (0.395, 0.045, 0.050),
        (0.425, 0.10, 0.065),
        (0.425, 0.17, 0.065),
        (0.425, 0.26, 0.065),
        (0.33, 0.26, 0.005),
        (0.18, 0.25, 0),
    ]
    offsets = [
        (0.035, -0.035),
        (0.01, 0.01),
        (-0.045, 0.015),
        (0.035, -0.02),
        (0, 0),
        (-0.04, 0.025),
        (-0.025, 0.025),
    ]
    for j, (dx, dy) in enumerate(offsets):
        ring(m, profile, rubber, 39, dx, dy, 0.255 * j, 0.072 * j, True)
    dx, dy = offsets[-1]
    base = 0.255 * 6
    rim = [
        (0.036, 0.158, 0),
        (0.145, 0.158, 0),
        (0.18, 0.225, 0),
        (0.183, 0.245, 0),
        (0.169, 0.245, 0),
        (0.111, 0.190, 0),
        (0.036, 0.190, 0),
    ]
    ring(m, rim, rust, 20, dx, dy, base)
    ring(
        m,
        [(0.177, 0.237, 0), (0.185, 0.244, 0), (0.179, 0.253, 0), (0.173, 0.247, 0)],
        metal,
        20,
        dx,
        dy,
        base,
    )
    for i in range(5):
        a = i * math.tau / 5
        m.frustum(
            dx + 0.068 * math.cos(a),
            dy + 0.068 * math.sin(a),
            base + 0.190,
            0.010,
            0.010,
            0.002,
            dark,
            6,
        )
    m.faces = [([(x, y, z * 1.035) for x, y, z in ps], k, u) for ps, k, u in m.faces]
    left, _, right, _ = image.getbbox()
    xs = [64 * (x - y) + 64 for ps, k, u in m.faces for x, y, z in ps]
    radial = (right - left - 1) / (max(xs) - min(xs))
    m.faces = [
        ([(x * radial, y * radial, z) for x, y, z in ps], k, u) for ps, k, u in m.faces
    ]
    xs = [64 * (x - y) + 64 for ps, k, u in m.faces for x, y, z in ps]
    delta = values[4] + (left + right - 1) / 2 - (min(xs) + max(xs)) / 2
    m = m.transformed(dx=delta / 128, dy=-delta / 128)
    project_observed_rubber(
        m,
        images,
        "stack_tire1_observed_rubber",
        values,
        image,
        (64, 80, 22, 14),
        {rubber},
        1.80,
        (50, 52, 55),
    )
    return (
        m,
        "Seven slightly offset horizontal off-road tires with integrated rounded chevron relief and rusty dished upper wheel",
    )
