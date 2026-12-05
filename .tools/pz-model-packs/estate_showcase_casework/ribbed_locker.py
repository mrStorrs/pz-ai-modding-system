"""Corrugated Estate 39 display lockers with an inset drawer and usable lower bay."""

from PIL import Image

from model_geometry import Mesh


OUTLINE = {
    "robin_furniture03_36": (-0.415, 0.117, -0.477, 0.475, 0.912),
    "robin_furniture03_38": (-0.415, 0.117, -0.477, 0.475, 0.912),
    "robin_furniture03_56": (-0.518, 0.221, -0.362, 0.378, 0.919),
    "robin_furniture03_58": (-0.518, 0.221, -0.362, 0.378, 0.919),
    "robin_furniture03_60": (-0.400, 0.150, -0.468, 0.477, 0.943),
    "robin_furniture03_62": (-0.400, 0.150, -0.468, 0.477, 0.943),
}


def box(mesh, bounds, mat):
    mesh.box(*bounds, mat)


def finish(mesh, facing, roles, field):
    out = Mesh()
    for points, material, uv in mesh.faces:
        if facing == "S":
            points = [(y - 0.015625, x + 0.015625, z) for x, y, z in reversed(points)]
            uv = list(reversed(uv))
        if material in roles:
            a, b, c = points[:3]
            n = (
                (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
                (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
                (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
            )
            if n[0] + n[1] + 0.81 * n[2] > 0:
                uv = [
                    (
                        max(0, min(1, (63.5 + 64 * (x - y)) / 127)),
                        max(0, min(1, (223.5 + 32 * (x + y) - 78.383666 * z) / 255)),
                    )
                    for x, y, z in points
                ]
                material = field
        out.face(points, material, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    x0, x1, y0, y1, top = OUTLINE[name]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mats = {}
    colors = {
        "black": (42, 41, 42),
        "inner": (49, 66, 65),
        "paint": (28, 121, 117),
        "metal": (114, 117, 108),
        "trim": (65, 69, 68),
        "wood": (157, 129, 89),
        "floor": (133, 136, 108),
        "glass": (67, 128, 117),
    }
    for role, rgb in colors.items():
        key = f"estate_ribbed_locker_{name}_{role}"
        mats[role] = key
        images[key] = Image.new("RGBA", (1, 1), (*rgb, 50 if role == "glass" else 255))
    finished_case = name in ("robin_furniture03_56", "robin_furniture03_58", "robin_furniture03_60", "robin_furniture03_62")
    if finished_case:
        source = canvas if props["Facing"] == "E" else canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        images[mats["black"]] = source.crop((16, 204, 33, 218)).convert("RGB").convert("RGBA")
    texture = Image.new("RGBA", canvas.size)
    texture.putdata(
        [
            (*tuple(min(255, round(c * 1.18)) for c in p[:3]), 255)
            if p[3] > 160
            else (*colors["black"], 255)
            for p in canvas.getdata()
        ]
    )
    field = f"estate_ribbed_locker_{name}_print"
    images[field] = texture

    mesh = Mesh()
    # A full-depth bottom, overlapping back and sides support both storage bays.
    box(mesh, (x0 - 0.005, x1 + 0.005, y0 - 0.006, y1 + 0.006, 0, 0.078), mats["black"])
    for y in (y0 + 0.022, y1 - 0.022):
        box(
            mesh,
            (x0 + 0.001, x1 - 0.003, y - 0.023, y + 0.023, 0.058, top - 0.019),
            mats["black"],
        )
    box(
        mesh,
        (x0 - 0.002, x0 + 0.049, y0 + 0.029, y1 - 0.029, 0.062, top - 0.023),
        mats["black"],
    )
    box(
        mesh,
        (x0 + 0.039, x0 + 0.062, y0 + 0.040, y1 - 0.040, 0.073, top - 0.045),
        mats["inner"],
    )
    box(
        mesh,
        (x0 + 0.031, x1 - 0.010, y0 + 0.033, y1 - 0.033, 0.063, 0.104),
        mats["floor"],
    )
    box(
        mesh,
        (x0 + 0.034, x1 - 0.006, y0 + 0.027, y1 - 0.027, 0.622, 0.661),
        mats["trim"],
    )
    box(
        mesh,
        (x0 - 0.003, x1 + 0.003, y0 - 0.003, y1 + 0.003, top - 0.059, top - 0.014),
        mats["black"],
    )

    frame_lo, frame_hi = y0 + 0.025, y1 - 0.025
    for z in (0.080, 0.624):
        box(
            mesh,
            (
                x1 - 0.024,
                x1 + 0.009,
                frame_lo - 0.009,
                frame_hi + 0.009,
                z - 0.018,
                z + 0.017,
            ),
            mats["paint"],
        )
    for y in (frame_lo, frame_hi):
        box(
            mesh,
            (x1 - 0.025, x1 + 0.010, y - 0.014, y + 0.014, 0.069, 0.646),
            mats["paint"],
        )
    box(
        mesh,
        (x1 - 0.022, x1 - 0.012, frame_lo + 0.002, frame_hi - 0.002, 0.088, 0.632),
        mats["glass"],
    )
    for i in range(4):
        lo = y0 + 0.056 + i * (y1 - y0 - 0.095) / 4
        box(mesh, (x0 + 0.058, x1 - 0.032, lo, lo + 0.012, 0.099, 0.107), mats["floor"])

    middle = (y0 + y1) / 2
    box(
        mesh,
        (x0 + 0.082, x1 - 0.009, frame_lo + 0.028, middle + 0.155, 0.645, 0.809),
        mats["wood"],
    )
    box(
        mesh,
        (x0 + 0.044, x1 - 0.028, middle + 0.149, middle + 0.174, 0.641, top - 0.046),
        mats["trim"],
    )
    for y in (middle - 0.109, middle + 0.030):
        box(
            mesh,
            (x1 - 0.023, x1 + 0.012, y - 0.009, y + 0.009, 0.720, 0.746),
            mats["metal"],
        )
    box(
        mesh,
        (x1 + 0.006, x1 + 0.022, middle - 0.128, middle + 0.051, 0.733, 0.750),
        mats["metal"],
    )
    box(
        mesh,
        (x0 + 0.032, x1 - 0.029, middle + 0.157, frame_hi - 0.015, 0.652, 0.679),
        mats["inner"],
    )

    for i in range(12):
        y = y0 + 0.033 + i * (y1 - y0 - 0.066) / 11
        box(
            mesh,
            (x0 + 0.015, x1 - 0.011, y - 0.006, y + 0.006, top - 0.019, top - 0.003),
            mats["metal"],
        )
    for y, direction in ((y0, -1), (y1, 1)):
        for i in range(10):
            x = x0 + 0.058 + i * (x1 - x0 - 0.106) / 9
            lo, hi = sorted((y - direction * 0.009, y + direction * 0.004))
            box(mesh, (x - 0.005, x + 0.005, lo, hi, 0.509, 0.803), mats["trim"])
        for i in range(4):
            x = x0 + 0.078 + i * (x1 - x0 - 0.116) / 4
            lo, hi = sorted((y - direction * 0.010, y + direction * 0.002))
            box(mesh, (x - 0.040, x + 0.040, lo, hi, 0.024, 0.062), mats["paint"])
    if finished_case:
        for z in (0.084, top - 0.080):
            box(mesh, (x0 - 0.006, x0 + 0.001, y0 + 0.038, y1 - 0.038,
                       z, z + 0.011), mats["black"])
    painted = {mats["black"], mats["paint"], mats["wood"]}
    # The RR-CM return uses the opposite cabinet art even though both tile
    # definitions specify E. Keep the gameplay metadata and follow the art.
    facing = "S" if name == "robin_furniture03_38" else props["Facing"]
    return (
        finish(mesh, facing, painted, field),
        "Corrugated display locker with a recessed upper drawer, supported floor runners and inset tinted glazing",
    )
