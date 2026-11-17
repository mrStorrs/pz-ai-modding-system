"""Reference-shaped two-cell timber tool bench with individually modeled storage and tools."""

import json, math, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
from model_geometry import Mesh, Atlas
from mesh_clip import partition

SOURCE_HASHES = {
    "shisan_otherfurniture_88": "a78afdf386493e8ae41c087b2ef770e717135d545f213d88d0abe3d7870a6d9f",
    "shisan_otherfurniture_89": "59754277758148a0bb8c281255d5094adde62f909d61c8cd73bbccc3668dc1a1",
    "shisan_otherfurniture_90": "58bb3e30cac4c3db348442f83334b681c9c48c412da0c7efdcb1b874fd5dd1e0",
    "shisan_otherfurniture_91": "b6d49778f1d4e36e7f9b46f1e623b087b7f698d6765de77eb93ba3255554a689",
}
NAMES = tuple("shisan_otherfurniture_" + str(i) for i in (88, 89, 90, 91))
P = "tool_table_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "wood" in images:
        return
    canvases = []
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases.append(c)
    for key, idx, b, sz in [
        ("post", 0, (15, 164, 19, 206), (128, 16)),
        ("crate", 0, (34, 217, 44, 224), (96, 48)),
        ("book", 0, (77, 79, 83, 94), (48, 96)),
        ("red", 1, (59, 86, 65, 94), (64, 48)),
        ("rust", 1, (48, 222, 56, 234), (48, 72)),
    ]:
        crop = canvases[idx].crop(b)
        assert crop.getchannel("A").getextrema()[0] > 200, (key, "alpha")
        if key == "post":
            crop = crop.transpose(Image.Transpose.ROTATE_90)
        crop.putalpha(255)
        images[P + key] = crop.resize(sz)
    images[P + "post"] = ImageEnhance.Brightness(images[P + "post"]).enhance(1.18)
    images[P + "wood"] = ImageEnhance.Color(
        ImageEnhance.Brightness(images[P + "post"]).enhance(0.96)
    ).enhance(0.85)
    for key, idx, quad, size in [
        ("book", 0, (73, 76, 73, 98, 82, 94, 82, 72), (48, 96)),
        ("red", 1, (60, 83, 60, 94, 78, 102, 78, 91), (96, 48)),
    ]:
        crop = canvases[idx].transform(
            size, Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
        )
        assert crop.getchannel("A").getextrema()[0] > 200, (key, "rectified alpha")
        crop.putalpha(255)
        images[P + key] = crop
    images[P + "red_top"] = Image.new("RGBA", (8, 8), (158, 112, 111, 255))


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        axes = [j for j in range(3) if ranges[j] > 1e-8]
        a = max(axes, key=lambda j: ranges[j])
        b = next(j for j in axes if j != a)
        if k in (P + "book", P + "pages") and 2 in axes:
            a = next(j for j in axes if j != 2)
            b = 2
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


def roundbox(m, x0, x1, y0, y1, z0, z1, k, e=0.015):
    ring = [
        (x0 + e, y0),
        (x1 - e, y0),
        (x1, y0 + e),
        (x1, y1 - e),
        (x1 - e, y1),
        (x0 + e, y1),
        (x0, y1 - e),
        (x0, y0 + e),
    ]
    m.face([(x, y, z0) for x, y in ring[::-1]], k)
    m.face([(x, y, z1) for x, y in ring], k)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % 8]
        m.face(
            [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
            k,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def line(m, points, r, k, n=6):
    for a, b in zip(points, points[1:]):
        m.segment(a, b, r, k, n)


def lathe(m, x, y, z, profile, k, cap=None, n=10):
    target = m
    m = Mesh()
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / n),
                y + r * math.sin(i * math.tau / n),
                z + zz,
            )
            for i in range(n)
        ]
        for r, zz in profile
    ]
    m.face(rows[0][::-1], k)
    m.face(rows[-1], cap or k)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                cap if cap and j == len(rows) - 2 else k,
                [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
            )
    m.smooth(
        set([k, cap or k])
        & {P + "white", P + "red_cap", P + "blue_grip", P + "metal", P + "dark"}
    )
    target.add(m)


