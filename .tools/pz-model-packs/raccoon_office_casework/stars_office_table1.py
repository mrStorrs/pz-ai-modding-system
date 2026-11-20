"""Two-cell Stars office workstation with source-oriented S/E sections."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "stars_office_table1_"
NAMES = {f"shisan_rpd5_{index}" for index in range(68, 72)}
S_CELLS = [(0, 0), (1, 0)]
E_CELLS = [(0, 0), (0, 1)]


def texture(images, key, image, crop=None, fallback=(66, 67, 68)):
    if key not in images:
        sample = (image.crop(crop) if crop else image).convert("RGBA")
        pixels = [pixel[:3] for pixel in sample.getdata() if pixel[3] >= 128]
        color = (
            tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))
            if pixels
            else fallback
        )
        images[key] = Image.new("RGBA", (64, 64), color + (255,))
    return key


def source_patch(images, key, image, crop, fallback):
    if key not in images:
        sample = image.crop(crop).convert("RGBA")
        base = Image.new("RGBA", sample.size, fallback + (255,))
        base.alpha_composite(sample)
        images[key] = base.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def octagonal_crt(mesh, x0, x1, y0, y1, z0, z1, bevel, material):
    outline = [
        (x0 + bevel, z0),
        (x1 - bevel, z0),
        (x1, z0 + bevel),
        (x1, z1 - bevel),
        (x1 - bevel, z1),
        (x0 + bevel, z1),
        (x0, z1 - bevel),
        (x0, z0 + bevel),
    ]
    back = [(x, y0, z) for x, z in outline]
    front = [(x, y1, z) for x, z in outline]
    mesh.face(back, material)
    mesh.face(front[::-1], material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([back[j], back[i], front[i], front[j]], material)


def box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        mesh.faces[index] = (points, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def orient_e(mesh):
    # East-facing source cells run from y=1 (tower) toward y=0 (drawer pedestal).
    return mesh.transformed(-90, dx=0, dy=1)


def desktop(images, art):
    _, clean = art["shisan_rpd5_69"]
    _, tower = art["shisan_rpd5_68"]
    _, screen = art["shisan_rpd5_71"]
    _, drawers = art["shisan_rpd5_69"]
    return {
        "top": source_patch(
            images,
            PREFIX + "sampled_desktop",
            art["shisan_rpd5_70"][1],
            (75, 40, 91, 52),
            (69, 72, 74),
        ),
        "edge": texture(
            images,
            PREFIX + "sampled_desktop_edge",
            clean,
            (4, 99, 22, 111),
            (50, 51, 52),
        ),
        "frame": texture(
            images,
            PREFIX + "sampled_steel_frame",
            tower,
            (3, 104, 15, 129),
            (61, 57, 51),
        ),
        "tower": texture(
            images, PREFIX + "sampled_tower_case", tower, (26, 20, 34, 31), (52, 53, 53)
        ),
        "tower_front": texture(
            images,
            PREFIX + "sampled_tower_face",
            tower,
            (8, 32, 20, 43),
            (153, 151, 143),
        ),
        "plastic": texture(
            images,
            PREFIX + "sampled_monitor_case",
            screen,
            (2, 1, 12, 8),
            (210, 210, 198),
        ),
        "screen": texture(
            images,
            PREFIX + "sampled_monitor_screen",
            screen,
            (6, 4, 11, 8),
            (94, 104, 106),
        ),
        "keyboard": texture(
            images,
            PREFIX + "sampled_keyboard",
            screen,
            (42, 48, 67, 58),
            (197, 196, 182),
        ),
        "drawer": texture(
            images,
            PREFIX + "sampled_drawer_front",
            drawers,
            (54, 92, 75, 117),
            (72, 70, 61),
        ),
        "cabinet_side": texture(
            images,
            PREFIX + "sampled_pedestal_side",
            drawers,
            (83, 74, 105, 99),
            (63, 62, 56),
        ),
        "handle": texture(
            images,
            PREFIX + "sampled_handle",
            drawers,
            (32, 80, 44, 84),
            (130, 124, 102),
        ),
        "mouse": texture(
            images, PREFIX + "sampled_mouse", screen, (69, 37, 73, 41), (178, 177, 163)
        ),
        "cable": texture(
            images, PREFIX + "sampled_cable", tower, (66, 19, 82, 32), (43, 44, 45)
        ),
        "floor": texture(
            images,
            PREFIX + "sampled_lower_rail",
            tower,
            (8, 114, 20, 140),
            (49, 48, 44),
        ),
    }


def cable(mesh, points, material, radius=0.008):
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, radius, material, 6)


def tower(mesh, c):
    # Upright desktop PC at the left end; its front and side are separate real surfaces.
    box(mesh, (-0.39, -0.04, -0.31, 0.17, 0.91, 1.49), c["tower"])
    box(mesh, (-0.365, -0.065, 0.166, 0.227, 0.94, 1.45), c["tower_front"])
    # Drive bays, power indicator, ventilation slots and lower front panel.
    box(mesh, (-0.32, -0.18, 0.224, 0.235, 1.34, 1.385), c["frame"])
    box(mesh, (-0.32, -0.18, 0.224, 0.235, 1.255, 1.292), c["frame"])
    mesh.ellipsoid(-0.255, 0.231, 1.405, 0.018, 0.009, 0.018, c["cable"], 8, 4)
    for z in (1.13, 1.105, 1.08, 1.055):
        box(mesh, (-0.34, -0.13, 0.224, 0.237, z, z + 0.008), c["frame"])
    # Two observed thin leads loop behind the tower toward the CRT and keyboard.
    cable(
        mesh,
        [
            (-0.07, 0.12, 1.0),
            (0.08, 0.30, 0.98),
            (0.36, 0.31, 0.98),
            (0.63, 0.12, 0.98),
            (0.73, -0.28, 0.98),
        ],
        c["cable"],
    )
    cable(
        mesh,
        [
            (-0.04, 0.15, 0.98),
            (0.10, 0.34, 0.96),
            (0.40, 0.35, 0.96),
            (0.67, 0.02, 0.98),
            (0.80, -0.22, 1.0),
        ],
        c["cable"],
        0.006,
    )


def monitor(mesh, c):
    # Deep CRT housing, thick bezel, inset glass, lower chin and feet.
    octagonal_crt(mesh, 0.72, 1.28, -0.43, 0.04, 0.99, 1.48, 0.055, c["plastic"])
    box(mesh, (0.755, 1.245, 0.04, 0.086, 1.065, 1.421), c["frame"])
    box(mesh, (0.785, 1.215, 0.086, 0.096, 1.102, 1.385), c["screen"])
    box(mesh, (0.84, 1.14, 0.032, 0.111, 1.012, 1.059), c["plastic"])
    # Tilted-looking pedestal, attached to the case and the desktop.
    box(mesh, (0.92, 1.08, -0.26, -0.06, 0.90, 1.00), c["plastic"])
    box(mesh, (0.81, 1.19, -0.30, -0.06, 0.89, 0.92), c["plastic"])


def keyboard_mouse(mesh, c):
    box(mesh, (0.39, 0.91, 0.18, 0.43, 0.895, 0.925), c["keyboard"])
    # Raised compact key caps read as a real keyboard in close views.
    for row in range(4):
        count = 12 if row < 3 else 8
        for col in range(count):
            x0 = 0.415 + col * (0.46 / count) + (0.012 if row == 3 else 0)
            x1 = x0 + (0.025 if row < 3 else 0.041)
            y0 = 0.205 + row * 0.048
            box(mesh, (x0, x1, y0, y0 + 0.029, 0.925, 0.932), c["plastic"])
    # A separate off-white mouse beside the keyboard and its short cable.
    mesh.ellipsoid(1.02, 0.28, 0.915, 0.055, 0.082, 0.026, c["mouse"], 10, 5)
    cable(
        mesh,
        [(1.02, 0.20, 0.92), (0.99, 0.14, 0.92), (0.88, 0.19, 0.92)],
        c["cable"],
        0.006,
    )


def pedestal(mesh, c):
    x0, x1 = 0.68, 1.36
    y0, y1 = -0.24, 0.47
    box(mesh, (x0, x1, y0, y1, 0.12, 0.86), c["cabinet_side"])
    # Three independently bounded drawer fronts with recessed shadow gaps and pulls.
    for idx in range(3):
        z0 = 0.17 + idx * 0.215
        z1 = z0 + 0.196
        box(mesh, (x0 + 0.018, x1 - 0.018, y1 - 0.012, y1 + 0.019, z0, z1), c["drawer"])
        mesh.segment(
            (0.96, y1 + 0.021, z0 + 0.093),
            (1.08, y1 + 0.021, z0 + 0.093),
            0.010,
            c["handle"],
            8,
        )
        for hx in (0.97, 1.07):
            mesh.segment(
                (hx, y1 - 0.012, z0 + 0.093),
                (hx, y1 + 0.016, z0 + 0.093),
                0.009,
                c["handle"],
                8,
            )
    # Solid side panel and short bottom toe-kick are visible on the source end.
    box(
        mesh,
        (x1 - 0.015, x1 + 0.006, y0 + 0.025, y1 - 0.025, 0.16, 0.81),
        c["cabinet_side"],
    )
    box(mesh, (x0 + 0.015, x1 - 0.015, y0 - 0.014, y1, 0.12, 0.17), c["floor"])


def workbench(images, art):
    m = Mesh()
    c = desktop(images, art)
    # Two-cell desktop with rounded-looking chamfered edging and source-matched dark top.
    box(m, (-0.52, 1.52, -0.52, 0.52, 0.84, 0.90), c["edge"])
    box(m, (-0.50, 1.50, -0.50, 0.50, 0.90, 0.928), c["top"])
    # Steel square-tube frame: four legs, perimeter rails and the visible cross braces.
    for x in (-0.40, 1.40):
        for y in (-0.43, 0.43):
            box(m, (x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.0, 0.84), c["frame"])
    for z in (0.12, 0.78):
        box(m, (-0.40, 1.40, -0.43, -0.39, z, z + 0.045), c["frame"])
        box(m, (-0.40, 1.40, 0.39, 0.43, z, z + 0.045), c["frame"])
        for x in (-0.40, 1.40):
            box(m, (x - 0.025, x + 0.025, -0.40, 0.40, z, z + 0.045), c["frame"])
    # A lower cross-brace at the clear left end; it leaves the knee opening open.
    box(m, (-0.39, -0.34, -0.40, 0.40, 0.12, 0.165), c["floor"])
    devices = Mesh()
    tower(devices, c)
    monitor(devices, c)
    keyboard_mouse(devices, c)
    m.add(devices)
    pedestal(m, c)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Stars office workstation requires all four verified source sprites"
        )
    whole_s = workbench(images, source_art)
    facing = props.get("Facing")
    if facing == "S":
        cells = S_CELLS
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        whole = whole_s
    elif facing == "E":
        cells = E_CELLS
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        whole = orient_e(whole_s)
    else:
        raise ValueError(f"Unexpected workstation facing {facing!r}")
    local = whole.transformed(dx=-gx, dy=-gy)
    relative_cells = [(x - gx, y - gy) for x, y in cells]
    section = partition(local, {"SpriteGridPos": "0,0", "_GridCells": relative_cells})
    return (
        section,
        "exclusive source-grid section of the steel-frame Stars office computer workstation",
    )
