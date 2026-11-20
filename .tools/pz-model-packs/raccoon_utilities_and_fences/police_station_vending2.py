"""Source-projected, volumetric Coca-Cola vending machine for the police station."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(60, 64)}
PREFIX = "police_station_vending2_"
PROJECTED = "source_surface"
FACINGS = {
    "shisan_rpd6_60": 0,
    "shisan_rpd6_61": 270,
    "shisan_rpd6_62": 180,
    "shisan_rpd6_63": 90,
}
CAMERA = (0.6123, 0.6123, 0.5)


def source_canvas(images, source_art, name):
    key = PREFIX + "source_" + name
    if key not in images:
        values, art = source_art[name]
        canvas = Image.new("RGBA", (128, 256), (23, 24, 27, 255))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def sampled_color(images, source_art, name, rect, source_name):
    key = PREFIX + name
    if key not in images:
        values, art = source_art[source_name]
        canvas = Image.new("RGBA", (128, 256), (23, 24, 27, 255))
        canvas.alpha_composite(art, (values[4], values[5]))
        from PIL import ImageStat

        rgb = tuple(
            round(v) for v in ImageStat.Stat(canvas.crop(rect).convert("RGB")).mean
        )
        images[key] = Image.new("RGBA", (2, 2), rgb + (255,))
    return key


def rotate(point, degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = point
    return (x * c - y * s, x * s + y * c, z)


def projected_uv(points, reference_facing, target_facing):
    # Pixel-edge coordinates map to the source image's pixel-center sampler.
    result = []
    for point in points:
        canonical = rotate(point, -FACINGS[target_facing])
        x, y, z = rotate(canonical, FACINGS[reference_facing])
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - 78.383666 * z
        result.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
    return result


def reference_for_face(points, target_facing):
    canonical = [rotate(point, -FACINGS[target_facing]) for point in points[:3]]
    a = [canonical[1][i] - canonical[0][i] for i in range(3)]
    b = [canonical[2][i] - canonical[0][i] for i in range(3)]
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    options = []
    for facing, degrees in FACINGS.items():
        rotated = rotate(normal, degrees)
        score = sum(rotated[i] * CAMERA[i] for i in range(3))
        if score > 1e-10:
            options.append((facing == target_facing, score, facing))
    if not options:
        return target_facing
    options.sort(reverse=True)
    return options[0][2]


def face(mesh, points, material=PROJECTED):
    mesh.face(points, material, [(0.5, 0.5)] * len(points))


def octagonal_ring(x0, x1, y0, y1, bevel, z):
    return [
        (x0 + bevel, y0, z),
        (x1 - bevel, y0, z),
        (x1, y0 + bevel, z),
        (x1, y1 - bevel, z),
        (x1 - bevel, y1, z),
        (x0 + bevel, y1, z),
        (x0, y1 - bevel, z),
        (x0, y0 + bevel, z),
    ]


def cabinet_shell(mesh, x0, x1, y0, y1, z0, z1, bevel):
    ring = octagonal_ring(x0, x1, y0, y1, bevel, z0)
    face(mesh, ring[::-1])
    face(mesh, [(x, y, z1) for x, y, z in ring])
    for i in range(8):
        j = (i + 1) % 8
        face(
            mesh,
            [
                ring[i],
                ring[j],
                (ring[j][0], ring[j][1], z1),
                (ring[i][0], ring[i][1], z1),
            ],
        )


def chamfered_cap(mesh, x0, x1, y0, y1, z0, z1, bevel, inset):
    low = octagonal_ring(x0, x1, y0, y1, bevel, z0)
    high = octagonal_ring(
        x0 + inset, x1 - inset, y0 + inset, y1 - inset, bevel * 0.7, z1
    )
    face(mesh, low[::-1])
    face(mesh, high)
    for i in range(8):
        j = (i + 1) % 8
        face(mesh, [low[i], low[j], high[j], high[i]])


def add_box(mesh, bounds, material, omit=()):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for index, points in enumerate(
        (
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        )
    ):
        if index not in omit:
            mesh.face(points, material)


def build(images, source_art, name, props):
    for source_name in NAMES:
        source_canvas(images, source_art, source_name)
    cavity = sampled_color(
        images, source_art, "rear_cavity", (25, 218, 50, 228), "shisan_rpd6_62"
    )
    rail = sampled_color(
        images, source_art, "rear_rail", (55, 207, 58, 231), "shisan_rpd6_62"
    )
    m = Mesh()
    # A closed octagonal cabinet body with a real back service/chute opening.
    cabinet_shell(m, -0.42, 0.42, -0.071, 0.153, 0.0, 1.407, 0.030)
    chamfered_cap(m, -0.42, 0.42, -0.215, 0.215, 1.395, 1.45, 0.035, 0.018)

    # The inset front panel is a finite slab with a source-projected display;
    # the surround remains a separate raised black frame in the cabinet shell.
    add_box(m, (-0.385, 0.385, 0.137, 0.160, 0.035, 1.40), PROJECTED)
    add_box(m, (-0.42, -0.381, 0.119, 0.218, 0.033, 1.402), PROJECTED)
    add_box(m, (0.382, 0.42, 0.121, 0.218, 0.033, 1.402), PROJECTED)
    add_box(m, (-0.387, 0.389, 0.134, 0.218, 0.001, 0.039), PROJECTED)
    add_box(m, (-0.386, 0.388, 0.131, 0.217, 1.375, 1.401), PROJECTED)

    # The back's full-height brushed service plate is a separate, finite panel.
    add_box(m, (-0.395, 0.395, -0.232, -0.201, 0.459, 1.385), PROJECTED)
    add_box(m, (-0.42, -0.395, -0.229, -0.061, 0.457, 1.403), PROJECTED)
    add_box(m, (0.395, 0.42, -0.229, -0.061, 0.457, 1.403), PROJECTED)
    add_box(m, (-0.395, 0.395, -0.231, -0.062, 1.380, 1.402), PROJECTED)

    # Recessed dispensing/maintenance cavity on the rear. The outer rear face is
    # intentionally absent here; dark walls and a deep return form a real opening.
    add_box(m, (-0.385, -0.355, -0.215, -0.054, 0.095, 0.433), cavity)
    add_box(m, (0.355, 0.385, -0.215, -0.054, 0.095, 0.433), cavity)
    add_box(m, (-0.355, 0.355, -0.217, -0.054, 0.096, 0.126), cavity)
    add_box(m, (-0.355, 0.355, -0.219, -0.054, 0.403, 0.436), cavity)
    add_box(m, (-0.355, 0.355, -0.061, -0.045, 0.125, 0.405), cavity)
    add_box(m, (-0.405, -0.385, -0.244, -0.205, 0.10, 0.46), cavity)
    add_box(m, (0.385, 0.405, -0.244, -0.205, 0.10, 0.46), cavity)
    add_box(m, (-0.385, 0.385, -0.244, -0.054, 0.43, 0.466), cavity)
    add_box(m, (-0.385, 0.385, -0.244, -0.053, 0.002, 0.103), cavity)
    # A slim metal lip meets the bottom of the cavity and both side returns.
    add_box(m, (-0.36, 0.36, -0.244, -0.205, 0.116, 0.128), rail)

    # Small controls sit on the inset front panel. Their raised bodies retain
    # the source's red/gray/yellow pixels while matching the front projection.
    for z, width, height in (
        (1.165, 0.095, 0.095),
        (1.089, 0.095, 0.038),
        (0.974, 0.095, 0.065),
    ):
        add_box(
            m,
            (
                0.35 - width / 2,
                0.35 + width / 2,
                0.155,
                0.168,
                z - height / 2,
                z + height / 2,
            ),
            PROJECTED,
        )

    # The common -Y anchor is recovered from all four art bounds, then the
    # facing rotation carries it to the corresponding source position.
    m.faces = [
        ([(x, y - 0.32, z) for x, y, z in points], material, uv)
        for points, material, uv in m.faces
    ]
    m = orient(m, props)
    # Visible surfaces use the matching reference facing; hidden surfaces draw
    # their finish from the original view that exposes that physical side.
    m.faces = [
        (
            points,
            (
                PREFIX + "source_" + reference_for_face(points, name)
                if material == PROJECTED
                else material
            ),
            projected_uv(points, reference_for_face(points, name), name)
            if material == PROJECTED
            else uv,
        )
        for points, material, uv in m.faces
    ]
    return (
        m,
        "Closed chamfered vending-machine cabinet with source-projected Coca-Cola display, modeled controls, brushed rear service panel and recessed lower chute",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All four vending-machine facings are required")
    expected = {
        "shisan_rpd6_60": "S",
        "shisan_rpd6_61": "E",
        "shisan_rpd6_62": "N",
        "shisan_rpd6_63": "W",
    }[name]
    if props.get("Facing") != expected:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    # The source's four silhouettes resolve to this same canonical placement;
    # the -Y anchor rotates with Facing through orient().
    return build(images, source_art, name, props)
