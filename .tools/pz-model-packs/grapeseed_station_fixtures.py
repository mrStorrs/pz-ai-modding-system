"""Static Paper Co. double dispenser and street access cover."""

import math

from PIL import Image

import grapeseed_paperco_panel
from mesh_clip import partition
from model_geometry import Mesh
from source_fit import rectify, source_silhouette

PUMPS = ("location_gas_paperco_01_8", "location_gas_paperco_01_9")
COVER = "misc_street_details_01_2"
NAMES = (*PUMPS, COVER, *grapeseed_paperco_panel.NAMES)


def shell(mesh, bottom, top, material):
    def ring(bounds):
        x0, x1, y0, y1, z = bounds
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

    a, b = ring(bottom), ring(top)
    mesh.face(a[::-1], material)
    mesh.face(b, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([a[i], a[j], b[j], b[i]], material, [(0, 1), (1, 1), (1, 0), (0, 0)])


def tube(mesh, path, radius, material, sides=6):
    # Continuous rings keep the hose watertight through each bend.
    rings = []
    normal = (1, 0, 0)
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(i + 1, len(path) - 1)]
        t = [b[j] - a[j] for j in range(3)]
        length = math.hypot(*t)
        t = [c / length for c in t]
        axis = normal
        along = sum(c * d for c, d in zip(t, axis))
        normal = [c - along * d for c, d in zip(axis, t)]
        length = math.hypot(*normal)
        normal = [c / length for c in normal]
        nx, ny, nz = normal
        tx, ty, tz = t
        cross = (ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx)
        rings.append(
            [
                tuple(
                    p[j]
                    + radius
                    * (
                        normal[j] * math.cos(k * math.tau / sides)
                        + cross[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], material)
    mesh.face(rings[-1], material)


def dispenser(images):
    m = Mesh()
    steel, enamel, hose = "pump_frame", "pump_enamel", "pump_hose"
    for name, color in [
        (steel, (60, 58, 54)),
        (hose, (35, 35, 32)),
        ("yellow_grip", (213, 185, 55)),
        ("green_grip", (123, 151, 82)),
        ("pump_label", (155, 169, 133)),
    ]:
        images[name] = Image.new("RGBA", (1, 1), (*color, 255))
    paint = Image.new("RGBA", (40, 56))
    for y in range(paint.height):
        for x in range(paint.width):
            patina = (math.cos(x * 1.9 + y * 0.43) + math.sin(x * 0.6 - y * 0.54)) * 3
            grime = (y / 55) ** 4 * (18 + 8 * math.sin(x * 0.39 + y * 0.27))
            paint.putpixel(
                (x, y),
                tuple(round(c + patina - grime) for c in (127, 145, 94)) + (255,),
            )
    images[enamel] = paint
    lower = (0.065, 1.035, -0.405, 0.19)
    waist = (0.08, 1.02, -0.40, 0.166)
    upper = (0.11, 1.0, -0.375, 0.105)
    shell(m, (*lower, 0), (*lower, 0.075), steel)
    shell(m, (*lower, 0.075), (*waist, 0.88), enamel)
    shell(m, (*waist, 0.88), (*upper, 1.505), steel)
    shell(
        m, (0.087, 1.023, -0.40, 0.13, 1.505), (0.087, 1.023, -0.40, 0.13, 1.55), steel
    )
    for x in (lower[0], lower[1] - 0.034):
        shell(
            m,
            (x, x + 0.034, -0.405, 0.194, 0.07),
            (x, x + 0.032, -0.398, 0.169, 0.885),
            steel,
        )
    for x, inward in ((lower[0] - 0.004, 1), (lower[1] + 0.004, -1)):
        inner = x + inward * 0.05
        x0, x1 = sorted((x, inner))
        shell(m, (x0, x1, -0.368, 0.156, 0.079), (x0, x1, -0.366, 0.127, 0.88), enamel)
        shell(m, (x0, x1, -0.366, 0.127, 0.88), (x0, x1, -0.35, 0.075, 1.505), enamel)
    for edge in (-0.402, 0.165):
        m.box(0.079, 1.022, edge - 0.005, edge + 0.005, 0.854, 0.889, steel)
    # The two hose bays share a cabinet and a double-sided header.
    m.box(0.11, 1.0, -0.202, -0.127, 1.545, 1.886, steel)
    for y in (-0.207, -0.126):
        m.box(0.131, 0.98, y, y + 0.006, 1.557, 1.865, enamel)
    for side in (-1, 1):

        def face_y(z):
            y = 0.166 - (z - 0.88) * 0.098
            return y if side == 1 else -0.235 - y

        for x, grip, outlet in (
            (0.309, "green_grip", 0.065),
            (0.785, "yellow_grip", 1.035),
        ):

            def block(w, z0, z1, y0, y1, key):
                lo, hi = sorted((face_y(z0) + side * y0, face_y(z0) + side * y1))
                tl, th = sorted((face_y(z1) + side * y0, face_y(z1) + side * y1))
                shell(m, (x - w, x + w, lo, hi, z0), (x - w, x + w, tl, th, z1), key)

            block(0.166, 0.915, 1.465, -0.008, 0.012, "pump_frame")
            block(0.098, 1.265, 1.32, 0.012, 0.018, "pump_label")
            block(0.088, 0.946, 1.23, 0.012, 0.032, "pump_hose")
            block(0.047, 1.088, 1.137, 0.028, 0.095, grip)
            block(0.038, 0.946, 1.09, 0.067, 0.097, grip)
            block(0.025, 0.955, 1.09, 0.027, 0.042, grip)
            block(0.036, 0.943, 0.966, 0.033, 0.078, grip)
            m.segment(
                (x, face_y(1.12) + side * 0.079, 1.12),
                (x, face_y(1.19) + side * 0.027, 1.19),
                0.027,
                "metal",
                8,
            )
            m.segment(
                (x, face_y(0.93) + side * 0.074, 0.922),
                (x, face_y(0.97) + side * 0.075, 0.97),
                0.028,
                "metal",
                8,
            )
            end_dir = 1 if outlet > 0.5 else -1
            points = [
                (x, face_y(0.93) + side * 0.074, 0.93),
                (x, face_y(0.93) + side * 0.082, 0.61),
                (x, face_y(0.93) + side * 0.095, 0.24),
                (x, face_y(0.93) + side * 0.14, 0.095),
                (x + 0.036 * end_dir, face_y(0.93) + side * 0.20, 0.046),
                (outlet - 0.09 * end_dir, face_y(0.93) + side * 0.20, 0.031),
                (outlet + 0.055 * end_dir, face_y(0.93) + side * 0.14, 0.037),
                (outlet + 0.085 * end_dir, face_y(0.93) + side * 0.023, 0.068),
                (outlet + 0.067 * end_dir, face_y(0.93) - side * 0.065, 0.116),
                (outlet, face_y(0.93) - side * 0.098, 0.149),
            ]
            tube(m, points, 0.024, hose)
    return m


def access_cover(name, values, image, images):
    m = Mesh()
    x, y = 0.014, 0.032
    radius = 0.381
    # Cast surround, nested seating lip, and the recessed checker plate.
    profile = [
        (0.0, radius, "stone"),
        (0.089, radius, "stone"),
        (0.112, 0.36, "metal"),
        (0.112, 0.336, "darkmetal"),
        (0.105, 0.325, "darkmetal"),
    ]
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 32),
                y + r * math.sin(i * math.tau / 32),
                z,
            )
            for i in range(32)
        ]
        for z, r, _ in profile
    ]
    m.face(rings[0][::-1], "stone")
    for a, b, (_, _, key) in zip(rings, rings[1:], profile[1:]):
        for i in range(32):
            j = (i + 1) % 32
            m.face([a[i], a[j], b[j], b[i]], key)
    r = profile[-1][1]
    z = profile[-1][0]
    corners = [
        (x + dx * r, y + dy * r, z) for dx, dy in ((-1, 1), (1, 1), (1, -1), (-1, -1))
    ]
    images[name] = rectify(
        image,
        values,
        corners,
        source_silhouette(values, image),
        64,
        64,
        min_coverage=0.65,
        nearest=True,
    )
    uv = [((px - x + r) / (2 * r), (py - y + r) / (2 * r)) for px, py, _ in rings[-1]]
    m.face(rings[-1], name, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if name in grapeseed_paperco_panel.NAMES:
        return grapeseed_paperco_panel.make(owner,name,props,values,image,images,source_art)
    if name == COVER:
        return access_cover(
            name, values, image, images
        ), "Recessed iron access cover in a raised cast surround"
    index = PUMPS.index(name)
    m = dispenser(images).transformed(dx=-index)
    return partition(
        m, {"SpriteGridPos": f"{index},0", "_GridCells": [(0, 0), (1, 0)]}
    ), "Joined Paper Co. dispenser with sloped nozzle bays, continuous hoses and header"
