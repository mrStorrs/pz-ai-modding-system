"""Black bass drum and two mounted rack toms, exact inspected source assembly."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_stool import metal_finish

NAMES = {"shisan_furniture_5_65", "shisan_furniture_5_73"}
PREFIX = "black_kick_drum_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def drum(r, h, shell, head, hoop, with_lugs=True, sides=24):
    m = Mesh()
    m.frustum(0, 0, 0, r, r, h, shell, sides)
    for j in (0, 1):
        ps, k, uv = m.faces[j]
        m.faces[j] = (ps, head, uv)
    for i in range(2, len(m.faces)):
        ps, k, _ = m.faces[i]
        u = (i - 2) / sides
        m.faces[i] = (ps, k, [(u, 1), (u + 1 / sides, 1), (u + 1 / sides, 0), (u, 0)])
    for z in (-0.002, h + 0.002):
        m.torus(0, 0, z, r + 0.002, 0.006, hoop, 20, 4)
    if with_lugs:
        for i in range(6):
            t = i * math.tau / 6
            x = (r + 0.007) * math.cos(t)
            y = (r + 0.007) * math.sin(t)
            m.segment((x, y, 0.035), (x, y, h - 0.035), 0.006, hoop, 5)
            for z in (0.040, h - 0.040):
                m.ellipsoid(x, y, z, 0.012, 0.012, 0.018, hoop, 6, 4)
    return m


def orient_axis(mesh, u, v, n, center):
    out = Mesh()
    for ps, key, uv in mesh.faces:
        out.face(
            [
                tuple(center[j] + x * u[j] + y * v[j] + z * n[j] for j in range(3))
                for x, y, z in ps
            ],
            key,
            uv,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Kick drums require original finishes and head motif")
    shell = PREFIX + "shell"
    logo = PREFIX + "head_motif"
    if shell not in images:
        sample = (
            source_art["shisan_furniture_5_65"][1]
            if source_art and "shisan_furniture_5_65" in source_art
            else image
        )
        patch = sample.crop((60, 68, 77, 82)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("shell finish crossed source margin")
        patch.putalpha(255)
        images[shell] = patch.resize((64, 48), Image.Resampling.BILINEAR)
        mark = sample.crop((23, 65, 34, 73)).convert("RGBA")
        for y in range(mark.height):
            for x in range(mark.width):
                r, g, b, a = mark.getpixel((x, y))
                strength = max(r, g, b)
                mark.putpixel(
                    (x, y), (r, g, b, 255 if strength > 75 and y > x * 0.4 - 0.5 else 0)
                )
        images[logo] = mark.resize((22, 16), Image.Resampling.BILINEAR)
    head = material(images, "black_head", (8, 11, 11))
    white = material(images, "head_ring", (200, 205, 194))
    chrome = material(images, "chrome", (132, 143, 137))
    dark = material(images, "dark_hoop", (39, 47, 44))
    rubber = material(images, "feet", (25, 31, 27))
    gold = material(images, "shell_trim", (91, 80, 38))
    m = Mesh()
    # Kick shell's horizontal axis and closed black heads are actual round volume.
    kick = drum(0.325, 0.790, shell, head, dark, False, 32)
    # Local Z maps to world +Y; this orthonormal basis keeps handedness positive.
    u = (1, 0, 0)
    v = (0, 0, -1)
    n = (0, 1, 0)
    m.add(orient_axis(kick, u, v, n, (0, -0.395, 0.360)))
    for y in (-0.3955, 0.3955):
        sign = 1 if y > 0 else -1
        for i in range(32):
            a = i * math.tau / 32
            b = (i + 1) * math.tau / 32
            ps = [
                (r * math.cos(t), y, 0.36 + r * math.sin(t))
                for r, t in ((0.283, a), (0.289, a), (0.289, b), (0.283, b))
            ]
            if sign > 0:
                ps.reverse()
            m.face(ps, white, [(0.5, 0.5)] * 4)
    # Eight paired lug housings and tension rods attach to the real shell facets.
    for i in range(8):
        t = (i + 0.5) * math.tau / 8
        x = 0.333 * math.cos(t)
        z = 0.36 + 0.333 * math.sin(t)
        for sign in (-1, 1):
            m.segment((x, sign * 0.225, z), (x, sign * 0.370, z), 0.007, chrome, 6)
            m.ellipsoid(x, sign * 0.225, z, 0.016, 0.029, 0.016, chrome, 6, 3)
            m.ellipsoid(x, sign * 0.377, z, 0.012, 0.016, 0.012, chrome, 6, 3)
    # Tiny observed crown-like head motif, attached to the planar head membrane.
    m.face(
        [
            (-0.075, 0.3952, 0.570),
            (-0.075, 0.3952, 0.630),
            (0.075, 0.3952, 0.630),
            (0.075, 0.3952, 0.570),
        ],
        logo,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    m.segment((-0.14, -0.39, 0.069), (-0.14, 0.39, 0.069), 0.004, gold, 5)
    co, si = math.cos(math.radians(5)), math.sin(math.radians(5))

    def tilted(point):
        x, y, z = point
        return x, co * y - si * (z - 0.36), 0.36 + si * y + co * (z - 0.36)

    m.faces = [([tilted(point) for point in ps], key, uv) for ps, key, uv in m.faces]
    floor = min(z for ps, key, uv in m.faces for x, y, z in ps)
    m = m.transformed(dz=-floor)
    for sign in (-1, 1):
        x, y, z = tilted((sign * 0.308, 0.255, 0.230))
        z -= floor
        m.segment((x, y, z), (sign * 0.430, 0.340, 0.012), 0.008, chrome, 6)
        m.ellipsoid(x, y, z, 0.025, 0.023, 0.025, chrome, 6, 3)
        m.frustum(sign * 0.430, 0.340, 0, 0.018, 0.012, 0.017, rubber, 8)
    # One common mounting mast and two short branches support both rack toms.
    m.frustum(0, -0.075, 0.665, 0.034, 0.030, 0.025, chrome, 12)
    m.segment((0, -0.075, 0.680), (0, -0.075, 0.845), 0.012, chrome, 8)
    for sign, r in ((-1, 0.135), (1, 0.150)):
        center = (sign * 0.190, -0.060, 0.854)
        m.segment(
            (0, -0.075, 0.823),
            (center[0], center[1], center[2] + 0.020),
            0.010,
            chrome,
            8,
        )
        m.ellipsoid(
            center[0], center[1], center[2] + 0.012, 0.023, 0.023, 0.023, dark, 6, 4
        )
        axis = (sign * 0.20, -0.55, 0.81)
        length = math.sqrt(sum(a * a for a in axis))
        axis = tuple(a / length for a in axis)
        # Cross-section stays in object space while the whole drum tilts.
        uu = (axis[2], 0, -axis[0])
        l = math.sqrt(sum(a * a for a in uu))
        uu = tuple(a / l for a in uu)
        vv = (
            axis[1] * uu[2] - axis[2] * uu[1],
            axis[2] * uu[0] - axis[0] * uu[2],
            axis[0] * uu[1] - axis[1] * uu[0],
        )
        m.add(orient_axis(drum(r, 0.232, shell, head, chrome), uu, vv, axis, center))
    m.smooth([shell, chrome, dark])
    metal_finish(m, images, chrome)
    return (
        m.transformed(dx=0.015, dy=-0.015).transformed(
            {"S": 0, "E": 270}[props["Facing"]]
        ),
        "Black kick drum with two tilted mounted rack toms, pale head rings, chrome hoops/lugs/yoke and support spurs",
    )
