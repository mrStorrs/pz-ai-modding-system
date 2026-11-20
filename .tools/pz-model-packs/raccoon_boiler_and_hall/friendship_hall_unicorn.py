"""Source-matched freestanding unicorn statue for Friendship Hall."""

import math

from authored_models import project_front
from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd5_42", "shisan_rpd5_43"}
PREFIX = "friendship_unicorn_"
EXPECTED = {
    "shisan_rpd5_42": ("S", (128, 256)),
    "shisan_rpd5_43": ("E", (128, 256)),
}

COLORS = {
    "pedestal": (42, 40, 24),
    "pedestal_side": (54, 49, 28),
    "trim": (104, 104, 63),
    "gold": (155, 119, 49),
    "plate": (173, 163, 116),
    "dark": (33, 28, 19),
    "top": (108, 61, 48),
    "top_light": (152, 91, 75),
    "coat": (123, 72, 55),
    "coat_light": (161, 101, 80),
    "coat_dark": (65, 39, 33),
    "hoof": (42, 29, 22),
    "mane": (185, 133, 101),
    "mane_light": (195, 157, 103),
    "horn": (216, 181, 112),
    "eye": (26, 19, 16),
}


def _material(images, name, color):
    key = PREFIX + name
    if key not in images:
        from PIL import Image

        images[key] = Image.new("RGBA", (4, 4), (*color, 255))
    return key


def _bone(mesh, a, b, ra, rb, material, sides=8):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (axis[1] * ref[2] - axis[2] * ref[1],
         axis[2] * ref[0] - axis[0] * ref[2],
         axis[0] * ref[1] - axis[1] * ref[0])
    ul = math.sqrt(sum(v * v for v in u))
    u = [v / ul for v in u]
    v = (axis[1] * u[2] - axis[2] * u[1],
         axis[2] * u[0] - axis[0] * u[2],
         axis[0] * u[1] - axis[1] * u[0])
    rings = []
    for point, radius in ((a, ra), (b, rb)):
        rings.append([
            tuple(point[k] + radius * (u[k] * math.cos(i * math.tau / sides)
                                       + v[k] * math.sin(i * math.tau / sides))
                  for k in range(3))
            for i in range(sides)
        ])
    first, last = rings
    mesh.face(first[::-1], material)
    mesh.face(last, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([first[i], first[j], last[j], last[i]], material)


def _loft_y(mesh, sections, material, sides=12):
    rings = []
    for y, z, rx, rz in sections:
        rings.append([
            (rx * math.cos(i * math.tau / sides), y,
             z + rz * math.sin(i * math.tau / sides))
            for i in range(sides)
        ])
    mesh.face(rings[0], material)
    mesh.face(rings[-1][::-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], upper[i], upper[j], lower[j]], material)


