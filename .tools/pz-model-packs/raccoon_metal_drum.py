"""Five source-textured open metal drums, each empty or liquid-filled."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material

NAMES = {f"shisan_furniture_3_{i}" for i in range(48, 58)}
INNER = ((128, 67, 28), (65, 51, 34), (127, 112, 35), (49, 129, 137), (61, 55, 28))


def canvas(values, image):
    out = Image.new("RGBA", (128, 256))
    out.alpha_composite(image, (values[4], values[5]))
    return out


def screen(x, y, z):
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z


FLOORS = (0.65, 0.50, 0.68, 0.72, 0.50)
PROFILE = [
    (0.360, 0),
    (0.377, 0.012),
    (0.377, 0.033),
    (0.369, 0.048),
    (0.370, 0.285),
    (0.380, 0.296),
    (0.380, 0.315),
    (0.370, 0.327),
    (0.370, 0.665),
    (0.380, 0.676),
    (0.380, 0.695),
    (0.370, 0.707),
    (0.370, 0.961),
    (0.381, 0.977),
    (0.381, 0.994),
]


def median(colors):
    return tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))


def label_pixel(pair, color):
    if color is None:
        return True
    r, g, b = color
    if pair == 0:
        return r > 100 and r > g * 2.8 and r > b * 2
    if pair == 4:
        return r > 80 and r > g * 1.35 and r > b * 1.5
    if pair == 2 and max(r, g, b) < 85:
        return True
    return (
        pair in (1, 2, 3) and min(r, g, b) > 130 and abs(r - g) < 12 and abs(g - b) < 20
    )


def shape(values, image):
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 1
    radial = (right - left) / (2 * math.sqrt(2) * 64 * 0.381)
    vertical = ((bottom - top) - 33.8 * radial) / (0.994 * 78.383666)
    cx = (left + right) / 2
    cy = bottom - 0.360 * radial * math.sqrt(2) * 32
    diff = (cx - 64) / 64
    total = (cy - 224) / 32
    return {
        "radial": radial,
        "vertical": vertical,
        "cx": cx,
        "cy": cy,
        "dx": (diff + total) / 2,
        "dy": (total - diff) / 2,
    }


def sample(source, p, x, y, z):
    sx = round(p["cx"] + 64 * p["radial"] * (x - y))
    sy = round(p["cy"] + 32 * p["radial"] * (x + y) - 78.383666 * p["vertical"] * z)
    if 0 <= sx < 128 and 0 <= sy < 256:
        color = source.getpixel((sx, sy))
        if color[3] >= 240:
            return color[:3]
    return None


def radius_at(z):
    for (r0, z0), (r1, z1) in zip(PROFILE, PROFILE[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    raise ValueError("Drum paint sample outside body profile")


def visible_inside(p, x, y, z):
    total = x + y
    distance = (
        -total + math.sqrt(max(0, total * total + 2 * (0.357**2 - x * x - y * y)))
    ) / 2
    slope = 64 * p["radial"] / (78.383666 * p["vertical"])
    return z + slope * distance >= 0.994 - 0.001


def textures(images, pair, values, image, source_art):
    body = f"metal_drum_{pair}_source_paint"
    water = f"metal_drum_{pair}_source_liquid"
    innertex = f"metal_drum_{pair}_source_inner"
    floor = f"metal_drum_{pair}_source_floor"
    rimkey = f"metal_drum_{pair}_rim"
    if body in images:
        return body, water, innertex, floor, rimkey
    if source_art is None:
        raise ValueError("Drums require every empty/full source reference")
    even = f"shisan_furniture_3_{48+pair*2}"
    odd = f"shisan_furniture_3_{49+pair*2}"
    v, im = source_art[even]
    p = shape(v, im)
    empty = canvas(v, im)
    fv, fi = source_art[odd]
    full = canvas(fv, fi)
    angles = [math.pi / 4 - 1.1 + 2.2 * i / 16 for i in range(17)]
    rows = []
    costs = [0.0] * 17
    for iy in range(96):
        z = 0.974 - 0.945 * iy / 95
        r = radius_at(z)
        colors = [sample(empty, p, r * math.cos(a), r * math.sin(a), z) for a in angles]
        valid = [c for c in colors if c is not None and not label_pixel(pair, c)]
        if not valid:
            raise ValueError("No opaque source paint at drum height " + str(z))
        base = median(valid)
        rows.append((z, r, base))
        for i, c in enumerate(colors):
            costs[i] += (
                sum((c[j] - base[j]) ** 2 for j in range(3))
                if c is not None and not label_pixel(pair, c)
                else 100000
            )
    clean_angle = angles[min(range(3, 14), key=lambda i: sum(costs[i - 2 : i + 3]))]
    tex = Image.new("RGBA", (128, 96))
    for iy, (z, r, base) in enumerate(rows):
        for ix in range(128):
            a = ix / 127 * math.tau
            delta = math.atan2(math.sin(a - math.pi / 4), math.cos(a - math.pi / 4))
            # Unseen rear paint uses a clean source field without repeated labels.
            back_angle = clean_angle + 0.30 * math.sin(2 * a)
            back = sample(
                empty, p, r * math.cos(back_angle), r * math.sin(back_angle), z
            )
            if (
                label_pixel(pair, back)
                or max(abs(back[j] - base[j]) for j in range(3)) > 70
            ):
                back = base
            weight = max(0, min(1, (math.pi / 2 - abs(delta)) / 0.22))
            front = (
                sample(empty, p, r * math.cos(a), r * math.sin(a), z)
                if weight
                else None
            )
            if front is None:
                weight = 0
                front = back
            color = tuple(
                round(front[j] * weight + back[j] * (1 - weight)) for j in range(3)
            )
            tex.putpixel((ix, iy), color + (255,))
        tex.putpixel((127, iy), tex.getpixel((0, iy)))
    images[body] = tex
    inner_image = Image.new("RGBA", (64, 48))
    inner_rows = []
    last = None
    for iy in range(48):
        z = 0.994 - (0.994 - FLOORS[pair]) * iy / 47
        r = 0.350 + 0.007 * (z - FLOORS[pair]) / (0.994 - FLOORS[pair])
        colors = []
        for i in range(25):
            a = 5 * math.pi / 4 - 1.2 + 2.4 * i / 24
            x, y = r * math.cos(a), r * math.sin(a)
            c = sample(empty, p, x, y, z) if visible_inside(p, x, y, z) else None
            if c is not None:
                colors.append(c)
        if colors:
            last = median(colors)
        if last is None:
            raise ValueError("Original empty opening has no visible inner paint")
        # Below the visible cavity, continue its last observed paint color.
        inner_rows.append(last)
        for ix in range(64):
            a = ix / 63 * math.tau
            x, y = r * math.cos(a), r * math.sin(a)
            c = sample(empty, p, x, y, z) if visible_inside(p, x, y, z) else None
            inner_image.putpixel((ix, iy), (c or last) + (255,))
        inner_image.putpixel((63, iy), inner_image.getpixel((0, iy)))
    images[innertex] = inner_image
    floor_image = Image.new("RGBA", (64, 64))
    observed = []
    for iy in range(64):
        for ix in range(64):
            x = (ix / 63 - 0.5) * 0.70
            y = (iy / 63 - 0.5) * 0.70
            if x * x + y * y <= 0.35**2 and visible_inside(p, x, y, FLOORS[pair]):
                c = sample(empty, p, x, y, FLOORS[pair])
                if c is not None:
                    observed.append(c)
    if pair == 0:
        opening = im.crop((5, 5, im.width - 5, 34))
        pale = [
            c[:3]
            for c in opening.getdata()
            if c[3] >= 240 and min(c[:3]) > 140 and max(c[:3]) - min(c[:3]) < 65
        ]
        if not pale:
            raise ValueError("Original pale orange-drum inner floor is missing")
        floor_base = median(pale)
    else:
        floor_base = median(observed) if observed else inner_rows[-1]
    water_image = Image.new("RGBA", (64, 64))
    water_colors = []
    center_liquid = [
        sample(full, p, x, y, 0.978) for x in (-0.1, 0, 0.1) for y in (-0.1, 0, 0.1)
    ]
    if any(c is None for c in center_liquid):
        raise ValueError("Original liquid center is missing")
    water_base = median(center_liquid)
    for iy in range(64):
        for ix in range(64):
            x = (ix / 63 - 0.5) * 0.70
            y = (iy / 63 - 0.5) * 0.70
            c = (
                sample(empty, p, x, y, FLOORS[pair])
                if x * x + y * y <= 0.35**2 and visible_inside(p, x, y, FLOORS[pair])
                else None
            )
            if c is None or (
                pair == 0 and max(abs(c[j] - floor_base[j]) for j in range(3)) > 80
            ):
                c = floor_base
            floor_image.putpixel((ix, iy), c + (255,))
            liquid = sample(full, p, x, y, 0.978)
            if liquid is None:
                if x * x + y * y <= 0.353**2:
                    raise ValueError(
                        "Original filled drum surface intersects source alpha"
                    )
                liquid = (
                    water_base  # Square texture corners lie outside the circular mesh.
                )
            water_image.putpixel((ix, iy), liquid + (255,))
            water_colors.append(liquid)
    images[floor] = floor_image
    images[water] = water_image
    edge = median(water_colors)
    images[f"metal_drum_{pair}_liquid_edge"] = Image.new("RGBA", (8, 8), edge + (255,))
    rim = []
    for i in range(48):
        a = i * math.tau / 48
        c = sample(empty, p, 0.375 * math.cos(a), 0.375 * math.sin(a), 0.988)
        if c is not None:
            rim.append(c)
    if not rim:
        raise ValueError("Original rolled drum rim is missing")
    images[rimkey] = Image.new("RGBA", (8, 8), median(rim) + (255,))
    return body, water, innertex, floor, rimkey


def ring(radius, z, sides=24):
    return [
        (
            radius * math.cos(i * math.tau / sides),
            radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def walls(m, lower, upper, key, inside=False, uv_bottom=0.029, uv_top=0.974):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        ps = [lower[i], lower[j], upper[j], upper[i]]
        uv = [
            (
                i / len(lower),
                max(0, min(1, (uv_top - lower[i][2]) / (uv_top - uv_bottom))),
            ),
            (
                (i + 1) / len(lower),
                max(0, min(1, (uv_top - lower[j][2]) / (uv_top - uv_bottom))),
            ),
            (
                (i + 1) / len(lower),
                max(0, min(1, (uv_top - upper[j][2]) / (uv_top - uv_bottom))),
            ),
            (
                i / len(lower),
                max(0, min(1, (uv_top - upper[i][2]) / (uv_top - uv_bottom))),
            ),
        ]
        m.face(ps[::-1] if inside else ps, key, uv[::-1] if inside else uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    pair = (index - 48) // 2
    filled = index % 2
    body, water, innertex, floor, rim = textures(
        images, pair, values, image, source_art
    )
    inner = material(images, f"metal_drum_{pair}_inner", INNER[pair])
    m = Mesh()
    profile = PROFILE
    rings = [ring(r, z) for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        walls(m, a, b, body)
    m.face(
        rings[0][::-1],
        inner,
        [(0.5 + x / 0.76, 0.5 - y / 0.76) for x, y, z in rings[0][::-1]],
    )
    innerbottom = ring(0.350, FLOORS[pair])
    innertop = ring(0.357, 0.994)
    walls(m, innerbottom, innertop, innertex, True, FLOORS[pair], 0.994)
    m.face(
        innerbottom,
        floor,
        [(0.5 + x / 0.70, 0.5 + y / 0.70) for x, y, z in innerbottom],
    )
    outer = rings[-1]
    for i in range(24):
        j = (i + 1) % 24
        m.face(
            [outer[i], outer[j], innertop[j], innertop[i]],
            rim,
            [(i / 24, 0), ((i + 1) / 24, 0), ((i + 1) / 24, 1), (i / 24, 1)],
        )
    # The rolled bead is a small closed tube over the finite shell rim.
    m.torus(0, 0, 0.994, 0.369, 0.009, rim, 24, 4)
    if filled:
        low = ring(0.353, 0.969)
        high = ring(0.353, 0.978)
        walls(m, low, high, f"metal_drum_{pair}_liquid_edge")
        m.face(
            low[::-1],
            f"metal_drum_{pair}_liquid_edge",
            [(0.5 + x / 0.71, 0.5 + y / 0.71) for x, y, z in low[::-1]],
        )
        # Actual source reflections are mapped to a physical circular liquid surface.
        for i in range(24):
            j = (i + 1) % 24
            ps = [(0, 0, 0.978), high[i], high[j]]
            m.face(ps, water, [(0.5 + x / 0.71, 0.5 + y / 0.71) for x, y, z in ps])
    p = shape(*source_art[f"shisan_furniture_3_{48+pair*2}"])
    m.faces = [
        (
            [
                (
                    p["dx"] + p["radial"] * x,
                    p["dy"] + p["radial"] * y,
                    p["vertical"] * z,
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]
    return m, (
        "Full" if filled else "Empty"
    ) + " open metal drum, source paint/labels, rolled rim, hoops and " + (
        "reflective dark liquid"
        if filled
        else "source-matched inner cavity and visible floor"
    )
