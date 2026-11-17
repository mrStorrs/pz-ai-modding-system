"""Two-bay timber workbench with pegboard tools, wheeled chest, light and vise."""

import math
from PIL import Image, ImageDraw, ImageEnhance
from collections import deque
from model_geometry import Mesh
from mesh_clip import partition
from raccoon_the_ring import fit_reference

NAMES = {f"shisan_furniture_3_{i}" for i in (44, 45, 46, 47)}


def mat(images, name, rgb):
    key = "wooden_tool_table_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args, grain=None):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        if grain is None:
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        else:
            varying = [
                a
                for a in range(3)
                if max(p[a] for p in ps) - min(p[a] for p in ps) > 1e-8
            ]
            a = grain if grain in varying else varying[0]
            b = next(q for q in varying if q != a)
            lo = [min(p[q] for p in ps) for q in range(3)]
            hi = [max(p[q] for p in ps) for q in range(3)]
            uv = [
                ((p[a] - lo[a]) / (hi[a] - lo[a]), (p[b] - lo[b]) / (hi[b] - lo[b]))
                for p in ps
            ]
        m.faces[i] = (ps, k, uv)


def textures(images, art):
    if "wooden_tool_table_wood" in images:
        return
    vals, pixels = art["shisan_furniture_3_44"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(pixels, (vals[4], vals[5]))
    options = []
    for y in range(152, 184):
        for x in range(18, 100):
            p = c.crop((x, y, x + 9, y + 4))
            ps = list(p.getdata())
            if min(q[3] for q in ps) < 240:
                continue
            if all(
                70 < q[0] < 225 and q[0] > q[1] * 1.04 and q[1] > q[2] * 1.12
                for q in ps
            ):
                mean = sum(sum(q[:3]) for q in ps) / 108
                var = sum((sum(q[:3]) / 3 - mean) ** 2 for q in ps)
                options.append((var, x, y))
    if not options:
        raise ValueError("No clean source tabletop grain sample")
    _, x, y = max(options)
    p = c.crop((x, y, x + 9, y + 4))
    p = p.point(lambda q: min(255, round(q * 1.15 + 7)))
    p.putalpha(255)
    images["wooden_tool_table_wood"] = p.resize((96, 32), Image.Resampling.BICUBIC)
    p = c.crop((65, 67, 78, 80))
    if min(p.getchannel("A").getdata()) < 240:
        raise ValueError("Clean pegboard sample crosses silhouette")
    ps = [q for q in p.getdata() if sum(q[:3]) / 3 > 110]
    if not ps:
        raise ValueError("Missing clean pegboard background color")
    mean = tuple(round(sum(q[i] for q in ps) / len(ps)) for i in range(3))
    for y in range(p.height):
        for x in range(p.width):
            q = p.getpixel((x, y))
            if sum(q[:3]) / 3 < 110:
                p.putpixel((x, y), mean + (255,))
    p.putalpha(255)
    tile = p.resize((26, 26), Image.Resampling.BICUBIC)
    field = Image.new("RGBA", (104, 104))
    for y in range(0, 104, 26):
        for x in range(0, 104, 26):
            field.paste(tile, (x, y))
    d = ImageDraw.Draw(field)
    for y in range(4, 104, 8):
        for x in range(4, 104, 8):
            d.ellipse((x, y, x + 1, y + 1), fill=(84, 84, 73, 255))
    images["wooden_tool_table_pegboard"] = ImageEnhance.Brightness(field).enhance(1.30)


def washer(m, x, y, z, r0, r1, h, key, n=12):
    for i in range(n):
        a = i * math.tau / n
        b = (i + 1) * math.tau / n
        inner_a = (x + r0 * math.cos(a), y + r0 * math.sin(a), z)
        outer_a = (x + r1 * math.cos(a), y + r1 * math.sin(a), z)
        inner_b = (x + r0 * math.cos(b), y + r0 * math.sin(b), z)
        outer_b = (x + r1 * math.cos(b), y + r1 * math.sin(b), z)
        raised = lambda p: (p[0], p[1], p[2] + h)
        m.face([inner_a, inner_b, outer_b, outer_a], key)
        m.face(
            [raised(inner_a), raised(outer_a), raised(outer_b), raised(inner_b)], key
        )
        m.face([outer_a, outer_b, raised(outer_b), raised(outer_a)], key)
        m.face([inner_a, raised(inner_a), raised(inner_b), inner_b], key)


def wrench(m, length, key):
    box(m, -length / 2 + 0.020, length / 2 - 0.020, -0.009, 0.009, 0, 0.008, key)
    for sign in (-1, 1):
        x = sign * (length / 2 - 0.015)
        box(m, x - 0.018, x + 0.018, -0.027, -0.014, 0, 0.010, key)
        box(m, x - 0.018, x + 0.018, 0.014, 0.027, 0, 0.010, key)
        xx = x - sign * 0.014
        box(m, xx - 0.007, xx + 0.007, -0.015, 0.015, 0, 0.010, key)


def hook(m, x, z, key):
    m.segment((x, -0.318, z), (x, -0.279, z), 0.004, key, 4)
    m.segment((x, -0.279, z), (x, -0.279, z - 0.012), 0.004, key, 4)


def pliers(m, x, y, z, key, metal, angle=0):
    p = Mesh()
    for sign in (-1, 1):
        p.segment((0, 0, 0.010), (sign * 0.040, -0.095, 0.010), 0.009, key, 5)
        p.segment((0, 0.005, 0.010), (sign * 0.013, 0.055, 0.010), 0.005, metal, 4)
    p.frustum(0, 0, 0, 0.014, 0.014, 0.020, metal, 8)
    m.add(p.transformed(angle, dx=x, dy=y, dz=z))


def whole(images, art):
    textures(images, art)
    m = Mesh()
    wood = "wooden_tool_table_wood"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "green_frame": (39, 60, 43),
            "metal": (123, 135, 132),
            "steel": (161, 171, 167),
            "black": (35, 39, 37),
            "red": (140, 28, 17),
            "red_edge": (103, 23, 16),
            "blue": (34, 63, 86),
            "blue_light": (46, 79, 117),
            "yellow": (174, 146, 45),
            "tape": (145, 153, 146),
            "white": (255, 255, 238),
            "light_back": (109, 123, 120),
        }.items()
    }
    # Six posts support two bays; grain follows each timber member.
    for x in (-0.330, 0.540, 1.360):
        for y in (-0.240, 0.350):
            box(
                m,
                x - 0.047,
                x + 0.047,
                y - 0.047,
                y + 0.047,
                0,
                0.915,
                (
                    "wooden_tool_table_post_grain"
                    if "wooden_tool_table_post_grain" in images
                    else wood
                ),
                grain=2,
            )
    for y in (-0.240, 0.350):
        box(m, -0.377, 1.407, y - 0.030, y + 0.030, 0.790, 0.915, wood, grain=0)
    for i in range(5):
        y = -0.350 + i * 0.160
        start = len(m.faces)
        box(m, -0.430, 1.460, y, y + 0.154, 0.915, 0.980, wood, grain=0)
        if "wooden_tool_table_top_grain" in images:
            ps, key, uv = m.faces[start + 1]
            m.faces[start + 1] = (
                ps,
                "wooden_tool_table_top_grain",
                [(u * 0.82 + i * 0.035, v) for u, v in uv],
            )
    box(m, -0.430, 1.460, -0.365, -0.320, 0.980, 1.105, wood, grain=0)
    # Left pegboard and dark-green finite edge frame.
    box(m, -0.380, 0.620, -0.356, -0.320, 1.100, 2.080, "wooden_tool_table_pegboard")
    for x in (-0.384, 0.624):
        box(m, x - 0.009, x + 0.009, -0.361, -0.312, 1.095, 2.090, c["green_frame"])
    for z in (1.095, 2.078):
        box(m, -0.393, 0.633, -0.361, -0.312, z, z + 0.012, c["green_frame"])
    # Open lower-right shelf has separately painted slats and actual support rails.
    for y in (-0.245, 0.350):
        box(m, 0.540, 1.360, y - 0.025, y + 0.025, 0.165, 0.215, wood, grain=0)
    for i in range(4):
        y = -0.230 + i * 0.140
        start = len(m.faces)
        box(m, 0.540, 1.360, y, y + 0.116, 0.210, 0.245, wood, grain=0)
        ps, k, uv = m.faces[start + 1]
        m.faces[start + 1] = (ps, c["blue"], uv)
    # Wheeled red chest under the left bay, with closed drawer fronts and pulls.
    box(m, -0.250, 0.480, -0.205, 0.380, 0.110, 0.785, c["red_edge"])
    for i in range(7):
        z = 0.165 + i * 0.082
        box(m, -0.230, 0.460, 0.381, 0.389, z, z + 0.071, c["red"])
        box(m, -0.203, 0.433, 0.390, 0.405, z + 0.048, z + 0.059, c["steel"])
    for x in (-0.190, 0.420):
        for y in (-0.140, 0.315):
            p = Mesh()
            p.frustum(0, 0, 0, 0.045, 0.045, 0.028, c["black"], 8)
            for ps, k, uv in p.faces:
                m.face(
                    [(x + a, y + b - 0.014, 0.045 + q) for a, q, b in ps[::-1]],
                    k,
                    uv[::-1],
                )
            box(m, x - 0.025, x + 0.025, y - 0.023, y + 0.023, 0.075, 0.120, c["metal"])
    # Actual hanging hand tools; hooks bridge the board to the tool bodies.
    for x in (-0.270, -0.120):
        hook(m, x, 1.680, c["metal"])
        p = Mesh()
        wrench(p, 0.255, c["metal"])
        for ps, k, uv in p.faces:
            m.face([(x + b, -0.293 + q, 1.550 + a) for a, b, q in ps], k, uv)
    # Two long empty hooks high on the source board.
    for x in (-0.265, -0.145):
        hook(m, x, 1.850, c["metal"])
    p = Mesh()
    pliers(p, 0, 0, 0, c["blue"], c["metal"])
    for ps, k, uv in p.faces:
        m.face(
            [(0.070 + a, -0.290 + q, 1.600 + b) for a, b, q in ps[::-1]], k, uv[::-1]
        )
    hook(m, 0.070, 1.665, c["metal"])
    box(m, 0.210, 0.480, -0.310, -0.280, 1.470, 1.495, c["black"])
    for x, key in ((0.250, c["red"]), (0.335, c["red"]), (0.420, c["green_frame"])):
        m.frustum(x, -0.281, 1.470, 0.009, 0.009, 0.120, key, 6)
        m.segment((x, -0.281, 1.470), (x, -0.281, 1.355), 0.003, c["metal"], 4)
    hook(m, 0.540, 1.697, c["metal"])
    m.segment((0.540, -0.287, 1.350), (0.540, -0.287, 1.660), 0.011, wood, 6)
    box(m, 0.488, 0.592, -0.311, -0.269, 1.652, 1.690, c["metal"])
    # Tabletop tools are independently supported, not photographed on the grain.
    p = Mesh()
    wrench(p, 0.240, c["metal"])
    m.add(p.transformed(-18, dx=0.080, dy=0.110, dz=0.980))
    m.segment((-0.160, 0.005, 0.988), (-0.055, 0.070, 0.988), 0.006, c["yellow"], 5)
    m.segment((-0.055, 0.070, 0.988), (0.050, 0.135, 0.988), 0.003, c["metal"], 4)
    m.segment((-0.325, 0.190, 0.987), (-0.245, 0.210, 0.987), 0.005, c["blue"], 5)
    m.segment((-0.245, 0.210, 0.987), (-0.150, 0.234, 0.987), 0.0025, c["metal"], 4)
    box(m, 0.315, 0.375, -0.190, -0.135, 0.980, 1.030, c["black"])
    m.frustum(0.345, -0.162, 1.030, 0.024, 0.024, 0.005, c["red"], 8)
    pliers(m, 0.690, 0.045, 0.980, c["red"], c["metal"], 75)
    washer(m, 0.860, -0.060, 0.980, 0.025, 0.055, 0.035, c["tape"], 12)
    # Blue right-end bench vise with a real jaw gap and supported spindle/handle.
    box(m, 1.120, 1.400, 0.130, 0.310, 0.980, 1.020, c["blue"])
    box(m, 1.155, 1.365, 0.170, 0.275, 1.020, 1.075, c["blue_light"])
    box(m, 1.145, 1.205, 0.145, 0.300, 1.075, 1.150, c["blue"])
    box(m, 1.245, 1.305, 0.145, 0.300, 1.075, 1.150, c["blue"])
    box(m, 1.197, 1.206, 0.142, 0.303, 1.127, 1.152, c["steel"])
    box(m, 1.244, 1.253, 0.142, 0.303, 1.127, 1.152, c["steel"])
    m.segment((1.085, 0.220, 1.060), (1.485, 0.220, 1.060), 0.010, c["metal"], 8)
    m.segment((1.485, 0.220, 0.940), (1.485, 0.220, 1.170), 0.007, c["metal"], 6)
    # Twin-tube work light and the actual back mounting plate/stem.
    box(m, 0.805, 0.905, -0.368, -0.339, 1.080, 2.055, c["light_back"])
    box(m, 0.840, 0.870, -0.367, -0.340, 1.025, 1.100, c["metal"])
    for x in (0.827, 0.884):
        m.frustum(x, -0.311, 1.155, 0.019, 0.019, 0.810, c["white"], 8)
        for z in (1.135, 1.965):
            m.frustum(x, -0.311, z, 0.024, 0.024, 0.021, c["metal"], 8)
            box(
                m,
                x - 0.025,
                x + 0.025,
                -0.341,
                -0.307,
                z + 0.003,
                z + 0.017,
                c["metal"],
            )
    return m