def bottle(m, x, y, z, r, h, k, cap):
    lathe(
        m,
        x,
        y,
        z,
        [
            (r, 0),
            (r, h * 0.78),
            (r * 0.55, h * 0.88),
            (r * 0.55, h * 0.95),
            (r * 0.66, h * 0.95),
            (r * 0.66, h),
        ],
        k,
        cap,
    )


def ring_vertical(m, x, y, z, r, t, k, n=8):
    part = Mesh()
    part.torus(0, 0, 0, r, t, k, n, 3)
    for ps, ma, uv in part.faces:
        m.face([(x + a, y - c, z + b) for a, b, c in ps], ma, uv)


def spanner(m, x, y, z, length, angle, k):
    t = Mesh()
    box(t, -0.010, 0.010, -length / 2 + 0.025, length / 2 - 0.025, 0, 0.010, k)
    # Open jaws at each end have real negative space.
    for sign in (-1, 1):
        yy = sign * (length / 2 - 0.024)
        box(t, -0.027, 0.027, yy - 0.010, yy + 0.010, 0, 0.010, k)
        for xx in (-0.023, 0.023):
            box(
                t,
                xx - 0.006,
                xx + 0.006,
                min(yy, yy + sign * 0.038),
                max(yy, yy + sign * 0.038),
                0,
                0.010,
                k,
            )
    m.add(t.transformed(angle, dx=x, dy=y, dz=z))


def pliers(m, x, y, z, angle, grip, steel):
    t = Mesh()
    for s in (-1, 1):
        line(
            t,
            [
                (s * 0.025, -0.105, 0.007),
                (s * 0.014, -0.025, 0.007),
                (s * 0.004, 0.012, 0.007),
            ],
            0.009,
            grip,
            6,
        )
        line(
            t,
            [
                (s * 0.004, 0.012, 0.007),
                (s * 0.022, 0.045, 0.007),
                (s * 0.016, 0.075, 0.007),
            ],
            0.007,
            steel,
            6,
        )
    t.frustum(0, 0, 0.003, 0.015, 0.015, 0.010, steel, 8)
    m.add(t.transformed(angle, dx=x, dy=y, dz=z))


def basin(m, x, y, z, r, h, k):
    profile = [
        (0, 0),
        (r * 0.4, 0),
        (r * 0.95, h),
        (r, h),
        (r * 0.88, h * 0.91),
        (r * 0.31, h * 0.13),
        (0, h * 0.13),
    ]
    n = 12
    rows = [
        [
            (
                x + rr * math.cos(i * math.tau / n),
                y + rr * math.sin(i * math.tau / n),
                z + zz,
            )
            for i in range(n)
        ]
        for rr, zz in profile
    ]
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            ps = (
                [a[i], b[q], b[i]]
                if profile[j][0] == 0
                else (
                    [a[i], a[q], b[i]]
                    if profile[j + 1][0] == 0
                    else [a[i], a[q], b[q], b[i]]
                )
            )
            m.face(ps, k)


def book(m, x, y, z, w, d, h, cover, pages):
    box(
        m,
        x - w / 2 + 0.004,
        x + w / 2 - 0.004,
        y - d / 2 + 0.003,
        y + d / 2 - 0.003,
        z + 0.005,
        z + h - 0.005,
        pages,
    )
    for xx in (x - w / 2, x + w / 2):
        box(m, xx - 0.004, xx + 0.004, y - d / 2, y + d / 2, z, z + h, cover)
    box(m, x - w / 2, x + w / 2, y - d / 2, y - d / 2 + 0.009, z, z + h, cover)


def crate(m, x, y, z, w, d, h, wood):
    box(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + 0.025, wood)
    for xx in (x - w / 2, x + w / 2):
        for yy in (y - d / 2, y + d / 2):
            box(m, xx - 0.018, xx + 0.018, yy - 0.018, yy + 0.018, z, z + h, wood)
    for zz in (z + 0.045, z + 0.155):
        for yy in (y - d / 2, y + d / 2):
            box(m, x - w / 2, x + w / 2, yy - 0.012, yy + 0.012, zz, zz + 0.10, wood)
        for xx in (x - w / 2, x + w / 2):
            box(m, xx - 0.012, xx + 0.012, y - d / 2, y + d / 2, zz, zz + 0.10, wood)


