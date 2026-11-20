"""Source-matched two-cell wooden flower trough for HavenFall ESHF_flower bad02."""

import math

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition
from match_semantics import art_hash

PREFIX = "hf_wallvines02_28_"
K = 78.383666
SPRITES = {
    "HavenFall-f_wallvines-02_28": (
        "E",
        (0, 1),
        "5dd4d74f12e6748281704a34fff7d95284f8adc5ce290c8a415339aa33bb85bc",
    ),
    "HavenFall-f_wallvines-02_29": (
        "E",
        (0, 0),
        "3baa1dceba877c84c43cd708a886c014ed40af8600c5b7a1bf8be7984dd17475",
    ),
    "HavenFall-f_wallvines-02_30": (
        "S",
        (0, 0),
        "79d206596e6331764c25f9799fe10a65271b6478b1b7543b2929829459d50df8",
    ),
    "HavenFall-f_wallvines-02_31": (
        "S",
        (1, 0),
        "4dc66aff20296793f421c3cc4d3d0431d24dad030d2ee5c048994fa428991bf7",
    ),
}
CELLS = {"E": ((0, 1), (0, 0)), "S": ((0, 0), (1, 0))}
WOOD_PALETTE = {
    "plank_dark": (150, 121, 81),
    "plank_mid": (190, 164, 123),
    "plank_light": (194, 167, 126),
    "rim": (208, 185, 152),
    "soil": (38, 35, 25),
    "stem": (64, 78, 49),
    "leaf_dark": (64, 89, 53),
    "leaf_mid": (98, 128, 71),
    "leaf_light": (110, 137, 80),
    "petal_dark": (192, 94, 36),
    "petal_mid": (230, 122, 35),
    "petal_light": (245, 155, 50),
    "pollen": (246, 169, 58),
}


