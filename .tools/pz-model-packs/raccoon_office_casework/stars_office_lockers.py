"""Build the three adjoining Stars Office steel locker sections."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = ("shisan_rpd5_77", "shisan_rpd5_78", "shisan_rpd5_79")
SLUG = "stars_office_lockers"


def _mat(images, key, color):
    name = SLUG + "_" + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), color + (255,))
    return name


def _sample(image, bounds):
    x0, y0, x1, y1 = bounds
    samples = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 200
    ]
    if not samples:
        raise ValueError(f"No opaque samples in {bounds}")
    samples.sort(key=lambda c: c[1])
    return tuple(sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3))


def _canvas(images, name, entry, metal, metal_only=False):
    key = (
        SLUG + "_art_" + name.rsplit("_", 1)[1] + ("_metal" if metal_only else "_full")
    )
    if key not in images:
        values, art = entry
        image = Image.new("RGBA", (values[-2], values[-1]), metal + (255,))
        image.alpha_composite(art, (values[4], values[5]))
        images[key] = image
        if metal_only:
            for y in range(image.height):
                for x in range(image.width):
                    r, g, b, a = image.getpixel((x, y))
                    if a > 0 and r > 120 and r > g + 16 and g > b + 10:
                        image.putpixel((x, y), metal + (255,))
    return key


def _project(p, values):
    _, _, _, _, _, _, w, h = values
    scale = 1 if (w, h) == (64, 128) else 2
    x, y, z = p
    px = 32 * scale * (x - y) + w / 2
    py = h - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z
    return (px - 0.5) / (w - 1), (py - 0.5) / (h - 1)


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _door_panel(mesh, x0, x1, y0, y1, z0, z1, metal):
    mesh.box(x0, x1, y0, y1, z0, z1, metal)


def _open_box(mesh, cx, cy, z0, cardboard, dark):
    x0, x1 = cx - 0.225, cx + 0.225
    y0, y1 = cy - 0.185, cy + 0.185
    z1 = z0 + 0.37
    t = 0.014

    def ring(x0, x1, y0, y1, z):
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

    foot = ring(x0, x1, y0, y1, z0)
    lip = ring(x0, x1, y0, y1, z1)
    inside = ring(x0 + t, x1 - t, y0 + t, y1 - t, z1)
    bottom = ring(x0 + t, x1 - t, y0 + t, y1 - t, z0 + 0.024)
    mesh.face(foot[::-1], cardboard)
    mesh.face(bottom, dark)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([foot[i], foot[j], lip[j], lip[i]], cardboard)
        mesh.face([lip[i], lip[j], inside[j], inside[i]], cardboard)
        mesh.face([inside[i], inside[j], bottom[j], bottom[i]], dark)
    mesh.box(
        x0 - 0.04, x0 + 0.01, y0 + 0.008, y1 - 0.008, z1 - 0.007, z1 + 0.011, cardboard
    )
    mesh.box(
        x1 - 0.01, x1 + 0.04, y0 + 0.006, y1 - 0.006, z1 - 0.008, z1 + 0.012, cardboard
    )


def _locker(
    images, section, source_entry, metal, trim, dark, handle, rust, cardboard, boxdark
):
    m = Mesh()
    z0 = 0.0
    zt = 1.84
    # The closed steel case has a closed shell and a real front opening behind its door.
    m.box(-0.46, 0.39, -0.48, -0.455, z0, zt, metal)
    m.box(-0.459, -0.435, -0.460, 0.45, z0, zt, metal)
    m.box(0.365, 0.389, -0.461, 0.45, z0, zt, metal)
    m.box(-0.440, 0.370, -0.458, 0.449, z0, z0 + 0.025, dark)
    m.box(-0.468, 0.398, -0.487, 0.456, zt - 0.028, zt + 0.004, trim)
    # A shallow toe-kick and reinforced case edges.
    m.box(-0.455, 0.385, -0.485, -0.465, z0, z0 + 0.10, dark)
    m.box(-0.445, -0.420, 0.448, 0.466, z0 + 0.06, zt - 0.05, trim)
    m.box(0.345, 0.370, 0.448, 0.466, z0 + 0.06, zt - 0.05, trim)
    # A dark interior and one shelf remain visible when the nearest door is open.
    m.box(-0.420, 0.345, -0.460, -0.410, z0 + 0.10, zt - 0.08, dark)
    m.box(-0.395, 0.320, -0.416, 0.443, 0.82, 0.845, trim)
    m.box(-0.395, 0.320, -0.416, 0.443, 1.22, 1.245, trim)
    # Closed doors on the two rear bays; the nearest bay receives a door below in open pose.
    door = _mat(images, "door_surface", (79, 86, 78))
    if section != "open":
        _door_panel(m, -0.42, 0.34, 0.452, 0.482, 0.075, zt - 0.055, door)
        # Border returns, raised seam and a small horizontal pull/latch.
        m.box(-0.42, -0.395, 0.478, 0.494, 0.075, zt - 0.055, trim)
        m.box(0.315, 0.34, 0.478, 0.494, 0.075, zt - 0.055, trim)
        m.box(-0.398, 0.318, 0.477, 0.492, 0.075, 0.10, trim)
        m.box(-0.398, 0.318, 0.477, 0.492, zt - 0.09, zt - 0.055, trim)
        m.box(0.19, 0.28, 0.480, 0.512, 1.10, 1.15, handle)
        m.box(0.252, 0.270, 0.508, 0.520, 0.96, 1.15, handle)
        m.box(-0.416, -0.404, 0.484, 0.499, 0.15, 0.34, rust)
        m.box(0.325, 0.337, 0.484, 0.499, 1.52, 1.70, rust)
    else:
        # The front door is a hinged plate swung open toward the room and left on screen.
        leaf = Mesh()
        leaf.box(-0.835, -0.015, -0.018, 0.018, z0, zt - 0.055, door)
        # Inner stiffener and handle travel with the door.
        leaf.box(-0.82, -0.80, 0.015, 0.035, 0.12, zt - 0.11, trim)
        leaf.box(-0.15, -0.07, 0.016, 0.040, 1.28, 1.33, handle)
        leaf.box(-0.09, -0.075, 0.037, 0.052, 1.16, 1.33, handle)
        leaf = leaf.transformed(degrees=-30, dx=0.34, dy=0.462)
        m.add(leaf)
        for z in (0.17, 1.45):
            m.box(0.318, 0.368, 0.443, 0.481, z, z + 0.104, trim)
        for z in (0.16, 0.62, 1.08, 1.54):
            m.box(-0.448, -0.420, 0.425, 0.49, z, z + 0.11, rust)
    # One open corrugated shipping carton sits on the middle bay's roof.
    if section == "box":
        _open_box(m, -0.05, 0, zt - 0.01, cardboard, boxdark)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES) <= source_art.keys():
        raise ValueError("All three locker source sections are required")
    if (
        props.get("CustomName") != "Lockers"
        or props.get("GroupName") != "Stars office"
        or props.get("Facing") != "W"
    ):
        raise ValueError("Unexpected Stars Office locker metadata")
    section = {
        "shisan_rpd5_77": "open",
        "shisan_rpd5_78": "box",
        "shisan_rpd5_79": "closed",
    }[name]
    entry = source_art[name]
    metal_color = _sample(source_art["shisan_rpd5_78"][1], (35, 60, 80, 160))
    trim_color = metal_color
    metal = _mat(images, "metal", metal_color)
    trim = _mat(images, "trim", trim_color)
    dark = _mat(images, "cavity", (28, 30, 28))
    handle = _mat(images, "handle", (179, 171, 135))
    rust = _mat(images, "rust", (91, 55, 38))
    cardboard = _mat(images, "cardboard", (174, 144, 83))
    boxdark = _mat(images, "box_interior", (54, 43, 25))
    canvas = _canvas(images, name, entry, metal_color)
    metal_canvas = _canvas(images, name, entry, metal_color, True)
    m = _locker(
        images, section, entry, metal, trim, dark, handle, rust, cardboard, boxdark
    )
    m = m.transformed(dx=0.0625, dy=-0.0625)
    # Source art samples the observed outward surfaces in this facing; keep geometry in the section's local origin.
    faces = []
    for points, material, uv in m.faces:
        n = _normal(points)
        visible = n[0] * 0.58 + n[1] * 0.58 > 1e-8 or n[2] > 1e-8
        projected = [_project(p, values) for p in points]
        inbounds = all(
            -1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in projected
        )
        if visible and inbounds and material not in {dark, boxdark, rust}:
            faces.append(
                (points, canvas if material == cardboard else metal_canvas, projected)
            )
        else:
            faces.append((points, material, uv if uv else [(0.5, 0.5)] * len(points)))
    m.faces = faces
    return (
        m,
        "One floor-standing steel locker bay with a closed case, source-specific door pose, aged metal trim, and observed open carton where present",
    )
