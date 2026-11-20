"""Finite stacked Ro-MG AC-02 military crate sections."""

from PIL import Image
from model_geometry import Mesh


NAMES = {"robin_furniture04_8", "robin_furniture04_9", "robin_furniture04_10"}
X0, X1 = -0.4468, 0.4160
Y0, Y1 = -0.4439, 0.4131
SECTION_H = 0.8769
STACK_STEP = 0.78885
CENTRAL_HOLE = (-0.115, 0.115, -0.285, 0.285)
SLOT_HOLES = [
    (-0.310, -0.240, -0.300, -0.230),
    (-0.310, -0.240, 0.230, 0.300),
    (0.240, 0.310, -0.300, -0.230),
    (0.240, 0.310, 0.230, 0.300),
]
TOP_HOLES = [CENTRAL_HOLE, *SLOT_HOLES]
TOP_XS = sorted({X0, X1, *(v for hole in TOP_HOLES for v in hole[:2])})
TOP_YS = sorted({Y0, Y1, *(v for hole in TOP_HOLES for v in hole[2:])})


def _restore(values, image):
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _art_material(images, name, values, image):
    key = "estate_furniture04_08_art_" + name
    if key not in images:
        canvas = _restore(values, image)
        canvas.putalpha(Image.new("L", canvas.size, 255))
        images[key] = canvas
    return key


def _swatch(images, name, image, predicate):
    key = "estate_furniture04_08_" + name
    if key not in images:
        pixels = [p[:3] for p in image.getdata() if p[3] > 200 and predicate(p[:3])]
        if not pixels:
            pixels = [p[:3] for p in image.getdata() if p[3] > 200]
        rgb = tuple(round(sum(p[i] for p in pixels) / len(pixels)) for i in range(3))
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _uv(point):
    x, y, z = point
    return ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - 78.383666 * z) / 256)


def _face(mesh, points, material, uv=None):
    mesh.face(points, material, [_uv(p) for p in points] if uv is None else uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, materials):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    if isinstance(materials, str):
        materials = (materials,) * 6
    for points, material in zip(faces, materials):
        _face(mesh, points, material)


def _open_box(mesh, x0, x1, y0, y1, z0, z1, materials):
    bottom, yminus, yplus, xminus, xplus = materials
    for xa, xb in zip(TOP_XS, TOP_XS[1:]):
        for ya, yb in zip(TOP_YS, TOP_YS[1:]):
            _face(
                mesh, [(xa, ya, z0), (xa, yb, z0), (xb, yb, z0), (xb, ya, z0)], bottom
            )
    for xa, xb in zip(TOP_XS, TOP_XS[1:]):
        _face(mesh, [(xa, y0, z0), (xb, y0, z0), (xb, y0, z1), (xa, y0, z1)], yminus)
        _face(mesh, [(xb, y1, z0), (xa, y1, z0), (xa, y1, z1), (xb, y1, z1)], yplus)
    for ya, yb in zip(TOP_YS, TOP_YS[1:]):
        _face(mesh, [(x0, yb, z0), (x0, ya, z0), (x0, ya, z1), (x0, yb, z1)], xminus)
        _face(mesh, [(x1, ya, z0), (x1, yb, z0), (x1, yb, z1), (x1, ya, z1)], xplus)


def _frame(mesh, base, steel, teal, dark):
    top = base + SECTION_H
    panel_low, panel_high = base + 0.135, base + 0.746
    # Four corner guards stay inside the measured silhouette and meet the base and cap.
    for x in (X0, X1 - 0.028):
        for y in (Y0, Y1 - 0.028):
            _box(mesh, x, x + 0.028, y, y + 0.028, base + 0.025, top - 0.025, steel)

    # The painted inset panels have a narrow, continuous cyan perimeter on both visible sides.
    inset = 0.337
    t = 0.009
    for x in (X1 - 0.012,):
        for y in (-inset, inset - t):
            _box(mesh, x, X1, y, y + t, panel_low, panel_high, teal)
        for z in (panel_low, panel_high - t):
            _box(
                mesh,
                x + 0.001,
                X1 + 0.002,
                -inset + 0.002,
                inset - 0.002,
                z,
                z + t,
                teal,
            )
    for y in (Y1 - 0.012,):
        for x in (-inset, inset - t):
            _box(mesh, x, x + t, y, Y1, panel_low, panel_high, teal)
        for z in (panel_low, panel_high - t):
            _box(
                mesh,
                -inset + 0.002,
                inset - 0.002,
                y + 0.001,
                Y1 + 0.002,
                z,
                z + t,
                teal,
            )

    # Rear panels share the recessed ribbed finish on the painted faces.
    _box(mesh, X0 - 0.004, X0 + 0.010, -0.332, 0.332, panel_low, panel_high, dark)
    _box(mesh, -0.332, 0.332, Y0 - 0.004, Y0 + 0.010, panel_low, panel_high, dark)

    # A small top latch on the rifle-marked side is visible in the source facing.
    _box(mesh, X1 - 0.004, X1, -0.12, 0.12, top - 0.155, top - 0.135, steel)


