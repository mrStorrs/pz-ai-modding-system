"""Continuous source-owned library painting with exclusive grid sections."""

from statistics import median
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(8)}
PREFIX = "library_wall_painting_"
K = 78.383666
ORIGIN = 256
FRONT = -0.455
BACK = -0.5
EXPECTED = {
    **{f"shisan_rpd6_{i}": ("S", (i, 0)) for i in range(4)},
    **{f"shisan_rpd6_{i}": ("E", (0, 7 - i)) for i in range(4, 8)},
}


def hull(points):
    points = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    upper = []
    for p in points:
        while len(lower) > 1 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(points):
        while len(upper) > 1 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def point(px, py, facing):
    t = (px - ORIGIN - 64) / 64
    x, y = (t + FRONT, FRONT) if facing == "S" else (FRONT, FRONT - t)
    return (x, y, (224 + 32 * (x + y) - py) / K)


def prepare(facing, art, images):
    names = sorted(
        (n for n in NAMES if EXPECTED[n][0] == facing),
        key=lambda n: sum(EXPECTED[n][1]),
    )
    sheet = Image.new("RGBA", (768, 512))
    ranges = []
    for n in names:
        values, image = art[n]
        gx, gy = EXPECTED[n][1]
        px = ORIGIN + 64 * (gx - gy) + values[4]
        py = 32 * (gx + gy) + values[5]
        sheet.alpha_composite(image, (px, py))
        limits = sorted(
            (
                point(px, py, facing)[0 if facing == "S" else 1],
                point(px + image.width, py, facing)[0 if facing == "S" else 1],
            )
        )
        ranges.append((n, *limits))
    ranges.sort(key=lambda r: r[1])
    cuts = []
    for left, right in zip(ranges, ranges[1:]):
        if abs(left[2] - right[1]) > 1e-7:
            raise ValueError("Original painting sections do not meet")
        cuts.append((left[2] + right[1]) / 2)
    box = sheet.getbbox()
    assert box
    crop = sheet.crop(box)
    key = PREFIX + facing + "_print"
    if key not in images:
        light = 0.79 if facing == "S" else 0.755
        adjusted = crop.copy()
        data = []
        for r, g, b, a in crop.getdata():
            gain = min(1 / light, 255 / max(r, g, b, 1))
            data.append((round(r * gain), round(g * gain), round(b * gain), a))
        adjusted.putdata(data)
        images[key] = adjusted
    pixels = sheet.load()
    outline = hull(
        [
            (x + 0.5, y + 0.5)
            for y in range(box[1], box[3])
            for x in range(box[0], box[2])
            if pixels[x, y][3] > 0
        ]
    )
    wood = [
        px[:3]
        for px in crop.getdata()
        if px[3] > 200
        and px[0] > px[1] * 1.10
        and px[1] > px[2] * 1.08
        and 20 < px[0] < 190
    ]
    assert wood
    color = tuple(round(median(p[i] for p in wood)) for i in range(3))
    for suffix, gain in [("back", 0.72), ("edge", 0.88)]:
        images.setdefault(
            PREFIX + facing + "_" + suffix,
            Image.new("RGBA", (1, 1), tuple(round(c * gain) for c in color) + (255,)),
        )
    return outline, box, ranges, cuts, key


def whole(facing, art, images):
    outline, box, ranges, cuts, key = prepare(facing, art, images)
    front = [point(x, y, facing) for x, y in outline]
    uv = [
        (
            (x - box[0] - 0.5) / (box[2] - box[0] - 1),
            (y - box[1] - 0.5) / (box[3] - box[1] - 1),
        )
        for x, y in outline
    ]
    a, b, c = front[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    normal = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    if normal[1 if facing == "S" else 0] < 0:
        front.reverse()
        uv.reverse()
    back = [(x, BACK, z) if facing == "S" else (BACK, y, z) for x, y, z in front]
    m = Mesh()
    m.face(front, key, uv)
    m.face(back[::-1], PREFIX + facing + "_back")
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face([front[j], front[i], back[i], back[j]], PREFIX + facing + "_edge")
    return m, ranges, cuts


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All eight verified painting sections required")
    facing, grid = EXPECTED[name]
    if (
        props.get("Facing") != facing
        or tuple(map(int, props["SpriteGridPos"].split(","))) != grid
    ):
        raise ValueError("Unexpected painting properties")
    m, ranges, cuts = whole(facing, source_art, images)
    axis = 0 if facing == "S" else 1
    index = next(i for i, r in enumerate(ranges) if r[0] == name)
    out = Mesh()
    for ps, key, uv in m.faces:
        vertices = list(zip(ps, uv))
        if index:
            vertices = clip_polygon(
                vertices,
                -1 if axis == 0 else 0,
                -1 if axis == 1 else 0,
                -cuts[index - 1],
            )
        if index < len(cuts):
            vertices = clip_polygon(
                vertices, 1 if axis == 0 else 0, 1 if axis == 1 else 0, cuts[index]
            )
        vertices = clean_polygon(vertices)
        if len(vertices) >= 3:
            out.face(
                [(p[0] - grid[0], p[1] - grid[1], p[2]) for p, t in vertices],
                key,
                [t for p, t in vertices],
            )
    return (
        out,
        "source-owned section of one continuous closed wall painting with original print, finite frame backing and real wall contact",
    )
