"""Two-cell metal luggage display with open racks, pale trays and actual rounded bags."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from mesh_clip import partition

NAMES = tuple("shisan_furniture_5_" + str(i) for i in (28, 29, 30, 31))
P = "backpack_shelves_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "camo" in images:
        return
    v, im = art[NAMES[1]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, b, sz in [
        ("camo", (85, 101, 94, 111), (64, 72)),
        ("brown", (33, 138, 42, 148), (64, 72)),
        ("bin", (82, 156, 90, 163), (32, 32)),
    ]:
        crop = c.crop(b)
        assert crop.getchannel("A").getextrema()[0] >= 240, (k, "source alpha")
        crop.putalpha(255)
        images[P + k] = crop.resize(sz)
    images[P + "bin"] = ImageEnhance.Brightness(images[P + "bin"]).enhance(1.14)
    badge = c.crop((97, 116, 102, 127))
    assert badge.getchannel("A").getextrema()[0] >= 240
    images[P + "backpack_patch"] = badge.resize((16, 32), Image.Resampling.BICUBIC)
    images[P + "handbag_brown"] = ImageEnhance.Brightness(images[P + "brown"]).enhance(
        1.6
    )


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


def rounded(m, x, y, z, w, d, h, k):
    # Eight-point closed outline keeps broad cloth faces and rounded shoulders.
    ring = [
        (-0.45 * w, 0),
        (0.45 * w, 0),
        (0.50 * w, 0.12 * h),
        (0.47 * w, 0.78 * h),
        (0.31 * w, h),
        (-0.31 * w, h),
        (-0.47 * w, 0.78 * h),
        (-0.50 * w, 0.12 * h),
    ]
    rows = []
    for dy, scale in ((-d / 2, 0.94), (-d * 0.32, 1), (d * 0.32, 1), (d / 2, 0.94)):
        rows.append(
            [(x + a * scale, y + dy, z + h / 2 + (b - h / 2) * scale) for a, b in ring]
        )
    m.face(rows[0], k, [(a / w + 0.5, 1 - b / h) for a, b in ring])
    m.face(rows[-1][::-1], k, [(a / w + 0.5, 1 - b / h) for a, b in ring[::-1]])
    for back, front in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face(
                [back[i], front[i], front[j], back[j]],
                k,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )


def loop(m, x, y, z, w, h, k):
    points = [
        (x - w / 2, y, z),
        (x - w * 0.45, y, z + h * 0.7),
        (x - w * 0.25, y, z + h),
        (x + w * 0.25, y, z + h),
        (x + w * 0.45, y, z + h * 0.7),
        (x + w / 2, y, z),
    ]
    for a, b in zip(points, points[1:]):
        m.segment(a, b, 0.006, k, 5)


def bag(m, x, y, z, w, d, h, k, strap, metal):
    rounded(m, x, y, z, w, d, h, k)
    rounded(m, x, y + d * 0.52, z + 0.035, w * 0.72, 0.025, h * 0.40, k)
    m.segment(
        (x - w * 0.34, y + d * 0.69, z + h * 0.46),
        (x + w * 0.34, y + d * 0.69, z + h * 0.46),
        0.003,
        metal,
        5,
    )
    for yy in (y - d * 0.36, y + d * 0.36):
        loop(m, x, yy, z + h * 0.90, w * 0.45, h * 0.32, strap)
    for xx in (x - w * 0.29, x + w * 0.29):
        box(
            m,
            xx - 0.007,
            xx + 0.007,
            y + d * 0.53,
            y + d * 0.64,
            z + 0.05,
            z + h * 0.83,
            strap,
        )


def tray(m, x0, x1, y0, y1, z, k):
    box(m, x0, x1, y0, y1, z, z + 0.018, k)
    for x in (x0, x1):
        box(m, x - 0.009, x + 0.009, y0, y1, z + 0.018, z + 0.10, k)
    box(m, x0, x1, y0, y0 + 0.018, z + 0.018, z + 0.10, k)
    box(m, x0, x1, y1 - 0.018, y1, z + 0.018, z + 0.065, k)


def whole(images, art):
    textures(images, art)
    frame = mat(images, "frame", (172, 174, 160))
    dark = mat(images, "rubber", (37, 39, 33))
    brown = P + "brown"
    camo = P + "camo"
    pale = P + "bin"
    strap = mat(images, "straps", (67, 54, 33))
    olive = mat(images, "olive", (81, 85, 63))
    metal = mat(images, "zipper", (156, 157, 139))
    orange = mat(images, "orange", (175, 77, 24))
    m = Mesh()
    for x in (-0.42, 1.0, 1.46):
        for y in (-0.30, 0.30):
            box(
                m,
                x - 0.018,
                x + 0.018,
                y - 0.018,
                y + 0.018,
                0.05,
                1.82 if x <= 1 else 1.34,
                frame,
            )
    # Open main rack: back vertical wires, rails and three sparse wire shelves.
    for x in [-0.40 + i * 0.140 for i in range(11)]:
        box(m, x - 0.006, x + 0.006, -0.306, -0.294, 0.20, 1.82, frame)
    for z in (0.20, 0.84, 1.43, 1.82):
        box(m, -0.44, 1.02, -0.316, -0.284, z - 0.012, z + 0.012, frame)
    for z in (0.20, 0.84, 1.43):
        for y in (0.30,):
            box(m, -0.44, 1.02, y - 0.012, y + 0.012, z - 0.012, z + 0.012, frame)
        for x in [-0.40 + i * 0.140 for i in range(11)]:
            box(m, x - 0.006, x + 0.006, -0.30, 0.30, z - 0.007, z + 0.007, frame)
        for x in [-0.40 + i * 0.140 for i in range(11)]:
            box(m, x - 0.006, x + 0.006, 0.294, 0.306, z, z + 0.10, frame)
        box(m, -0.44, 1.02, 0.288, 0.312, z + 0.09, z + 0.11, frame)
    for x in (-0.42, 1.0):
        for z in (0.84, 1.43):
            box(m, x - 0.013, x + 0.013, -0.30, 0.30, z - 0.013, z + 0.013, frame)
    # Narrow side tower contains three pale trays and a bright orange top board.
    for z in (0.18, 0.54, 0.90):
        tray(m, 1.02, 1.45, -0.31, 0.31, z, pale)
    box(m, 1.02, 1.45, -0.31, 0.31, 1.28, 1.305, orange)
    for x in (1.01, 1.46):
        path = [
            (x, -0.30, 1.31),
            (x, -0.30, 1.45),
            (x, -0.25, 1.50),
            (x, 0.25, 1.50),
            (x, 0.30, 1.45),
            (x, 0.30, 1.31),
        ]
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.013, frame, 8)
    # End uprights attach the wire levels to the caster frame.
    for x in (1.01, 1.46):
        for y in (-0.30, 0.30):
            box(m, x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.08, 1.32, frame)
    path = [
        (-0.43, 0.30, 0.08),
        (-0.43, 0.30, 1.48),
        (-0.43, 0.28, 1.63),
        (-0.43, 0.20, 1.72),
        (-0.43, -0.30, 1.82),
    ]
    for a, b in zip(path, path[1:]):
        m.segment(a, b, 0.016, frame, 8)
    # Bottom main bins: two loaded outer bins, one intentionally empty middle bin.
    for x in (-0.20, 0.28, 0.76):
        tray(m, x - 0.21, x + 0.21, -0.29, 0.29, 0.205, pale)
    webbing = mat(images, "military_webbing", (122, 123, 114))
    bag(m, -0.20, 0.02, 0.223, 0.29, 0.19, 0.25, camo, webbing, metal)
    bag(m, 0.76, 0.02, 0.223, 0.29, 0.19, 0.25, camo, webbing, metal)
    # Two rounded brown zip cases sit on the middle wire shelf.
    for x in (-0.12, 0.62):
        bag(m, x, 0.02, 0.847, 0.36, 0.22, 0.29, brown, strap, metal)
    # Three small handled bags line the top main shelf.
    bag(m, -0.22, 0.02, 1.437, 0.27, 0.18, 0.24, olive, strap, metal)
    for x in (0.26, 0.68):
        bag(m, x, 0.02, 1.437, 0.28, 0.18, 0.25, P + "handbag_brown", strap, metal)
    bag(m, 1.235, 0.02, 0.198, 0.30, 0.21, 0.20, brown, strap, metal)
    # Large tower backpack: finite rounded body, layered pockets, top loop and rear straps.
    bx, by, bz = 1.235, 0.0, 1.305
    rounded(m, bx, by, bz, 0.35, 0.30, 0.46, camo)
    rounded(m, bx, by + 0.16, bz + 0.04, 0.24, 0.055, 0.23, camo)
    for x in (bx - 0.075, bx + 0.075):
        rounded(m, x, by + 0.16, bz + 0.29, 0.095, 0.045, 0.12, camo)
    box(
        m,
        bx + 0.042,
        bx + 0.087,
        by + 0.189,
        by + 0.191,
        bz + 0.08,
        bz + 0.17,
        P + "backpack_patch",
    )
    cord = mat(images, "zipper_cord", (104, 45, 30))
    m.segment(
        (bx + 0.02, by + 0.187, bz + 0.26),
        (bx + 0.02, by + 0.192, bz + 0.26),
        0.003,
        cord,
        5,
    )
    m.segment(
        (bx + 0.02, by + 0.192, bz + 0.26),
        (bx + 0.045, by + 0.192, bz + 0.20),
        0.003,
        cord,
        5,
    )
    for xx in (bx - 0.12, bx + 0.12):
        rows = []
        for dy, dz in (
            (0.151, 0.05),
            (0.191, 0.09),
            (0.191, 0.25),
            (0.151, 0.28),
            (0.151, 0.41),
        ):
            rows.append(
                [
                    (xx - 0.009, by + dy - 0.004, bz + dz),
                    (xx + 0.009, by + dy - 0.004, bz + dz),
                    (xx + 0.009, by + dy + 0.004, bz + dz),
                    (xx - 0.009, by + dy + 0.004, bz + dz),
                ]
            )
        m.face(rows[0][::-1], webbing)
        m.face(rows[-1], webbing)
        for a, b in zip(rows, rows[1:]):
            for i in range(4):
                j = (i + 1) % 4
                m.face([a[i], a[j], b[j], b[i]], webbing)
        loop(m, xx, by - 0.148, bz + 0.08, 0.065, 0.31, webbing)
        box(
            m,
            xx - 0.015,
            xx + 0.015,
            by + 0.195,
            by + 0.203,
            bz + 0.17,
            bz + 0.19,
            metal,
        )
    loop(m, bx, by, bz + 0.435, 0.12, 0.08, webbing)
    for z in (bz + 0.12,):
        m.segment(
            (bx - 0.11, by + 0.190, z), (bx + 0.11, by + 0.190, z), 0.004, metal, 5
        )
    for y in (-0.30, 0.30):
        box(m, -0.44, 1.48, y - 0.018, y + 0.018, 0.065, 0.105, frame)
    for x in (-0.36, 1.40):
        box(m, x - 0.026, x + 0.026, -0.30, 0.30, 0.065, 0.105, frame)
    # Four short casters support the full rack at ground level.
    for x in (-0.36, 1.40):
        for y in (-0.25, 0.25):
            box(m, x - 0.026, x + 0.026, y - 0.022, y + 0.022, 0.04, 0.12, frame)
            w = Mesh()
            w.frustum(0, 0, -0.018, 0.043, 0.043, 0.036, dark, 10)
            for ps, k, uv in w.faces:
                m.face([(a + x, c + y, b + 0.043) for a, b, c in ps[::-1]], k, uv[::-1])
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    return m.transformed(dz=-floor)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = mesh.transformed(270, dy=1)
        cells = ((0, 0), (0, 1))
    facing = props["Facing"]
    source = Image.new("RGBA", (512, 512))
    grids = {NAMES[0]: (0, 0), NAMES[1]: (1, 0), NAMES[2]: (0, 1), NAMES[3]: (0, 0)}
    for sn in NAMES[:2] if facing == "S" else NAMES[2:]:
        v, im = source_art[sn]
        a, b = grids[sn]
        source.alpha_composite(
            im, (180 + 64 * (a - b) + v[4], 30 + 32 * (a + b) + v[5])
        )
    mesh = fit_reference(mesh, [0, 0, 512, 512, -180, -30, 512, 512], source)
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(mesh.transformed(dx=-gx, dy=-gy), p),
        "Two-cell metal luggage rack with rounded handbags, cases and backpack, open wire shelves and pale bins",
    )