def _material(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _tube(mesh, start, end, radius, material, sides=6):
    mesh.segment(start, end, radius, material, sides=sides)


def _octa(mesh, center, axis, width_axis, length, width, thickness, material):
    def unit(v):
        n = math.sqrt(sum(q * q for q in v))
        if n < 1e-9:
            raise ValueError("Degenerate leaf or petal axis")
        return tuple(q / n for q in v)

    a = unit(axis)
    raw_w = tuple(
        width_axis[i] - sum(width_axis[j] * a[j] for j in range(3)) * a[i]
        for i in range(3)
    )
    w = unit(raw_w)
    n = unit(
        (
            a[1] * w[2] - a[2] * w[1],
            a[2] * w[0] - a[0] * w[2],
            a[0] * w[1] - a[1] * w[0],
        )
    )

    def add(direction, radius):
        return tuple(center[i] + direction[i] * radius for i in range(3))

    vertices = [
        add(a, length),
        add(tuple(-q for q in a), length),
        add(w, width),
        add(tuple(-q for q in w), width),
        add(n, thickness),
        add(tuple(-q for q in n), thickness),
    ]
    ring = (0, 2, 1, 3)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append((4, ring[i], ring[j]))
        faces.append((5, ring[j], ring[i]))
    volume = 0.0
    for i, j, k in faces:
        p, q, r = vertices[i], vertices[j], vertices[k]
        volume += (
            sum(
                p[t]
                * (q[(t + 1) % 3] * r[(t + 2) % 3] - q[(t + 2) % 3] * r[(t + 1) % 3])
                for t in range(3)
            )
            / 6
        )
    if volume < 0:
        faces = [(i, k, j) for i, j, k in faces]
    materials = material if isinstance(material, tuple) else (material, material)
    for index, face in enumerate(faces):
        mesh.face([vertices[i] for i in face], materials[0 if index % 2 == 0 else 1])


def _plant(mesh, x, y, head_z, index, materials):
    (
        stem,
        leaf_dark,
        leaf_mid,
        leaf_light,
        petal_dark,
        petal_mid,
        petal_light,
        pollen,
    ) = materials
    height = head_z - 0.31
    sway_a = index * 2.399963229728653
    base = (x, y, 0.31)
    middle = (
        x + 0.018 * math.cos(sway_a),
        y + 0.018 * math.sin(sway_a),
        0.31 + height * 0.53,
    )
    head = (x, y, head_z)
    _tube(mesh, base, middle, 0.009, stem)
    _tube(mesh, middle, head, 0.008, stem)

    for tier, fraction in enumerate((0.18, 0.40, 0.62, 0.82)):
        anchor = tuple(base[i] + (head[i] - base[i]) * fraction for i in range(3))
        angle = sway_a + tier * 2.35
        for side in (-1, 1):
            theta = angle + side * 1.12
            axis = (
                math.cos(theta),
                math.sin(theta),
                0.23 + 0.025 * ((index + tier) % 3),
            )
            width_axis = (-math.sin(theta), math.cos(theta), 0.02)
            length = 0.092 + 0.008 * ((index + tier + side) % 3)
            leaf_center = (
                anchor[0] + axis[0] * length * 0.35,
                anchor[1] + axis[1] * length * 0.35,
                anchor[2] + axis[2] * length * 0.35,
            )
            _tube(mesh, anchor, leaf_center, 0.005, stem, sides=5)
            top = (leaf_dark, leaf_mid, leaf_mid, leaf_light)[
                (index + tier + (side > 0)) % 4
            ]
            _octa(
                mesh,
                leaf_center,
                axis,
                width_axis,
                length,
                0.065,
                0.015,
                (top, leaf_dark),
            )

    mesh.ellipsoid(
        head[0],
        head[1],
        head[2] + 0.005,
        0.062,
        0.062,
        0.035,
        petal_mid,
        sides=8,
        rings=2,
    )
    mesh.ellipsoid(
        head[0], head[1], head[2] + 0.031, 0.024, 0.024, 0.015, pollen, sides=6, rings=2
    )


def _source_composite(facing, source_art):
    cells = [name for name, (view, _, _) in SPRITES.items() if view == facing]
    offsets = {}
    for name in cells:
        _, grid, _ = SPRITES[name]
        offsets[name] = (64 * (grid[0] - grid[1]), 32 * sum(grid))
    left = min(x for x, _ in offsets.values())
    top = min(y for _, y in offsets.values())
    canvas = Image.new("RGBA", (192, 288))
    for name in cells:
        values, crop = source_art[name]
        dx, dy = offsets[name]
        canvas.alpha_composite(
            crop.convert("RGBA"), (values[4] + dx - left, values[5] + dy - top)
        )
    return canvas


def _flower_centers(composite, facing):
    width, height = composite.size
    pixels = composite.load()
    mask = [[False] * width for _ in range(height)]
    for y in range(120, min(238, height)):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            mask[y][x] = a >= 128 and r > g * 1.30 and g > b * 1.10
    seen = set()
    centers = []
    for y in range(height):
        for x in range(width):
            if not mask[y][x] or (x, y) in seen:
                continue
            queue, component = [(x, y)], []
            seen.add((x, y))
            while queue:
                px, py = queue.pop()
                component.append((px, py))
                for yy in range(max(0, py - 1), min(height, py + 2)):
                    for xx in range(max(0, px - 1), min(width, px + 2)):
                        if mask[yy][xx] and (xx, yy) not in seen:
                            seen.add((xx, yy))
                            queue.append((xx, yy))
            if len(component) < 15:
                continue
            xs, ys = zip(*component)
            if max(xs) - min(xs) > 15 or max(ys) - min(ys) > 15:
                continue
            centers.append((sum(xs) / len(xs) + 0.5, sum(ys) / len(ys) + 0.5))
    if len(centers) not in (21, 24):
        raise ValueError(
            f"Expected observed orange flower heads in {facing}, found {len(centers)}"
        )
    return sorted(centers, key=lambda point: (point[1], point[0]))


def _root_from_source(u, v, index, facing):
    d = (u - (128 if facing == "E" else 64)) / 64.0
    if facing == "E":
        x_min, x_max, y_min, y_max = -0.50, 0.50, -0.50, 1.50
    else:
        x_min, x_max, y_min, y_max = -0.50, 1.50, -0.50, 0.50
    s_min = max(2 * x_min - d, 2 * y_min + d)
    s_max = min(2 * x_max - d, 2 * y_max + d)
    if s_min > s_max:
        d = max(x_min - y_max, min(x_max - y_min, d))
        s_min = max(2 * x_min - d, 2 * y_min + d)
        s_max = min(2 * x_max - d, 2 * y_max + d)
    desired_z = 0.78 + 0.10 * math.sin(index * 1.61803398875)
    desired_s = (v + K * desired_z - 224) / 32.0
    low_z_s = (v + K * 0.43 - 224) / 32.0
    high_z_s = (v + K * 1.14 - 224) / 32.0
    s_min = max(s_min, low_z_s)
    s_max = min(s_max, high_z_s)
    if s_min > s_max:
        s_min, s_max = (
            max(2 * x_min - d, 2 * y_min + d),
            min(2 * x_max - d, 2 * y_max + d),
        )
    s = max(s_min, min(s_max, desired_s))
    x, y = (s + d) / 2.0, (s - d) / 2.0
    z = (224 + 32 * s - v) / K
    return x, y, z


def _canonical(images, facing, centers):
    keys = {name: PREFIX + facing + "_" + name for name in WOOD_PALETTE}
    for name, rgb in WOOD_PALETTE.items():
        if name.startswith("plank_"):
            delta = (18, 2, -4) if facing == "E" else (35, 20, 12)
            rgb = tuple(
                max(0, min(255, channel + shift)) for channel, shift in zip(rgb, delta)
            )
        _material(images, keys[name], rgb)
    mesh = Mesh()
    dark, mid, light, rim = (
        keys[name] for name in ("plank_dark", "plank_mid", "plank_light", "rim")
    )

    half = 0.50
    y0, y1 = -0.50, 1.50
    wall_inner = half - 0.065
    inner_y0, inner_y1 = y0 + 0.065, y1 - 0.065

    def face(points, material):
        mesh.face(points, material)

    x0, x1, iy0, iy1 = -half, half, y0, y1
    ix0, ix1, jy0, jy1 = -wall_inner, wall_inner, inner_y0, inner_y1
    face([(x0, y0, 0), (x0, y1, 0), (x1, y1, 0), (x1, y0, 0)], dark)
    face(
        [(ix0, jy0, 0.075), (ix1, jy0, 0.075), (ix1, jy1, 0.075), (ix0, jy1, 0.075)],
        dark,
    )
    bands = (
        (0, 0.055, dark),
        (0.055, 0.185, dark),
        (0.185, 0.193, dark),
        (0.193, 0.322, mid),
        (0.322, 0.330, dark),
        (0.330, 0.445, light),
        (0.445, 0.49, rim),
    )
    for z0, z1, material in bands:
        face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], material)
        face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], material)
        face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], material)
        face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], material)
    for z0, z1, material in ((0.075, 0.49, dark),):
        face([(ix0, jy0, z0), (ix0, jy1, z0), (ix0, jy1, z1), (ix0, jy0, z1)], material)
        face([(ix1, jy1, z0), (ix1, jy0, z0), (ix1, jy0, z1), (ix1, jy1, z1)], material)
        face([(ix1, jy0, z0), (ix0, jy0, z0), (ix0, jy0, z1), (ix1, jy0, z1)], material)
        face([(ix0, jy1, z0), (ix1, jy1, z0), (ix1, jy1, z1), (ix0, jy1, z1)], material)
    face([(x0, y0, 0.49), (x1, y0, 0.49), (ix1, jy0, 0.49), (ix0, jy0, 0.49)], rim)
    face([(x1, y1, 0.49), (x0, y1, 0.49), (ix0, jy1, 0.49), (ix1, jy1, 0.49)], rim)
    face([(x0, y1, 0.49), (x0, y0, 0.49), (ix0, jy0, 0.49), (ix0, jy1, 0.49)], rim)
    face([(x1, y0, 0.49), (x1, y1, 0.49), (ix1, jy1, 0.49), (ix1, jy0, 0.49)], rim)

    _box(
        mesh,
        (-wall_inner + 0.005, wall_inner - 0.005, inner_y0, inner_y1, 0.07, 0.405),
        keys["soil"],
    )

    leaves = (
        keys["stem"],
        keys["leaf_dark"],
        keys["leaf_mid"],
        keys["leaf_light"],
        keys["petal_dark"],
        keys["petal_mid"],
        keys["petal_light"],
        keys["pollen"],
    )
    for index, (u, v) in enumerate(centers):
        x, y, head_z = _root_from_source(u, v, index, facing)
        if facing == "S":
            x, y = -y, x
        _plant(mesh, x, y, head_z, index, leaves)

    if facing == "S":
        rotated = Mesh()
        for points, material, uv in mesh.faces:
            rotated.face([(p[1], -p[0], p[2]) for p in points], material, uv)
        mesh = rotated
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in SPRITES:
        return None
    facing, grid, expected_hash = SPRITES[name]
    if tuple(values[-2:]) != (128, 256) or props.get("Facing") != facing:
        raise ValueError(f"Unexpected source facing or canvas for {name}")
    if (
        props.get("GroupName"),
        props.get("CustomName"),
        props.get("SpriteGridPos"),
    ) != ("ESHF_flower bad02", "case", f"{grid[0]},{grid[1]}"):
        raise ValueError(f"Unexpected source properties for {name}")
    if art_hash(values, image) != expected_hash:
        raise ValueError(f"Restored source artwork changed for {name}")
    if source_art is None or set(SPRITES) - set(source_art):
        raise ValueError("All four source sprites are required for the whole planter")

    whole_source = _source_composite(facing, source_art)
    centers = _flower_centers(whole_source, facing)
    whole = _canonical(images, facing, centers)
    gx, gy = grid
    local = whole.transformed(dx=-gx, dy=-gy)
    clipped = partition(local, {**props, "_GridCells": CELLS[facing]})
    if clipped.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {clipped.triangles()}")
    description = (
        f"Source-matched 1-by-2-unit rectangular wood flower trough with an open planted soil bed, "
        f"{len(centers)} supported flower stems, finite leaves and orange flower heads; "
        f"{facing} grid section {grid}"
    )
    return clipped, description
