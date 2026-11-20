"""Finite, source-fitted barbed chain-link fence segment."""

import math
from statistics import median

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_wasteland_56", "shisan_wasteland_59"}
PREFIX = "wasteland_wire_mesh_barbed1_"
EXPECTED_VALUES = {
    "shisan_wasteland_56": (108, 487, 92, 227, 29, 16, 128, 256),
    "shisan_wasteland_59": (826, 189, 93, 224, 6, 18, 128, 256),
}
K = 78.383666


def _median_color(image, region, predicate):
    x0, y0, x1, y1 = region
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 140 and predicate(image.getpixel((x, y))[:3])
    ]
    if not pixels:
        pixels = [
            image.getpixel((x, y))[:3]
            for y in range(y0, y1)
            for x in range(x0, x1)
            if image.getpixel((x, y))[3] > 140
        ]
    return tuple(round(median(p[c] for p in pixels)) for c in range(3))


def _source_uv(p, values, size):
    x, y, z = p
    return (
        max(0.0, min(1.0, (64 + 64 * (x - y) - values[4]) / size[0])),
        max(0.0, min(1.0, (224 + 32 * (x + y) - K * z - values[5]) / size[1])),
    )


def _rod(mesh, a, b, r, material, sides=6):
    mesh.segment(a, b, r, material, sides=sides)


