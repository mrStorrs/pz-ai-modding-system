"""Opaque source-bark tube with an observed eccentric opening and finite floor."""

import math
from PIL import Image
from model_geometry import Mesh
from cathaya_radioactive_barrel import padded, field_uv, expose, median

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_6", "cathaya_furniture_01_7"}
K = 78.383666
N = 48
SEAM = -3 * math.pi / 4
PREFIX = "cathaya_source_bark_bucket_"


def projected(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def fit(values, source):
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(source, tuple(values[4:6]))
    left, top, right, bottom = (
        canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    )
    radius = (right - left) / (128 * math.sqrt(2))
    vf = bottom - 32 * math.sqrt(2) * radius
    su = (vf - 224) / 32
    diff = ((left + right) / 2 - 64) / 64
    center = ((su + diff) / 2, (su - diff) / 2)
    height = (vf - 32 * math.sqrt(2) * radius - top + 0.5) / K
    profile = [(radius, 0), (radius, height)]
    seed = source.getpixel((19, 8))[:3]
    todo = [(19, 8)]
    seen = set()
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < source.width and 0 <= y < 22):
            continue
        p = source.getpixel((x, y))
        if p[3] < 128 or max(abs(p[c] - seed[c]) for c in range(3)) > 20:
            continue
        seen.add((x, y))
        todo.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    if len(seen) < 100:
        raise ValueError("Observed dark opening changed")
    x0 = min(x for x, y in seen)
    x1 = max(x for x, y in seen) + 1
    y0 = min(y for x, y in seen)
    y1 = max(y for x, y in seen) + 1
    u = values[4] + (x0 + x1) / 2
    v = values[5] + (y0 + y1) / 2
    su = (v - 224 + K * height) / 32
    diff = (u - 64) / 64
    hole = ((su + diff) / 2, (su - diff) / 2)
    ri = (x1 - x0) / (128 * math.sqrt(2))
    if math.dist(center, hole) + ri >= radius:
        raise ValueError("Opening does not leave a finite bark wall")
    return canvas, center, profile, height, hole, ri, seen


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Both source bucket variants required")
    v, source = source_art[sorted(NAMES)[0]]
    if any(
        source_art[n][1].size != source.size
        or source_art[n][1].tobytes() != source.tobytes()
        for n in NAMES
    ):
        raise ValueError("Expected identical original bark variants")
    if source.size != (39, 65) or tuple(v[-2:]) != (128, 256):
        raise ValueError("Bark source packing changed")
    canvas, center, profile, height, hole, ri, dark = fit(v, source)
    outer_key = PREFIX + "outer"
    inner_key = PREFIX + "inner"
    rim_key = PREFIX + "rim"

    def radius(z):
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            if z <= z1:
                return r0 + (r1 - r0) * max(0, (z - z0) / (z1 - z0)), (r1 - r0) / (
                    z1 - z0
                )
        return profile[-1][0], 0

    if outer_key not in images:
        patch = source.crop((6, 22, 33, 57))
        assert patch.getchannel("A").getextrema()[0] >= 128
        field = Image.new("RGBA", (256, 128))
        for y in range(field.height):
            z = height * (1 - (y + 0.5) / field.height)
            r, slope = radius(z)
            for x in range(field.width):
                angle = SEAM + math.tau * (x + 0.5) / field.width
                nx, ny = math.cos(angle), math.sin(angle)
                p = (center[0] + r * nx, center[1] + r * ny, z)
                u, sv = projected(p)
                normal = (nx, ny, -slope)
                length = math.sqrt(1 + slope * slope)
                normal = tuple(q / length for q in normal)
                if (
                    nx + ny > 0
                    and 0 <= u < 128
                    and 0 <= sv < 256
                    and canvas.getpixel((int(u), int(sv)))[3] >= 128
                ):
                    rgb = canvas.getpixel((int(u), int(sv)))[:3]
                else:
                    px = round((0.5 + 0.5 * math.cos(angle * 2)) * (patch.width - 1))
                    py = min(
                        patch.height - 1,
                        max(0, round((1 - z / height) * (patch.height - 1))),
                    )
                    rgb = patch.getpixel((px, py))[:3]
                    normal = (
                        math.sqrt(0.5) / length,
                        math.sqrt(0.5) / length,
                        -slope / length,
                    )
                field.putpixel((x, y), expose(rgb, normal))
        images[outer_key] = padded(field, True)
        dark_rgb = median([source.getpixel(p)[:3] for p in dark])
        images[inner_key] = Image.new(
            "RGBA", (8, 8), tuple(min(255, round(c / 0.7)) for c in dark_rgb) + (255,)
        )
        rim = Image.new("RGBA", canvas.size)
        pixels = []
        fallback = median(
            [
                patch.getpixel((x, y))[:3]
                for y in range(patch.height)
                for x in range(patch.width)
            ]
        )
        for p in canvas.getdata():
            pixels.append(expose(p[:3] if p[3] >= 128 else fallback, (0, 0, 1)))
        rim.putdata(pixels)
        images[rim_key] = rim

    def point(c, r, z, a):
        # Reuse the same angular sample at the wrap seam, including exact rounding ties.
        a = SEAM + math.tau * (round((a - SEAM) * N / math.tau) % N) / N
        return c[0] + r * math.cos(a), c[1] + r * math.sin(a), z

    def uv(a, z):
        return field_uv((a - SEAM) / math.tau, 1 - z / height, 256, 128)

    def rim_uv(p):
        u, sv = projected(p)
        return ((u - 0.5) / 127, (sv - 0.5) / 255)

    inner_profile = [
        (ri, height),
        (ri * 0.98, height - 0.02),
        (ri * 0.95, 0.08),
        (ri * 0.79, 0.052),
    ]
    mesh = Mesh()
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for i in range(N):
            a, b = SEAM + math.tau * i / N, SEAM + math.tau * (i + 1) / N
            ps = [
                point(center, r0, z0, a),
                point(center, r0, z0, b),
                point(center, r1, z1, b),
                point(center, r1, z1, a),
            ]
            mesh.face(ps, outer_key, [uv(a, z0), uv(b, z0), uv(b, z1), uv(a, z1)])
    for i in range(N):
        a, b = SEAM + math.tau * i / N, SEAM + math.tau * (i + 1) / N
        ps = [
            point(center, profile[-1][0], height, a),
            point(center, profile[-1][0], height, b),
            point(hole, ri, height, b),
            point(hole, ri, height, a),
        ]
        mesh.face(ps, rim_key, [rim_uv(p) for p in ps])
    for (r0, z0), (r1, z1) in zip(inner_profile, inner_profile[1:]):
        for i in range(N):
            a, b = SEAM + math.tau * i / N, SEAM + math.tau * (i + 1) / N
            mesh.face(
                [
                    point(hole, r0, z0, a),
                    point(hole, r0, z0, b),
                    point(hole, r1, z1, b),
                    point(hole, r1, z1, a),
                ],
                inner_key,
            )
    for i in range(N):
        a, b = SEAM + math.tau * i / N, SEAM + math.tau * (i + 1) / N
        mesh.face(
            [
                (*center, 0),
                point(center, profile[0][0], 0, b),
                point(center, profile[0][0], 0, a),
            ],
            inner_key,
        )
        mesh.face(
            [
                point(hole, inner_profile[-1][0], 0.052, a),
                point(hole, inner_profile[-1][0], 0.052, b),
                (*hole, 0.052),
            ],
            inner_key,
        )
    return (
        mesh,
        "Source-fitted opaque bark bucket, observed thick eccentric annular rim, source-projected front grain and inferred own-bark reverse, true open cavity with supported inner floor and finite Z0 base",
    )
