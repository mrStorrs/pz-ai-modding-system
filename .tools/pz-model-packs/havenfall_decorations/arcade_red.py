"""Finite source-matched arcade display and driving-control sections."""

import math

from PIL import Image

from model_geometry import Mesh  # noqa: E402

SLUG = "havenfall_decorate01_108"
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
NAMES = {
    "HavenFall-decorate-01_108",
    "HavenFall-decorate-01_109",
    "HavenFall-decorate-01_111",
}
PALETTE = {
    "black": (22, 23, 26, 255),
    "dark": (34, 32, 34, 255),
    "red": (157, 26, 23, 255),
    "red_dark": (94, 18, 22, 255),
    "silver": (122, 124, 119, 255),
    "rubber": (27, 27, 28, 255),
    "yellow": (185, 163, 57, 255),
}


def _uv_source(point):
    x, y, z = point
    u = (64 + 64 * (x - y) - 0.5) / 127
    v = (224 + 32 * (x + y) - K * z - 0.5) / 255
    return min(1, max(0, u)), min(1, max(0, v))


def _opaque_canvas(values, image, background):
    canvas = Image.new("RGBA", (values[6], values[7]), background)
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    if canvas.getchannel("A").getextrema() == (255, 255):
        return canvas
    solid = Image.new("RGBA", canvas.size, background)
    solid.alpha_composite(canvas)
    solid.putalpha(255)
    return solid


def _normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    return tuple(q / length for q in n) if length else (0, 0, 0)


def _face(mesh, points, images, source_key, base_key, uv=None):
    points = [tuple(p) for p in points]
    if (
        _normal(points)[0] * CAMERA[0]
        + _normal(points)[1] * CAMERA[1]
        + _normal(points)[2] * CAMERA[2]
        > 0.035
    ):
        material = source_key
        uv = [_uv_source(p) for p in points]
    else:
        material = base_key
        uv = uv or [(0.5, 0.5)] * len(points)
    mesh.face(points, material, uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, images, source_key, base_key):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, face, images, source_key, base_key)


def _prism_yz(mesh, x0, x1, profile, images, source_key, base_key):
    signed_area = sum(
        profile[i][0] * profile[(i + 1) % len(profile)][1]
        - profile[(i + 1) % len(profile)][0] * profile[i][1]
        for i in range(len(profile))
    )
    if abs(signed_area) < 1e-9:
        raise ValueError("degenerate YZ profile")
    if signed_area < 0:
        profile = list(reversed(profile))
    low = [(x0, y, z) for y, z in profile]
    high = [(x1, y, z) for y, z in profile]
    _face(mesh, list(reversed(low)), images, source_key, base_key)
    _face(mesh, high, images, source_key, base_key)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        _face(mesh, [low[i], low[j], high[j], high[i]], images, source_key, base_key)


