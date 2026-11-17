"""Three long hollow concrete socket pipes, stacked whole and partitioned by source cells."""

import math
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_5_{i}" for i in (114, 115, 116, 117)}


def source_canvas(art, facing):
    canvas = Image.new("RGBA", (512, 512))
    for idx in (114, 115) if facing == "S" else (117, 116):
        gx, gy = (idx - 114, 0) if facing == "S" else (0, 117 - idx)
        values, pixels = art[f"shisan_furniture_5_{idx}"]
        canvas.alpha_composite(
            pixels, (180 + 64 * (gx - gy) + values[4], 30 + 32 * (gx + gy) + values[5])
        )
    return canvas


def fitting(parts, art, facing):
    source = source_canvas(art, facing)
    mask = Image.new("L", source.size)
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = source.getpixel((x, y))
            if a >= 128 and min(r, g, b) > 55:
                mask.putpixel((x, y), 255)
    x0, y0, x1, y1 = mask.getbbox()
    points = [
        (64 * (x - y) + 244, 254 + 32 * (x + y) - 78.383666 * z)
        for m in parts
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    lo = [min(p[j] for p in points) for j in range(2)]
    hi = [max(p[j] for p in points) for j in range(2)]
    scale = (x1 - x0) / (hi[0] - lo[0])
    # Uniform scale preserves truly circular object-space pipe cross-sections.
    sx = ((x0 + x1) / 2 - 244 - scale * ((lo[0] + hi[0]) / 2 - 244)) / 64
    sy = ((y0 + y1) / 2 - 254 - scale * ((lo[1] + hi[1]) / 2 - 254)) / 32
    return scale, (sx + sy) / 2, (sy - sx) / 2


def textures(images, art):
    key = "industrial_casing_concrete"
    if key in images:
        return
    parts = []
    for y, upper, bell in (
        (0.230, False, False),
        (-0.230, False, False),
        (0, True, True),
    ):
        m = Mesh()
        pipe(m, y, upper, bell)
        parts.append(m)
    scale, dx, dy = fitting(parts, art, "S")
    source = source_canvas(art, "S")
    field = Image.new("RGBA", (128, 24))
    valid = 0
    for v in range(24):
        angle = math.pi / 2 * v / 23
        for u in range(128):
            x = -0.28 + 1.36 * u / 127
            t = (x + 0.42) / 1.84
            z = (
                0.233
                - 0.053 * t
                + math.sqrt(0.410**2 - 0.230**2)
                + 0.18 * math.sin(angle)
            )
            y = 0.18 * math.cos(angle)
            x, y, z = x * scale + dx, y * scale + dy, z * scale
            sx = round(64 * (x - y) + 244)
            sy = round(254 + 32 * (x + y) - 78.383666 * z)
            color = source.getpixel((sx, sy))
            if color[3] < 240 or min(color[:3]) < 80:
                raise ValueError(
                    f"Pipe paint projection leaves visible concrete at{sx},{sy}"
                )
            field.putpixel((u, v), color)
            valid += 1
    low = field.filter(ImageFilter.GaussianBlur(4))
    median = tuple(
        sorted(p[j] for p in field.getdata())[field.width * field.height // 2]
        for j in range(3)
    )
    for v in range(field.height):
        for u in range(field.width):
            p = field.getpixel((u, v))
            b = low.getpixel((u, v))
            field.putpixel(
                (u, v),
                tuple(
                    min(
                        255,
                        max(
                            0,
                            round(
                                (
                                    median[j]
                                    + 0.9 * (p[j] - b[j])
                                    + 0.25 * (b[j] - median[j])
                                )
                                * 1.12
                            ),
                        ),
                    )
                    for j in range(3)
                )
                + (255,),
            )
    images[key] = field
    inside = field.copy()
    for v in range(inside.height):
        for u in range(inside.width):
            distance = min(u, inside.width - 1 - u) / (inside.width - 1)
            gain = 0.30 + 0.35 * math.exp(-distance / 0.10)
            color = field.getpixel((u, v))
            inside.putpixel((u, v), tuple(round(q * gain) for q in color[:3]) + (255,))
    images["industrial_casing_inside"] = inside
    images["industrial_casing_lip"] = field.resize((32, 16)).point(
        lambda q: min(255, round(q * 1.04 + 4))
    )
    images["industrial_casing_lip"].putalpha(255)


def pipe(m, y, upper, bell_positive):
    x0, x1 = -0.42, 1.42
    n = 24
    # Profile has a real thicker bell, bevel and widened inner socket, never a cap.
    profile = [
        (x0, 0.180, 0.136),
        (1.19, 0.180, 0.136),
        (1.23, 0.216, 0.136),
        (1.27, 0.228, 0.158),
        (1.395, 0.230, 0.168),
        (x1, 0.226, 0.168),
    ]
    if not bell_positive:
        profile = sorted((1 - x, r, i) for x, r, i in profile)
    outer = []
    inner = []
    for x, r, ri in profile:
        t = (x - x0) / (x1 - x0)
        # Lower bell ends and their opposite body ends touch the floor.
        lower_axis = 0.233 - 0.053 * t
        z = lower_axis + (math.sqrt((0.180 + 0.230) ** 2 - 0.230**2) if upper else 0)
        outer.append(
            [
                (
                    x,
                    y + r * math.cos(k * math.tau / n),
                    z + r * math.sin(k * math.tau / n),
                )
                for k in range(n)
            ]
        )
        inner.append(
            [
                (
                    x,
                    y + ri * math.cos(k * math.tau / n),
                    z + ri * math.sin(k * math.tau / n),
                )
                for k in range(n)
            ]
        )
    out = "industrial_casing_concrete"
    inside = "industrial_casing_inside"
    lip = "industrial_casing_lip"
    for ring in range(len(profile) - 1):
        u0 = (profile[ring][0] - x0) / (x1 - x0)
        u1 = (profile[ring + 1][0] - x0) / (x1 - x0)
        for k in range(n):
            j = (k + 1) % n
            v0 = (k % (n // 4)) / (n // 4)
            v1 = (k % (n // 4) + 1) / (n // 4)
            uv = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
            m.face(
                [
                    outer[ring][k],
                    outer[ring][j],
                    outer[ring + 1][j],
                    outer[ring + 1][k],
                ],
                out,
                uv,
            )
            m.face(
                [
                    inner[ring][k],
                    inner[ring + 1][k],
                    inner[ring + 1][j],
                    inner[ring][j],
                ],
                inside,
                [(u0, k / n), (u1, k / n), (u1, (k + 1) / n), (u0, (k + 1) / n)],
            )
    for end in (0, len(profile) - 1):
        for k in range(n):
            j = (k + 1) % n
            ps = [outer[end][k], outer[end][j], inner[end][j], inner[end][k]]
            if end == 0:
                ps.reverse()
            # End annuli remain hard-edged while the cylindrical surfaces are smooth.
            axis = outer[end][0][2]
            radius = profile[end][1]
            m.face(
                ps,
                lip,
                [
                    (0.5 + 0.46 * (yy - y) / radius, 0.5 - 0.46 * (zz - axis) / radius)
                    for xx, yy, zz in ps
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Industrial pipes need original concrete finish")
    textures(images, source_art)
    parts = []
    for y, upper, bell_positive in (
        (0.230, False, False),
        (-0.230, False, False),
        (0, True, True),
    ):
        part = Mesh()
        pipe(part, y, upper, bell_positive)
        if props["Facing"] == "E":
            part = part.transformed(90)
        parts.append(part)
    scale, dx, dy = fitting(parts, source_art, props["Facing"])
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = [(0, 0), (1, 0)] if props["Facing"] == "S" else [(0, 0), (0, 1)]
    m = Mesh()
    for part in parts:
        part.faces = [
            (
                [
                    (x * scale + dx - gx, y * scale + dy - gy, z * scale)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in part.faces
        ]
        part = partition(part, dict(props, _GridCells=cells))
        part.smooth(["industrial_casing_concrete", "industrial_casing_inside"])
        m.add(part)
    return (
        m,
        "Three through-open concrete socket pipes stacked two below/one above with flared socket collars, actual inner walls and original projected weathered finish",
    )
