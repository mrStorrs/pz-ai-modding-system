from __future__ import annotations


from PIL import Image

from model_geometry import Mesh

PREFIX = "hf_messy_counter"
BOUNDS = {
    "HavenFall-conuters-01_9": (-0.5112, 0.5168, -0.1256, 0.4678, "N"),
    "HavenFall-conuters-01_11": (-0.4612, 0.1326, -0.5216, 0.5066, "E"),
    "HavenFall-conuters-01_13": (-0.5271, 0.5011, -0.4612, 0.1322, "S"),
    "HavenFall-conuters-01_15": (-0.1224, 0.4714, -0.5203, 0.5079, "W"),
}
WOOD_PATCH = {
    "HavenFall-conuters-01_9": (58, 191, 82, 234),
    "HavenFall-conuters-01_11": (8, 184, 31, 231),
    "HavenFall-conuters-01_13": (99, 186, 121, 231),
    "HavenFall-conuters-01_15": (45, 192, 68, 236),
}
HEIGHT = 0.8742


def _restore_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _opaque_source(values, image):
    canvas = _restore_canvas(values, image)
    rgb = Image.new("RGBA", canvas.size, (45, 31, 19, 255))
    rgb.alpha_composite(canvas)
    return rgb


def _sample_hardware(source_art):
    measured = []
    for name, points in (
        ("HavenFall-conuters-01_13", ((49, 170), (60, 174))),
        ("HavenFall-conuters-01_11", ((70, 183), (83, 177))),
    ):
        if not source_art or name not in source_art:
            continue
        values, image = source_art[name]
        canvas = _restore_canvas(values, image).convert("RGB")
        for x, y in points:
            candidates = [
                canvas.getpixel((px, py))
                for py in range(max(0, y - 2), min(canvas.height, y + 3))
                for px in range(max(0, x - 2), min(canvas.width, x + 3))
            ]
            warm = [
                rgb
                for rgb in candidates
                if rgb[0] >= rgb[1] >= rgb[2] and rgb[0] - rgb[2] > 22
            ]
            if warm:
                measured.append(max(warm, key=lambda rgb: sum(rgb)))
    if measured:
        color = tuple(
            round(sum(rgb[channel] for rgb in measured) / len(measured))
            for channel in range(3)
        )
    else:
        color = (79, 57, 23)
    return color


def _project(p):
    x, y, z = p
    u = max(0.0, min(127.0, 64 + 64 * (x - y))) / 127
    v = max(0.0, min(255.0, 224 + 32 * (x + y) - 78.383666 * z)) / 255
    return u, v


def _face(mesh, points, material, projected=True):
    uv = (
        [_project(p) for p in points]
        if projected
        else [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
    )
    mesh.face(points, material, uv)


def _ring(x0, x1, y0, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _counter_shell(mesh, bounds, tex, wood):
    x0, x1, y0, y1 = bounds
    inset = 0.022
    levels = [
        _ring(x0 + inset, x1 - inset, y0 + inset, y1 - inset, 0.0),
        _ring(x0 + inset, x1 - inset, y0 + inset, y1 - inset, 0.065),
        _ring(x0, x1, y0, y1, 0.105),
        _ring(x0, x1, y0, y1, 0.765),
        _ring(x0, x1, y0, y1, 0.817),
        _ring(x0 + 0.014, x1 - 0.014, y0 + 0.014, y1 - 0.014, 0.866),
        _ring(x0 + 0.014, x1 - 0.014, y0 + 0.014, y1 - 0.014, HEIGHT),
    ]
    _face(mesh, list(reversed(levels[0])), wood, False)
    for lower, upper in zip(levels, levels[1:]):
        for i in range(4):
            j = (i + 1) % 4
            projected = i in (1, 2)
            finish = tex if projected else wood
            points = [lower[i], lower[j], upper[j], upper[i]]
            _face(mesh, points, finish, projected)
    _face(mesh, levels[-1], tex)


def _knob(mesh, center, outward, material):
    x, y, z = center
    ox, oy = outward
    anchor = (x - ox * 0.008, y - oy * 0.008, z)
    rx, ry = (0.020, 0.014) if ox else (0.014, 0.020)
    mesh.ellipsoid(
        anchor[0], anchor[1], anchor[2], rx, ry, 0.016, material, sides=8, rings=4
    )


def _panel(mesh, axis, front, lo, hi, tex, wood):
    z0, z1, depth = 0.145, 0.735, 0.026
    if axis in ("y", "-y"):
        x0, x1 = lo, hi
        if axis == "y":
            y0, y1 = front - depth, front + 0.014
            faces = [
                ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
                ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
                ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], tex, True),
                ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], wood, False),
                ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wood, False),
                ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], wood, False),
            ]
        else:
            y0, y1 = front - 0.014, front + depth
            faces = [
                ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
                ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
                ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], tex, True),
                ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], wood, False),
                ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wood, False),
                ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], wood, False),
            ]
    elif axis in ("x", "-x"):
        y0, y1 = lo, hi
        if axis == "x":
            x0, x1 = front - depth, front + 0.014
            faces = [
                ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wood, False),
                ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], tex, True),
                ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], wood, False),
                ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], wood, False),
                ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
                ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
            ]
        else:
            x0, x1 = front - 0.014, front + depth
            faces = [
                ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], tex, True),
                ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], wood, False),
                ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], wood, False),
                ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], wood, False),
                ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], wood, False),
                ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wood, False),
            ]
    for points, material, projected in faces:
        _face(mesh, points, material, projected)


