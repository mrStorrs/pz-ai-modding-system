"""Offline source-faithful conference lectern for the Raccoon City pack."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "conference_platform_"
ATTRIBUTION_FILES = ()


def texture(images, variant, key, image, box, fallback, gain=1.0):
    name = PREFIX + variant + "_" + key
    if key in ("wood", "wood_top", "wood_dark"):
        gain *= 1.10
    if name not in images:
        x0, y0, x1, y1 = box
        crop = image.crop((x0, y0, x1, y1)).convert("RGBA")
        if crop.width < 1 or crop.height < 1:
            crop = Image.new("RGBA", (4, 4), fallback + (255,))
        if crop.getbbox() is None:
            crop = Image.new("RGBA", (4, 4), fallback + (255,))
        crop = crop.resize((16, 16), Image.Resampling.BILINEAR)
        crop = Image.eval(crop, lambda v: min(255, round(v * gain)))
        if key == "gold":
            crop = Image.new("RGBA", (16, 16), (142, 112, 39, 255))
        elif key in ("black", "screen"):
            crop = Image.new("RGBA", (16, 16), (10, 18, 42, 255))
        elif key == "wood":
            crop = Image.eval(crop, lambda v: min(255, round(v * 0.9)))
        elif key == "wood_top":
            crop = Image.eval(crop, lambda v: min(255, round(v * 0.95)))
        elif key == "wood_dark":
            crop = Image.eval(crop, lambda v: min(255, round(v * 1.0)))
        images[name] = crop
    return name


def cube(mesh, x0, x1, y0, y1, z0, z1, material):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for pts, uv in faces:
        mesh.face(pts, material, uv)


def face_quad(mesh, pts, material):
    mesh.face(pts, material, [(0, 0), (1, 0), (1, 1), (0, 1)])


def sloped_box(mesh, x0, x1, y0, y1, zfront, zback, thickness, topmat, sidemat):
    # A closed, pitched tabletop; high edge is at the rear (+Y).
    ring = [(x0, y0, zfront), (x1, y0, zfront), (x1, y1, zback), (x0, y1, zback)]
    low = [(x, y, z - thickness) for x, y, z in ring]
    mesh.face(ring, topmat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face(list(reversed(low)), sidemat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [ring[i], low[i], low[j], ring[j]],
            sidemat,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def rod(mesh, a, b, r, mat, sides=8):
    mesh.segment(a, b, r, mat, sides)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ("shisan_rpd6_88", "shisan_rpd6_89"):
        return None
    # Pixel crops come only from wood-only portions of the exact source facing.
    metal_image = source_art["shisan_rpd6_88"][1]
    wood = texture(images, name, "wood", image, (27, 40, 33, 47), (105, 47, 25))
    woodtop = texture(images, name, "wood_top", image, (9, 39, 24, 43), (112, 53, 29))
    darkwood = texture(images, name, "wood_dark", image, (12, 56, 22, 67), (62, 27, 17))
    gold = texture(
        images, name, "gold", image, (42, 62, 48, 76), (150, 118, 42), gain=1.0
    )
    steel = texture(
        images, name, "steel", metal_image, (23, 25, 30, 29), (145, 143, 128), gain=1.15
    )
    keyboard = texture(
        images,
        name,
        "keyboard",
        metal_image,
        (23, 25, 30, 29),
        (101, 103, 99),
        gain=1.10,
    )
    screen = texture(
        images, name, "screen", image, (27, 6, 32, 14), (11, 20, 43), gain=0.35
    )
    black = texture(
        images, name, "black", image, (27, 6, 32, 14), (13, 19, 34), gain=0.35
    )
    silver = texture(
        images,
        name,
        "silver",
        metal_image,
        (38, 34, 41, 38),
        (174, 173, 158),
        gain=1.05,
    )
    m = Mesh()

    # Wide plinth and narrow vertical cabinet rise from the floor.
    cube(m, -0.39, 0.39, -0.32, 0.32, 0.00, 0.075, darkwood)
    cube(m, -0.36, 0.36, -0.29, 0.29, 0.075, 0.13, wood)
    # Cabinet side walls and back surround a real front-side cubby opening.
    cube(m, -0.281, 0.281, -0.23, -0.189, 0.13, 0.80, darkwood)  # rear wall
    cube(m, -0.32, -0.27, -0.19, 0.24, 0.13, 0.80, wood)
    cube(m, 0.27, 0.32, -0.19, 0.24, 0.13, 0.80, wood)
    cube(m, -0.28, 0.28, -0.19, 0.24, 0.13, 0.18, wood)
    cube(m, -0.28, 0.28, -0.19, 0.24, 0.75, 0.80, wood)
    # Shelf at the middle is a genuine horizontal support inside the opening.
    cube(m, -0.27, 0.27, -0.17, 0.23, 0.43, 0.46, darkwood)
    # Shadowed inside rear and side are separate, visible surfaces, not a painted hole.
    cube(m, -0.245, 0.245, -0.24, -0.225, 0.18, 0.75, darkwood)
    # Raised trim on the open face edges and shelf fronts.
    cube(m, -0.30, -0.27, 0.17, 0.205, 0.13, 0.80, woodtop)
    cube(m, 0.27, 0.30, 0.17, 0.205, 0.13, 0.80, woodtop)
    cube(m, -0.28, 0.28, 0.17, 0.205, 0.43, 0.46, woodtop)

    # Perpendicular door face on the right side: inset wood panel and brass frame.
    # The panel sits flush on the +X face and the narrow gold rails outline it.
    cube(m, 0.318, 0.326, -0.105, 0.17, 0.22, 0.70, darkwood)
    cube(m, 0.326, 0.332, -0.085, 0.15, 0.24, 0.68, gold)
    cube(m, 0.332, 0.336, -0.068, 0.133, 0.258, 0.662, wood)
    cube(m, 0.3355, 0.341, -0.054, -0.037, 0.42, 0.465, gold)  # small pull

    # A solid sloped crown joins the cabinet top to the underside of the pitched desk.
    # Its top follows the desk underside exactly; the bottom embeds 0.01 into the cabinet.
    y0, y1 = -0.22, 0.24
    z0 = 0.79
    zf = 0.92 + 0.18 * (y0 + 0.37) / 0.76 - 0.13
    zb = 0.92 + 0.18 * (y1 + 0.37) / 0.76 - 0.13
    zf -= 0.5 * y0 - 0.005
    zb -= 0.5 * y1 - 0.005
    ring = [(y0, z0), (y1, z0), (y1, zb), (y0, zf)]
    x0, x1 = -0.30, 0.30

    def wedge_face(points, normal):
        a, b, c = points[:3]
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        if sum(n[i] * normal[i] for i in range(3)) < 0:
            points = list(reversed(points))
        m.face(points, wood, [(0, 0), (1, 0), (1, 1), (0, 1)])

    wedge_face([(x0, y, z) for y, z in ring], (-1, 0, 0))
    wedge_face([(x1, y, z) for y, z in ring], (1, 0, 0))
    for i, (yy, zz) in enumerate(ring):
        yn, zn = ring[(i + 1) % len(ring)]
        p = [(x0, yy, zz), (x1, yy, zz), (x1, yn, zn), (x0, yn, zn)]
        wedge_face(p, (0, zn - zz, yy - yn))

    # Pitched desktop rests directly on the cabinet top; front fascia and raised rim.
    upper_start = len(m.faces)
    sloped_box(m, -0.43, 0.43, -0.37, 0.39, 0.92, 1.10, 0.13, woodtop, wood)
    # Upper work surface inset is a second thin slab that follows the same pitch.
    sloped_box(m, -0.405, 0.405, -0.345, 0.365, 0.933, 1.113, 0.018, wood, wood)
    # Raised side lips and back rail follow the sloped perimeter, leaving front accessible.
    for x in (-0.397, 0.397):
        rod(m, (x, -0.33, 0.948), (x, 0.35, 1.123), 0.022, woodtop, 6)
    rod(m, (-0.397, -0.33, 0.948), (0.397, -0.33, 0.948), 0.022, woodtop, 6)
    # The keyboard faces the cubby side; its underside follows the worktop pitch.
    laptop = Mesh()
    laptop.box(-0.18, 0.18, -0.17, 0.19, 0.02, 0.045, steel)
    laptop.box(-0.155, 0.155, -0.11, 0.105, 0.0445, 0.049, keyboard)
    for ix in range(9):
        for iy in range(4):
            x = -0.135 + ix * 0.033
            y = -0.085 + iy * 0.043
            laptop.box(x, x + 0.019, y, y + 0.015, 0.0485, 0.052, keyboard)
    laptop.box(-0.055, 0.055, -0.155, -0.12, 0.0445, 0.049, keyboard)
    lid = Mesh()
    lid.box(-0.17, 0.17, 0.17, 0.188, 0.04, 0.255, steel)
    lid.box(-0.145, 0.145, 0.167, 0.171, 0.065, 0.235, black)
    for ps, mat, uv in lid.faces:
        laptop.face([(x, y + (z - 0.04) * 0.09, z) for x, y, z in ps], mat, uv)
    rod(laptop, (-0.14, 0.17, 0.04), (0.14, 0.17, 0.04), 0.009, steel, 8)
    angle = math.atan2(0.18, 0.71)
    c = math.cos(angle)
    sn = math.sin(angle)
    ox, oy = (-0.24 if props.get("Facing") == "E" else -0.04), 0.13
    oz = 0.933 + 0.18 * (oy + 0.345) / 0.71 - 0.02 / c - 0.0002
    for ps, mat, uv in laptop.faces:
        m.face(
            [(ox - x, oy - y * c - z * sn, oz - y * sn + z * c) for x, y, z in ps],
            mat,
            uv,
        )

    # Desk microphone: weighted circular base, vertical stem, head, and short boom.
    mic_start = len(m.faces)
    micx, micy = 0.23, -0.06
    m.frustum(micx, micy, 1.0064, 0.075, 0.068, 0.018, silver, 12)
    m.ellipsoid(micx, micy, 1.0314, 0.068, 0.062, 0.012, steel, 12, 4)
    rod(m, (micx, micy, 1.0424), (micx, micy, 1.1124), 0.008, steel, 8)
    rod(m, (micx, micy, 1.1024), (micx - 0.045, micy, 1.1224), 0.007, steel, 8)
    m.ellipsoid(micx - 0.05, micy, 1.1324, 0.020, 0.020, 0.026, silver, 10, 4)

    for fi in range(mic_start, len(m.faces)):
        ps, mat, uv = m.faces[fi]
        m.faces[fi] = (
            [(x, y + 0.23, z - 0.02 + 0.18 * 0.23 / 0.71) for x, y, z in ps],
            mat,
            uv,
        )

    for fi in range(upper_start, len(m.faces)):
        ps, mat, uv = m.faces[fi]
        m.faces[fi] = ([(x, y, z - 0.5 * y + 0.005) for x, y, z in ps], mat, uv)

    facing = props.get("Facing", "S")
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(facing, 0)
    m = m.transformed(rotation)
    # The packed S and E sprites use different source anchors; fit in fixed art pixels.
    shift = {"S": (0.0465, -0.2035), "E": (-0.2265, 0.0705), "N": (0, 0), "W": (0, 0)}[
        facing
    ]
    fitted = Mesh()
    for pts, mat, uv in m.faces:
        fitted.face(
            [
                (p[0] * 0.69 + shift[0], p[1] * 0.69 + shift[1], p[2] * 0.86)
                for p in pts
            ],
            mat,
            uv,
        )
    m = fitted
    return (
        m,
        "floor-standing wooden lectern with a pitched rimmed worktop, laptop and microphone, framed side door, and open lower cubby; facing="
        + facing,
    )
