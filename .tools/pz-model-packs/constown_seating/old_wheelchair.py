"""Source-matched finite wheelchair for Constown's two Old facings."""

from PIL import Image
import math
import random
import statistics
from model_geometry import Mesh

PREFIX = "constown_old_wheelchair_"
NAMES = {"pineville_tiles_02_18", "pineville_tiles_02_19"}
ROTATION = {"S": 0, "E": 270}
SOURCE_OFFSETS = {"S": (0.0277, -0.1171), "E": (-0.1405, 0.0512)}


def source_canvas(source_art, name):
    values, crop = source_art[name]
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(crop, (values[4], values[5]))
    return full


def source_color(images, source_art, facing, kind, predicate, fallback):
    key = PREFIX + facing.lower() + "_" + kind
    if key in images:
        return key
    samples = []
    for name in sorted(NAMES):
        canvas = source_canvas(source_art, name)
        for r, g, b, a in canvas.getdata():
            if a > 220 and predicate((r, g, b)):
                samples.append((r, g, b))
    if samples:
        base = tuple(int(statistics.median(p[c] for p in samples)) for c in range(3))
    else:
        base = fallback
    image = Image.new("RGBA", (8, 8))
    rng = random.Random((facing, kind).__repr__())
    for y in range(8):
        for x in range(8):
            noise = (
                rng.randrange(-2, 3)
                if kind in ("metal", "tire")
                else rng.randrange(-1, 2)
            )
            image.putpixel(
                (x, y), tuple(max(0, min(255, c + noise)) for c in base) + (255,)
            )
    images[key] = image
    return key


def box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for i in range(start, start + 6):
        points, key, _ = mesh.faces[i]
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda j: abs(n[j]))
        uv = []
        for x, y, z in points:
            if axis == 0:
                uv.append(
                    ((y - y0) / max(1e-6, y1 - y0), (z - z0) / max(1e-6, z1 - z0))
                )
            elif axis == 1:
                uv.append(
                    ((x - x0) / max(1e-6, x1 - x0), (z - z0) / max(1e-6, z1 - z0))
                )
            else:
                uv.append(
                    ((x - x0) / max(1e-6, x1 - x0), (y - y0) / max(1e-6, y1 - y0))
                )
        mesh.faces[i] = (
            points,
            key,
            [(max(0, min(1, u)), max(0, min(1, v))) for u, v in uv],
        )


def rounded_outline(x0, x1, y0, y1, r):
    return [
        (x0 + r, y0),
        (x1 - r, y0),
        (x1, y0 + r),
        (x1, y1 - r),
        (x1 - r, y1),
        (x0 + r, y1),
        (x0, y1 - r),
        (x0, y0 + r),
    ]


def rounded_pad(mesh, bounds, radius, material):
    x0, x1, y0, y1, z0, z1 = bounds
    shape = rounded_outline(x0, x1, y0, y1, radius)
    lower = [(x, y, z0) for x, y in shape]
    upper = [(x, y, z1) for x, y in shape]
    mesh.face(lower[::-1], material)
    mesh.face(upper, material)
    for i in range(len(shape)):
        j = (i + 1) % len(shape)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def panel_xz(mesh, x0, x1, y0, y1, z0, z1, radius, material):
    outline = [
        (x0 + radius, z0),
        (x1 - radius, z0),
        (x1, z0 + radius),
        (x1, z1 - radius),
        (x1 - radius, z1),
        (x0 + radius, z1),
        (x0, z1 - radius),
        (x0, z0 + radius),
    ]
    front = [(x, y0, z) for x, z in outline]
    back = [(x, y1, z) for x, z in outline]
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([front[i], back[i], back[j], front[j]], material)


def tube(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, min(sides, 5))


def annulus_x(
    mesh, xcenter, ycenter, zcenter, r_outer, r_inner, half_width, material, sides=24
):
    def ring(x, r):
        vertices = []
        for i in range(sides):
            a = (i + 0.5) * math.tau / sides
            height = zcenter + r * math.sin(a)
            if abs(zcenter - r) < 0.001 and math.sin(a) < -0.91:
                height = 0.0
            vertices.append((x, ycenter + r * math.cos(a), height))
        return vertices

    outer_minus = ring(xcenter - half_width, r_outer)
    inner_minus = ring(xcenter - half_width, r_inner)
    outer_plus = ring(xcenter + half_width, r_outer)
    inner_plus = ring(xcenter + half_width, r_inner)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [outer_minus[i], outer_minus[j], outer_plus[j], outer_plus[i]], material
        )
        mesh.face(
            [inner_plus[i], inner_plus[j], inner_minus[j], inner_minus[i]], material
        )
        mesh.face(
            [outer_minus[i], inner_minus[i], inner_minus[j], outer_minus[j]], material
        )
        mesh.face(
            [inner_plus[i], outer_plus[i], outer_plus[j], inner_plus[j]], material
        )


