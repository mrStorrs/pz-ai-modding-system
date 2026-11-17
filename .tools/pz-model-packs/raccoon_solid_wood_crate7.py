"""Source-grain solid wooden Crate7 packing cases in all four facings."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_" + str(i) for i in range(114, 118)}
PREFIX = "solid_wood_crate7_"


def patch(image, quad, size):
    out = image.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in quad for v in p),
        Image.Resampling.BICUBIC,
    ).convert("RGBA")
    if out.getchannel("A").getextrema()[0] < 240:
        raise ValueError("wood crop crossed transparent source margin")
    out.putalpha(255)
    return out


def box(m, x0, x1, y0, y1, z0, z1, key, grain_axis=None):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        spans = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        axes = sorted(range(3), key=lambda j: spans[j], reverse=True)
        u = grain_axis if grain_axis is not None and spans[grain_axis] > 0 else axes[0]
        v = next(j for j in axes if j != u and spans[j] > 0)
        uv = [
            (
                (p[u] - min(q[u] for q in ps)) / spans[u],
                1 - (p[v] - min(q[v] for q in ps)) / spans[v],
            )
            for p in ps
        ]
        m.faces[i] = (ps, mat, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    wood = PREFIX + "wood"
    top = PREFIX + "top"
    end = PREFIX + "end"
    frame = PREFIX + "frame"
    dark = PREFIX + "dark"
    if wood not in images:
        if source_art and "shisan_furniture_2_114" in source_art:
            image = source_art["shisan_furniture_2_114"][1]
        elif name.endswith(("_115", "_117")):
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        images[wood] = patch(image, [(11, 31), (11, 59), (50, 79), (50, 51)], (128, 96))
        images[top] = patch(image, [(48, 6), (10, 25), (52, 46), (90, 27)], (128, 96))
        images[end] = patch(image, [(62, 53), (62, 81), (94, 65), (94, 37)], (96, 96))
        images[frame] = patch(image, [(27, 12), (20, 16), (27, 20), (34, 16)], (64, 32))
        images[dark] = Image.new("RGBA", (8, 8), (64, 34, 19, 255))
    m = Mesh()
    # Recessed closed inner core remains behind narrow natural plank seams.
    box(m, -0.468, 0.468, -0.253, 0.253, 0.009, 0.486, dark)
    # Long side walls have three horizontal boards, with real finite edges.
    for y0, y1 in ((-0.266, -0.248), (0.248, 0.266)):
        for z0, z1 in ((0.013, 0.164), (0.167, 0.324), (0.327, 0.484)):
            box(m, -0.475, 0.475, y0, y1, z0, z1, wood, 0)
    # Short ends have individual upright boards.
    for x0, x1 in ((-0.485, -0.465), (0.465, 0.485)):
        for i in range(5):
            y0 = -0.251 + i * 0.1004
            box(m, x0, x1, y0, y0 + 0.098, 0.011, 0.485, end, 2)
    # The sealed plank lid rests on the four walls.
    for i in range(5):
        y0 = -0.264 + i * 0.1056
        box(m, -0.482, 0.482, y0, y0 + 0.1035, 0.486, 0.502, top, 0)
    box(m, -0.475, 0.475, -0.253, 0.253, 0, 0.013, wood, 0)
    # Thick corner stiles and rails are attached to the wall surfaces.
    for y0, y1 in ((-0.282, -0.264), (0.264, 0.282)):
        for x in (-0.415, 0.415):
            box(m, x - 0.032, x + 0.032, y0, y1, 0.002, 0.504, frame, 2)
        for z0, z1 in ((0.008, 0.055), (0.437, 0.488)):
            box(m, -0.449, 0.449, y0, y1, z0, z1, frame, 0)
    for x0, x1 in ((-0.501, -0.483), (0.483, 0.501)):
        for z0, z1 in ((0.008, 0.057), (0.434, 0.49)):
            box(m, x0, x1, -0.281, 0.281, z0, z1, frame, 1)
    # Two raised battens cross the lid at the reinforced ends.
    for x in (-0.415, 0.415):
        box(m, x - 0.046, x + 0.046, -0.282, 0.282, 0.501, 0.524, frame, 1)
    # One continuous sampled finish spans the planks instead of stretching a whole
    # source face separately onto every narrow board.
    for i, (points, key, uv) in enumerate(m.faces):
        spans = [
            max(p[a] for p in points) - min(p[a] for p in points) for a in range(3)
        ]
        if key == wood and spans[0] > 0.1 and spans[2] > 0.05:
            uv = [((x + 0.475) / 0.95, 1 - (z - 0.013) / 0.471) for x, y, z in points]
        elif key == end and spans[1] > 0.05 and spans[2] > 0.1:
            uv = [((0.251 - y) / 0.502, 1 - (z - 0.011) / 0.474) for x, y, z in points]
        elif key == top and spans[0] > 0.1 and spans[1] > 0.05:
            uv = [((x + 0.482) / 0.964, 1 - (y + 0.264) / 0.528) for x, y, z in points]
        m.faces[i] = (points, key, uv)
    m.faces = [
        ([(x * 0.90, y * 1.14, z) for x, y, z in ps], key, uv)
        for ps, key, uv in m.faces
    ]
    turn = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    m = m.transformed(turn)
    # Original source positions differ slightly even after facing rotation.
    centers = {"S": (74, 220), "E": (56, 220), "N": (56, 228), "W": (71, 228)}
    sx, sy = centers[props["Facing"]]
    diff = (sx - 64) / 64
    total = (sy - 224) / 32
    return (
        m.transformed(dx=(diff + total) / 2, dy=(total - diff) / 2),
        "Closed scorched timber crate with horizontal long-face boards, upright ends, sealed plank lid and raised cross battens",
    )
