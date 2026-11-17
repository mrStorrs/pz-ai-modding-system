"""Staggered stack of individual raw wood planks with a few source-visible hand tools."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from mesh_clip import partition

NAMES = tuple("shisan_furniture_5_" + str(i) for i in (104, 105, 106, 107))
P = "industrial_plank_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "wood" in images:
        return
    c = Image.new("RGBA", (400, 400))
    for n, gx in ((104, 0), (105, 1)):
        v, im = art[f"shisan_furniture_5_{n}"]
        c.alpha_composite(im, (120 + 64 * gx + v[4], 10 + 32 * gx + v[5]))
    c = c.crop(c.getbbox())
    for key, size, points in (
        ("wood", (128, 8), ((34, 20), (28, 23), (134, 76), (140, 73))),
        ("endgrain", (20, 8), ((124, 91), (124, 95), (139, 87), (139, 83))),
    ):
        crop = c.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in points for v in p),
            Image.Resampling.BICUBIC,
        )
        if crop.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Wood finish crop crosses alpha")
        crop.putalpha(255)
        images[P + key] = ImageEnhance.Brightness(crop).enhance(1.10)


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        a, b = [j for j in range(3) if ranges[j] > 1e-8]
        m.faces[i] = (
            ps,
            ma,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def plank(m, x0, x1, y0, y1, z0, z1, k, end, variant):
    # Solid boards have small worn edge bevels; broad faces keep grain along their length.
    eps = 0.003
    bottom = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    shoulder = [
        (x0, y0, z1 - eps),
        (x1, y0, z1 - eps),
        (x1, y1, z1 - eps),
        (x0, y1, z1 - eps),
    ]
    top = [
        (x0 + eps, y0 + eps, z1),
        (x1 - eps, y0 + eps, z1),
        (x1 - eps, y1 - eps, z1),
        (x0 + eps, y1 - eps, z1),
    ]
    shift = (variant % 5) * 0.035

    def uv(ps):
        return [
            ((x - x0) / (x1 - x0) * 0.82 + shift, (y - y0) / (y1 - y0) * 0.70 + 0.08)
            for x, y, z in ps
        ]

    m.face(bottom[::-1], k, uv(bottom[::-1]))
    m.face(top, k, uv(top))
    for i in range(4):
        j = (i + 1) % 4
        ps = [bottom[i], bottom[j], shoulder[j], shoulder[i]]
        if i in (0, 2):
            m.face(
                ps,
                k,
                [(0 + shift, 1), (0.82 + shift, 1), (0.82 + shift, 0), (shift, 0)],
            )
        else:
            m.face(ps, end, [(0, 1), (1, 1), (1, 0), (0, 0)])
        m.face(
            [shoulder[i], shoulder[j], top[j], top[i]],
            k,
            uv([shoulder[i], shoulder[j], top[j], top[i]]),
        )


def whole(images, art):
    textures(images, art)
    wood = P + "wood"
    end = mat(images, "endgrain", (166, 134, 91))
    handle = mat(images, "handle", (151, 113, 62))
    steel = mat(images, "tool_steel", (60, 66, 63))
    silver = mat(images, "hardware", (144, 151, 145))
    black = mat(images, "black", (33, 38, 35))
    m = Mesh()
    widths = [0.19, 0.235, 0.225, 0.20]
    thick = 0.042
    gap = 0.0
    for layer in range(6):
        y = -0.425 + 0.007 * ((layer % 3) - 1)
        for j, w in enumerate(widths):
            start = -0.49 + 0.018 * ((layer * 3 + j * 2) % 5 - 2)
            finish = 1.49 + 0.018 * ((layer + j * 3) % 5 - 2)
            plank(
                m,
                start,
                finish,
                y,
                y + w - 0.006,
                layer * (thick + gap),
                layer * (thick + gap) + thick,
                wood,
                end,
                layer + j,
            )
            y += w
    topz = 5 * (thick + gap) + thick
    # One hammer and screwdriver lie on the source's right end, not stored inside the stack.
    m.segment((1.04, 0.06, topz + 0.018), (1.04, 0.27, topz + 0.018), 0.013, handle, 8)
    box(m, 0.985, 1.095, 0.035, 0.073, topz + 0.005, topz + 0.040, steel)
    box(m, 0.98, 1.00, 0.025, 0.083, topz + 0.003, topz + 0.044, steel)
    # Split claw prongs give the hammer head its characteristic open end.
    box(m, 1.08, 1.13, 0.035, 0.046, topz + 0.010, topz + 0.035, steel)
    box(m, 1.08, 1.13, 0.064, 0.075, topz + 0.010, topz + 0.035, steel)
    m.segment((1.17, 0.29, topz + 0.017), (1.24, 0.22, topz + 0.017), 0.019, black, 8)
    m.segment((1.24, 0.22, topz + 0.017), (1.34, 0.12, topz + 0.017), 0.004, silver, 6)
    box(m, 1.325, 1.349, 0.106, 0.130, topz + 0.012, topz + 0.018, silver)
    # Small gray hardware block/box is source-visible but too small to identify exactly.
    box(m, 1.11, 1.27, -0.21, -0.105, topz, topz + 0.075, silver)
    for x in (1.14, 1.23):
        m.frustum(x, -0.15, topz + 0.075, 0.011, 0.011, 0.002, steel, 8)
        box(m, x - 0.007, x + 0.007, -0.151, -0.149, topz + 0.077, topz + 0.078, black)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = mesh.transformed(90)
        cells = ((0, 0), (0, 1))
    facing = props["Facing"]
    canvas = Image.new("RGBA", (512, 512))
    for n in NAMES:
        original = source_art[n]
        if (int(n.rsplit("_", 1)[1]) < 106) != (facing == "S"):
            continue
        idx = int(n.rsplit("_", 1)[1])
        cx, cy = (idx - 104, 0) if facing == "S" else (0, 107 - idx)
        v, im = original
        canvas.alpha_composite(
            im, (180 + 64 * (cx - cy) + v[4], 30 + 32 * (cx + cy) + v[5])
        )
    mesh = fit_reference(mesh, [0, 0, 512, 512, -180, -30, 512, 512], canvas)
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(mesh.transformed(dx=-gx, dy=-gy), p),
        "Low staggered six-layer stack of individual raw wood planks with hammer, screwdriver and small gray hardware box",
    )
