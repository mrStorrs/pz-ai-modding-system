"""Source-shaped gray espresso machine with open upper and lower grates."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient
from havenfall_storage01_furniture.paint import paint_observed_faces

NAMES = {f"pineville_tiles_02_{i}" for i in range(68, 72)}
FACE = {68: "S", 69: "E", 70: "W", 71: "N"}
BASE = 34 / 78.383666
PREFIX = "constown_gray_coffee_"


def sampled(art, name, bounds):
    values, image = art[name]
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(image, (values[4], values[5]))
    crop = full.crop(bounds)
    pixels = crop.load()
    opaque = [
        (x, y, pixels[x, y][:3])
        for y in range(crop.height)
        for x in range(crop.width)
        if pixels[x, y][3] >= 220
    ]
    if not opaque:
        raise ValueError(f"No opaque source pixels for material {name} {bounds}")
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = pixels[x, y]
            if a < 220:
                _, _, rgb = min(opaque, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                crop.putpixel((x, y), rgb + (255,))
            else:
                crop.putpixel((x, y), (r, g, b, 255))
    if crop.size != (16, 16):
        crop = crop.resize((16, 16), Image.Resampling.NEAREST)
    return crop


def materials(images, art):
    patches = {
        "housing": sampled(art, "pineville_tiles_02_70", (72, 144, 88, 160)),
        "rear": sampled(art, "pineville_tiles_02_71", (48, 144, 64, 160)),
        "fascia": sampled(art, "pineville_tiles_02_68", (67, 115, 83, 131)),
        "steel": sampled(art, "pineville_tiles_02_68", (72, 99, 88, 115)),
        "tray": sampled(art, "pineville_tiles_02_68", (61, 143, 77, 159)),
        "dark": sampled(art, "pineville_tiles_02_69", (46, 145, 62, 161)),
        "red": sampled(art, "pineville_tiles_02_68", (54, 123, 62, 131)),
    }
    names = {}
    for key, patch in patches.items():
        name = PREFIX + key
        images.setdefault(name, patch)
        names[key] = name
    return names


def textured_box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        axes = [
            axis
            for axis in range(3)
            if max(p[axis] for p in points) - min(p[axis] for p in points) > 1e-7
        ]
        a, b = axes
        lo_a, lo_b = min(p[a] for p in points), min(p[b] for p in points)
        span_a = max(p[a] for p in points) - lo_a
        span_b = max(p[b] for p in points) - lo_b
        mesh.faces[index] = (
            points,
            key,
            [((p[a] - lo_a) / span_a, (p[b] - lo_b) / span_b) for p in points],
        )


def prism_x(mesh, x0, x1, ring, material):
    area = sum(
        ring[i][0] * ring[(i + 1) % len(ring)][1]
        - ring[(i + 1) % len(ring)][0] * ring[i][1]
        for i in range(len(ring))
    )
    if area < 0:
        ring = list(reversed(ring))
    mesh.face([(x0, y, z) for y, z in reversed(ring)], material)
    mesh.face([(x1, y, z) for y, z in ring], material)
    for i, (y, z) in enumerate(ring):
        yy, zz = ring[(i + 1) % len(ring)]
        mesh.face([(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)], material)


def rounded_head(mesh, mats):
    # Extruded machine hood has a sloping control face and rounded upper/front shoulders.
    ring = [
        (-0.235, BASE + 0.435),
        (0.215, BASE + 0.435),
        (0.215, BASE + 0.620),
        (0.198, BASE + 0.685),
        (0.155, BASE + 0.735),
        (0.085, BASE + 0.760),
        (-0.195, BASE + 0.760),
        (-0.235, BASE + 0.715),
    ]
    prism_x(mesh, -0.255, 0.255, ring, mats["housing"])


def whole(images, art):
    m = Mesh()
    mats = materials(images, art)
    # Grounded tabletop plinth and genuine open metal drain grid.
    textured_box(m, (-0.275, 0.275, -0.245, 0.255, BASE, BASE + 0.055), mats["housing"])
    textured_box(
        m, (-0.255, 0.255, -0.215, 0.235, BASE + 0.055, BASE + 0.085), mats["dark"]
    )
    for x in (-0.245, 0.245):
        textured_box(
            m,
            (x - 0.016, x + 0.016, 0.015, 0.235, BASE + 0.085, BASE + 0.112),
            mats["steel"],
        )
    for y in (0.02, 0.23):
        textured_box(
            m,
            (-0.245, 0.245, y - 0.014, y + 0.014, BASE + 0.085, BASE + 0.112),
            mats["steel"],
        )
    for i in range(7):
        x = -0.205 + i * 0.068
        textured_box(
            m,
            (x - 0.006, x + 0.006, 0.035, 0.215, BASE + 0.107, BASE + 0.119),
            mats["steel"],
        )
    for i in range(5):
        y = 0.055 + i * 0.034
        textured_box(
            m,
            (-0.22, 0.22, y - 0.004, y + 0.004, BASE + 0.107, BASE + 0.119),
            mats["steel"],
        )

    # Rear housing and side cheeks leave the central dispensing cavity open.
    textured_box(
        m, (-0.20, 0.20, -0.235, -0.185, BASE + 0.075, BASE + 0.655), mats["rear"]
    )
    for x in (-0.245, 0.195):
        textured_box(
            m, (x, x + 0.05, -0.205, 0.205, BASE + 0.085, BASE + 0.755), mats["housing"]
        )
    rounded_head(m, mats)

    # Source-visible top warming rack is an open supported metal lattice.
    for y in (-0.205, 0.145):
        textured_box(
            m,
            (-0.235, 0.235, y - 0.014, y + 0.014, BASE + 0.750, BASE + 0.790),
            mats["steel"],
        )
    for x in (-0.235, 0.235):
        textured_box(
            m,
            (x - 0.014, x + 0.014, -0.205, 0.145, BASE + 0.750, BASE + 0.790),
            mats["steel"],
        )
    for i in range(9):
        x = -0.20 + i * 0.05
        textured_box(
            m,
            (x - 0.004, x + 0.004, -0.201, 0.139, BASE + 0.776, BASE + 0.789),
            mats["steel"],
        )
    for i in range(7):
        y = -0.165 + i * 0.045
        textured_box(
            m,
            (-0.230, 0.229, y - 0.004, y + 0.004, BASE + 0.776, BASE + 0.789),
            mats["steel"],
        )

    # Sloped silver control fascia and the two controls seen on the front art.
    textured_box(
        m, (-0.205, 0.205, 0.205, 0.238, BASE + 0.515, BASE + 0.650), mats["fascia"]
    )
    m.segment(
        (-0.145, 0.229, BASE + 0.592),
        (-0.145, 0.255, BASE + 0.592),
        0.024,
        mats["red"],
        10,
    )
    m.segment(
        (0.145, 0.230, BASE + 0.592),
        (0.145, 0.255, BASE + 0.592),
        0.021,
        mats["dark"],
        10,
    )
    textured_box(
        m, (-0.18, 0.18, 0.232, 0.248, BASE + 0.505, BASE + 0.526), mats["dark"]
    )

    # A real finite outlet pipe descends into the open tray cavity; it does not terminate as a painted streak.
    m.segment(
        (0.095, 0.206, BASE + 0.510),
        (0.095, 0.178, BASE + 0.400),
        0.013,
        mats["steel"],
        10,
    )
    m.segment(
        (0.095, 0.178, BASE + 0.400),
        (0.095, 0.165, BASE + 0.345),
        0.011,
        mats["steel"],
        10,
    )
    m.segment(
        (0.095, 0.165, BASE + 0.345),
        (0.095, 0.110, BASE + 0.345),
        0.011,
        mats["steel"],
        10,
    )
    return m


def source_proportions(mesh):
    adjusted = Mesh()
    for points, material, uv in mesh.faces:
        adjusted.face(
            [(x * 0.90, y * 0.90, BASE + (z - BASE) * 0.68) for x, y, z in points],
            material,
            uv,
        )
    return adjusted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Complete source family required to recover gray machine surfaces"
        )
    index = int(name.rsplit("_", 1)[1])
    if (
        props.get("Facing") != FACE[index]
        or props.get("GroupName") != "Gray"
        or props.get("CustomName") != "coffee machine"
    ):
        raise ValueError("Coffee machine source identity changed")
    mesh = orient(source_proportions(whole(images, source_art)), props)
    # The source-facing canvases use distinct XY anchors; fit each documented art pose.
    offsets = {
        "S": (-0.5565, -0.7655),
        "E": (-0.7620, -0.5600),
        "W": (-0.3140, -0.5160),
        "N": (-0.5275, -0.3025),
    }
    dx, dy = offsets[FACE[index]]
    mesh = mesh.transformed(dx=dx + 0.574, dy=dy + 0.574, dz=0.87 - BASE)
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "One-cell gray espresso machine with open warming and drip grates, rounded control head, two source-visible controls, real steam outlet, open lower bay, rear shell and tabletop-height base",
    )
