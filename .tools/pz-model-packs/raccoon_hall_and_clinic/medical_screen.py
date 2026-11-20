"""Two-panel hinged medical screen with finite cloth and floor-supported feet."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = ("shisan_rpd2_96", "shisan_rpd2_97")
P = "medical_screen_"


def _sample(canvas, box, size):
    return canvas.transform(
        size, Image.Transform.QUAD, box, Image.Resampling.BICUBIC
    ).convert("RGBA")


def _textures(images, art):
    if P + "fabric96" in images:
        return
    crops = {
        "fabric96": ("shisan_rpd2_96", (56, 103, 56, 209, 99, 215, 99, 107), (64, 128)),
        "return96": ("shisan_rpd2_96", (39, 78, 39, 189, 51, 208, 51, 100), (32, 128)),
        "fabric97": ("shisan_rpd2_97", (22, 108, 22, 217, 67, 209, 67, 104), (64, 128)),
        "return97": ("shisan_rpd2_97", (73, 102, 73, 209, 81, 191, 81, 79), (32, 128)),
    }
    for key, (name, quad, size) in crops.items():
        v, image = art[name]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, (v[4], v[5]))
        finish = Image.new("RGBA", size, (133, 147, 154, 255))
        finish.alpha_composite(_sample(canvas, quad, size))
        images[P + key] = finish
    # Neutral opaque galvanized frame paint sampled from the clearly visible rails.
    picks = []
    for name, rect in [
        ("shisan_rpd2_96", (67, 96, 71, 101)),
        ("shisan_rpd2_97", (17, 103, 21, 107)),
    ]:
        v, im = art[name]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        picks += [p[:3] for p in c.crop(rect).getdata() if p[3] > 180]
    rgb = (
        tuple(sorted(p[i] for p in picks)[len(picks) // 2] for i in range(3))
        if picks
        else (150, 157, 157)
    )
    images[P + "metal"] = Image.new("RGBA", (8, 8), rgb + (255,))
    images[P + "joint"] = Image.new(
        "RGBA", (8, 8), tuple(round(c * 0.72) for c in rgb) + (255,)
    )


def _quad(m, ps, key, uv=None):
    m.face(ps, key, uv)


def _panel(m, a, b, z0, z1, thick, front, back):
    # The finite fabric has visible front, reverse, and hem edges.
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = (dx * dx + dy * dy) ** 0.5
    nx, ny = -dy / length * thick, dx / length * thick
    frontp = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
    backp = [(x + nx, y + ny, z) for x, y, z in frontp]
    _quad(m, frontp, front, [(0, 1), (1, 1), (1, 0), (0, 0)])
    _quad(m, list(reversed(backp)), back, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        _quad(m, [frontp[j], frontp[i], backp[i], backp[j]], P + "joint")


def _bar(m, a, b, r=0.025, mat=P + "metal"):
    m.segment(a, b, r, mat, sides=8)


def _unproject(column, row, height, mirror):
    if mirror:
        column = 124 - column
    diagonal = (column - 64) / 64
    depth = (row - 224 + 78.383666 * height) / 32
    return ((depth + diagonal) / 2, (depth - diagonal) / 2)


def _join(a, b, t):
    return tuple(start + (end - start) * t for start, end in zip(a, b))


def _model(which):
    m = Mesh()
    mirror = which == 97
    lower, upper = 0.16, 1.71
    a, hinge, b = [
        _unproject(u, v, lower, mirror) for u, v in ((38, 191), (52, 214), (101, 222))
    ]
    if mirror:
        cloth = (("fabric97", "fabric96"), ("return97", "return96"))
    else:
        cloth = (("fabric96", "fabric97"), ("return96", "return97"))
    for (start, end), (front, reverse) in zip(((hinge, b), (a, hinge)), cloth):
        if mirror:
            start, end = end, start
        _panel(
            m,
            _join(start, end, 0.012),
            _join(start, end, 0.986),
            lower + 0.006,
            upper - 0.006,
            0.020,
            P + front,
            P + reverse,
        )
        for z in (lower, upper):
            _bar(
                m, (*_join(start, end, 0.005), z), (*_join(start, end, 0.989), z), 0.018
            )
    for x, y in (a, hinge, b):
        _bar(m, (x, y, lower - 0.01), (x, y, upper + 0.006), 0.020)
    for root, pixel in ((a, (24, 214)), (hinge, (52, 230)), (b, (80, 238))):
        fx, fy = _unproject(*pixel, 0, mirror)
        _bar(m, (*root, lower + 0.012), (fx, fy, 0.026), 0.023)
        m.frustum(fx, fy, 0, 0.024, 0.021, 0.024, P + "joint", sides=8)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Both observed medical-screen facings are required")
    facing = 96 if name.endswith("96") else 97
    if props.get("Facing") != ("S" if facing == 96 else "E"):
        raise ValueError("Unexpected screen facing")
    _textures(images, source_art)
    return (
        _model(facing),
        "Two finite cloth wings on galvanized frames, with a shared hinge and floor-contacting feet",
    )
