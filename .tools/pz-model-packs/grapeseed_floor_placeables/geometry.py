"""Reference-shaped pallet stacks, steel drums and hollow rubber tire stacks."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from grapeseed_workshop_drum import make as workshop_drum

OWNER = "42Grapeseed"
PREFIX = "grapeseed_floor_placeables_"
PALETTES = {
    "deck": (147, 117, 83),
    "blocks": (103, 77, 51),
    "steel": (82, 105, 109),
    "steel_rim": (66, 84, 89),
    "steel_lid": (78, 82, 78),
    "bung": (56, 61, 61),
    "rubber": (61, 61, 59),
    "rubber_side": (72, 71, 66),
    "rubber_inner": (45, 45, 45),
}
PALLETS = {5: 6, 6: 4, 7: 9, 13: 3, 14: 5, 15: 11}
NAMES = tuple(
    f"location_gas_paperco_01_{i}" for i in (*PALLETS, 11, 12, 32, 33, 34, 35, 36, 37)
)


def point(u, v, z=0):
    d = (u - 64) / 64
    s = (v - 224 + 78.383666 * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def box(m, x0, x1, y0, y1, z0, z1, key):
    m.box(x0, x1, y0, y1, z0, z1, PREFIX + key)


def pallets(n, values):
    m = Mesh()
    oy = values[5]
    x0, x1 = -0.476, 0.475
    y0, y1 = -0.477, 0.476
    z_top = (224 + 32 * (x0 + y0) - oy) / 78.383666
    step = z_top / PALLETS[n]
    for index in range(PALLETS[n]):
        z = index * step
        for y in (-0.410, 0.407):
            box(
                m,
                x0 + 0.014,
                x1 - 0.016,
                y - 0.057,
                y + 0.057,
                z,
                z + step * 0.23,
                "deck",
            )
        for x in (-0.411, 0, 0.411):
            box(
                m,
                x - 0.057,
                x + 0.057,
                y0 + 0.020,
                y1 - 0.024,
                z + step * 0.207,
                z + step * 0.84,
                "blocks",
            )
        for y in (-0.380, -0.189, 0.003, 0.193, 0.380):
            box(m, x0, x1, y - 0.083, y + 0.088, z + step * 0.79, z + step, "deck")
    return m


def ring(m, x, y, sections, sides, closed):
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r, _ in sections
    ]
    if not closed:
        m.face(rows[0][::-1], PREFIX + sections[0][-1])
    else:
        rows.append(rows[0])
    height = max(z for z, _, _ in sections) - sections[0][0]
    radius = max(r for _, r, _ in sections)
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        next_level = (level + 1) % len(sections)
        material = PREFIX + sections[next_level][2]
        if (
            material.endswith("rubber_side")
            and max(sections[level][0], sections[next_level][0])
            < sections[0][0] + height * 0.2
        ):
            material = PREFIX + "rubber"
        v = []
        for section in (sections[level], sections[(level + 1) % len(sections)]):
            z, r, _ = section
            if material.endswith("rubber_side"):
                v.append(max(0, min(1, (r / radius - 0.65) / 0.35)))
            else:
                v.append(1 - (z - sections[0][0]) / height)
        v0, v1 = v
        for i in range(sides):
            j = (i + 1) % sides
            uv = [
                (i / sides, v0),
                ((i + 1) / sides, v0),
                ((i + 1) / sides, v1),
                (i / sides, v1),
            ]
            m.face(
                [a[i], a[j], b[j], b[i]],
                material,
                uv if all(0 <= p[1] <= 1 for p in uv) else None,
            )
    if not closed:
        m.face(rows[-1], PREFIX + sections[-1][-1])


def tires(n, values):
    m = Mesh()
    _, _, w, h, ox, oy, *_ = values
    levels = 3 if n < 35 else 2
    radius = (min(w, 83) - 1) / (128 * math.sqrt(2))
    step = (h - radius * 64 * math.sqrt(2)) / (levels * 78.383666)
    x, y, _ = point(ox + w / 2, oy + h - radius * 32 * math.sqrt(2))
    off = {32: 0, 33: 0.023, 34: 0.046, 35: 0, 36: 0.023, 37: 0.016}[n]
    profile = (
        (0, 0.863, "rubber_side"),
        (0.090, 0.953, "rubber_side"),
        (0.293, 1, "rubber"),
        (0.778, 0.986, "rubber"),
        (0.938, 0.927, "rubber_side"),
        (1, 0.826, "rubber_side"),
        (0.993, 0.704, "rubber_side"),
        (0.874, 0.650, "rubber_inner"),
        (0.104, 0.650, "rubber_inner"),
        (0, 0.729, "rubber_side"),
    )
    for i in range(levels):
        shift = off * (i % 2 - 0.25)
        z = i * (step - 0.006)
        ring(
            m,
            x + shift,
            y - shift,
            [(z + step * ll, radius * r, key) for ll, r, key in profile],
            16,
            True,
        )
    return m


def tire_finish(mesh, name, image, images):
    # Top course is common to both stack heights. Follow its ellipse so the tread,
    # shoulder and inner bead each sample only their own band of rubber.
    alpha = image.getchannel("A")
    top = alpha.point(lambda a: 255 if a >= 200 else 0).getbbox()[1]
    xs = [x for x in range(image.width) if alpha.getpixel((x, top + 2)) >= 200]
    center = (min(xs) + max(xs)) / 2
    for role in ("rubber", "rubber_side", "rubber_inner"):
        field = Image.new("RGBA", (144, 16))
        for ix in range(field.width):
            t = math.tau * ix / (field.width - 1) - math.pi / 4
            horizontal = 0.85 * math.sin(t)
            arc = math.sqrt(1 - horizontal * horizontal)
            for iy in range(field.height):
                v = iy / (field.height - 1)
                if role == "rubber":
                    x = center + 36 * horizontal
                    y = top + 18 + 18 * arc + 2 + 14 * v
                elif role == "rubber_side":
                    r = 30.5 + 4.5 * v
                    x = center + r * horizontal
                    y = top + 19 + 0.5 * r * arc + 1.5 * v
                else:
                    x = center + 21 * horizontal
                    y = top + 18 - 12 * arc + 2 + 9 * v
                color = image.getpixel((round(x), round(y)))
                if color[3] < 200:
                    raise ValueError(f"{name} samples outside solid rubber on {role}")
                rgb = color[:3]
                field.putpixel(
                    (ix, iy), tuple(min(255, round(c * 1.13)) for c in rgb) + (255,)
                )
        images[name + "_" + role] = field
    mesh.faces = [
        (ps, name + "_" + mat.removeprefix(PREFIX), uv) for ps, mat, uv in mesh.faces
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    for key, rgb in PALETTES.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if n in PALLETS:
        mesh = pallets(n, values)
        label = "Stacked timber pallets with separated deck boards, runner blocks and open channels"
    elif n in (11, 12):
        return workshop_drum(name, values, image, images)
    else:
        mesh = tires(n, values)
        tire_finish(mesh, name, image, images)
        return (
            mesh,
            "Stacked rubber tires with hollow centers, thick sidewalls and circumferential tread wear",
        )
    paint_observed_faces(mesh, name, values, image, images)
    return mesh, label
