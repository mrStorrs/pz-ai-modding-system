"""Empty framed display case with a real inclined perforated board insert."""

from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_furniture_4_{i}" for i in range(36, 40)}


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    p = "gun_exhibition_"
    colors = {
        "black": (15, 18, 17),
        "frame": (30, 38, 39),
        "silver": (173, 184, 189),
        "white": (194, 192, 178),
        "glass": (154, 176, 187),
    }
    for k, rgb in colors.items():
        if p + k not in images:
            images[p + k] = Image.new(
                "RGBA", (8, 8), rgb + (70 if k == "glass" else 255,)
            )
    s = art["shisan_furniture_4_36"][1]
    if p + "pegboard" not in images:
        im = s.transform(
            (160, 160),
            Image.Transform.QUAD,
            (50, 17, 14, 78, 61, 99, 101, 40),
            Image.Resampling.BICUBIC,
        )
        assert (
            im.getchannel("A").getextrema()[0] >= 240
        ), "Display finish crosses source alpha"
        im.putalpha(255)
        images[p + "pegboard"] = im
    if p + "logo" not in images:
        im = s.transform(
            (192, 64),
            Image.Transform.QUAD,
            (4, 73, 4, 93, 60, 121, 60, 101),
            Image.Resampling.BICUBIC,
        )
        assert (
            im.getchannel("A").getextrema()[0] >= 240
        ), "Display finish crosses source alpha"
        im.putalpha(255)
        images[p + "logo"] = im
    return {k: p + k for k in [*colors, "pegboard", "logo"]}


def wedge(m, t):
    x0, x1, y0, y1, z0 = -0.444, 0.444, -0.254, 0.494, 0.39
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, 0.846)
    f = (x1, y0, 0.846)
    g = (x1, y1, 0.414)
    h = (x0, y1, 0.414)
    for ps in [(a, d, c, b), (a, b, f, e), (d, h, g, c), (a, e, h, d), (b, c, g, f)]:
        m.face(ps, t["white"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face([e, f, g, h], t["pegboard"], [(0, 0), (1, 0), (1, 1), (0, 1)])


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    x0, x1 = -0.475, 0.475
    y0, y1 = -0.28, 0.52
    bottom = 0.38
    top = 0.94
    box(m, x0, x1, y0, y1, 0, bottom, t["black"])
    # The faint original green emblem is part of the plinth's front finish.
    m.face(
        [
            (x0, y1 + 0.0003, 0),
            (x0, y1 + 0.0003, bottom),
            (x1, y1 + 0.0003, bottom),
            (x1, y1 + 0.0003, 0),
        ],
        t["logo"],
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    wedge(m, t)
    # Glass panes have finite thin edges. Their low alpha preserves the empty interior.
    box(
        m,
        x0 + 0.013,
        x1 - 0.013,
        y0 + 0.013,
        y0 + 0.018,
        bottom + 0.012,
        top - 0.012,
        t["glass"],
    )
    box(
        m,
        x0 + 0.013,
        x1 - 0.013,
        y1 - 0.018,
        y1 - 0.013,
        bottom + 0.012,
        top - 0.012,
        t["glass"],
    )
    box(
        m,
        x0 + 0.013,
        x0 + 0.018,
        y0 + 0.018,
        y1 - 0.018,
        bottom + 0.012,
        top - 0.012,
        t["glass"],
    )
    box(
        m,
        x1 - 0.018,
        x1 - 0.013,
        y0 + 0.018,
        y1 - 0.018,
        bottom + 0.012,
        top - 0.012,
        t["glass"],
    )
    box(
        m,
        x0 + 0.018,
        x1 - 0.018,
        y0 + 0.018,
        y1 - 0.018,
        top - 0.012,
        top - 0.007,
        t["glass"],
    )
    # Slim structural posts, top rails and lower metal beading surround each pane.
    for x in (x0, x1):
        for y in (y0, y1):
            box(m, x - 0.009, x + 0.009, y - 0.009, y + 0.009, bottom, top, t["frame"])
    for z in (bottom, top):
        for y in (y0, y1):
            box(
                m,
                x0 + 0.009,
                x1 - 0.009,
                y - 0.009,
                y + 0.009,
                z - 0.009,
                z + 0.009,
                t["frame"],
            )
        for x in (x0, x1):
            box(
                m,
                x - 0.009,
                x + 0.009,
                y0 + 0.009,
                y1 - 0.009,
                z - 0.009,
                z + 0.009,
                t["frame"],
            )
    for y in (y0, y1):
        box(
            m,
            x0 + 0.009,
            x1 - 0.009,
            y - 0.007,
            y + 0.007,
            top + 0.009,
            top + 0.013,
            t["silver"],
        )
    for x in (x0, x1):
        box(
            m,
            x - 0.007,
            x + 0.007,
            y0 + 0.009,
            y1 - 0.009,
            top + 0.009,
            top + 0.013,
            t["silver"],
        )
    for x in (x0 + 0.013, x1 - 0.013):
        box(
            m,
            x - 0.002,
            x + 0.002,
            y0 + 0.013,
            y0 + 0.019,
            bottom + 0.012,
            top - 0.012,
            t["silver"],
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Exhibition case needs source artwork")
    m = whole(images, source_art)
    m.faces = [
        ([(x * 0.985, (y - 0.12) * 0.985 + 0.12, z * 0.96) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    return (
        m.transformed({"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]),
        "Empty black-plinth framed glass display case with original emblem and white inclined perforated insert",
    )
