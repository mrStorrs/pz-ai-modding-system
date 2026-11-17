"""One rectangular wood-laminate table on a single post/base, split across two source cells."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_kfc_22", "shisan_kfc_23"}


def textures(images, art):
    if "kfc_table2_top" in images:
        return
    whole = Image.new("RGBA", (256, 320))
    for n in (22, 23):
        values, pixels = art[f"shisan_kfc_{n}"]
        gx = n - 22
        whole.alpha_composite(pixels, (values[4] + 64 * gx, values[5] + 32 * gx))
    p = Image.new("RGBA", (128, 64))
    for j in range(64):
        for i in range(128):
            x = -0.15 + 1.18 * i / 127
            y = -0.39 + 0.56 * j / 63
            z = 0.660
            q = whole.getpixel(
                (round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z))
            )
            if q[3] < 240:
                raise ValueError(
                    "KFC tabletop grain sampling crossed source silhouette"
                )
            p.putpixel((i, j), q[:3] + (255,))
    images["kfc_table2_top"] = p
    p = whole.crop((76, 236, 82, 239))
    if min(p.getchannel("A").getdata()) < 240:
        raise ValueError("KFC base finish sample crossed silhouette")
    p.putalpha(255)
    images["kfc_table2_base"] = p
    images["kfc_table2_edge"] = Image.new("RGBA", (8, 8), (64, 75, 78, 255))
    images["kfc_table2_post"] = Image.new("RGBA", (8, 8), (52, 61, 64, 255))


def rect_ring(x0, x1, y0, y1, z, c):
    return [
        (x0 + c, y0, z),
        (x1 - c, y0, z),
        (x1, y0 + c, z),
        (x1, y1 - c, z),
        (x1 - c, y1, z),
        (x0 + c, y1, z),
        (x0, y1 - c, z),
        (x0, y0 + c, z),
    ]


def prism(m, a, b, key):
    xs = [p[0] for p in a]
    ys = [p[1] for p in a]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    def uv(ps):
        return [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, z in ps]

    m.face(a[::-1], key, uv(a[::-1]))
    m.face(b, key, uv(b))
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def whole(images, art):
    textures(images, art)
    m = Mesh()
    # Source shows one full table, including one base and post, not two tables.
    prism(
        m,
        rect_ring(0.190, 0.590, -0.280, 0.140, 0, 0.006),
        rect_ring(0.192, 0.588, -0.278, 0.138, 0.020, 0.006),
        "kfc_table2_base",
    )
    m.box(0.378, 0.422, -0.061, -0.019, 0.020, 0.628, "kfc_table2_post")
    for i, (ps, k, uv) in enumerate(m.faces):
        if k == "kfc_table2_post":
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    prism(
        m,
        rect_ring(-0.200, 1.080, -0.440, 0.220, 0.628, 0.006),
        rect_ring(-0.200, 1.080, -0.440, 0.220, 0.646, 0.006),
        "kfc_table2_edge",
    )
    prism(
        m,
        rect_ring(-0.194, 1.074, -0.434, 0.214, 0.646, 0.006),
        rect_ring(-0.194, 1.074, -0.434, 0.214, 0.660, 0.006),
        "kfc_table2_top",
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("KFC table needs original continuous wood-grain top")
    m = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = m.transformed(dx=-gx, dy=-gy)
    return (
        partition(m, dict(props, _GridCells=[(0, 0), (1, 0)])),
        "One empty rectangular continuous wood-grain tabletop with thin gray edge, single square metal post and grounded rectangular beveled pedestal plate",
    )
