"""Two-cell market trestle table carrying bread, preserves, cheese and corn."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = tuple("shisan_furniture_3_" + str(i) for i in (8, 9, 10, 11))
P = "vegetable_rack2_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "wood" in images:
        return
    v, im = art[NAMES[1]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, b, size in [
        ("wood", (99, 145, 111, 151), (96, 32)),
        ("wicker", (63, 194, 74, 202), (64, 48)),
        ("cheese", (53, 159, 62, 165), (32, 24)),
        ("curd", (49, 143, 64, 151), (48, 32)),
    ]:
        im = c.crop(b)
        assert im.getchannel("A").getextrema()[0] > 200, (k, "crop alpha")
        im.putalpha(255)
        images[P + k] = im.resize(size)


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


def basket(m, x, y, z, w, d, h, k, edge):
    box(m, x - w * 0.45, x + w * 0.45, y - d * 0.45, y + d * 0.45, z, z + 0.025, k)
    for xx in (x - w / 2, x + w / 2):
        box(m, xx - 0.012, xx + 0.012, y - d / 2, y + d / 2, z, z + h, k)
    for yy in (y - d / 2, y + d / 2):
        box(m, x - w / 2, x + w / 2, yy - 0.012, yy + 0.012, z, z + h, k)
    for zz in (z + h * 0.3, z + h * 0.65, z + h):
        for yy in (y - d / 2, y + d / 2):
            box(
                m,
                x - w / 2 - 0.012,
                x + w / 2 + 0.012,
                yy - 0.014,
                yy + 0.014,
                zz - 0.006,
                zz + 0.006,
                edge,
            )
        for xx in (x - w / 2, x + w / 2):
            box(
                m,
                xx - 0.014,
                xx + 0.014,
                y - d / 2,
                y + d / 2,
                zz - 0.006,
                zz + 0.006,
                edge,
            )


def whole(images, art):
    textures(images, art)
    wood = P + "wood"
    wicker = P + "wicker"
    edge = mat(images, "wicker_edge", (102, 66, 29))
    metal = mat(images, "tray_metal", (131, 133, 118))
    amber = mat(images, "amber_preserves", (151, 103, 31))
    silver = mat(images, "jar_lid_silver", (191, 194, 181))
    yellow = mat(images, "jar_lid_gold", (191, 137, 34))
    bread = mat(images, "bread_crust", (180, 141, 78))
    crumb = mat(images, "bread_score", (225, 201, 149))
    green = mat(images, "husk", (59, 104, 28))
    corn = mat(images, "corn", (197, 174, 56))
    sack = mat(images, "sack", (170, 145, 94))
    cloth = mat(images, "cloth", (184, 177, 154))
    dark = mat(images, "dark", (33, 36, 30))
    m = Mesh()
    # Three A trestles and one lower shelf support a continuous two-cell top.
    for board in range(6):
        y = -0.42 + board * 0.14
        box(m, -0.46, 1.46, y, y + 0.137, 1.02, 1.065, wood)
    box(m, -0.39, 1.39, -0.34, 0.34, 0.20, 0.245, wood)
    for x in (-0.32, 0.50, 1.32):
        for sign in (-1, 1):
            m.segment((x, sign * 0.43, 0.025), (x, sign * 0.27, 1.02), 0.048, wood, 4)
        box(m, x - 0.045, x + 0.045, -0.44, 0.44, 0.27, 0.335, wood)
    for y in (-0.28, 0.28):
        box(m, -0.36, 1.36, y - 0.025, y + 0.025, 0.92, 0.98, wood)
    # Left rear basket holds separately formed scored loaves.
    basket_start = len(m.faces)
    basket(m, -0.18, -0.17, 1.07, 0.44, 0.34, 0.11, wicker, edge)
    for i in range(2):
        x = -0.29 + i * 0.22
        m.ellipsoid(x, -0.17, 1.215, 0.095, 0.14, 0.060, bread, 8, 4)
        for y in (-0.245, -0.17, -0.095):
            m.segment(
                (x - 0.055, y - 0.015, 1.265),
                (x + 0.055, y + 0.015, 1.265),
                0.005,
                crumb,
                5,
            )
    angle = math.radians(23)
    for index in range(basket_start, len(m.faces)):
        ps, k, uv = m.faces[index]
        m.faces[index] = (
            [
                (
                    x,
                    0.03 + (y - 0.03) * math.cos(angle) + (z - 1.07) * math.sin(angle),
                    1.07 - (y - 0.03) * math.sin(angle) + (z - 1.07) * math.cos(angle),
                )
                for x, y, z in ps
            ],
            k,
            uv,
        )
    # Four capped amber preserves stand inside the middle rectangular basket.
    basket(m, 0.48, -0.14, 1.07, 0.58, 0.34, 0.13, wicker, edge)
    for x in (0.32, 0.61):
        for y in (-0.23, -0.055):
            m.frustum(x, y, 1.09, 0.061, 0.061, 0.14, amber, 10)
            m.frustum(
                x, y, 1.23, 0.066, 0.066, 0.025, silver if x > 0.4 else yellow, 10
            )
            box(m, x - 0.033, x + 0.033, y + 0.055, y + 0.062, 1.13, 1.19, cloth)
    # Round metal tray carries three smaller preserves and a round baked loaf.
    m.frustum(-0.19, 0.22, 1.068, 0.205, 0.205, 0.018, metal, 16)
    for x, y in ((-0.31, 0.23), (-0.21, 0.32), (-0.08, 0.29)):
        m.frustum(x, y, 1.086, 0.039, 0.039, 0.11, amber, 8)
        m.frustum(x, y, 1.196, 0.043, 0.043, 0.018, yellow, 8)
    m.ellipsoid(-0.12, 0.14, 1.14, 0.10, 0.075, 0.055, bread, 10, 4)
    # Right-hand cheese wheel has its characteristic pale curd top and dark utensil.
    m.frustum(1.08, 0.15, 1.067, 0.19, 0.19, 0.21, P + "cheese", 20)
    m.frustum(1.08, 0.15, 1.277, 0.184, 0.184, 0.006, P + "curd", 20)
    box(m, 1.035, 1.055, -0.005, 0.10, 1.28, 1.32, dark)
    box(m, 1.041, 1.049, 0.10, 0.23, 1.281, 1.296, metal)
    # Sacks beneath the left/middle top have irregular gathered cloth upper shoulders.
    for x, y, r, h in (
        (-0.15, -0.05, 0.15, 0.42),
        (0.27, -0.04, 0.14, 0.38),
        (0.57, -0.10, 0.13, 0.43),
    ):
        m.frustum(x, y, 0.246, r * 0.83, r, h * 0.70, sack, 10)
        m.frustum(x, y, 0.246 + h * 0.70, r, r * 0.72, h * 0.25, cloth, 10)
        m.frustum(x, y, 0.246 + h * 0.95, r * 0.72, r * 0.32, h * 0.05, cloth, 10)
    # Staved round basket of real yellow ears and pointed green husks.
    bx, by, bz = 1.08, 0.03, 0.247
    m.frustum(bx, by, bz, 0.17, 0.21, 0.35, wicker, 16)
    for dz in (0.035, 0.12, 0.22, 0.33):
        m.torus(bx, by, bz + dz, 0.17 + 0.04 * dz / 0.35, 0.009, edge, 16, 4)
    for i in range(7):
        a = i * math.tau / 7
        xx = bx + 0.13 * math.cos(a)
        yy = by + 0.13 * math.sin(a)
        zz = 0.67 + 0.03 * (i % 3)
        m.ellipsoid(xx, yy, zz, 0.037, 0.037, 0.12, corn, 8, 4)
        for off in (-0.045, 0.045):
            # Small closed tapered leaves rise around the base of each ear.
            m.frustum(xx + off * 0.5, yy, 0.53, 0.027, 0.004, 0.20, green, 5)
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    return m.transformed(dz=-floor)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass every assigned source art"
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if props["Facing"] == "E":
        mesh = mesh.transformed(90)
        cells = ((0, 0), (0, 1))
    else:
        cells = ((0, 0), (1, 0))
    local = mesh.transformed(dx=-gx, dy=-gy)
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(local, p),
        "Two-cell market trestle table with modeled bread, jar preserves, cheese wheel, sacks and basket of corn",
    )
