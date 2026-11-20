"""Source-fitted, partitioned Old bed for Constown."""

from PIL import Image
import random
import statistics
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

PREFIX = "constown_old_bed_"
NAMES = {f"pineville_tiles_02_{i}" for i in range(60, 64)}
PAD = 32
SHEET = (256, 384)
K = 78.383666


def source_canvas(source_art, name):
    values, crop = source_art[name]
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(crop, (values[4], values[5]))
    return full


def source_field(images, source_art, facing):
    key = PREFIX + f"{facing.lower()}_mattress_top"
    if key in images:
        return key
    names = (
        ("pineville_tiles_02_60", "pineville_tiles_02_61")
        if facing == "E"
        else ("pineville_tiles_02_63", "pineville_tiles_02_62")
    )
    fallback = (228, 227, 216)
    sheet = Image.new("RGBA", SHEET, (0, 0, 0, 0))
    for name in names:
        gx, gy = {
            "pineville_tiles_02_60": (0, 0),
            "pineville_tiles_02_61": (1, 0),
            "pineville_tiles_02_62": (0, 1),
            "pineville_tiles_02_63": (0, 0),
        }[name]
        src = source_canvas(source_art, name)
        sheet.alpha_composite(src, (64 + 64 * (gx - gy), 64 + 32 * (gx + gy)))
    image = Image.new(
        "RGBA", (SHEET[0] + PAD * 2, SHEET[1] + PAD * 2), fallback + (255,)
    )
    image.alpha_composite(sheet, (PAD, PAD))
    images[key] = image
    return key


def source_palette(images, source_art, facing, kind, predicate, fallback):
    key = PREFIX + f"{facing.lower()}_{kind}"
    if key in images:
        return key
    names = (
        ("pineville_tiles_02_60", "pineville_tiles_02_61")
        if facing == "E"
        else ("pineville_tiles_02_63", "pineville_tiles_02_62")
    )
    palette = []
    for name in names:
        src = source_canvas(source_art, name)
        for r, g, b, a in src.getdata():
            if a > 220 and predicate((r, g, b)):
                palette.append((r, g, b))
    palette.sort(key=lambda p: (sum(p), p))
    center = (
        tuple(
            int(statistics.median(p[channel] for p in palette)) for channel in range(3)
        )
        if palette
        else fallback
    )
    exposure = 1.35 if kind == "spring" and facing == "E" else 1.0
    center = tuple(min(255, round(channel * exposure)) for channel in center)
    rng = random.Random(f"{facing}_{kind}")
    image = Image.new("RGBA", (16, 16))
    for y in range(16):
        grain = rng.randrange(-2, 3) if kind == "wood" else rng.randrange(-1, 2)
        for x in range(16):
            shade = grain + (rng.randrange(-1, 2) if kind == "wood" else 0)
            image.putpixel(
                (x, y), tuple(max(0, min(255, c + shade)) for c in center) + (255,)
            )
    images[key] = image
    return key


def ring_points(x0, x1, y0, y1, bevel):
    b = min(bevel, (x1 - x0) * 0.25, (y1 - y0) * 0.25)
    return [
        (x0 + b, y0),
        (x1 - b, y0),
        (x1, y0 + b),
        (x1, y1 - b),
        (x1 - b, y1),
        (x0 + b, y1),
        (x0, y1 - b),
        (x0, y0 + b),
    ]


def loft(mesh, bounds, levels, side_material, top_material, bottom_material=None):
    x0, x1, y0, y1, bevel = bounds
    rings = [
        [
            (x, y, z)
            for x, y in ring_points(
                x0 + inset, x1 - inset, y0 + inset, y1 - inset, bevel - inset * 0.25
            )
        ]
        for z, inset in levels
    ]
    mesh.face(rings[0][::-1], bottom_material or side_material)
    mesh.face(rings[-1], top_material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], side_material)