def spoke(mesh, x, cy, cz, r0, r1, angle, material):
    y0, z0 = cy + r0 * math.cos(angle), cz + r0 * math.sin(angle)
    y1, z1 = cy + r1 * math.cos(angle), cz + r1 * math.sin(angle)
    tube(mesh, (x, y0, z0), (x, y1, z1), 0.006, material, 6)


def wheel(mesh, x, y, z, radius, width, metal, rubber, spokes=True):
    tire_inner = radius * 0.78
    annulus_x(
        mesh, x, y, z, radius, tire_inner, width * 0.5, rubber, 12 if spokes else 8
    )
    if spokes:
        rim_outer = radius * 0.79
        rim_inner = radius * 0.67
        annulus_x(mesh, x, y, z, rim_outer, rim_inner, width * 0.22, metal, 12)
        for i in range(8):
            spoke(
                mesh, x, y, z, radius * 0.10, rim_inner * 1.07, math.tau * i / 8, metal
            )
        mesh.segment(
            (x - width * 0.28, y, z), (x + width * 0.28, y, z), radius * 0.14, metal, 6
        )
    else:
        mesh.segment(
            (x - width * 0.35, y, z), (x + width * 0.35, y, z), radius * 0.81, metal, 6
        )


def build(materials):
    steel, bright, rubber, fabric, dark = materials
    m = Mesh()

    # The two large rear wheels have open rubber annuli, rims, eight spokes and hubs.
    for side in (-1, 1):
        x = side * 0.325
        cy = -0.055
        cz = 0.270
        wheel(m, x, cy, cz, 0.270, 0.080, bright, rubber, True)
        # Rear axle enters both wheel hubs and the side frame.
        tube(m, (side * 0.23, cy, cz), (side * 0.325, cy, cz), 0.025, steel, 12)
        tube(m, (side * 0.27, cy, cz), (side * 0.27, cy, 0.43), 0.014, steel, 8)
        # The side frame carries the seat and descends to each front caster fork.
        tube(m, (side * 0.27, -0.055, 0.43), (side * 0.27, 0.34, 0.23), 0.018, steel, 8)
        tube(m, (side * 0.27, -0.055, 0.43), (side * 0.27, 0.35, 0.43), 0.016, steel, 8)
        tube(m, (side * 0.27, 0.35, 0.43), (side * 0.27, 0.42, 0.20), 0.017, steel, 8)

        # Upright back supports, armrest struts and source-visible padded arms.
        tube(m, (side * 0.27, 0.04, 0.43), (side * 0.27, 0.12, 0.88), 0.018, steel, 8)
        tube(m, (side * 0.27, 0.02, 0.43), (side * 0.27, 0.02, 0.61), 0.015, steel, 8)
        tube(m, (side * 0.33, 0.015, 0.63), (side * 0.33, 0.31, 0.63), 0.025, dark, 10)
        tube(m, (side * 0.27, 0.02, 0.603), (side * 0.33, 0.022, 0.622), 0.012, steel)
        tube(m, (side * 0.27, 0.34, 0.421), (side * 0.328, 0.295, 0.617), 0.011, steel)
        tube(m, (side * 0.27, 0.12, 0.88), (side * 0.27, -0.045, 0.99), 0.014, steel, 8)
        tube(
            m, (side * 0.27, -0.045, 0.99), (side * 0.27, -0.11, 0.99), 0.022, dark, 10
        )

        # Front caster wheels, paired fork arms and footrest supports.
        fx = side * 0.245
        caster_y = 0.425
        caster_z = 0.065
        wheel(m, fx, caster_y, caster_z, 0.065, 0.045, steel, rubber, False)
        tube(
            m,
            (fx - 0.022, caster_y, caster_z),
            (side * 0.27, 0.42, 0.20),
            0.010,
            steel,
            6,
        )
        tube(
            m,
            (fx + 0.022, caster_y, caster_z),
            (side * 0.27, 0.42, 0.20),
            0.010,
            steel,
            6,
        )
        tube(m, (side * 0.27, 0.40, 0.20), (side * 0.20, 0.48, 0.17), 0.012, steel, 8)
        box(
            m,
            (side * 0.255 - 0.075, side * 0.255 + 0.075, 0.455, 0.585, 0.145, 0.175),
            dark,
        )

    # Cross-braces and seat frame form a real open chassis beneath the cushion.
    for y, z in ((-0.04, 0.405), (0.33, 0.405)):
        tube(m, (-0.27, y, z), (0.27, y, z), 0.014, steel, 8)
    tube(m, (-0.27, 0.34, 0.23), (0.27, 0.34, 0.23), 0.014, steel, 8)
    tube(m, (-0.27, -0.055, 0.43), (0.27, -0.055, 0.43), 0.014, steel, 8)
    tube(m, (-0.20, 0.12, 0.35), (0.20, 0.12, 0.405), 0.012, steel, 8)

    # Dark upholstered seat and back are separate finite pads held by the tubing.
    rounded_pad(m, (-0.27, 0.27, 0.045, 0.405, 0.415, 0.475), 0.045, fabric)
    panel_xz(m, -0.29, 0.29, 0.13, 0.175, 0.53, 0.855, 0.035, fabric)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both wheelchair source facings are required")
    expected = {
        "pineville_tiles_02_18": ("E", [291, 714, 80, 97, 19, 142, 128, 256]),
        "pineville_tiles_02_19": ("S", [576, 436, 80, 97, 26, 142, 128, 256]),
    }[name]
    if props.get("Facing") != expected[0] or list(values) != expected[1]:
        raise ValueError(f"Source facing or packing changed for {name}")
    for key in (
        "GroupName",
        "CustomName",
        "IsMoveAble",
        "BedType",
        "Material",
        "Material2",
        "PickUpWeight",
        "ScrapSize",
        "bed",
        "solidtrans",
        "BlocksPlacement",
        "CanScrap",
    ):
        if key not in props:
            raise ValueError(f"Missing original property {key} on {name}")
    steel = source_color(
        images,
        source_art,
        props["Facing"],
        "aged_pipe",
        lambda c: 95 <= sum(c) / 3 < 150 and max(c) - min(c) < 48,
        (118, 116, 113),
    )
    bright = source_color(
        images,
        source_art,
        props["Facing"],
        "spoke_metal",
        lambda c: sum(c) / 3 >= 145 and max(c) - min(c) < 35,
        (165, 164, 160),
    )
    rubber = source_color(
        images,
        source_art,
        props["Facing"],
        "wheel_rubber",
        lambda c: max(c) < 53,
        (39, 39, 39),
    )
    fabric = source_color(
        images,
        source_art,
        props["Facing"],
        "seat_fabric",
        lambda c: 52 <= sum(c) / 3 < 90 and max(c) - min(c) < 35,
        (68, 67, 67),
    )
    dark = source_color(
        images,
        source_art,
        props["Facing"],
        "grips",
        lambda c: 38 <= sum(c) / 3 < 68 and max(c) - min(c) < 25,
        (52, 50, 49),
    )
    mesh = build((steel, bright, rubber, fabric, dark))
    facing = props["Facing"]
    # Recover the authored width-to-depth ratio and original canvas anchor from both views.
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        fitted.face(
            [(0.68 * x, 0.90 * y, 0.90 * z) for x, y, z in points], material, uv
        )
    mesh = fitted
    if ROTATION[facing]:
        mesh = mesh.transformed(ROTATION[facing])
    dx, dy = SOURCE_OFFSETS[facing]
    mesh = mesh.transformed(dx=dx, dy=dy)
    sx, sy, sz, tx, ty, wx, wy = {
        "E": (0.95, 1.13, 1.115, 0.065, 0.0, 0.0225, 0.081),
        "S": (1.238, 0.818, 1.279, 0.0, 0.115, 0.0999, -0.0999),
    }[facing]
    mesh.faces = [
        (
            [(x * sx + tx + z * wx, y * sy + ty + z * wy, z * sz) for x, y, z in ps],
            k,
            uv,
        )
        for ps, k, uv in mesh.faces
    ]
    return (
        mesh,
        "finite old wheelchair: paired open annular rear wheels with eight spokes, seat/back pads, tubular frame, paired front casters and footrests",
    )