def _segment(mesh, a, b, radius, images, source_key, base_key, sides=8):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    if length < 1e-8:
        raise ValueError("zero-length machine detail")
    axis = [q / length for q in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    n = math.sqrt(sum(q * q for q in u))
    u = tuple(q / n for q in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for center in (a, b):
        rows.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    bottom, top = rows
    _face(mesh, bottom[::-1], images, source_key, base_key)
    _face(mesh, top, images, source_key, base_key)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh, [bottom[i], bottom[j], top[j], top[i]], images, source_key, base_key
        )


def _map_source(mesh, source_key):
    """Reproject source-painted faces after a geometric transform."""
    mesh.faces = [
        (
            points,
            material,
            [_uv_source(point) for point in points] if material == source_key else uv,
        )
        for points, material, uv in mesh.faces
    ]
    return mesh


def _reclassify_source_faces(mesh, source_key, fallback_key):
    """Orient source paint toward the independently observed facing."""
    faces = []
    for points, material, uv in mesh.faces:
        visible = sum(a * b for a, b in zip(_normal(points), CAMERA)) > 0.035
        if visible:
            material, uv = source_key, [_uv_source(point) for point in points]
        elif material == source_key:
            material, uv = fallback_key, [(0.5, 0.5)] * len(points)
        faces.append((points, material, uv))
    mesh.faces = faces
    return mesh


def _scaled_about(mesh, center, xy, z, source_key):
    cx, cy, cz = center
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        changed = [
            (cx + (x - cx) * xy, cy + (y - cy) * xy, cz + (height - cz) * z)
            for x, y, height in points
        ]
        out.face(changed, material, uv)
        if index in mesh.face_normals:
            out.face_normals[len(out.faces) - 1] = mesh.face_normals[index]
    # The diagonal translation preserves the source projection while keeping
    # z=0 feet on the actual floor after reducing cabinet height.
    out = out.transformed(dx=-0.153, dy=-0.153)
    return _map_source(out, source_key)


def _display_fit(mesh, source_key):
    """Measured source fit: narrow the cabinet, shorten crown, retain floor feet."""
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        changed = [(0.94 * x, -0.094 + 0.94 * y, 0.88 * z) for x, y, z in points]
        out.face(changed, material, uv)
        if index in mesh.face_normals:
            out.face_normals[len(out.faces) - 1] = mesh.face_normals[index]
    return _map_source(out, source_key)


def _arcade_display(source_key, images):
    mesh = Mesh()
    base = f"{SLUG}_black"
    # A closed slanted case encloses the CRT/display body and its lower speaker panel.
    _prism_yz(
        mesh,
        -0.46,
        0.48,
        [(-0.39, 0.35), (0.12, 0.35), (0.08, 1.91), (-0.42, 1.91)],
        images,
        source_key,
        base,
    )
    # The inset screen has real depth and a closed glass panel, with a raised bezel.
    _box(mesh, -0.39, 0.48, 0.07, 0.145, 0.88, 1.57, images, source_key, f"{SLUG}_dark")
    _box(mesh, -0.42, -0.37, 0.11, 0.17, 0.84, 1.62, images, source_key, f"{SLUG}_red")
    _box(mesh, 0.46, 0.51, 0.11, 0.17, 0.84, 1.62, images, source_key, f"{SLUG}_red")
    _box(mesh, -0.39, 0.48, 0.11, 0.17, 1.56, 1.63, images, source_key, f"{SLUG}_red")
    _box(mesh, -0.39, 0.48, 0.11, 0.17, 0.82, 0.89, images, source_key, f"{SLUG}_red")
    # Raised top header and three finite angular fins match the source's black crest.
    _prism_yz(
        mesh,
        -0.37,
        0.43,
        [(-0.37, 1.89), (-0.33, 2.13), (-0.08, 2.16), (0.10, 1.91)],
        images,
        source_key,
        f"{SLUG}_red_dark",
    )
    for x, height, lean in (
        (-0.25, 2.28, -0.07),
        (-0.04, 2.42, -0.02),
        (0.18, 2.31, 0.05),
        (0.32, 2.22, 0.08),
    ):
        _prism_yz(
            mesh,
            x,
            x + 0.055,
            [(-0.29, 2.12), (-0.22 + lean, height), (-0.14, 2.12)],
            images,
            source_key,
            f"{SLUG}_black",
        )
    # Two red steel supports and broad floor pads are attached to the display carcass.
    for sign in (-1, 1):
        x = sign * 0.34
        _segment(
            mesh,
            (x * 0.78, 0.02, 0.47),
            (x, 0.39, 0.06),
            0.033,
            images,
            source_key,
            f"{SLUG}_red",
        )
        _box(
            mesh,
            x - 0.06,
            x + 0.06,
            0.33,
            0.44,
            0,
            0.075,
            images,
            source_key,
            f"{SLUG}_red_dark",
        )
    # The lower control shelf is an attached, supported tray rather than a painted ledge.
    _prism_yz(
        mesh,
        -0.38,
        0.42,
        [(-0.03, 0.77), (0.39, 0.77), (0.32, 0.91), (0.03, 0.96)],
        images,
        source_key,
        f"{SLUG}_red",
    )
    # The source shows a broad red lower pedestal below the control tray,
    # reaching the floor between the two small side braces.
    _prism_yz(
        mesh,
        0.26,
        0.42,
        [(0.04, 0.83), (0.26, 0.83), (0.48, 0.0), (0.30, 0.0)],
        images,
        source_key,
        f"{SLUG}_red_dark",
    )
    _segment(
        mesh,
        (-0.26, 0.03, 0.82),
        (-0.26, 0.17, 0.94),
        0.022,
        images,
        source_key,
        f"{SLUG}_silver",
    )
    _segment(
        mesh,
        (0.25, 0.03, 0.82),
        (0.25, 0.17, 0.94),
        0.022,
        images,
        source_key,
        f"{SLUG}_silver",
    )
    # Small speaker/control disks overlap the bezel face to make the source details physical.
    for x in (-0.25, 0.27):
        mesh.ellipsoid(
            x, 0.034, 0.77, 0.047, 0.018, 0.047, f"{SLUG}_silver", sides=10, rings=4
        )
    return mesh


def _console(source_key, images):
    mesh = Mesh()
    # Offset follows the measured section artwork; the sealed lower cabinet reaches the floor.
    cx, cy = 0.165, -0.165
    x0, x1 = cx - 0.29, cx + 0.29
    y0, y1 = cy - 0.28, cy + 0.28
    _box(mesh, x0, x1, y0, y1, 0.02, 0.68, images, source_key, f"{SLUG}_black")
    # Angled red control hood with finite sides and a distinct sloped input surface.
    profile = [
        (y0 - 0.01, 0.65),
        (y1 + 0.02, 0.65),
        (y1 - 0.03, 0.88),
        (y0 + 0.10, 0.96),
    ]
    _prism_yz(mesh, x0 - 0.025, x1 + 0.025, profile, images, source_key, f"{SLUG}_red")
    # The prominent round silver control and joystick/button cluster are true solid parts.
    disk_x, disk_y = cx - 0.11, cy - 0.10
    mesh.ellipsoid(
        disk_x, disk_y, 0.965, 0.105, 0.083, 0.026, f"{SLUG}_silver", sides=16, rings=4
    )
    mesh.ellipsoid(
        cx + 0.12,
        cy + 0.045,
        0.96,
        0.035,
        0.035,
        0.045,
        f"{SLUG}_black",
        sides=10,
        rings=4,
    )
    for bx in (cx + 0.20, cx + 0.265):
        mesh.ellipsoid(
            bx, cy + 0.13, 0.94, 0.022, 0.022, 0.026, f"{SLUG}_yellow", sides=8, rings=4
        )
        _segment(
            mesh,
            (bx, cy + 0.13, 0.88),
            (bx, cy + 0.13, 0.97),
            0.010,
            images,
            source_key,
            f"{SLUG}_yellow",
            sides=8,
        )
    # The reference has low controls on the sloped deck, without projecting hand grips.
    # Feet and side cable loops attach the controls to the cabinet and floor.
    for x in (x0 + 0.075, x1 - 0.075):
        for y in (y0 + 0.07, y1 - 0.07):
            _box(
                mesh,
                x - 0.055,
                x + 0.055,
                y - 0.055,
                y + 0.055,
                0,
                0.055,
                images,
                source_key,
                f"{SLUG}_rubber",
            )
    for sign in (-1, 1):
        x = x1 - sign * 0.017
        path = [
            (x, cy + 0.08, 0.60),
            (x + sign * 0.035, cy + 0.10, 0.42),
            (x + sign * 0.050, cy + 0.00, 0.25),
            (x + sign * 0.035, cy - 0.15, 0.17),
            (x, cy - 0.28, 0.28),
        ]
        for a, b in zip(path, path[1:]):
            _segment(mesh, a, b, 0.007, images, source_key, f"{SLUG}_black", sides=6)
    return _scaled_about(mesh, (cx, cy, 0), 0.90, 0.75, source_key)


def _material_images(images, name, values, image):
    source_key = f"{SLUG}_{name}_source"
    if source_key not in images:
        images[source_key] = _opaque_canvas(values, image, PALETTE["black"])
    for material, color in PALETTE.items():
        key = f"{SLUG}_{material}"
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), color)
    return source_key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("GroupName") != "ESHF_electronic game02"
        or props.get("CustomName") != "Machine"
    ):
        raise ValueError(f"Unexpected electronic-game metadata for {name}")
    if props.get("MaterialType") != "Glass_Solid" or "IsLow" not in props:
        raise ValueError(f"Unexpected material/placement flags for {name}")
    expected = {
        "HavenFall-decorate-01_108": ("S", "0,1", True),
        "HavenFall-decorate-01_109": ("S", "0,0", False),
        "HavenFall-decorate-01_111": ("E", "1,0", True),
    }[name]
    if (
        props.get("Facing"),
        props.get("SpriteGridPos"),
        "ForceSingleItem" in props,
    ) != expected:
        raise ValueError(f"Facing/grid/source properties changed for {name}")
    source_key = _material_images(images, name, values, image)
    if name.endswith("_109"):
        mesh = _display_fit(_arcade_display(source_key, images), source_key)
        description = "Closed high CRT shell with physical inset glass/display, raised crest, controls and two grounded steel supports"
    else:
        mesh = _console(source_key, images)
        if name.endswith("_111"):
            # The E source is the same control unit quarter-turned, with its authored tile anchor retained.
            mesh = mesh.transformed(-90, dx=0.008, dy=0.352)
            # S-fit floor compensation rotates onto a constant-sum axis for E;
            # restore the independently measured source anchor in this facing.
            mesh = mesh.transformed(dy=-0.306)
            mesh = _reclassify_source_faces(mesh, source_key, f"{SLUG}_black")
            description = "E-facing closed driving-control cabinet with sloped red deck, solid controls, side cables and four floor feet"
        else:
            description = "S-facing closed driving-control cabinet with sloped red deck, solid controls, side cables and four floor feet"
    return mesh, description
