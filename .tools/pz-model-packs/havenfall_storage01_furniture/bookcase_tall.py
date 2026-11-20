"""Physical six-bay HavenFall wood bookcase with open and back facings."""

from PIL import Image, ImageEnhance

from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {f"HavenFall-Storage-01_{i}" for i in (96, 97, 100, 101)}
PREFIX = "havenfall_storage01_96_"
ANGLES = {"E": 0, "S": -90, "W": 180, "N": 90}
ANCHORS = {
    "HavenFall-Storage-01_96": (-0.2197, 0.0077),
    "HavenFall-Storage-01_97": (0.0106, -0.2236),
    "HavenFall-Storage-01_100": (0.300, 0.003),
    "HavenFall-Storage-01_101": (0.0068, 0.3038),
}


def _materials(images, source_art):
    wood_key = PREFIX + "wood_grain"
    if wood_key not in images:
        _, source = source_art["HavenFall-Storage-01_100"]
        patch = source.crop((28, 65, 62, 183)).resize(
            (48, 128), Image.Resampling.LANCZOS
        )
        images[wood_key] = ImageEnhance.Brightness(patch.convert("RGBA")).enhance(1.42)
        images[PREFIX + "wood_lit"] = ImageEnhance.Brightness(images[wood_key]).enhance(
            1.04
        )
        images[PREFIX + "wood_shadow"] = ImageEnhance.Brightness(
            images[wood_key]
        ).enhance(0.82)
        _, front = source_art["HavenFall-Storage-01_96"]
        colors = [p[:3] for p in front.getdata() if p[3] >= 128]
        brown = [p for p in colors if p[0] > p[1] * 1.12 and p[1] > p[2] * 1.08]
        if brown:
            brown.sort(key=lambda c: sum(c))
            iron = tuple(
                sorted(c[i] for c in brown[: max(1, len(brown) // 12)])[
                    len(brown[: max(1, len(brown) // 12)]) // 2
                ]
                for i in range(3)
            )
        else:
            iron = (62, 48, 36)
        images[PREFIX + "screw_dark"] = Image.new("RGBA", (8, 8), iron + (255,))
    return {
        key: PREFIX + key
        for key in ("wood_grain", "wood_lit", "wood_shadow", "screw_dark")
    }


def _box(mesh, bounds, material, serial):
    x0, x1, y0, y1, z0, z1 = bounds
    # Tiny deterministic interpenetration keeps each plank a closed shell
    # without coincident interface edges in the serialized OBJ.
    e = 0.00011
    dx = ((serial * 5) % 13 - 6) * e
    dy = ((serial * 7) % 11 - 5) * e
    dz = (serial % 9) * e
    x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
    z0, z1 = max(0, z0 + dz), z1 + dz
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e0, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e0, f, g, h),
        (a, b, f, e0),
        (d, h, g, c),
        (a, e0, h, d),
        (b, c, g, f),
    )
    uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    for points in faces:
        mesh.face(points, material, uv)


def _bookcase(mesh, material, lit, shadow, screw, height):
    width, depth = 0.875, 0.465
    t = 0.045
    x0, x1 = -width / 2, width / 2
    y0, y1 = -depth / 2, depth / 2
    serial = 0

    def plank(bounds, finish=material):
        nonlocal serial
        _box(mesh, bounds, finish, serial)
        serial += 1

    # Full-height side panels and a finite closed back make a real carcass.
    plank((x0, x0 + t, y0, y1, 0, height), material)
    plank((x1 - t, x1, y0, y1, 0, height), material)
    plank((x0 + t, x1 - t, y0, y0 + t, 0, height), shadow)

    # Bottom, five internal shelves, and a separate top cap form six empty bays.
    levels = (0.045, 0.405, 0.765, 1.125, 1.485, 1.845)
    shelf_t = 0.038
    for i, z in enumerate(levels):
        plank(
            (
                x0 + t - 0.001,
                x1 - t + 0.001,
                y0 + t - 0.001,
                y1 + 0.001,
                z,
                z + shelf_t,
            ),
            lit if i else material,
        )
        if i:
            # Narrow side cleats carry each shelf while remaining inside the side walls.
            cleat_z0 = z - 0.024
            for sx0, sx1 in (
                (x0 + t - 0.004, x0 + t + 0.018),
                (x1 - t - 0.018, x1 - t + 0.004),
            ):
                plank((sx0, sx1, y0 + t, y1 - 0.008, cleat_z0, z + 0.002), shadow)
            for sx0 in (x0 + t - 0.003, x1 - t - 0.005):
                mesh.segment(
                    (sx0, y1 - 0.072, z + 0.020),
                    (sx0 + 0.008, y1 - 0.072, z + 0.020),
                    0.006,
                    screw,
                    sides=6,
                )
    plank((x0, x1, y0, y1, height - t, height), material)


def _transform(mesh, angle, anchor):
    tx, ty = anchor
    if angle not in (0, 90, -90, 180):
        raise ValueError("Unsupported facing rotation")
    for index, (points, material, uv) in enumerate(mesh.faces):
        turned = []
        for x, y, z in points:
            if angle == 0:
                rx, ry = x, y
            elif angle == 90:
                rx, ry = -y, x
            elif angle == -90:
                rx, ry = y, -x
            else:
                rx, ry = -x, -y
            turned.append((rx + tx, ry + ty, z))
        mesh.faces[index] = (turned, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values[2:]) not in (
        (91, 223, 6, 16, 128, 256),
        (91, 223, 31, 16, 128, 256),
        (88, 224, 39, 32, 128, 256),
        (89, 224, 1, 32, 128, 256),
    ):
        raise ValueError("Unexpected bookcase source packing or canvas scale")
    if (
        props.get("GroupName") != "ESHF_bookcase01"
        or props.get("CustomName") != "Shelves"
    ):
        raise ValueError("Unexpected bookcase metadata")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four exact bookcase source facings are required")
    materials = _materials(images, source_art)
    mesh = Mesh()
    height = 2.29 if props["Facing"] in ("W", "N") else 2.30
    _bookcase(
        mesh,
        materials["wood_grain"],
        materials["wood_lit"],
        materials["wood_shadow"],
        materials["screw_dark"],
        height,
    )
    _transform(mesh, ANGLES[props["Facing"]], ANCHORS[name])
    return (
        mesh,
        "Six-bay empty wood bookcase; open E/S facings and solid W/N rear facings",
    )