def add_box(mesh, bounds, material):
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
                    ((y - y0) / max(1e-6, y1 - y0), 1 - (z - z0) / max(1e-6, z1 - z0))
                )
            elif axis == 1:
                uv.append(
                    ((x - x0) / max(1e-6, x1 - x0), 1 - (z - z0) / max(1e-6, z1 - z0))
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


def build_canonical(fabric_top, fabric_side, spring, wood, shadow):
    """Build one closed, south-facing whole bed in two centered grid cells."""
    m = Mesh()

    # Mattress has a softened shoulder and source-matched fabric on its top and sides.
    loft(
        m,
        (-0.455, 0.455, -0.455, 1.455, 0.075),
        ((0.420, 0.035), (0.445, 0.0), (0.565, 0.0), (0.600, 0.030)),
        fabric_side,
        fabric_top,
    )

    # The olive box spring is a separate finite supported layer below the mattress.
    loft(
        m,
        (-0.490, 0.490, -0.490, 1.490, 0.035),
        ((0.300, 0.020), (0.325, 0.0), (0.410, 0.0), (0.435, 0.025)),
        spring,
        spring,
    )

    # Six short legs support the open timber side rails and cross braces.
    for x0, x1 in ((-0.455, -0.355), (0.355, 0.455)):
        for y0, y1 in ((-0.455, -0.355), (0.455, 0.545), (1.355, 1.455)):
            add_box(m, (x0, x1, y0, y1, 0.0, 0.275), wood)

    # Four open framed bays on each long side reproduce the exposed dark recesses.
    for x0, x1 in ((-0.455, -0.385), (0.385, 0.455)):
        for z0, z1 in ((0.080, 0.135), (0.245, 0.295)):
            add_box(m, (x0, x1, -0.405, 1.405, z0, z1), wood)
        for y in (-0.405, -0.025, 0.355, 0.735, 1.115, 1.405):
            add_box(m, (x0, x1, y - 0.035, y + 0.035, 0.080, 0.295), wood)

    # End rails close the frame; the middle cross member and slats carry the spring.
    for y0, y1 in ((-0.455, -0.385), (1.385, 1.455)):
        add_box(m, (-0.405, 0.405, y0, y1, 0.080, 0.295), wood)
    add_box(m, (-0.405, 0.405, 0.465, 0.535, 0.080, 0.330), wood)
    for y in (-0.335, -0.055, 0.225, 0.505, 0.785, 1.065, 1.345):
        add_box(m, (-0.392, 0.392, y - 0.025, y + 0.025, 0.295, 0.335), wood)

    # Dark, recessed interior faces make the side openings real rather than painted slots.
    for x0, x1 in ((-0.40, -0.39), (0.390, 0.40)):
        for y0, y1 in (
            (-0.37, -0.06),
            (0.0, 0.32),
            (0.38, 0.70),
            (0.76, 1.08),
            (1.14, 1.37),
        ):
            add_box(m, (x0, x1, y0, y1, 0.128, 0.249), shadow)
    return m


def clip_to_cell(mesh, gx, gy):
    result = Mesh()
    for points, material, uv in mesh.faces:
        vertices = list(zip(points, uv))
        bounds = (
            (1, 0, gx + 0.5),
            (-1, 0, -(gx - 0.5)),
            (0, 1, gy + 0.5),
            (0, -1, -(gy - 0.5)),
        )
        for nx, ny, limit in bounds:
            vertices = clip_polygon(vertices, nx, ny, limit)
            if not vertices:
                break
        vertices = clean_polygon(vertices)
        if len(vertices) >= 3:
            result.face([p for p, _ in vertices], material, [u for _, u in vertices])
    return result


def owns_boundary_face(name, props, face_points):
    cells = {"E": ((0, 0), (1, 0)), "S": ((0, 0), (0, 1))}[props["Facing"]]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    current = (gx, gy)
    for other in cells:
        if other == current:
            continue
        dx, dy = other[0] - gx, other[1] - gy
        limit = (dx * dx + dy * dy) / 2
        if (
            all(abs(dx * p[0] + dy * p[1] - limit) < 1e-8 for p in face_points)
            and other < current
        ):
            return False
    return True


def source_uv(point, grid):
    x, y, z = point
    x += grid[0]
    y += grid[1]
    u = 64 + 64 * (x - y) + 64
    v = 224 + 32 * (x + y) - K * z + 64
    return (
        max(0.0, min(1.0, (u + PAD) / (SHEET[0] + PAD * 2 - 1))),
        max(0.0, min(1.0, (v + PAD) / (SHEET[1] + PAD * 2 - 1))),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("The complete four-source bed family is required")
    grid = tuple(map(int, props["SpriteGridPos"].split(",")))
    facing = props["Facing"]
    expected = {
        "pineville_tiles_02_60": ((0, 0), "E"),
        "pineville_tiles_02_61": ((1, 0), "E"),
        "pineville_tiles_02_62": ((0, 1), "S"),
        "pineville_tiles_02_63": ((0, 0), "S"),
    }[name]
    if grid != expected[0] or facing != expected[1]:
        raise ValueError(f"Unexpected grid/facing for {name}: {grid}/{facing}")

    fabric_top = source_field(images, source_art, facing)
    fabric_side = source_palette(
        images,
        source_art,
        facing,
        "fabric_side",
        lambda c: c[0] > 180 and c[1] > 174 and c[2] > 160 and max(c) - min(c) < 45,
        (217, 214, 199),
    )
    spring = source_palette(
        images,
        source_art,
        facing,
        "spring",
        lambda c: 55 < c[0] < 175 and c[1] >= c[0] - 25 and c[1] > c[2] * 1.05,
        (111, 111, 91),
    )
    wood = source_palette(
        images,
        source_art,
        facing,
        "wood",
        lambda c: 35 < c[0] < 180 and c[0] > c[1] * 1.12 and c[1] > c[2] * 1.08,
        (101, 67, 43),
    )
    shadow = source_palette(
        images, source_art, facing, "recess", lambda c: max(c) < 100, (39, 36, 30)
    )
    whole = build_canonical(fabric_top, fabric_side, spring, wood, shadow)
    if facing == "E":
        whole = whole.transformed(270)
    section = clip_to_cell(whole, *grid)
    section = section.transformed(dx=-grid[0], dy=-grid[1])
    for i, (points, material, uv) in enumerate(section.faces):
        world_points = [(x + grid[0], y + grid[1], z) for x, y, z in points]
        if not owns_boundary_face(name, props, world_points):
            section.faces[i] = ([], material, [])
            continue
        section.faces[i] = (
            points,
            material,
            [source_uv(p, grid) for p in points] if material == fabric_top else uv,
        )
    section.faces = [face for face in section.faces if face[0]]
    return (
        section,
        "two-cell old bed with rounded worn mattress, olive spring band, open wood frame, six supports and source-matched finish",
    )
