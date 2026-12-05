"""Metal medical display cases with supported stock behind a tinted pane."""

from PIL import Image

from estate_service_cabinets.light_csl_cabinet import _shell
from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from estate_tabletop.light_jukebox_m1t1 import project_front
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in (32, 33, 34, 35)}


def material_patch(image, color):
    # Sample a contiguous opaque patch to preserve the tile artist's surface wear.
    best = None
    error = float("inf")
    pixels = image.load()
    for y in range(0, image.height - 3, 2):
        for x in range(0, image.width - 3, 2):
            sample = [pixels[x + dx, y + dy] for dy in range(4) for dx in range(4)]
            if any(p[3] < 255 for p in sample):
                continue
            distance = sum(sum(abs(p[k] - color[k]) for k in range(3)) for p in sample)
            if distance < error:
                best = (x, y, x + 4, y + 4)
                error = distance
    if best and error < 16 * 90:
        return image.crop(best)
    return Image.new("RGBA", (4, 4), (*color, 255))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    vax = int(name.rsplit("_", 1)[1]) <= 33
    colors = {
        "case": (174, 177, 177, 255),
        "unseen": (225, 229, 228, 255),
        "trim": (45, 130, 132, 255),
        "interior": (72, 94, 92, 255),
        "grille": (43, 46, 48, 255),
        "panes": (68, 155, 163, 55),
        "stock": (118, 157, 151, 255),
        "label": (180, 201, 187, 255),
        "cap": (205, 195, 171, 255),
        "ochre": (212, 171, 94, 255),
        "notice": (211, 169, 64, 255),
    }
    keys = {label: "estate_medical_" + label for label in colors}
    for label, rgb in colors.items():
        images[keys[label]] = Image.new("RGBA", (2, 2), rgb)
    if vax:
        for label in ("unseen", "stock", "label", "cap", "ochre", "interior"):
            keys[label] = f"{name}_vax_{label}"
            images[keys[label]] = material_patch(image, colors[label][:3])
    m = keys
    print_key = f"{name}_medical_art"
    field = Image.new("RGBA", (128, 256), colors["case"])
    field.alpha_composite(image, (values[4], values[5]))
    images[print_key] = field
    glass_key = f"{name}_window_print"
    if vax:
        window = field.copy()
        # The amber warning label is printed on the glass, while the bay stays clear.
        window.putdata([
            (red, green, blue, 255 if red > 155 and green > 85 and red - blue > 85 else 38)
            for red, green, blue, _ in field.getdata()
        ])
        images[glass_key] = window
    mesh = Mesh()
    top = 1.57 if vax else 1.82
    win_bottom, win_top = 0.77, (1.38 if vax else 1.54)
    x0, x1, y0, front = -0.46, 0.45, -0.435, 0.21
    _shell(
        mesh,
        x0,
        x1,
        y0,
        front,
        0,
        top,
        -0.383,
        0.377,
        win_bottom,
        win_top,
        m["grille"],
        m["unseen"],
        m["case"],
        m["trim"],
        m["grille"],
        m["interior"],
    )
    if vax:
        y1 = front
        b = [(x0, y0, 1.567), (x1, y0, 1.567), (x1, y1, 1.567), (x0, y1, 1.567)]
        t = [(x0, y0, 1.79), (x1, y0, 1.79), (x1, 0.017, 1.79), (x0, 0.017, 1.79)]
        lip = [(x0, y1, 1.611), (x1, y1, 1.611)]
        mesh.face(b[::-1], m["unseen"])
        mesh.face(t, m["unseen"])
        mesh.face([b[0], b[1], t[1], t[0]], m["unseen"])
        mesh.face([b[0], t[0], t[3], lip[0], b[3]], m["case"])
        mesh.face([b[1], b[2], lip[1], t[2], t[1]], m["case"])
        mesh.face([lip[0], t[3], t[2], lip[1]], m["grille"])
        mesh.face([b[3], lip[0], lip[1], b[2]], m["trim"])
    mesh.box(
        -0.386, 0.38, front - 0.006, front + 0.001, win_bottom - 0.004, win_top + 0.005, m["panes"]
    )
    if vax:
        # Keep the source window markings registered to the exterior glass.
        points, _, uv = mesh.faces[-3]
        mesh.faces[-3] = (points, glass_key, uv)
    for index in range(1 if vax else 3):
        height = win_bottom + 0.037 + (0.169 if vax else 0.21) * index
        mesh.box(-0.386, 0.380, -0.386, front - 0.034, height, height + 0.018, m["interior"])
        mesh.box(-0.385, 0.379, front - 0.038, front - 0.030, height + 0.005, height + 0.022, m["label"])
        for column in range(3 if vax else 6):
            x = -0.303 + column * 0.119
            lid = m["ochre"] if (column + index) % 3 == 0 else m["cap"]
            y = front - 0.139
            if vax:
                mesh.box(
                    x - 0.051,
                    x + 0.048,
                    y - 0.065,
                    y + 0.065,
                    height + 0.015,
                    height + 0.113,
                    m["stock"],
                )
                mesh.box(
                    x - 0.048,
                    x + 0.045,
                    y - 0.062,
                    y + 0.062,
                    height + 0.108,
                    height + 0.126,
                    lid,
                )
                mesh.box(x - 0.036, x + 0.039, y + 0.064, y + 0.067,
                         height + 0.043, height + 0.084, m["label"])
            else:
                mesh.frustum(x, y, height + 0.015, 0.034, 0.031, 0.094, m["stock"], 6)
                mesh.frustum(x, y, height + 0.109, 0.030, 0.030, 0.021, lid, 6)
                mesh.box(x - 0.017, x + 0.017, y + 0.025, y + 0.030,
                         height + 0.042, height + 0.074, m["label"])
    mesh.box(-0.30, 0.31, front - 0.005, front + 0.011, 0.32, 0.69, m["grille"])
    for row in range(5):
        z = 0.355 + row * 0.052
        mesh.box(-0.27, 0.275, front + 0.010, front + 0.016, z, z + 0.012, m["trim"])
    mesh.box(-0.222, -0.091, front + 0.008, front + 0.021, 0.579, 0.621, m["trim"])
    mesh.box(-0.204, -0.112, front + 0.020, front + 0.026, 0.588, 0.611, m["stock"])
    mesh.box(-0.27, 0.27, y0 - 0.012, y0 + 0.002, 0.14, 0.50, m["case"])
    for row in range(5):
        z = 0.19 + row * 0.03
        mesh.box(-0.21, 0.21, y0 - 0.016, y0 - 0.010, z, z + 0.010, m["grille"])
    if not vax:
        z = 1.185 if vax else 1.112
        mesh.box(-0.088, 0.057, front, front + 0.009, z, z + 0.148, m["notice"])
        for number in range(3):
            x = -0.061 + number * 0.036
            mesh.box(
                x,
                x + 0.021,
                front + 0.008,
                front + 0.013,
                z + 0.049 + 0.012 * (number % 2),
                z + 0.098,
                m["interior"],
            )
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh, dx=-0.016, dy=0.014)
    protected = {
        m["panes"],
        m["stock"],
        m["label"],
        m["interior"],
        m["cap"],
        m["ochre"],
        m["unseen"],
        m["notice"],
    }
    window_faces = [i for i, (_, key, _) in enumerate(mesh.faces) if key == glass_key]
    mesh = project_front(mesh, print_key, protected)
    for i in window_faces:
        points, _, uv = mesh.faces[i]
        mesh.faces[i] = (points, glass_key, uv)
    desc = "VAX vaccine" if vax else "MSL first-aid"
    return (
        mesh,
        f"{desc} tower with finite glazed medicine bay, stocked shelves and raised ventilation.",
    )
