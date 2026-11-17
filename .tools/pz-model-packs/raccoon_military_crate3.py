"""Closed low ammunition case with separate lid, hardware and source stencil."""

from PIL import Image
from model_geometry import Mesh

PREFIX = "military_crate3_"


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def material(images, key, rgb):
    key = PREFIX + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def textures(images, values, image, source_art):
    paint = PREFIX + "paint"
    label = PREFIX + "stencil"
    if paint in images:
        return paint, label
    if source_art and "shisan_furniture_2_84" in source_art:
        values, image = source_art["shisan_furniture_2_84"]
    # Tight interior quadrilateral excludes transparent margins and rim hardware.
    top = image.transform(
        (128, 64),
        Image.Transform.QUAD,
        (25, 3, 4, 14, 65, 43, 85, 32),
        Image.Resampling.BICUBIC,
    )
    opaque = [p[:3] for p in top.getdata() if p[3] > 200 and p[0] < 130 and p[1] < 135]
    rgb = tuple(sorted(p[i] for p in opaque)[len(opaque) // 2] for i in range(3))
    # A clear paint-only patch avoids projecting the lid lettering onto side panels.
    patch = top.crop((12, 18, 29, 45)).resize((32, 64), Image.Resampling.BICUBIC)
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = patch.getpixel((x, y))
            patch.putpixel((x, y), (r, g, b, 255) if a >= 245 else rgb + (255,))
    # The actual lid finish retains its worn stencil; no front hardware is sampled.
    for y in range(top.height):
        for x in range(top.width):
            r, g, b, a = top.getpixel((x, y))
            if a < 245:
                top.putpixel((x, y), rgb + (255,))
    images[paint] = patch
    images[label] = top
    return paint, label


def whole(images, values, image, source_art):
    m = Mesh()
    paint, stencil = textures(images, values, image, source_art)
    dark = material(images, "gap", (25, 29, 14))
    edge = material(images, "rim", (92, 88, 43))
    metal = material(images, "worn_metal", (121, 122, 94))
    recess = material(images, "handle_recess", (31, 35, 23))
    x0, x1 = -0.52, 0.50
    y0, y1 = -0.46, -0.04
    box(m, x0, x1, y0, y1, 0, 0.018, edge)
    box(m, x0, x1, y0, y1, 0.018, 0.192, paint)
    box(m, x0 + 0.003, x1 - 0.003, y0 + 0.003, y1 - 0.003, 0.192, 0.199, dark)
    box(m, x0, x1, y0, y1, 0.199, 0.245, paint)
    # The source lid finish is flat; the case and all fittings remain volumetric.
    m.face(
        [
            (x0 + 0.018, y0 + 0.018, 0.2455),
            (x1 - 0.018, y0 + 0.018, 0.2455),
            (x1 - 0.018, y1 - 0.018, 0.2455),
            (x0 + 0.018, y1 - 0.018, 0.2455),
        ],
        stencil,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for x in (x0 + 0.014, x1 - 0.023):
        box(m, x, x + 0.009, y0 + 0.012, y1 - 0.012, 0.245, 0.249, edge)
    for y in (y0 + 0.012, y1 - 0.021):
        box(m, x0 + 0.014, x1 - 0.014, y, y + 0.009, 0.245, 0.249, edge)
    # Narrow end bands and corner guards are raised solid fittings.
    for x in (x0 + 0.055, x1 - 0.065):
        box(m, x, x + 0.012, y0 + 0.008, y1 - 0.008, 0.245, 0.25, edge)
    for x in (x0, x1 - 0.016):
        for y in (y0, y1 - 0.016):
            box(m, x, x + 0.016, y, y + 0.016, 0.004, 0.243, metal)
    for x in (-0.27, 0.25):
        # Two front latches have lid plates, catch and downward hasp.
        box(m, x - 0.025, x + 0.025, y1, y1 + 0.011, 0.206, 0.247, metal)
        box(m, x - 0.014, x + 0.014, y1 + 0.002, y1 + 0.018, 0.104, 0.206, edge)
        box(m, x - 0.011, x + 0.011, y1 + 0.019, y1 + 0.025, 0.158, 0.188, metal)
        for z, a, b in ((0.13, 0.017, 0.020), (0.226, 0.010, 0.013)):
            box(m, x - 0.005, x + 0.005, y1 + a, y1 + b, z, z + 0.008, dark)
        # Rear hinges replace the latch detail on the opposite long side.
        box(m, x - 0.029, x + 0.029, y0 - 0.01, y0, 0.166, 0.235, edge)
        m.segment(
            (x - 0.032, y0 - 0.012, 0.199),
            (x + 0.032, y0 - 0.012, 0.199),
            0.009,
            metal,
            8,
        )
    for x, sign in ((x0, -1), (x1, 1)):
        lo, hi = sorted((x - sign * 0.001, x + sign * 0.006))
        box(m, lo, hi, -0.35, -0.15, 0.068, 0.151, recess)
        # Carry handle recess is bounded by raised attachment plates and a bar.
        for y in (-0.35, -0.165):
            lo, hi = sorted((x + sign * 0.006, x + sign * 0.015))
            box(m, lo, hi, y, y + 0.015, 0.078, 0.142, metal)
        lo, hi = sorted((x + sign * 0.015, x + sign * 0.025))
        box(m, lo, hi, -0.342, -0.157, 0.112, 0.129, metal)
        for z in (0.068, 0.145):
            lo, hi = sorted((x + sign * 0.005, x + sign * 0.01))
            box(m, lo, hi, -0.35, -0.15, z, z + 0.006, edge)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furniture_2_{i}" for i in range(84, 88)
    }:
        return None
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        whole(images, values, image, source_art).transformed(degrees),
        "Closed olive ammunition case with lid stencil, latches, rear hinges and end carry handles",
    )