def source_canvas(art, facing):
    canvas = Image.new("RGBA", (512, 512))
    for idx, gx, gy in (
        ((44, 0, 0), (45, 1, 0)) if facing == "S" else ((47, 0, 0), (46, 0, 1))
    ):
        values, pixels = art[f"shisan_furniture_3_{idx}"]
        canvas.alpha_composite(
            pixels, (180 + 64 * (gx - gy) + values[4], 30 + 32 * (gx + gy) + values[5])
        )
    return canvas


def fitted(mesh, art, facing):
    source = source_canvas(art, facing)
    source.putalpha(source.getchannel("A").point(lambda a: 255 if a >= 240 else 0))
    original = list(mesh.faces)
    before = [p for ps, _, _ in original for p in ps]
    result = fit_reference(mesh, [0, 0, 512, 512, -180, -30, 512, 512], source)
    after = [p for ps, _, _ in result.faces for p in ps]
    scale = (max(p[0] for p in after) - min(p[0] for p in after)) / (
        max(p[0] for p in before) - min(p[0] for p in before)
    )
    for i, (ps, key, uv) in enumerate(original):
        if key == "wooden_tool_table_black" and max(p[2] for p in ps) < 0.09001:
            points, material, coords = result.faces[i]
            result.faces[i] = (
                [(x, y, ps[j][2] * scale) for j, (x, y, z) in enumerate(points)],
                material,
                coords,
            )
    return result


