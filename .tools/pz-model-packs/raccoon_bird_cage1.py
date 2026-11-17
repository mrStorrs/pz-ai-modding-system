"""Open wooden tabletop bird cage with wire bars, crossing perches and occupants."""

from PIL import Image
from model_geometry import Mesh
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_4_54", "shisan_furniture_4_55"}
PREFIX = "bird_cage1_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[start:] = [(ps, mat, UV) for ps, mat, _ in m.faces[start:]]


def bird(m, x, y, z, turn, body, wing, beak, eye, feet):
    part = Mesh()
    part.ellipsoid(0, 0, 0.018, 0.022, 0.034, 0.023, body, 10, 6)
    part.ellipsoid(0, 0.026, 0.045, 0.015, 0.016, 0.017, body, 8, 4)
    for side in (-1, 1):
        part.ellipsoid(side * 0.018, -0.003, 0.023, 0.008, 0.023, 0.014, wing, 8, 4)
        part.ellipsoid(side * 0.012, 0.036, 0.050, 0.002, 0.002, 0.002, eye, 6, 4)
        part.segment(
            (side * 0.009, 0.003, 0.008), (side * 0.009, 0.008, -0.008), 0.002, feet, 4
        )
    part.ellipsoid(0, -0.036, 0.008, 0.009, 0.023, 0.007, wing, 8, 4)
    part.segment((0, 0.041, 0.043), (0, 0.050, 0.041), 0.005, beak, 5)
    m.add(part.transformed(turn, dx=x, dy=y, dz=z))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    wood = PREFIX + "wood"
    if wood not in images:
        reference = source_art["shisan_furniture_4_54"][1] if source_art else image
        crop = reference.crop((18, 5, 25, 8)).convert("RGBA")
        if crop.getchannel("A").getextrema()[0] < 240:
            raise ValueError("wood sample crossed source silhouette")
        crop.putalpha(255)
        images[wood] = crop.resize((32, 32), Image.Resampling.BILINEAR)
    trim = material(images, "trim", (56, 23, 8))
    wire = material(images, "wire", (52, 58, 56))
    perch = material(images, "perches", (177, 153, 112))
    bedding = material(images, "bedding", (159, 145, 101))
    lightbed = material(images, "light_bedding", (181, 164, 116))
    silver = material(images, "silver", (155, 164, 165))
    yellow = material(images, "bird_yellow", (162, 137, 27))
    wing = material(images, "bird_wings", (81, 74, 29))
    beak = material(images, "beaks", (162, 116, 26))
    eye = material(images, "eyes", (20, 23, 17))
    feet = material(images, "feet", (122, 93, 40))
    m = Mesh()
    # Closed molded base and genuine empty space above its tray floor.
    box(m, -0.20, 0.20, -0.20, 0.20, 0, 0.026, trim)
    box(m, -0.19, 0.19, -0.19, 0.19, 0.026, 0.113, wood)
    box(m, -0.20, 0.20, -0.20, 0.20, 0.105, 0.131, wood)
    box(m, -0.166, 0.166, -0.166, 0.166, 0.131, 0.139, trim)
    box(m, -0.139, 0.139, -0.139, 0.139, 0.139, 0.143, bedding)
    for i in range(15):
        x = ((i * 37) % 23 - 11) * 0.010
        y = ((i * 29) % 19 - 9) * 0.012
        m.ellipsoid(x, y, 0.145, 0.014, 0.008, 0.003, lightbed, 6, 4)
    for x in (-0.176, 0.176):
        for y in (-0.176, 0.176):
            box(m, x - 0.013, x + 0.013, y - 0.013, y + 0.013, 0.122, 0.803, wood)
    # Fine bars sit outside the source's translucent side coverage.
    for i in range(17):
        q = -0.158 + i * 0.01975
        for fixed in (-0.176, 0.176):
            m.segment((q, fixed, 0.133), (q, fixed, 0.791), 0.0009, wire, 4)
            m.segment((fixed, q, 0.133), (fixed, q, 0.791), 0.0009, wire, 4)
    for z in (0.148, 0.367, 0.586, 0.784):
        for a, b in (
            ((-0.176, -0.176, z), (0.176, -0.176, z)),
            ((0.176, -0.176, z), (0.176, 0.176, z)),
            ((0.176, 0.176, z), (-0.176, 0.176, z)),
            ((-0.176, 0.176, z), (-0.176, -0.176, z)),
        ):
            m.segment(a, b, 0.0011, wire, 4)
    screen = PREFIX + "fine_screen"
    if screen not in images:
        images[screen] = Image.new("RGBA", (8, 8), (70, 76, 81, 50))
    for y in (-0.1735, 0.172):
        box(m, -0.163, 0.163, y, y + 0.0015, 0.140, 0.784, screen)
    for x in (-0.1735, 0.172):
        box(m, x, x + 0.0015, -0.163, 0.163, 0.140, 0.784, screen)
    # Crossing natural branch perches mount to the frame without floating ends.
    for a, b in (
        ((-0.176, 0.09875, 0.648), (0.176, -0.09875, 0.665)),
        ((-0.1185, -0.176, 0.475), (0.1185, 0.176, 0.512)),
        ((-0.176, -0.1185, 0.295), (0.176, 0.1185, 0.343)),
    ):
        m.segment(a, b, 0.0085, perch, 6)
    m.segment((0.01, 0.015, 0.491), (0.086, -0.055, 0.464), 0.0045, perch, 5)
    m.segment((-0.04, 0.022, 0.654), (-0.10, -0.045, 0.680), 0.0045, perch, 5)
    bird(m, -0.058, 0.035, 0.659, 150, yellow, wing, beak, eye, feet)
    bird(m, 0.022, 0.034, 0.502, 270, yellow, wing, beak, eye, feet)
    # Thin upper wooden rail and closed shallow hipped roof.
    for y0, y1 in ((-0.194, -0.164), (0.164, 0.194)):
        box(m, -0.194, 0.194, y0, y1, 0.785, 0.813, wood)
    for x0, x1 in ((-0.194, -0.164), (0.164, 0.194)):
        box(m, x0, x1, -0.164, 0.164, 0.785, 0.813, wood)
    box(m, -0.213, 0.213, -0.213, 0.213, 0.809, 0.823, trim)
    low = [
        (-0.213, -0.213, 0.823),
        (0.213, -0.213, 0.823),
        (0.213, 0.213, 0.823),
        (-0.213, 0.213, 0.823),
    ]
    high = [
        (-0.159, -0.159, 0.858),
        (0.159, -0.159, 0.858),
        (0.159, 0.159, 0.858),
        (-0.159, 0.159, 0.858),
    ]
    m.face(low[::-1], wood, UV)
    m.face(high, wood, UV)
    for i in range(4):
        j = (i + 1) % 4
        m.face([low[i], low[j], high[j], high[i]], wood, UV)
    box(m, -0.159, 0.159, -0.159, 0.159, 0.858, 0.863, wood)
    for y in (-0.159, 0.147):
        box(m, -0.159, 0.159, y, y + 0.012, 0.863, 0.870, wood)
    for x in (-0.159, 0.147):
        box(m, x, x + 0.012, -0.147, 0.147, 0.863, 0.870, wood)
    handle = Mesh()
    handle.torus(0, 0, 0, 0.018, 0.004, silver, 12, 4)
    for ps, k, u in handle.faces:
        m.face([(x, -z, y + 0.891) for x, y, z in ps], k, u)
    for x in (-0.012, 0.012):
        m.segment((x, 0, 0.863), (x, 0, 0.877), 0.004, silver, 6)
    planar_uv(m, wood, 0.05)
    # Local floor remains zero; PZ tabletop flags supply placement semantics.
    m = m.transformed(dx=0.008, dy=-0.285).transformed(
        {"S": 0, "E": 270}[props["Facing"]]
    )
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 1
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    radial = (right - left) / (max(xs) - min(xs))
    lo, hi = 0.5, 1.5
    for _ in range(24):
        vertical = (lo + hi) / 2
        ys = [
            224 + 32 * (x + y) * radial - 78.383666 * z * vertical for x, y, z in points
        ]
        if max(ys) - min(ys) < bottom - top:
            lo = vertical
        else:
            hi = vertical
    vertical = (lo + hi) / 2
    m.faces = [
        ([(x * radial, y * radial, z * vertical) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    ys = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
    difference = ((left + right) - (min(xs) + max(xs))) / 128
    total = (bottom - max(ys)) / 32
    m = m.transformed(dx=(total + difference) / 2, dy=(total - difference) / 2)
    return (
        m,
        "Wooden tabletop cage with faint screened sides, fine wire, molded base, hipped roof and two observed birds",
    )