def _add_door_knobs(mesh, bounds, facing, material, wood, hardware):
    x0, x1, y0, y1 = bounds
    if facing == "S":
        fixed = y1
        middle = (x0 + x1) * 0.5 + 0.035
        _panel(mesh, "y", fixed, x0 + 0.034, middle - 0.012, material, wood)
        _panel(mesh, "y", fixed, middle + 0.012, x1 - 0.034, material, wood)
        for u, v in ((49.0, 170.0), (60.0, 174.0)):
            x = u / 64 - 1 + fixed
            z = (224 + 32 * (x + fixed) - v) / 78.383666
            _knob(mesh, (x, fixed + 0.020, z), (0, 1), hardware)
    elif facing == "E":
        fixed = x1
        middle = (y0 + y1) * 0.5 - 0.03
        _panel(mesh, "x", fixed, y0 + 0.034, middle - 0.012, material, wood)
        _panel(mesh, "x", fixed, middle + 0.012, y1 - 0.034, material, wood)
        for u, v in ((70.0, 183.0), (83.0, 177.0)):
            y = fixed - (u / 64 - 1)
            z = (224 + 32 * (fixed + y) - v) / 78.383666
            _knob(mesh, (fixed + 0.020, y, z), (1, 0), hardware)
    elif facing == "N":
        fixed = y0
        source_fixed = BOUNDS["HavenFall-conuters-01_13"][3]
        middle = (x0 + x1) * 0.5 + 0.035
        _panel(mesh, "-y", fixed, x0 + 0.034, middle - 0.012, wood, wood)
        _panel(mesh, "-y", fixed, middle + 0.012, x1 - 0.034, wood, wood)
        for u, v in ((49.0, 170.0), (60.0, 174.0)):
            x = u / 64 - 1 + source_fixed
            z = (224 + 32 * (x + source_fixed) - v) / 78.383666
            _knob(mesh, (x, fixed - 0.020, z), (0, -1), hardware)
    elif facing == "W":
        fixed = x0
        source_fixed = BOUNDS["HavenFall-conuters-01_11"][1]
        middle = (y0 + y1) * 0.5 - 0.03
        _panel(mesh, "-x", fixed, y0 + 0.034, middle - 0.012, wood, wood)
        _panel(mesh, "-x", fixed, middle + 0.012, y1 - 0.034, wood, wood)
        for u, v in ((70.0, 183.0), (83.0, 177.0)):
            y = source_fixed - (u / 64 - 1)
            z = (224 + 32 * (source_fixed + y) - v) / 78.383666
            _knob(mesh, (fixed - 0.020, y, z), (-1, 0), hardware)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in BOUNDS:
        return None
    x0, x1, y0, y1, facing = BOUNDS[name]
    texture_key = f"{PREFIX}_{name}"
    if texture_key not in images:
        full = _opaque_source(values, image)
        images[texture_key] = full
        wood_key = f"{PREFIX}_{name}_wood"
        canvas = _restore_canvas(values, image)
        # The opposite faces reuse only an unmarked region of the source wood.
        patch = canvas.crop(WOOD_PATCH[name]).convert("RGBA")
        fallback = Image.new("RGBA", patch.size, (44, 31, 20, 255))
        fallback.alpha_composite(patch)
        images[wood_key] = fallback.resize((64, 128), Image.Resampling.BILINEAR)
        hardware_key = f"{PREFIX}_{name}_hardware"
        images[hardware_key] = Image.new(
            "RGBA", (8, 8), _sample_hardware(source_art) + (255,)
        )
    else:
        wood_key = f"{PREFIX}_{name}_wood"
        hardware_key = f"{PREFIX}_{name}_hardware"
    mesh = Mesh()
    _counter_shell(mesh, (x0, x1, y0, y1), texture_key, wood_key)
    _add_door_knobs(mesh, (x0, x1, y0, y1), facing, texture_key, wood_key, hardware_key)
    return (
        mesh,
        f"HavenFall source-projected closed counter shell, stepped toe plinth and observed {facing}-facing door hardware",
    )
