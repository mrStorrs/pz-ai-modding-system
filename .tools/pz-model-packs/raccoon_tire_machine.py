"""Worn blue two-cell tire changer with swing arm, clamp table and pneumatic fixture."""

from PIL import Image, ImageDraw
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_furniture_4_" + str(i) for i in range(4)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "tire_machine_"
    if pre + "paint" not in images:
        if source_art and "shisan_furniture_4_2" in source_art:
            v, im = source_art["shisan_furniture_4_2"]
        else:
            v, im = values, image
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        if props["Facing"] == "E" and not (
            source_art and "shisan_furniture_4_2" in source_art
        ):
            c = c.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        tex = c.transform(
            (48, 192),
            Image.Transform.QUAD,
            (49, 80, 49, 140, 65, 148, 65, 88),
            Image.Resampling.BICUBIC,
        )
        assert tex.getchannel("A").getextrema()[0] >= 240
        tex.putalpha(255)
        images[pre + "paint"] = tex
        v3, im3 = source_art["shisan_furniture_4_3"]
        front = Image.new("RGBA", (128, 256))
        front.alpha_composite(im3, (v3[4], v3[5]))
        v0, im0 = source_art["shisan_furniture_4_0"]
        opposite = Image.new("RGBA", (128, 256))
        opposite.alpha_composite(im0, (v0[4], v0[5]))
        for key, canvas, quad, size in (
            ("brand", front, (57, 171, 57, 203, 82, 191, 82, 159), (96, 112)),
            ("body", front, (18, 166, 18, 210, 32, 217, 32, 172), (64, 160)),
            ("bodyprinted", front, (16, 164, 16, 211, 53, 229, 53, 182), (96, 160)),
            ("bodyrust", opposite, (74, 168, 74, 222, 91, 213, 91, 161), (64, 160)),
        ):
            patch = canvas.transform(
                size, Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
            )
            if patch.getchannel("A").getextrema()[0] < 240:
                raise ValueError("Tire changer source finish crosses alpha: " + key)
            patch.putalpha(255)
            images[pre + key] = patch
        warning = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(warning)
        d.polygon(
            [(24, 3), (45, 43), (3, 43)],
            fill=(222, 190, 12),
            outline=(30, 28, 16),
            width=3,
        )
        d.line((24, 15, 24, 30), fill=(25, 25, 20), width=4)
        d.ellipse((22, 34, 26, 38), fill=(25, 25, 20))
        images[pre + "warning"] = warning
    colors = {
        "dark": (20, 26, 28),
        "steel": (138, 149, 157),
        "bright": (172, 180, 181),
        "rust": (143, 89, 42),
        "rubber": (31, 36, 34),
        "white": (196, 199, 180),
        "yellow": (186, 166, 24),
        "gauge": (165, 180, 165),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, k="paint"):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            span = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if span[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / span[aa], 1 - (p[bb] - lo[bb]) / span[bb])
                    for p in ps
                ],
            )

    def seg(a, b, r, k, s=8):
        m.segment(a, b, r, pre + k, s)

    def label(points, key):
        a = 1 if max(p[0] for p in points) - min(p[0] for p in points) < 1e-8 else 0
        low = min(p[a] for p in points)
        span = max(p[a] for p in points) - low
        z0 = min(p[2] for p in points)
        zs = max(p[2] for p in points) - z0
        m.face(
            points,
            pre + key,
            [
                (
                    (p[a] - low) / span if a == 0 else 1 - (p[a] - low) / span,
                    1 - (p[2] - z0) / zs,
                )
                for p in points
            ],
        )

    # Two adjacent machine bodies carry a single continuous mechanical assembly.
    box(0.48, 1.38, -0.34, 0.38, 0.06, 1.025, "body")
    for j, (ps, ma, uv) in enumerate(m.faces):
        if all(abs(p[1] + 0.34) < 1e-8 for p in ps):
            m.faces[j] = (ps, pre + "bodyrust", uv)
        elif all(abs(p[1] - 0.38) < 1e-8 for p in ps):
            m.faces[j] = (ps, pre + "bodyprinted", uv)
    box(-0.55, 0.48, -0.23, 0.27, 0.06, 0.63, "body")
    for x in (-0.49, 0.38, 0.56, 1.31):
        for y in (-0.24, 0.31):
            box(x - 0.06, x + 0.06, y - 0.07, y + 0.07, 0, 0.065)
    box(-0.47, -0.25, -0.14, 0.09, 0.63, 2.28)
    box(-0.48, -0.24, -0.15, 0.10, 2.25, 2.29, "rust")
    # A connected pivot and swing arm bring the tool over the turntable edge.
    m.frustum(-0.36, -0.015, 2.05, 0.095, 0.095, 0.20, pre + "dark", 12)
    box(-0.37, 0.40, -0.075, 0.055, 2.02, 2.14, "dark")
    m.frustum(0.39, -0.01, 1.98, 0.068, 0.068, 0.16, pre + "dark", 12)
    m.frustum(0.39, -0.01, 2.14, 0.021, 0.021, 0.40, pre + "steel", 8)
    for i in range(14):
        m.torus(0.39, -0.01, 2.16 + i * 0.025, 0.023, 0.004, pre + "dark", 8, 3)
    m.frustum(0.39, -0.01, 2.53, 0.042, 0.042, 0.09, pre + "dark", 10)
    m.frustum(0.39, -0.01, 1.77, 0.025, 0.025, 0.22, pre + "dark", 10)
    m.frustum(0.39, -0.01, 1.72, 0.025, 0.025, 0.05, pre + "steel", 8)
    seg((0.39, -0.01, 1.72), (0.43, 0.015, 1.66), 0.017, "steel", 6)
    box(0.42, 0.48, -0.005, 0.045, 1.65, 1.675, "bright")
    # Thick eight-corner turntable with a drive pedestal and four movable jaws.
    m.frustum(0.96, 0.02, 1.025, 0.20, 0.20, 0.08, pre + "dark", 20)
    ring = [
        (0.96 + x, 0.02 + y)
        for x, y in (
            (-0.35, -0.29),
            (0.35, -0.29),
            (0.41, -0.23),
            (0.41, 0.23),
            (0.35, 0.29),
            (-0.35, 0.29),
            (-0.41, 0.23),
            (-0.41, -0.23),
        )
    ]
    m.face([(x, y, 1.105) for x, y in ring[::-1]], pre + "steel")
    m.face([(x, y, 1.15) for x, y in ring], pre + "steel")
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % 8]
        m.face(
            [(x, y, 1.105), (a, b, 1.105), (a, b, 1.15), (x, y, 1.15)], pre + "steel"
        )
    for x, y in ((0.70, -0.18), (1.22, -0.18), (0.70, 0.22), (1.22, 0.22)):
        box(x - 0.055, x + 0.055, y - 0.045, y + 0.045, 1.15, 1.175, "bright")
        box(x - 0.013, x + 0.013, y - 0.012, y + 0.012, 1.175, 1.225, "dark")
    m.frustum(0.96, 0.02, 1.15, 0.025, 0.025, 0.08, pre + "dark", 8)
    # Exposed controls face +X, while CE marks remain on the broad side.
    label(
        [
            (1.381, 0.27, 0.33),
            (1.381, -0.23, 0.33),
            (1.381, -0.23, 0.88),
            (1.381, 0.27, 0.88),
        ][::-1],
        "brand",
    )
    label(
        [
            (-0.45, 0.271, 0.35),
            (-0.22, 0.271, 0.35),
            (-0.22, 0.271, 0.57),
            (-0.45, 0.271, 0.57),
        ][::-1],
        "warning",
    )
    box(1.38, 1.54, -0.28, 0.30, 0.20, 0.25, "dark")
    for y in (-0.18, -0.03, 0.12, 0.25):
        box(1.40, 1.52, y - 0.035, y + 0.035, 0.25, 0.275, "rubber")
        box(1.44, 1.49, y - 0.023, y + 0.023, 0.275, 0.28, "white")
    # Side bead-breaker assembly has an open frame and an actual pneumatic cylinder.
    box(0.01, 0.43, -0.40, -0.34, 0.16, 0.23, "dark")
    box(0.01, 0.08, -0.40, -0.34, 0.16, 0.56, "dark")
    box(0.39, 0.46, -0.40, -0.34, 0.16, 0.56, "dark")
    m.frustum(0.20, -0.31, 0.28, 0.067, 0.067, 0.30, pre + "steel", 12)
    m.frustum(0.20, -0.31, 0.58, 0.021, 0.021, 0.12, pre + "bright", 8)
    seg((0.20, -0.31, 0.70), (0.37, -0.38, 0.43), 0.025, "dark", 8)
    box(0.34, 0.49, -0.44, -0.31, 0.33, 0.43, "steel")
    # Small regulator, gauge, oil pot and two curved finite hoses.
    m.frustum(-0.03, 0.06, 0.63, 0.055, 0.055, 0.115, pre + "steel", 12)
    m.frustum(-0.03, 0.06, 0.745, 0.058, 0.058, 0.018, pre + "white", 12)
    seg((-0.10, 0.01, 0.63), (-0.10, 0.01, 0.92), 0.016, "steel", 8)
    m.ellipsoid(-0.10, 0.01, 0.94, 0.027, 0.025, 0.04, pre + "yellow", 8, 4)
    for xx in (-0.16, 0.03):
        ps = [
            (xx, 0.04, 0.94),
            (xx + 0.02, 0.05, 1.03),
            (xx + 0.08, 0.05, 1.04),
            (xx + 0.12, 0.05, 0.98),
            (xx + 0.11, 0.05, 0.84),
            (xx + 0.08, 0.05, 0.78),
        ]
        for a, b in zip(ps, ps[1:]):
            seg(a, b, 0.008, "rubber", 6)
    seg((1.32, -0.18, 1.025), (1.38, -0.18, 1.35), 0.010, "steel", 6)
    m.ellipsoid(1.38, -0.18, 1.35, 0.022, 0.022, 0.022, pre + "dark", 8, 4)
    # Replace joined cabinet end caps with the three exposed patches of their union.
    m.faces = [
        (ps, ma, uv)
        for ps, ma, uv in m.faces
        if not all(abs(p[0] - 0.48) < 1e-8 for p in ps)
    ]
    for y0, y1, z0, z1 in (
        (-0.34, 0.38, 0.63, 1.025),
        (-0.34, -0.23, 0.06, 0.63),
        (0.27, 0.38, 0.06, 0.63),
    ):
        m.face(
            [(0.48, y0, z0), (0.48, y0, z1), (0.48, y1, z1), (0.48, y1, z0)],
            pre + "paint",
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )
    if props["Facing"] == "E":
        m = m.transformed(90)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Two-cell worn blue tire changer with swing-arm tool, clamp table, pedals and pneumatic bead breaker",
    )
