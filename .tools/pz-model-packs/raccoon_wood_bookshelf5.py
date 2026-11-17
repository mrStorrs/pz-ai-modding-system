"""Empty two-tier inclined wooden literature rack, assembled before grid partition."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from mesh_clip import partition

NAMES = {"shisan_furniture_5_" + str(i) for i in range(12, 16)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "wood_bookshelf5_"
    if pre + "wood" not in images:
        if not source_art or not all(
            "shisan_furniture_5_" + str(i) in source_art for i in (12, 13)
        ):
            raise ValueError(
                "Bookshelf5 needs source_art12/13 for original whole-width wood finish"
            )
        c = Image.new("RGBA", (512, 512))
        for i, gx in ((12, 0), (13, 1)):
            v, im = source_art["shisan_furniture_5_" + str(i)]
            c.alpha_composite(im, (180 + 64 * gx + v[4], 30 + 32 * gx + v[5]))
        whole = c.crop(c.getbbox())
        wood = whole.transform(
            (256, 96),
            Image.Transform.QUAD,
            (23, 23, 8, 50, 123, 107, 138, 80),
            Image.Resampling.BICUBIC,
        )
        assert wood.getchannel("A").getextrema()[0] >= 240
        wood.putalpha(255)
        images[pre + "wood"] = ImageEnhance.Brightness(wood).enhance(1.18)
        images[pre + "recess"] = ImageEnhance.Brightness(wood).enhance(0.30)
        side = whole.transform(
            (48, 192),
            Image.Transform.QUAD,
            (146, 92, 146, 188, 154, 184, 154, 85),
            Image.Resampling.BICUBIC,
        )
        assert side.getchannel("A").getextrema()[0] >= 240
        side.putalpha(255)
        images[pre + "side"] = ImageEnhance.Brightness(side).enhance(1.18)
        images[pre + "edge"] = Image.new("RGBA", (8, 8), (154, 129, 75, 255))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, key="wood"):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + key)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            sp = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if sp[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / sp[aa], 1 - (p[bb] - lo[bb]) / sp[bb])
                    for p in ps
                ],
            )

    def incline(zback, zfront):
        q = Mesh()
        q.box(-0.425, 1.495, 0, 1, -0.030, 0, pre + "wood")
        for ps, k, _ in q.faces:
            sp = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if sp[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            uv = [((p[aa] - lo[aa]) / sp[aa], (p[bb] - lo[bb]) / sp[bb]) for p in ps]
            k = pre + "recess" if all(abs(p[2] + 0.030) < 1e-9 for p in ps) else k
            m.face(
                [
                    (x, -0.375 + 0.475 * v, zback + (zfront - zback) * v + z)
                    for x, v, z in ps
                ],
                k,
                uv,
            )

    def end(x0, x1, ring):
        uv = [((y + 0.43) / 0.56, 1 - z / 1.61) for y, z in ring]
        m.face([(x0, y, z) for y, z in ring[::-1]], pre + "side", uv[::-1])
        m.face([(x1, y, z) for y, z in ring], pre + "side", uv)
        for j, (y, z) in enumerate(ring):
            a, b = ring[(j + 1) % len(ring)]
            m.face(
                [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
                pre + "edge",
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )

    # Continuous rear panel, two open sloping trays and their retaining lips.
    box(-0.425, 1.495, -0.430, -0.400, 0, 1.60)
    for i, (ps, k, uv) in enumerate(m.faces):
        if all(abs(p[1] + 0.400) < 1e-9 for p in ps):
            m.faces[i] = (ps, pre + "recess", uv)
    incline(1.535, 1.10)
    incline(0.88, 0.45)
    box(-0.425, 1.495, 0.100, 0.135, 1.075, 1.165)
    box(-0.425, 1.495, 0.100, 0.135, 0.425, 0.525)
    box(-0.425, 1.495, 0.100, 0.135, 0, 0.425)
    box(-0.425, 1.495, -0.420, -0.350, 1.535, 1.61)
    box(-0.425, 1.495, -0.400, -0.355, 0.86, 0.93, "edge")
    for x0, x1 in ((-0.455, -0.425), (1.495, 1.525)):
        # Independent convex cheeks leave the characteristic opening between tiers.
        end(x0, x1, [(-0.430, 0), (0.135, 0), (0.135, 0.525), (-0.430, 0.96)])
        end(x0, x1, [(-0.430, 1.25), (0.135, 1.075), (0.135, 1.165), (-0.430, 1.61)])
        box(x0, x1, -0.430, -0.360, 0.90, 1.60, "side")
    # Fascia and lower retaining lip form one solid with no internal shared cap.
    m.faces = [
        (ps, k, uv)
        for ps, k, uv in m.faces
        if not all(abs(p[2] - 0.425) < 1e-8 for p in ps)
    ]
    if props["Facing"] == "E":
        m = m.transformed(270, dy=1.0)
    facing = props["Facing"]
    source = Image.new("RGBA", (512, 512))
    for source_name in sorted(NAMES):
        if (source_name.endswith(("_12", "_13"))) != (facing == "S"):
            continue
        v, im = source_art[source_name]
        index = int(source_name.rsplit("_", 1)[1])
        gx, gy = (index - 12, 0) if facing == "S" else (0, 15 - index)
        source.alpha_composite(
            im, (180 + 64 * (gx - gy) + v[4], 30 + 32 * (gx + gy) + v[5])
        )
    m = fit_reference(m, [0, 0, 512, 512, -180, -30, 512, 512], source)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Empty honey-wood two-tier inclined literature display with retaining lips and open tier gap",
    )
