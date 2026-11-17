"""Two-cell rusted graffiti dumpster with separate lids and a torn open end."""

from PIL import Image, ImageDraw, ImageStat
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_2_{i}" for i in (72, 73, 74, 75)}


def color(images, name, rgb):
    key = "raccoon_slums_bin_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(mesh, *args):
    start = len(mesh.faces)
    mesh.box(*args)
    for i in range(start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        mesh.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    if "raccoon_slums_bin_source" in images:
        return
    im = Image.new("RGBA", (256, 320), (66, 67, 56, 255))
    for i in (72, 73):
        v, p = art[f"shisan_furniture_2_{i}"]
        g = i - 72
        im.alpha_composite(p, (v[4] + 64 * g, v[5] + 32 * g))
    images["raccoon_slums_bin_source"] = im
    v, p = art["shisan_furniture_2_73"]
    side = Image.new("RGBA", (128, 256), (49, 60, 49, 255))
    side.alpha_composite(p, (v[4], v[5]))
    images["raccoon_slums_bin_side"] = side
    # Small unobstructed source patches supply matching concealed finishes.
    images["raccoon_slums_bin_finish"] = Image.new("RGBA", (16, 16), (48, 64, 48, 255))
    east = Image.new("RGBA", (320, 320), (48, 64, 48, 255))
    for i, gy in ((75, 0), (74, 1)):
        v, p = art[f"shisan_furniture_2_{i}"]
        east.alpha_composite(p, (64 + v[4] - 64 * gy, v[5] + 32 * gy))
    images["raccoon_slums_bin_source_e"] = east
    v, p = art["shisan_furniture_2_74"]
    eastside = Image.new("RGBA", (128, 256), (48, 64, 48, 255))
    eastside.alpha_composite(p, (v[4], v[5]))
    images["raccoon_slums_bin_side_e"] = eastside


def artface(mesh, points, key, images, side=False):
    w, h = images[key].size
    uv = []
    for x, y, z in points:
        if side:
            x = 0.45
        uv.append(
            (
                max(0, min(1, (64 * (x - y) + 64) / w)),
                max(0, min(1, (224 + 32 * (x + y) - 78.383666 * z) / h)),
            )
        )
    mesh.face(points, key, uv)


def slab(mesh, x0, x1, ring, key, images=None, art=False):
    # Convex Y/Z sections provide actual thickness on every torn metal fragment.
    left = [(x0, y, z) for y, z in reversed(ring)]
    right = [(x1, y, z) for y, z in ring]
    mesh.face(left, key, [(0, 0)] * len(left))
    if art:
        artface(mesh, right, "raccoon_slums_bin_side", images, True)
    else:
        mesh.face(right, key, [(0, 0)] * len(right))
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        mesh.face(
            [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def whole(images, art):
    textures(images, art)
    m = Mesh()
    c = {
        k: color(images, k, rgb)
        for k, rgb in {
            "rust": (111, 68, 38),
            "edge": (81, 60, 39),
            "dark": (27, 31, 25),
            "green": (47, 67, 48),
            "metal": (80, 78, 66),
            "inside": (44, 53, 43),
        }.items()
    }
    finish = "raccoon_slums_bin_finish"
    box(m, -0.48, 1.48, -0.38, 0.50, 0, 0.115, c["rust"])
    box(m, -0.445, 1.445, -0.345, 0.465, 0.115, 0.145, c["inside"])
    box(m, -0.45, 1.45, -0.36, -0.33, 0.115, 1.205, finish)
    box(m, -0.45, 1.45, 0.445, 0.47, 0.115, 1.005, finish)
    # Use original graffiti only on the long front panels, leaving volume geometric.
    for x0, x1 in ((-0.418, 0.475), (0.525, 1.418)):
        artface(
            m,
            [
                (x1, 0.471, 0.15),
                (x0, 0.471, 0.15),
                (x0, 0.471, 0.985),
                (x1, 0.471, 0.985),
            ],
            "raccoon_slums_bin_source",
            images,
        )
    slab(
        m,
        -0.45,
        -0.425,
        [(-0.36, 0.115), (0.47, 0.115), (0.47, 1.005), (-0.36, 1.205)],
        finish,
    )
    # Four solid remnants leave actual holes through the destroyed right end.
    slab(
        m,
        1.425,
        1.45,
        [(-0.36, 0.115), (0.47, 0.115), (0.47, 0.31), (-0.36, 0.31)],
        c["rust"],
        images,
        True,
    )
    slab(
        m,
        1.425,
        1.45,
        [(-0.36, 0.31), (-0.16, 0.31), (-0.09, 0.43), (-0.36, 0.57)],
        c["rust"],
        images,
        True,
    )
    slab(
        m,
        1.425,
        1.45,
        [(0.18, 0.31), (0.47, 0.31), (0.47, 0.66), (0.32, 0.56)],
        c["rust"],
        images,
        True,
    )
    slab(
        m,
        1.425,
        1.45,
        [(-0.36, 0.72), (-0.09, 0.88), (-0.36, 1.205)],
        c["rust"],
        images,
        True,
    )
    # Bent central flap is displaced from the end frame with finite edge faces.
    slab(
        m,
        1.46,
        1.49,
        [(-0.04, 0.57), (0.22, 0.70), (0.36, 0.93), (0.09, 1.06)],
        c["rust"],
        images,
        True,
    )
    for y in (-0.36, 0.47):
        for x in (-0.45, 1.45):
            box(
                m,
                x - 0.016,
                x + 0.016,
                y - 0.016,
                y + 0.016,
                0.115,
                1.205 if y < 0 else 1.005,
                c["rust"],
            )
    for x in (-0.44, 0.50, 1.44):
        box(m, x - 0.014, x + 0.014, 0.472, 0.488, 0.13, 1.005, c["rust"])
    box(m, -0.46, 1.46, 0.465, 0.49, 0.115, 0.145, c["edge"])
    box(m, -0.46, 1.46, 0.465, 0.49, 0.988, 1.016, c["edge"])
    m.segment((1.443, -0.34, 0.2), (1.443, 0.41, 0.83), 0.013, c["edge"], 5)
    m.segment((1.443, -0.32, 1.15), (1.443, 0.42, 0.29), 0.012, c["rust"], 5)

    # Each lid is a closed sloped steel plate; source graphics map only its top.
    def roof(y):
        return 1.205 - (y + 0.36) * 0.20 / 0.83

    for x0, x1 in ((-0.43, 0.475), (0.525, 1.43)):
        p = Mesh()
        box(p, x0, x1, -0.18, 0.455, -0.024, 0, c["metal"])
        for ps, key, uv in p.faces:
            ps = [(x, y, z + roof(y) + 0.018) for x, y, z in ps]
            if all(abs(z - roof(y) - 0.018) < 1e-7 for x, y, z in ps):
                artface(m, ps, "raccoon_slums_bin_source", images)
            else:
                m.face(ps, key, uv)
        for x in (x0 + 0.17, x1 - 0.17):
            y = -0.17
            box(
                m,
                x - 0.035,
                x + 0.035,
                y - 0.075,
                y + 0.06,
                roof(y) + 0.021,
                roof(y) + 0.035,
                c["edge"],
            )
        hx = (x0 + x1) / 2
        for x in (hx - 0.09, hx + 0.09):
            m.segment(
                (x, 0.34, roof(0.34) + 0.02),
                (x, 0.34, roof(0.34) + 0.065),
                0.009,
                c["edge"],
                6,
            )
        m.segment(
            (hx - 0.09, 0.34, roof(0.34) + 0.065),
            (hx + 0.09, 0.34, roof(0.34) + 0.065),
            0.011,
            c["rust"],
            6,
        )
    # Narrow back ridge is divided like the two lid sections.
    for x0, x1 in ((-0.46, 0.49), (0.51, 1.46)):
        p = Mesh()
        box(p, x0, x1, -0.38, -0.18, -0.018, 0, c["green"])
        for ps, key, uv in p.faces:
            m.face([(x, y, z + roof(y) + 0.025) for x, y, z in ps], key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("SlumsBin1 requires original source graphics")
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if props["Facing"] == "S":
        cells = [(0, 0), (1, 0)]
        mesh = mesh.transformed(dx=-gx)
    else:
        cells = [(0, 0), (0, 1)]
        reflected = Mesh()
        for ps, key, uv in mesh.faces:
            # E artwork places the torn end on the opposite canonical end.
            ps = [(1 - x, y, z) for x, y, z in reversed(ps)]
            uv = uv[::-1]
            world = [(y, 1 - x, z) for x, y, z in ps]
            if key == "raccoon_slums_bin_source":
                key = "raccoon_slums_bin_source_e"
                uv = [
                    (
                        (64 * (x - y) + 128) / 320,
                        (224 + 32 * (x + y) - 78.383666 * z) / 320,
                    )
                    for x, y, z in world
                ]
            elif key == "raccoon_slums_bin_side":
                key = "raccoon_slums_bin_side_e"
                uv = [
                    (
                        (64 * (x - 0.45) + 64) / 128,
                        (224 + 32 * (x + 0.45) - 78.383666 * z) / 256,
                    )
                    for x, y, z in world
                ]
            reflected.face(
                ps, key, [(max(0, min(1, u)), max(0, min(1, v))) for u, v in uv]
            )
        mesh = reflected.transformed(270, dy=1).transformed(dy=-gy)
    return (
        partition(mesh, dict(props, _GridCells=cells)),
        "Two-cell rusted green graffiti dumpster with two sloped lids, handles, hinges and torn open end panels",
    )
