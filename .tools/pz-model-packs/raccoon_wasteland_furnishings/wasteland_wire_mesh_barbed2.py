"""Physical single-tile barbed-wire fence for the two observed source facings."""

import math
import random

from PIL import Image

from model_geometry import Mesh
from begonia_furniture import orient


NAMES = {"shisan_wasteland_57", "shisan_wasteland_58"}
PREFIX = "wasteland_wire_mesh_barbed2_"


def _make_material(images, key, source, selector, fallback, seed, size=32):
    if key in images:
        return key
    pixels = []
    for im in source:
        rgba = im.convert("RGBA")
        for y in range(rgba.height):
            for x in range(rgba.width):
                r, g, b, a = rgba.getpixel((x, y))
                if a >= 112 and selector(r, g, b, x, y, im.width, im.height):
                    pixels.append((r, g, b))
    if not pixels:
        pixels = [fallback]
    rng = random.Random(seed)
    out = Image.new("RGBA", (size, size))
    cells = max(4, size // 4)
    for y in range(cells):
        for x in range(cells):
            r, g, b = pixels[rng.randrange(len(pixels))]
            grain = rng.randrange(-7, 8)
            color = tuple(max(0, min(255, c + grain)) for c in (r, g, b)) + (255,)
            for dy in range(size // cells):
                for dx in range(size // cells):
                    out.putpixel(
                        (x * (size // cells) + dx, y * (size // cells) + dy), color
                    )
    images[key] = out
    return key


def _materials(images, source_art):
    source = [source_art[n][1] for n in sorted(NAMES)]
    stone = _make_material(
        images,
        PREFIX + "concrete",
        source,
        lambda r, g, b, x, y, w, h: (
            y > h * 0.78
            and max(r, g, b) - min(r, g, b) < 55
            and 240 <= r + g + b <= 390
        ),
        (94, 91, 81),
        71231,
    )
    light = _make_material(
        images,
        PREFIX + "concrete_light",
        source,
        lambda r, g, b, x, y, w, h: (
            y > h * 0.78 and max(r, g, b) - min(r, g, b) < 55 and 330 < r + g + b < 450
        ),
        (117, 114, 102),
        71235,
    )
    dark = _make_material(
        images,
        PREFIX + "concrete_dark",
        source,
        lambda r, g, b, x, y, w, h: (
            y > h * 0.78 and max(r, g, b) - min(r, g, b) < 55 and 210 < r + g + b < 300
        ),
        (67, 66, 59),
        71236,
    )
    rust = _make_material(
        images,
        PREFIX + "rusted_steel",
        source,
        lambda r, g, b, x, y, w, h: r > g * 1.30 and r > b * 1.20 and r < 150,
        (75, 39, 26),
        71232,
    )
    mesh_wire = _make_material(
        images,
        PREFIX + "galvanized_mesh",
        source,
        lambda r, g, b, x, y, w, h: (
            y > h * 0.43
            and y < h * 0.78
            and max(r, g, b) - min(r, g, b) < 24
            and r + g + b < 345
        ),
        (58, 59, 57),
        71233,
    )
    oxide = _make_material(
        images,
        PREFIX + "oxide_stain",
        source,
        lambda r, g, b, x, y, w, h: y > h * 0.78 and r > g * 1.10 and r > b * 1.08,
        (102, 57, 43),
        71237,
    )
    coil = _make_material(
        images,
        PREFIX + "dark_barbed_wire",
        source,
        lambda r, g, b, x, y, w, h: y < h * 0.46 and max(r, g, b) - min(r, g, b) < 22,
        (39, 40, 39),
        71234,
    )
    return stone, light, dark, rust, mesh_wire, coil, oxide


def _ring_mesh(center, ring, low, high):
    """Closed irregular concrete foot with a broad, sloped top."""
    cx, cy = center
    lower = [(cx + x, cy + y, low) for x, y in ring]
    middle = [(cx + x * 1.035, cy + y * 1.045, low + 0.105) for x, y in ring]
    upper_shape = [
        (
            x * 0.92 + (0.008 if i % 2 else -0.004),
            y * 0.90,
            high - (0.012 if i in (1, 5) else 0.0),
        )
        for i, (x, y) in enumerate(ring)
    ]
    upper = [(cx + x, cy + y, z) for x, y, z in upper_shape]
    m = Mesh()
    stone, light, dark = (
        PREFIX + "concrete",
        PREFIX + "concrete_light",
        PREFIX + "concrete_dark",
    )
    # A sampled base texture plus subtle source-derived face values retains the original mottled stone.
    mats = [stone, light, stone, dark, stone, light, dark, stone]
    m.face(list(reversed(lower)), stone)
    for level_a, level_b, mat_cycle in (
        (lower, middle, mats),
        (middle, upper, mats[::-1]),
    ):
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            m.face([level_a[i], level_a[j], level_b[j], level_b[i]], mat_cycle[i])
    # Triangulate the uneven top around an interior point; the native loader fans n-gons.
    center = tuple(sum(p[i] for p in upper) / len(upper) for i in range(3))
    for i in range(len(upper)):
        m.face([center, upper[i], upper[(i + 1) % len(upper)]], mats[i])
    return m


def _post(mesh, x, y, z0, z1, mat):
    half = 0.022
    mesh.box(x - half, x + half, y - half, y + half, z0, z1, mat)


def _line(mesh, a, b, r, mat, sides=6):
    mesh.segment(a, b, r, mat, sides=sides)


def _clip_diagonal(slope, intercept, x0, x1, z0, z1):
    points = []
    for x in (x0, x1):
        z = slope * x + intercept
        if z0 <= z <= z1:
            points.append((x, z))
    for z in (z0, z1):
        x = (z - intercept) / slope
        if x0 <= x <= x1:
            points.append((x, z))
    unique = []
    for p in points:
        if not any(abs(p[0] - q[0]) < 1e-7 and abs(p[1] - q[1]) < 1e-7 for q in unique):
            unique.append(p)
    if len(unique) < 2:
        return None
    return sorted(unique, key=lambda p: p[0])[:2]


def _fence(images, source_art):
    concrete, concrete_light, concrete_dark, rust, lattice, coilmat, oxide = _materials(
        images, source_art
    )
    m = Mesh()
    stone = _ring_mesh(
        (0.0, -0.1534),
        [
            (-0.46, -0.205),
            (0.35, -0.215),
            (0.49, -0.12),
            (0.48, 0.14),
            (0.32, 0.22),
            (-0.39, 0.21),
            (-0.50, 0.10),
            (-0.48, -0.12),
        ],
        0.0,
        0.36,
    )
    m.add(stone)
    post_x = (-0.432, 0.432)
    post_y = -0.1534
    for x in post_x:
        _post(m, x, post_y, 0.12, 1.93, rust)
        # Two narrow retaining collars at the stone entry and panel rail.
        for z in (0.335, 0.405, 1.78, 1.87):
            m.box(
                x - 0.029,
                x + 0.029,
                post_y - 0.029,
                post_y + 0.029,
                z,
                z + 0.018,
                lattice,
            )
        # Rust transfer on the footing top is present in both original painted views.
        outward = -1 if x < 0 else 1
        _line(
            m,
            (x, post_y - 0.006, 0.365),
            (x + outward * 0.075, post_y - 0.115, 0.365),
            0.005,
            oxide,
            sides=5,
        )

    # The actual panel is an open criss-cross mesh held between finite top and bottom rails.
    panel_x0, panel_x1 = -0.412, 0.412
    panel_z0, panel_z1 = 0.405, 1.765
    front_y, rear_y = post_y - 0.022, post_y + 0.022
    for y, z in ((front_y, panel_z0), (front_y, panel_z1)):
        _line(m, (panel_x0, y, z), (panel_x1, y, z), 0.014, rust, sides=6)
    # Diagonals are real bounded tubes; alternating depth prevents a false solid sheet at crossings.
    step = 0.115
    lo, hi = panel_z0 + 0.018, panel_z1 - 0.018
    for slope, y in ((1.0, front_y - 0.004), (-1.0, rear_y + 0.004)):
        for k in range(-20, 21):
            clipped = _clip_diagonal(
                slope,
                k * step + (0.04 if slope < 0 else 0.0),
                panel_x0,
                panel_x1,
                lo,
                hi,
            )
            if clipped:
                a, b = clipped
                _line(m, (a[0], y, a[1]), (b[0], y, b[1]), 0.0077, lattice, sides=6)

    # A horizontal tension wire and short stays physically tie the coil to the posts.
    _line(m, (-0.48, post_y, 1.895), (0.48, post_y, 1.895), 0.008, coilmat, sides=6)
    turns, steps_per_turn = 5.2, 12
    segments = int(turns * steps_per_turn)
    x_start, x_end = -0.56, 0.56
    radius, cy, cz = 0.23, -0.2087, 2.10
    phase = 1.16

    def coil_point(x):
        t = (x - x_start) / (x_end - x_start)
        angle = t * turns * math.tau + phase
        return (x, cy + radius * math.cos(angle), cz + radius * math.sin(angle))

    for x in (-0.43, 0.43):
        _line(m, (x, post_y, 1.84), coil_point(x), 0.010, rust, sides=6)

    path = []
    for i in range(segments + 1):
        t = i / segments
        angle = t * turns * math.tau + phase
        path.append(
            (
                x_start + (x_end - x_start) * t,
                cy + radius * math.cos(angle),
                cz + radius * math.sin(angle),
            )
        )
    for a, b in zip(path, path[1:]):
        _line(m, a, b, 0.0066, coilmat, sides=6)

    # Repeated paired pointed barbs make the upper wire visibly barbed, not a smooth spring.
    for i in range(1, 7):
        x = x_start + (x_end - x_start) * i / 7
        angle = (i / 7) * turns * math.tau + phase
        y = cy + radius * math.cos(angle)
        z = cz + radius * math.sin(angle)
        for dy, dz in ((-0.028, -0.035), (0.028, 0.035)):
            _line(m, (x, y, z), (x + 0.010, y + dy, z + dz), 0.0048, coilmat, sides=5)
        for dy, dz in ((0.028, -0.035), (-0.028, 0.035)):
            _line(m, (x, y, z), (x - 0.010, y + dy, z + dz), 0.0048, coilmat, sides=5)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Barbed2 requires both original orthogonal source facings")
    canonical = _fence(images, source_art)
    return orient(canonical, props), (
        "Single-cell concrete-footed steel-post fence; open diamond wire panel, "
        "individually bounded lattice strands, and a supported 5.5-turn barbed concertina coil"
    )