def _make_geometry(
    mesh,
    y,
    colors,
    values,
    size,
    post_material,
    wire_material,
    barb_material,
    base_material,
    stone_top,
):
    # Chamfered concrete footing follows the three visible courses of the sprite.
    rings = []
    for x0, x1, half, z in (
        (-0.421, 0.777, 0.224, 0),
        (-0.424, 0.780, 0.225, 0.172),
        (-0.341, 0.705, 0.132, 0.525),
    ):
        rings.append(
            [(x0, y - half, z), (x1, y - half, z), (x1, y + half, z), (x0, y + half, z)]
        )
    mesh.face(rings[0][::-1], base_material)
    mesh.face(rings[-1], stone_top, [_source_uv(p, values, size) for p in rings[-1]])
    for lo, hi in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([lo[i], lo[j], hi[j], hi[i]], base_material)
    # Rusted end uprights and the rails terminate in overlapping, load-bearing joints.
    left, right = -0.244, 0.662
    bottom, top = 0.72, 1.79
    for x in (left, right):
        r = 0.031 if x == left else 0.012
        mesh.frustum(
            x,
            y,
            0.495,
            r,
            r * 0.82,
            (1.64 if x == left else 1.31),
            post_material,
            sides=8,
        )
    for z, thick in ((bottom, 0.025), (top, 0.023)):
        _rod(mesh, (left, y, z), (right, y, z), thick, post_material, sides=8)
    # Diagonal chain-link strands form a real open diamond grid. Endpoints overlap the rails/posts.
    lo, hi = left + 0.020, right - 0.006
    span_z = top - bottom - 0.06
    pitch = 0.165
    # Each strand is clipped at panel bounds, and rods cross at every cell intersection.
    for family in (-1, 1):
        offset = -span_z + (0.007 if family == -1 else 0)
        while offset <= hi - lo + span_z:
            # z = family*(x-lo) + offset in panel-local coordinates, with half-slope diamonds.
            slope = family * 0.95
            crossings = []
            for x in (lo, hi):
                z = bottom + 0.03 + offset + slope * (x - lo)
                if bottom + 0.016 <= z <= top - 0.015:
                    crossings.append((x, z))
            for z in (bottom + 0.016, top - 0.015):
                x = lo + (z - bottom - 0.03 - offset) / slope
                if lo <= x <= hi:
                    crossings.append((x, z))
            unique = []
            for p in crossings:
                if not any(math.dist(p, q) < 1e-6 for q in unique):
                    unique.append(p)
            if len(unique) >= 2:
                a, b = unique[:2]
                _rod(mesh, (a[0], y, a[1]), (b[0], y, b[1]), 0.008, wire_material, 6)
            offset += pitch

    # Concertina coils: a continuous helical wire, supported by short brackets fixed to the top rail.
    coil_center_z = 2.17
    coil_radius = 0.285
    coil_start, coil_end = left - 0.055, right + 0.055
    turns = 5.1
    steps = 112
    rows = []
    for i in range(steps + 1):
        t = i / steps
        angle = math.tau * turns * t
        c, s = math.cos(angle), math.sin(angle)
        x = coil_start + (coil_end - coil_start) * t
        center = (x, y + coil_radius * c, coil_center_z + coil_radius * s)
        # The radial and binormal axes keep the closed tube consistent along the helix.
        axial = coil_end - coil_start
        arc = math.tau * turns * coil_radius
        length = math.hypot(arc, axial)
        row = []
        for j in range(5):
            a = j * math.tau / 5
            u, v = 0.010 * math.cos(a), 0.010 * math.sin(a)
            row.append(
                (
                    center[0] - v * arc / length,
                    center[1] + c * u - axial * s * v / length,
                    center[2] + s * u + axial * c * v / length,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], wire_material)
    for lo, hi in zip(rows, rows[1:]):
        for j in range(5):
            k = (j + 1) % 5
            mesh.face([lo[j], lo[k], hi[k], hi[j]], wire_material)
    mesh.face(rows[-1], wire_material)
    for i in range(6):
        x = coil_start + (coil_end - coil_start) * i / 5
        t = i / 5
        ang = math.tau * turns * t
        coil = (
            x,
            y + coil_radius * math.cos(ang),
            coil_center_z + coil_radius * math.sin(ang),
        )
        _rod(mesh, (x, y, top - 0.02), coil, 0.018, post_material, 6)
    # Short four-point barbs are physically attached to the coil at regular stations.
    for i in range(11):
        t = (i + 0.35) / 11
        ang = math.tau * turns * t
        center = (
            coil_start + (coil_end - coil_start) * t,
            y + coil_radius * math.cos(ang),
            coil_center_z + coil_radius * math.sin(ang),
        )
        for dy, dz in (
            (0.052, 0.045),
            (-0.052, 0.045),
            (0.052, -0.045),
            (-0.052, -0.045),
        ):
            tip = (
                center[0] + (0.052 if i % 2 else -0.052),
                center[1] + dy,
                center[2] + dz,
            )
            _rod(mesh, center, tip, 0.010, barb_material, 5)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != EXPECTED_VALUES[name]:
        raise ValueError("Audited source trim changed for " + name)
    if props.get("CustomName") != "Barbed1" or props.get("GroupName") != "Wire Mesh":
        raise ValueError("Unexpected source object properties")
    if source_art is None or source_art.get(name, (None,))[0] != values:
        raise ValueError("Exact source artwork is required")
    source = source_art[name][1].convert("RGBA")
    stem = PREFIX + name + "_"
    textures = {
        key: stem + key for key in ("rust", "wire", "barbs", "stone", "stone_top")
    }
    if textures["rust"] not in images:
        rust = _median_color(
            source,
            (0, 0, *source.size),
            lambda c: c[0] > c[1] * 1.17 and c[0] > c[2] * 1.14 and c[0] < 170,
        )
        wire = _median_color(
            source, (0, 0, *source.size), lambda c: abs(c[0] - c[1]) < 20 and c[0] < 125
        )
        stone = _median_color(
            source,
            (0, source.height * 3 // 4, source.width, source.height),
            lambda c: c[0] > c[1] * 0.78 and c[1] > c[2] * 0.72,
        )
        barb = tuple(max(0, min(255, int(c * 0.78))) for c in wire)
        for key, color in (
            ("rust", rust),
            ("wire", wire),
            ("barbs", barb),
            ("stone", tuple(round(0.68 * c + 31) for c in stone)),
        ):
            images[textures[key]] = Image.new("RGBA", (8, 8), color + (255,))
        # Opaque source stone is used only on the top footprint, excluding transparent margins.
        opaque = Image.new("RGBA", source.size, stone + (255,))
        opaque.alpha_composite(source)
        opaque.putalpha(Image.new("L", opaque.size, 255))
        images[textures["stone_top"]] = opaque
    mesh = Mesh()
    _make_geometry(
        mesh,
        -0.056,
        {},
        values,
        source.size,
        textures["rust"],
        textures["wire"],
        textures["barbs"],
        textures["stone"],
        textures["stone_top"],
    )
    if props.get("Facing") == "E":
        # E artwork shows the same segment from its opposite end; reflect the whole
        # section around its world origin so the stone foot and post stay source-anchored.
        for index, (points, material, face_uv) in enumerate(mesh.faces):
            reflected = [(p[1], p[0], p[2]) for p in points]
            if material == textures["stone_top"]:
                face_uv = [_source_uv(p, values, source.size) for p in reflected]
            mesh.faces[index] = (reflected[::-1], material, face_uv[::-1])
            if index in mesh.face_normals:
                mesh.face_normals[index] = [
                    (n[1], n[0], n[2]) for n in mesh.face_normals[index][::-1]
                ]
    return (
        mesh,
        "freestanding stone-footed rust frame with physically open diagonal chain-link strands, supported helical concertina coil, and attached barbs",
    )
