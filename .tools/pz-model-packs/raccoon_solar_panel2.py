"""Two-cell inclined six-by-ten solar panel with tank and open braced stand."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_furniture_4_" + str(i) for i in range(50, 54)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "solar_panel2_"
    if pre + "cells" not in images:
        if not source_art or not all(
            "shisan_furniture_4_" + str(i) in source_art for i in (50, 51, 52)
        ):
            raise ValueError(
                "Solar Panel2 needs source sprites 50/51 for its panel and 52 for its opposite tank cap"
            )
        c = Image.new("RGBA", (512, 512))
        for i, gy in ((50, 1), (51, 0)):
            v, im = source_art["shisan_furniture_4_" + str(i)]
            c.alpha_composite(im, (180 - 64 * gy + v[4], 30 + 32 * gy + v[5]))
        whole = c.crop(c.getbbox())
        # Exact six-column, ten-row artwork; exclude stand, tank and outer rim.
        tex = whole.transform(
            (192, 384),
            Image.Transform.QUAD,
            (102, 30, 6, 145, 65, 176, 160, 62),
            Image.Resampling.BICUBIC,
        )
        assert tex.getchannel("A").getextrema()[0] >= 240
        tex.putalpha(255)
        images[pre + "cells"] = tex
        tank = Image.new("RGBA", (128, 32))
        for xx in range(128):
            underside = max(0, -math.sin(xx / 127 * math.tau))
            c = tuple(
                int(v - underside * d) for v, d in zip((211, 211, 202), (24, 26, 37))
            )
            for yy in range(32):
                tank.putpixel((xx, yy), c + (255,))
        images[pre + "tank"] = tank
        full = Image.new("RGBA", (512, 512))
        for suffix, gy in ((50, 1), (51, 0)):
            v, im = source_art["shisan_furniture_4_" + str(suffix)]
            full.alpha_composite(im, (180 - 64 * gy + v[4], 30 + 32 * gy + v[5]))
        source_tank = full.crop((180, 30, 308, 286))
        for key, suffix in (
            ("observed_tank", 51),
            ("end_positive", 51),
            ("end_negative", 52),
        ):
            canvas = Image.new("RGBA", (128, 256), (211, 211, 202, 255))
            if suffix == 51:
                canvas.alpha_composite(source_tank)
            else:
                v, im = source_art["shisan_furniture_4_" + str(suffix)]
                canvas.alpha_composite(im, (v[4], v[5]))
            if key == "observed_tank":
                for yy in range(256):
                    for xx in range(128):
                        r, g, b, a = canvas.getpixel((xx, yy))
                        # Remove photographed strap paint beneath the separate retaining ring.
                        co = (xx - 82.56) / -10.816
                        si = (yy - 123.40263 - 5.408 * co) / -13.24684
                        if (g > r * 1.1 and g > b * 1.1) or 0.82 < math.hypot(
                            co, si
                        ) < 1.18:
                            canvas.putpixel((xx, yy), (205, 203, 186, 255))
            images[pre + key] = canvas
    colors = {
        "green": (38, 68, 43),
        "dark": (35, 35, 27),
        "frame": (145, 156, 147),
        "back": (128, 139, 126),
        "end": (189, 190, 171),
        "pipe": (117, 126, 114),
        "rust": (87, 67, 42),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()

    def seg(a, b, r, k, s=4):
        m.segment(a, b, r, pre + k, s)

    def plank(x0, x1, v0, v1, z0, z1, key):
        q = Mesh()
        q.box(x0, x1, v0, v1, z0, z1, pre + key)
        for ps, ma, _ in q.faces:
            span = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if span[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            uv = [
                ((p[aa] - lo[aa]) / span[aa], (p[bb] - lo[bb]) / span[bb]) for p in ps
            ]
            m.face(
                [(x, -0.15 + 1.62 * v, 1.01 - 0.93 * v + z) for x, v, z in ps], ma, uv
            )

    plank(-0.52, 0.52, 0, 1, -0.025, 0, "back")
    # The PV image is a genuine flat surface on a finite backed panel.
    ps = [
        (-0.50, -0.134, 1.006),
        (0.50, -0.134, 1.006),
        (0.50, 1.454, 0.094),
        (-0.50, 1.454, 0.094),
    ]
    m.face(ps, pre + "cells", [(0, 0), (1, 0), (1, 1), (0, 1)])
    for x0, x1 in ((-0.53, -0.505), (0.505, 0.53)):
        plank(x0, x1, -0.005, 1.005, -0.026, 0.012, "frame")
    for v0, v1 in ((-0.005, 0.012), (0.988, 1.005)):
        plank(-0.505, 0.505, v0, v1, -0.026, 0.012, "frame")
    # Rear uprights, ground rails and diagonals are open, finite structural members.
    for x in (-0.47, 0.47):
        seg((x, -0.29, 0.012), (x, 1.48, 0.012), 0.012, "green")
        seg((x, -0.29, 0.012), (x, -0.29, 1.16), 0.012, "green")
        seg((x, -0.13, 0.98), (x, 1.46, 0.065), 0.012, "green")
        seg((x, -0.29, 0.03), (x, 0.86, 0.42), 0.007, "dark")
        seg((x, -0.29, 0.90), (x, 0.86, 0.03), 0.007, "dark")
    for y, z in ((-0.29, 0.02), (-0.29, 1.08), (0.62, 0.535), (1.46, 0.045)):
        seg((-0.47, y, z), (0.47, y, z), 0.010, "green")
    # Horizontal insulated white tank, rounded ends and three green retaining straps.
    tank = Mesh()
    tank.frustum(0, 0, 0, 0.169, 0.169, 1.02, pre + "tank", 24)
    for j, (ps, k, uv) in enumerate(tank.faces):
        if j >= 2:
            u = (j - 2) / 24
            v = (j - 1) / 24
            uv = [(u, 1), (v, 1), (v, 0), (u, 0)]
        world = [(z - 0.51, x - 0.29, y + 1.165) for x, y, z in ps]
        if j >= 2:
            a, b, c = world[:3]
            ab = [b[i] - a[i] for i in range(3)]
            ac = [c[i] - a[i] for i in range(3)]
            ny = ab[2] * ac[0] - ab[0] * ac[2]
            nz = ab[0] * ac[1] - ab[1] * ac[0]
            if ny * 0.612 + nz * 0.5 > 0:
                k = pre + "observed_tank"
                uv = [
                    (
                        (64 * (x - y) + 64) / 128,
                        (224 + 32 * (x + y) - 78.383666 * z) / 256,
                    )
                    for x, y, z in world
                ]
        m.face(world, k, uv)
    for x in (-0.51, 0.51):
        cap = Mesh()
        cap.ellipsoid(x, -0.29, 1.165, 0.016, 0.168, 0.168, pre + "end", 20, 6)
        for ps, k, uv in cap.faces:
            if sum(p[0] - x for p in ps) * x > 0:
                k = pre + ("end_positive" if x > 0 else "end_negative")
                projected = ps if x > 0 else [(y, -a, z) for a, y, z in ps]
                uv = [
                    (
                        (64 * (a - b) + 64) / 128,
                        (224 + 32 * (a + b) - 78.383666 * z) / 256,
                    )
                    for a, b, z in projected
                ]
            m.face(ps, k, uv)
    for x in (-0.505, 0, 0.505):
        q = Mesh()
        q.torus(0, 0, 0, 0.172, 0.007, pre + "green", 24, 4)
        for ps, k, uv in q.faces:
            m.face([(z + x, a - 0.29, b + 1.165) for a, b, z in ps], k, uv)
    # The short pipe and tank saddle connect the vessel to the frame.
    for x in (-0.40, 0.40):
        seg((x, -0.29, 1.01), (x, -0.29, 1.06), 0.028, "green", 8)
    seg((0.525, -0.29, 1.14), (0.57, -0.22, 1.08), 0.009, "pipe", 6)
    seg((0.57, -0.22, 1.08), (0.48, -0.13, 0.97), 0.009, "pipe", 6)
    if props["Facing"] == "E":
        m = m.transformed(270)
    # Keep the feet tangent to the floor after tube cross-section construction.
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    m = m.transformed(dz=-floor)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (0, 1)) if props["Facing"] == "S" else ((0, 0), (1, 0))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Sloped six-by-ten solar panel on braced green stand with horizontal insulated white tank",
    )