def _recess(
    mesh, x0, x1, y0, y1, top, floor, wall_material, floor_material, floor_uv_z=None
):
    xcuts = sorted({x0, x1, *(x for x in TOP_XS if x0 < x < x1)})
    ycuts = sorted({y0, y1, *(y for y in TOP_YS if y0 < y < y1)})
    uvz = floor if floor_uv_z is None else floor_uv_z
    for xa, xb in zip(xcuts, xcuts[1:]):
        for ya, yb in zip(ycuts, ycuts[1:]):
            points = [
                (xa, ya, floor),
                (xb, ya, floor),
                (xb, yb, floor),
                (xa, yb, floor),
            ]
            _face(
                mesh, points, floor_material, [_uv((x, y, uvz)) for x, y, z in points]
            )
    for ya, yb in zip(ycuts, ycuts[1:]):
        _face(
            mesh,
            [(x0, ya, floor), (x0, yb, floor), (x0, yb, top), (x0, ya, top)],
            wall_material,
        )
        _face(
            mesh,
            [(x1, yb, floor), (x1, ya, floor), (x1, ya, top), (x1, yb, top)],
            wall_material,
        )
    for xa, xb in zip(xcuts, xcuts[1:]):
        _face(
            mesh,
            [(xb, y0, floor), (xa, y0, floor), (xa, y0, top), (xb, y0, top)],
            wall_material,
        )
        _face(
            mesh,
            [(xa, y1, floor), (xb, y1, floor), (xb, y1, top), (xa, y1, top)],
            wall_material,
        )


def _top_deck(mesh, base, art, steel, dark, grille=True):
    top = base + SECTION_H
    central = CENTRAL_HOLE
    slots = SLOT_HOLES
    holes = TOP_HOLES
    xs, ys = TOP_XS, TOP_YS
    floor = top - 0.035

    # Subdivide the opaque deck around actual recessed apertures; no texture alpha makes holes.
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            cx, cy = (xa + xb) / 2, (ya + yb) / 2
            if any(h[0] <= cx <= h[1] and h[2] <= cy <= h[3] for h in holes):
                continue
            points = [(xa, ya, top), (xb, ya, top), (xb, yb, top), (xa, yb, top)]
            _face(mesh, points, art)

    _recess(mesh, *central, top, floor, steel, dark, floor_uv_z=top)
    for hole in slots:
        _recess(mesh, *hole, top, top - 0.023, steel, dark, floor_uv_z=top)

    if not grille:
        return

    gx0, gx1, gy0, gy1 = central
    grate_z = top - 0.014
    for i in range(1, 11):
        x = gx0 + (gx1 - gx0) * i / 11
        y = gy0 + (gy1 - gy0) * i / 11
        _box(
            mesh,
            x,
            x + 0.003,
            gy0 - 0.002,
            gy1 + 0.002,
            grate_z,
            grate_z + 0.004,
            steel,
        )
        _box(
            mesh,
            gx0 - 0.002,
            gx1 + 0.002,
            y,
            y + 0.003,
            grate_z - 0.002,
            grate_z + 0.002,
            steel,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    art = _art_material(images, name, values, image)
    palette = _restore(values, image)
    if source_art and "robin_furniture04_8" in source_art:
        donor_values, donor_crop = source_art["robin_furniture04_8"]
        palette = _restore(donor_values, donor_crop)
    steel = _swatch(
        images, "steel", palette, lambda p: 75 < min(p) and max(p) - min(p) < 42
    )
    dark = _swatch(
        images, "dark_grille", palette, lambda p: max(p) < 65 and max(p) - min(p) < 35
    )
    teal = _swatch(
        images,
        "cyan_trim",
        palette,
        lambda p: p[1] > 50 and p[2] > 50 and p[0] < 100 and p[1] > p[0] * 1.35,
    )
    if "_art_" not in art:
        raise ValueError("Expected source-specific art material")

    offset = int(props.get("StackReplaceTileOffset", "0") or 0)
    base = -offset * STACK_STEP
    top = base + SECTION_H
    mesh = Mesh()

    # Closed steel body; only the two source-visible graphic faces and cap use source paint.
    _open_box(mesh, X0, X1, Y0, Y1, base, top, (dark, steel, art, steel, art))
    _frame(mesh, base, steel, teal, dark)
    _top_deck(mesh, base, art, steel, dark)

    return mesh, (
        f"Opaque finite steel crate section, footprint {X1 - X0:.3f}x{Y1 - Y0:.3f}, "
        f"Z={base:.5f}..{top:.5f}; source-painted skull/rifle faces, raised cyan/steel "
        "panel guards, and recessed top grille/latch wells. StackReplaceTileOffset is retained."
    )