def reference_grain(images, art):
    key = "wooden_tool_table_top_grain"
    if key in images:
        return
    reference = whole(images, art)
    before = [p for ps, _, _ in reference.faces for p in ps]
    reference = fitted(reference, art, "S")
    after = [p for ps, _, _ in reference.faces for p in ps]
    scales = [
        (max(p[j] for p in after) - min(p[j] for p in after))
        / (max(p[j] for p in before) - min(p[j] for p in before))
        for j in range(3)
    ]
    offsets = [
        min(p[j] for p in after) - scales[j] * min(p[j] for p in before)
        for j in range(3)
    ]
    source = source_canvas(art, "S")
    field = Image.new("RGBA", (128, 8))
    known = set()
    queue = deque()
    for v in range(8):
        for u in range(128):
            point = (-0.39 + 1.79 * u / 127, 0.200 + 0.035 * v / 7, 0.98)
            x, y, z = [point[j] * scales[j] + offsets[j] for j in range(3)]
            sx = round(64 * (x - y) + 244)
            sy = round(254 + 32 * (x + y) - 78.383666 * z)
            r, g, b, a = source.getpixel((sx, sy))
            if a >= 240 and 40 < r < 240 and r > g * 1.02 and g > b * 1.05:
                field.putpixel((u, v), (r, g, b, 255))
                known.add((u, v))
                queue.append((u, v))
    if len(known) < 700:
        raise ValueError(
            f"Clean reference plank projection insufficient: {len(known)} pixels"
        )
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < 128 and 0 <= yy < 8 and (xx, yy) not in known:
                field.putpixel((xx, yy), field.getpixel((x, y)))
                known.add((xx, yy))
                queue.append((xx, yy))
    field = ImageEnhance.Brightness(field).enhance(1.18)
    images[key] = field
    values, pixels = art["shisan_furniture_3_44"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(pixels, (values[4], values[5]))
    post = canvas.crop((22, 173, 25, 191))
    if post.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Reference post grain crosses source alpha")
    post = ImageEnhance.Brightness(post).enhance(1.45)
    images["wooden_tool_table_post_grain"] = post.transpose(
        Image.Transpose.ROTATE_90
    ).resize((64, 16), Image.Resampling.BICUBIC)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError(
            "Wooden tool bench requires both complete original source facings"
        )
    reference_grain(images, source_art)
    m = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    facing = props["Facing"]
    if facing == "E":
        m = m.transformed(270, dy=1)
    m = fitted(m, source_art, facing)
    cells = [(0, 0), (1, 0)] if facing == "S" else [(0, 0), (0, 1)]
    m = partition(m.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    m.smooth(("wooden_tool_table_white", "wooden_tool_table_tape"))
    return (
        m,
        "Reference-fitted timber workbench with original long-grain planks, pegboard/hanging tools, grounded wheeled drawer chest, blue shelf, real vise, loose tools/tape and twin-tube work light",
    )