def jug(m, x, y, z, k, cap):
    roundbox(m, x - 0.15, x + 0.15, y - 0.095, y + 0.095, z, z + 0.34, k, 0.035)
    roundbox(m, x + 0.025, x + 0.14, y - 0.09, y + 0.09, z + 0.34, z + 0.47, k, 0.025)
    box(m, x - 0.12, x - 0.08, y - 0.065, y + 0.065, z + 0.34, z + 0.46, k)
    box(m, x - 0.12, x + 0.09, y - 0.065, y + 0.065, z + 0.46, z + 0.50, k)
    m.frustum(x + 0.085, y, z + 0.47, 0.035, 0.035, 0.055, k, 10)
    m.frustum(x + 0.085, y, z + 0.525, 0.037, 0.037, 0.025, cap, 10)


def shear(m, slope, base=0):
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        normals = None
        if i in m.face_normals:
            normals = []
            for nx, ny, nz in m.face_normals[i]:
                a = (nx - slope * nz, ny, nz)
                length = math.sqrt(sum(v * v for v in a))
                normals.append(tuple(v / length for v in a))
        out.face(
            [(x, y, z + base + slope * (x + 0.38)) for x, y, z in ps], k, uv, normals
        )
    return out


def whole(images, art):
    textures(images, art)
    post = P + "post"
    wood = P + "wood"
    cratewood = P + "crate"
    metal = mat(images, "metal", (151, 153, 148))
    dark = mat(images, "dark", (33, 37, 36))
    red = mat(images, "red_grip", (125, 48, 41))
    blue = mat(images, "blue_grip", (49, 58, 121))
    brown = mat(images, "handle", (171, 139, 91))
    white = mat(images, "white", (217, 218, 208))
    page = mat(images, "pages", (180, 178, 157))
    cap = mat(images, "red_cap", (113, 47, 39))
    m = Mesh()
    # Structural posts are whole-assembly supports, not duplicated per tile.
    for x in (-0.38, 0.48, 1.36):
        box(m, x - 0.035, x + 0.035, 0.34, 0.41, 0, 1.20 + 0.04 * (x + 0.38), post)
        box(m, x - 0.035, x + 0.035, -0.44, -0.37, 0, 1.25 + 0.114 * (x + 0.38), post)
    slab = Mesh()
    box(slab, -0.40, 1.40, -0.43, 0.43, 0.935, 0.975, wood)
    box(slab, -0.37, 1.37, -0.40, 0.40, 0.605, 0.635, wood)
    for y in (-0.36, 0.36):
        box(slab, -0.38, 1.38, y - 0.025, y + 0.025, 0.85, 0.935, wood)
    m.add(shear(slab, 0.04))
    # Middle storage: individually shaped wood handles, metal ferrules and brush heads.
    stored = Mesh()
    for i in range(11):
        x = -0.32 + i * 0.15
        part = Mesh()
        line(part, [(x, -0.28, 0.646), (x, 0.10, 0.658)], 0.011, brown, 6)
        box(part, x - 0.034, x + 0.034, 0.075, 0.17, 0.638, 0.668, metal)
        box(
            part,
            x - 0.037,
            x + 0.037,
            0.16,
            0.34 + 0.015 * (i % 3),
            0.635,
            0.673,
            mat(
                images,
                "bristles" + str(i % 3),
                ((169, 161, 139), (179, 166, 143), (139, 135, 119))[i % 3],
            ),
        )
        for j in range(3):
            xx = x - 0.025 + j * 0.025
            line(
                part,
                [(xx, 0.23, 0.674), (xx, 0.33 + 0.015 * (i % 3), 0.674)],
                0.002,
                mat(images, "bristle_line", (100, 94, 78)),
                4,
            )
        stored.add(
            part.transformed(
                (-1 if i % 2 else 1) * (3 + i % 3),
                dx=0.01 * (i % 2),
                dy=-0.02 * (i % 3),
            )
        )
    m.add(shear(stored, 0.04))
    # Lower open crate, blue bin, brown case, handled jug and loose cans.
    crate(m, -0.08, 0.16, 0.015, 0.65, 0.46, 0.32, cratewood)
    roundbox(
        m,
        -0.44,
        -0.08,
        -0.40,
        -0.08,
        0.01,
        0.31,
        mat(images, "bin_blue", (105, 141, 160)),
        0.025,
    )
    roundbox(
        m,
        -0.45,
        -0.07,
        -0.41,
        -0.07,
        0.31,
        0.345,
        mat(images, "bin_lid", (136, 165, 179)),
        0.025,
    )
    for x in (-0.23, -0.05):
        bottle(m, x, 0.15, 0.04, 0.036, 0.23, blue, white)
        box(m, x - 0.028, x + 0.032, 0.14, 0.20, 0.245, 0.263, white)
        box(m, x + 0.012, x + 0.028, 0.17, 0.19, 0.215, 0.255, white)
    roundbox(
        m,
        -0.29,
        -0.10,
        -0.045,
        0.13,
        0.04,
        0.22,
        mat(images, "crate_block", (142, 132, 112)),
        0.04,
    )
    roundbox(m, 0.94, 1.28, 0.10, 0.43, 0, 0.52, P + "rust", 0.025)
    m.frustum(1.10, 0.25, 0.52, 0.024, 0.024, 0.015, dark, 10)
    jug(m, 1.26, -0.25, 0, white, page)
    for x in (0.70, 0.82):
        bottle(m, x, 0.31, 0, 0.031, 0.22, metal, cap)
    for x, y in ((0.53, 0.16), (0.58, -0.11)):
        bottle(m, x, y, 0, 0.047, 0.24, mat(images, "tan_jar", (155, 131, 96)), page)
    # Upper gray shelf slopes as observed; every object shares its actual contact plane.
    upper = Mesh()
    box(
        upper,
        -0.40,
        1.44,
        -0.45,
        -0.23,
        1.25,
        1.285,
        mat(images, "shelf_gray", (113, 124, 122)),
    )
    for x in [-0.37 + i * 0.12 for i in range(16)]:
        box(upper, x - 0.004, x + 0.004, -0.45, -0.23, 1.285, 1.288, metal)
    book(upper, -0.265, -0.325, 1.285, 0.105, 0.24, 0.51, P + "book", page)
    book(upper, -0.135, -0.315, 1.285, 0.105, 0.24, 0.51, P + "book", page)
    book(upper, 1.25, -0.30, 1.285, 0.105, 0.29, 0.39, P + "book", page)
    for x in (0.015, 0.145):
        bottle(upper, x, -0.36, 1.285, 0.045, 0.43, white, cap)
    start = len(upper.faces)
    roundbox(upper, 0.60, 1.10, -0.48, -0.24, 1.285, 1.615, P + "red", 0.012)
    for j in range(start, len(upper.faces)):
        ps, k, uv = upper.faces[j]
        if all(abs(p[2] - 1.615) < 1e-8 for p in ps):
            upper.faces[j] = (ps, P + "red_top", uv)
    for z in (1.34, 1.40, 1.46):
        box(
            upper,
            0.64,
            1.06,
            -0.239,
            -0.233,
            z,
            z + 0.010,
            mat(images, "toolbox_pull", (164, 120, 115)),
        )
    box(upper, 0.601, 0.608, -0.435, -0.36, 1.43, 1.49, dark)
    for i in range(7):
        x = -0.28 + i * 0.085
        bottle(upper, x, -0.32, 1.035, 0.012, 0.19, dark, red)
        line(upper, [(x, -0.32, 1.035), (x, -0.32, 0.98)], 0.003, metal, 5)
        line(upper, [(x, -0.32, 1.225), (x, -0.32, 1.25)], 0.003, metal, 5)
    for i in range(6):
        x = 0.69 + i * 0.11
        zz = 1.04 + 0.03 * (i % 2)
        box(upper, x - 0.008, x + 0.008, -0.32, -0.303, zz + 0.025, 1.25, metal)
        ring_vertical(upper, x, -0.312, zz, 0.025, 0.006, metal, 8)
    m.add(shear(upper, 0.114))
    # Real countertop objects; original shadows/reflections are not substituted for tools.
    top = Mesh()
    z = 0.977
    bottle(top, 0.20, -0.21, z, 0.038, 0.28, dark, cap)
    lathe(top, 0, -0.17, z, [(0.046, 0), (0.046, 0.20), (0.040, 0.21)], metal, dark)
    for h in (0.03, 0.07, 0.11, 0.15):
        top.torus(0, -0.17, z + h, 0.046, 0.003, dark, 10, 3)
    basin(top, -0.27, -0.20, z, 0.07, 0.038, metal)
    basin(top, 0.03, -0.19, z, 0.065, 0.034, metal)
    # Shallow parts tray and scattered hardware.
    box(top, -0.36, -0.18, 0.045, 0.19, z, z + 0.015, metal)
    for xx in (-0.36, -0.18):
        box(top, xx - 0.006, xx + 0.006, 0.045, 0.19, z + 0.015, z + 0.030, metal)
    for yy in (0.045, 0.19):
        box(top, -0.36, -0.18, yy - 0.006, yy + 0.006, z + 0.015, z + 0.030, metal)
    for i in range(9):
        xx = -0.34 + (i % 4) * 0.038
        yy = 0.07 + (i // 4) * 0.037
        line(
            top,
            [
                (xx, yy, z + 0.018),
                (xx + 0.035, yy + 0.018 * (1 if i % 2 else -1), z + 0.018),
            ],
            0.003,
            dark,
            4,
        )
        top.frustum(xx, yy, z + 0.017, 0.007, 0.007, 0.004, metal, 6)
    # Hammer, pliers, open-jaw wrenches and hacksaw have genuine openings/shafts.
    line(top, [(0.26, -0.02, z + 0.013), (0.26, 0.26, z + 0.013)], 0.012, brown, 6)
    box(top, 0.205, 0.315, -0.035, 0.005, z + 0.001, z + 0.034, dark)
    pliers(top, 0.44, 0.10, z, 20, dark, metal)
    pliers(top, 0.64, 0.08, z, -15, red, metal)
    pliers(top, 0.83, -0.17, z, 80, blue, metal)
    for x, y, L, a in (
        (1.08, -0.15, 0.35, 35),
        (1.17, 0.02, 0.40, 60),
        (0.98, 0.18, 0.28, 35),
        (-0.05, 0.12, 0.17, 20),
        (0.08, 0.12, 0.15, -25),
    ):
        spanner(top, x, y, z + 0.001, L, a, metal)
    saw = Mesh()
    box(saw, -0.10, 0.10, -0.06, -0.04, 0, 0.018, blue)
    box(saw, -0.10, -0.08, -0.04, 0.07, 0, 0.018, blue)
    box(saw, 0.08, 0.10, -0.04, 0.07, 0, 0.018, metal)
    box(saw, -0.10, 0.10, 0.066, 0.073, 0, 0.008, metal)
    m.add(shear(saw.transformed(-15, dx=0.53, dy=-0.15, dz=z), 0.04))
    top.frustum(0.18, -0.09, z, 0.028, 0.028, 0.035, red, 10)
    m.add(shear(top, 0.04))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass every assigned original facing"
    from match_semantics import art_hash

    assert art_hash(values, image) == SOURCE_HASHES[name], ("source drift", name)
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = mesh.transformed(270, dy=1)
        cells = ((0, 0), (0, 1))
    p = dict(props)
    p["_GridCells"] = cells
    local = mesh.transformed(dx=-gx, dy=-gy)
    normal_lookup = {}
    for i, normals in local.face_normals.items():
        ps, k, uv = local.faces[i]
        for point, normal in zip(ps, normals):
            normal_lookup[k, tuple(round(v, 7) for v in point)] = normal
    part = partition(local, p)
    for i, (ps, k, uv) in enumerate(part.faces):
        keys = [(k, tuple(round(v, 7) for v in point)) for point in ps]
        if all(key in normal_lookup for key in keys):
            part.face_normals[i] = [normal_lookup[key] for key in keys]
    return (
        part,
        "Timber workbench with real hand tools, upper manuals/toolbox/driver rack and open lower cargo storage",
    )
