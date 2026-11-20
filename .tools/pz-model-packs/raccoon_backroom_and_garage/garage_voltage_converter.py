"""Source-aware low-poly reconstruction of the Voltageconverter cabinet."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
PREFIX = "garage_voltage_converter_"
NAMES = {f"shisan_rpd7_{i}" for i in range(110, 116)}


def _painted_source(name, source, images):
    images.setdefault(name, source.convert("RGBA"))
    return name


def _source_finish(name, source, images, kind, region, predicate, fallback):
    key = PREFIX + name + "_" + kind
    if key in images:
        return key
    rgba = source.convert("RGBA")
    x0, y0, x1, y1 = (
        int(region[0] * rgba.width),
        int(region[1] * rgba.height),
        max(1, int(region[2] * rgba.width)),
        max(1, int(region[3] * rgba.height)),
    )
    samples = [
        p[:3]
        for p in rgba.crop((x0, y0, x1, y1)).getdata()
        if p[3] >= 180 and predicate(p[:3])
    ]
    if samples:
        samples.sort(key=lambda p: (sum(p), p))
        color = samples[len(samples) // 2]
    else:
        color = fallback
    images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _box(mesh, bounds, material):
    before = len(mesh.faces)
    mesh.box(*bounds, material)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i in range(before, len(mesh.faces)):
        ps, key, _ = mesh.faces[i]
        mesh.faces[i] = (ps, key, list(uv))


def _cabinet(role, images, finishes):
    mesh = Mesh()
    for key, color in (
        ("paint", (46, 68, 43)),
        ("recess", (17, 20, 18)),
        ("metal", (103, 107, 96)),
        ("edge", (72, 79, 63)),
        ("plinth", (76, 74, 66)),
        ("glass", (58, 77, 75)),
        ("warning", (197, 178, 47)),
        ("label", (153, 62, 42)),
    ):
        images.setdefault(PREFIX + key, Image.new("RGBA", (8, 8), color + (255,)))
    green = finishes["paint"]
    roof = finishes["roof"]
    dark = PREFIX + "recess"
    metal = PREFIX + "metal"
    trim = PREFIX + "edge"
    stone = finishes["plinth"]
    glass = PREFIX + "glass"
    yellow = PREFIX + "warning"
    # The main transformer bay has a visibly taller hood than the controller bay.
    high = role in ("door", "plain-high")
    x0, x1 = (
        (-0.50, 0.70)
        if role == "door"
        else (-0.40, 0.40)
        if role == "control"
        else (-0.50, 0.50)
    )
    body_top = 1.66 if high else 1.35
    lid_bottom, lid_top = (1.68, 1.77) if high else (1.37, 1.46)
    roof_top = 1.87 if high else 1.55
    _box(mesh, (x0, x1, -0.34, 0.319, 0.115, body_top), green)
    _box(mesh, (x0 - 0.03, x1 + 0.03, -0.39, 0.37, 0, 0.13), stone)
    _box(mesh, (x0 - 0.02, x1 + 0.02, -0.37, 0.35, body_top - 0.01, lid_bottom), trim)
    _box(mesh, (x0 - 0.03, x1 + 0.03, -0.40, 0.39, lid_bottom - 0.004, lid_top), roof)
    # Source-visible broad overhanging roof lip and rear upstand.
    _box(mesh, (x0 - 0.08, x1 + 0.08, -0.43, 0.42, lid_top - 0.004, roof_top), roof)
    if high:
        _box(
            mesh,
            (x0 - 0.03, x1 + 0.03, -0.39, -0.28, roof_top - 0.005, roof_top + 0.06),
            roof,
        )

    # Front is +Y. The photograph-derived face texture retains the original paint wear,
    # labels and fine source pixel detail beneath individually modeled hardware.
    _box(
        mesh,
        (x0 + 0.006, x1 - 0.006, 0.311, 0.328, 0.16, min(body_top - 0.04, 1.62)),
        green,
    )
    _box(mesh, (x0 - 0.015, x0 + 0.005, 0.315, 0.339, 0.15, min(body_top, 1.63)), trim)
    _box(mesh, (x1 - 0.005, x1 + 0.015, 0.315, 0.339, 0.15, min(body_top, 1.63)), trim)

    if role == "door":
        # Two backed dark inspection windows and their raised metal bezels.
        for x in (-0.22, 0.12):
            _box(mesh, (x, x + 0.24, 0.324, 0.345, 0.86, 1.22), dark)
            _box(mesh, (x - 0.014, x + 0.254, 0.342, 0.354, 0.85, 1.235), metal)
            _box(mesh, (x + 0.012, x + 0.228, 0.352, 0.359, 0.875, 1.21), glass)
        # Door split, paired handles and lower hinge plates.
        _box(mesh, (-0.012, 0.006, 0.323, 0.344, 0.22, 1.35), dark)
        for x in (-0.08, 0.08):
            _box(mesh, (x - 0.014, x + 0.014, 0.326, 0.378, 0.48, 0.81), metal)
            _box(mesh, (x - 0.021, x + 0.021, 0.365, 0.378, 0.72, 0.77), trim)
        for x in (-0.40, 0.40):
            for z in (0.24, 1.22):
                _box(mesh, (x - 0.025, x + 0.025, 0.325, 0.362, z, z + 0.08), metal)
        _box(mesh, (-0.455, -0.287, 0.325, 0.345, 0.72, 0.825), yellow)
        _box(mesh, (-0.441, -0.301, 0.343, 0.350, 0.748, 0.799), PREFIX + "label")
    elif role == "control":
        # The controller has a real louver recess, a framed display, switches and
        # two deep lower sockets. The backing is set behind the grille apertures.
        _box(mesh, (-0.34, 0.34, 0.324, 0.347, 1.08, 1.31), dark)
        _box(mesh, (-0.36, 0.36, 0.341, 0.358, 1.305, 1.37), trim)
        for i in range(9):
            x = -0.30 + i * 0.075
            _box(mesh, (x, x + 0.025, 0.345, 0.365, 1.105, 1.285), metal)
        _box(mesh, (-0.33, 0.33, 0.326, 0.347, 0.65, 1.00), metal)
        _box(mesh, (-0.30, 0.30, 0.343, 0.352, 0.68, 0.97), dark)
        _box(mesh, (-0.27, 0.27, 0.350, 0.356, 0.72, 0.94), glass)
        for i in range(7):
            x = -0.255 + i * 0.085
            _box(mesh, (x, x + 0.052, 0.325, 0.374, 0.54, 0.61), yellow)
            _box(mesh, (x + 0.008, x + 0.044, 0.372, 0.379, 0.60, 0.615), trim)
        for x in (-0.20, 0.16):
            _box(mesh, (x, x + 0.12, 0.325, 0.347, 0.23, 0.39), trim)
            _box(mesh, (x + 0.014, x + 0.106, 0.345, 0.352, 0.245, 0.376), dark)
    else:
        # Plain rear/side section with a service seam, hinge straps and bolts.
        _box(mesh, (-0.015, 0.005, 0.323, 0.339, 0.19, 1.37), dark)
        for x in (-0.36, 0.36):
            for z in (0.25, 0.52, 0.79, 1.06, 1.31):
                _box(mesh, (x - 0.018, x + 0.018, 0.326, 0.351, z, z + 0.12), metal)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Voltageconverter":
        raise ValueError("Voltageconverter metadata changed")
    if source_art is None or name not in source_art:
        raise ValueError("Original source art is required")
    _, source = source_art[name]
    texture = _painted_source(name, source, images)
    role = {
        "shisan_rpd7_110": "plain",
        "shisan_rpd7_111": "plain-high",
        "shisan_rpd7_112": "door",
        "shisan_rpd7_113": "control",
        "shisan_rpd7_114": "door",
        "shisan_rpd7_115": "control",
    }[name]
    finishes = {
        "paint": _source_finish(
            name,
            source,
            images,
            "paint",
            (0.12, 0.20, 0.90, 0.82),
            lambda c: c[1] > c[0] * 1.07 and c[1] > c[2] * 1.02 and c[1] > 24,
            (46, 68, 43),
        ),
        "roof": _source_finish(
            name,
            source,
            images,
            "roof",
            (0.10, 0, 0.92, 0.30),
            lambda c: c[1] > c[0] * 1.04 and c[1] > c[2] * 1.01 and c[1] > 28,
            (56, 72, 53),
        ),
        "plinth": _source_finish(
            name,
            source,
            images,
            "plinth",
            (0, 0.80, 1, 1),
            lambda c: max(c) - min(c) < 55 and min(c) > 25,
            (76, 74, 66),
        ),
    }
    mesh = _cabinet(role, images, finishes)
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    mesh = mesh.transformed(degrees)
    _, _, w, h, ox, oy, _, _ = values
    for index, (points, material, uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        d = [b[i] - a[i] for i in range(3)]
        e = [c[i] - a[i] for i in range(3)]
        normal = (
            d[1] * e[2] - d[2] * e[1],
            d[2] * e[0] - d[0] * e[2],
            d[0] * e[1] - d[1] * e[0],
        )
        if sum(normal) <= 0 or material not in set(finishes.values()):
            continue
        mapped_uv = [
            (
                (64 + 64 * (x - y) - ox) / w,
                (224 + 32 * (x + y) - 78.383666 * z - oy) / h,
            )
            for x, y, z in points
        ]
        if all(0 <= u <= 1 and 0 <= v <= 1 for u, v in mapped_uv):
            mesh.faces[index] = (points, texture, mapped_uv)
    mesh.faces = [
        ([(x * 0.978, y * 0.978, z) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    return (
        mesh,
        "Two-cell green electrical cabinet with concrete plinth, overhanging hood, inspection doors and recessed controls",
    )