def _ellipsoid_xrot(mesh, center, radii, degrees, material, sides=12, rings=6):
    cx, cy, cz = center
    rx, ry, rz = radii
    angle = math.radians(degrees)
    ca, sa = math.cos(angle), math.sin(angle)
    levels = []
    for row in range(1, rings):
        phi = -math.pi / 2 + row * math.pi / rings
        levels.append([
            (cx + rx * math.cos(phi) * math.cos(i * math.tau / sides),
             cy + ry * math.cos(phi) * math.sin(i * math.tau / sides) * ca
             - rz * math.sin(phi) * sa,
             cz + ry * math.cos(phi) * math.sin(i * math.tau / sides) * sa
             + rz * math.sin(phi) * ca)
            for i in range(sides)
        ])
    bottom = (cx, cy + rz * sa, cz - rz * ca)
    top = (cx, cy - rz * sa, cz + rz * ca)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom, levels[0][j], levels[0][i]], material)
        mesh.face([levels[-1][i], levels[-1][j], top], material)
    for lower, upper in zip(levels, levels[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _side_plate(mesh, x, yc, zc, ry, rz, thickness, material, sides=12):
    outline = [(yc + ry * math.cos(i * math.tau / sides),
                zc + rz * math.sin(i * math.tau / sides)) for i in range(sides)]
    front = [(x + thickness / 2, y, z) for y, z in outline]
    back = [(x - thickness / 2, y, z) for y, z in outline]
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([front[i], back[i], back[j], front[j]], material)


def _medallion(mesh, x, yc, zc, radius, material):
    for i in range(20):
        a0, a1 = math.tau * i / 20, math.tau * (i + 1) / 20
        p0 = (x, yc + radius * math.cos(a0), zc + radius * math.sin(a0))
        p1 = (x, yc + radius * math.cos(a1), zc + radius * math.sin(a1))
        _bone(mesh, p0, p1, 0.009, 0.009, material, 5)
    _side_plate(mesh, x + 0.01, yc, zc, radius * 0.38, radius * 0.38,
                0.018, material, 8)


def _pedestal(mesh, materials):
    dark, side = materials["pedestal"], materials["pedestal_side"]
    trim, gold, plate = materials["trim"], materials["gold"], materials["plate"]
    top, top_light = materials["top"], materials["top_light"]
    mesh.box(-0.49, 0.49, -0.49, 0.49, 0.0, 0.12, dark)
    mesh.box(-0.44, 0.44, -0.44, 0.44, 0.12, 0.18, trim)
    mesh.box(-0.40, 0.40, -0.40, 0.40, 0.18, 0.70, dark)
    for x in (-0.36, 0.36):
        mesh.box(x - 0.035, x + 0.035, -0.405, 0.405, 0.21, 0.66, side)
    for y in (-0.36, 0.36):
        mesh.box(-0.365, 0.365, y - 0.035, y + 0.035, 0.21, 0.66, side)
    mesh.box(-0.44, 0.44, -0.44, 0.44, 0.70, 0.77, trim)
    mesh.box(-0.47, 0.47, -0.47, 0.47, 0.77, 0.81, gold)
    mesh.box(-0.48, 0.48, -0.48, 0.48, 0.81, 0.88, dark)
    mesh.box(-0.46, 0.46, -0.46, 0.46, 0.88, 0.91, trim)
    mesh.box(-0.49, 0.49, -0.49, 0.49, 0.91, 0.96, gold)
    mesh.box(-0.48, 0.48, -0.48, 0.48, 0.96, 1.00, top)
    mesh.box(-0.49, 0.49, -0.49, 0.49, 1.00, 1.16, top)
    mesh.box(-0.47, 0.47, -0.47, 0.47, 1.16, 1.19, top_light)

    # Recessed inset fields and gold keylines on the two source-visible faces.
    for z in (0.25, 0.62):
        mesh.box(-0.24, 0.24, 0.395, 0.411, z - 0.008, z + 0.008, gold)
        mesh.box(0.395, 0.411, -0.24, 0.24, z - 0.008, z + 0.008, gold)

    mesh.box(-0.008, 0.008, 0.394, 0.412, 0.29, 0.58, trim)
    mesh.box(0.394, 0.412, -0.008, 0.008, 0.29, 0.58, trim)

    # A small brass title plate is mounted to the head-facing pedestal side.
    mesh.box(-0.19, 0.19, 0.407, 0.43, 0.57, 0.68, gold)
    mesh.box(-0.165, 0.165, 0.426, 0.438, 0.594, 0.656, plate)
    for x in (-0.12, -0.06, 0.0, 0.06, 0.12):
        mesh.box(x - 0.018, x + 0.018, 0.436, 0.442, 0.617, 0.634, dark)


def _horse(mesh, materials):
    coat, light, dark = materials["coat"], materials["coat_light"], materials["coat_dark"]
    hoof, mane, mane_light, horn = (materials[k] for k in ("hoof", "mane", "mane_light", "horn"))
    eye = materials["eye"]

    _loft_y(mesh, [(-0.37, 1.43, 0.12, 0.14), (-0.27, 1.48, 0.20, 0.21),
                   (-0.08, 1.57, 0.23, 0.23), (0.12, 1.70, 0.21, 0.22),
                   (0.28, 1.80, 0.16, 0.17)], coat, 7)
    _ellipsoid_xrot(mesh, (0, 0.14, 1.77), (0.18, 0.27, 0.23), -28, light, 8, 4)
    _ellipsoid_xrot(mesh, (0, -0.25, 1.53), (0.20, 0.20, 0.22), 8, coat, 8, 4)

    # The rear legs brace on the plinth while the forelegs rear onto the crest.
    legs = [
        ((-0.13, -0.22, 1.46), (-0.15, -0.36, 1.30), (-0.15, -0.28, 1.205)),
        ((0.13, -0.22, 1.46), (0.14, -0.35, 1.29), (0.14, -0.27, 1.205)),
        ((-0.13, 0.14, 1.73), (-0.15, 0.28, 1.89), (-0.15, 0.42, 1.60)),
        ((0.13, 0.14, 1.73), (0.14, 0.30, 1.91), (0.14, 0.42, 1.60)),
    ]
    for index, (hip, knee, fetlock) in enumerate(legs):
        upper_r = 0.095 if index < 2 else 0.105
        _bone(mesh, hip, knee, upper_r, 0.064, coat, 7)
        mesh.ellipsoid(*knee, 0.068, 0.072, 0.075, light, 6, 3)
        _bone(mesh, knee, fetlock, 0.055, 0.038, coat, 6)
        mesh.ellipsoid(*fetlock, 0.044, 0.052, 0.046, coat, 6, 3)
        x, y, z = fetlock
        sole = 1.19 if index < 2 else 1.57
        mesh.box(x - 0.06, x + 0.06, y - 0.075, y + 0.075, sole, sole + 0.065, hoof)
        mesh.box(x - 0.061, x + 0.061, y - 0.076, y + 0.076, sole - 0.01, sole + 0.008, dark)

    # Curved rising neck and refined head profile.
    _ellipsoid_xrot(mesh, (0, 0.36, 1.90), (0.15, 0.31, 0.21), -34, coat, 6, 3)
    _ellipsoid_xrot(mesh, (0, 0.56, 2.06), (0.11, 0.17, 0.14), -18, light, 8, 4)
    _loft_y(mesh, [(0.54, 2.04, 0.105, 0.11), (0.64, 1.99, 0.09, 0.08),
                   (0.72, 1.94, 0.064, 0.06), (0.77, 1.92, 0.045, 0.045)], coat, 8)

    # The source crest is a separate upright support for the forehooves.
    _side_plate(mesh, 0.10, 0.40, 1.42, 0.17, 0.25, 0.09, dark, 12)
    _side_plate(mesh, 0.16, 0.40, 1.42, 0.145, 0.22, 0.025, materials["saddle"], 12)
    _medallion(mesh, 0.169, 0.40, 1.42, 0.075, materials["gold"])
    for y in (0.30, 0.50):
        _bone(mesh, (0.18, y, 1.22), (0.18, y + 0.025, 1.60), 0.012, 0.01,
              materials["gold"], 6)

    # Dorsal mane locks follow the rising neck; ears and the tapered unicorn horn are separate forms.
    locks = [(0.07, 1.79), (0.14, 1.88), (0.22, 1.97), (0.29, 2.04),
             (0.36, 2.10), (0.43, 2.16), (0.50, 2.20)]
    for i, (y, z) in enumerate(locks):
        side = -1 if i % 2 else 1
        a = (side * 0.052, y - 0.012, z - 0.085)
        b = (side * 0.09, y + 0.02, z + 0.035 + (0.025 if i % 3 == 0 else 0))
        _bone(mesh, a, b, 0.045 if i < 4 else 0.04, 0.012,
              mane_light if i % 2 == 0 else mane, 7)
    for side in (-1, 1):
        _bone(mesh, (side * 0.07, 0.52, 2.14), (side * 0.085, 0.49, 2.25),
              0.045, 0.012, mane, 7)
        _bone(mesh, (side * 0.095, 0.64, 2.05), (side * 0.105, 0.66, 2.06),
              0.018, 0.018, eye, 7)
        _bone(mesh, (side * 0.052, 0.75, 1.93), (side * 0.052, 0.77, 1.935),
              0.011, 0.007, dark, 6)

    _bone(mesh, (0, 0.66, 2.08), (0, 0.91, 2.18), 0.047, 0.002, horn, 10)
    for t in (0.18, 0.42, 0.66):
        y, z = 0.66 + t * 0.25, 2.08 + t * 0.10
        _bone(mesh, (-0.034 * (1 - t), y, z), (0.034 * (1 - t), y, z),
              0.006, 0.006, materials["gold"], 5)

    # Short tail with a grouped dark tuft, attached to the rump.
    tail = [(0, -0.36, 1.48), (0, -0.44, 1.43), (0, -0.49, 1.33), (0, -0.50, 1.27)]
    for a, b, r0, r1 in zip(tail, tail[1:], (0.052, 0.045, 0.038), (0.045, 0.038, 0.026)):
        _bone(mesh, a, b, r0, r1, dark, 8)
    for dx, dz in ((-0.045, 0), (0.0, -0.025), (0.045, 0.005)):
        _bone(mesh, (dx, -0.49, 1.32), (dx * 1.35, -0.51, 1.24 + dz),
              0.036, 0.006, coat, 7)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing, source_canvas = EXPECTED[name]
    if props.get("Facing") != facing or props.get("CustomName") != "Unicorn":
        raise ValueError(f"Source placement metadata changed for {name}")
    _, _, _, _, _, _, width, height = values
    if (width, height) != source_canvas:
        raise ValueError(f"Unexpected source canvas for {name}: {(width, height)}")

    materials = {key: _material(images, key, color) for key, color in COLORS.items()}
    materials["saddle"] = _material(images, "saddle", (106, 58, 42))
    if name not in images:
        images[name] = image.copy()
    mesh = Mesh()
    _pedestal(mesh, materials)
    _horse(mesh, materials)
    mesh.smooth({materials[k] for k in ("coat", "coat_light", "coat_dark", "mane", "mane_light")})
    if facing == "E":
        mesh = mesh.transformed(270)
    mesh = project_front(mesh, name, values, image)
    return mesh, "Freestanding unicorn sculpture with articulated horse anatomy, flank saddle, horn, mane, and layered Friendship Hall pedestal"
