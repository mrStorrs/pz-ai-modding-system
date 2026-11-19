"""Finite source-shaped jelly-filled test tubes from the exact Community sprite."""

from math import cos, pi, sin, tau
import hashlib
from statistics import median

from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAME = "DylansRandomFurniture03_2"
PREFIX = "community_jelly_test_tube_"
SOURCE_VALUES = [427, 134, 25, 28, 50, 140, 128, 256]
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "CanScrap": "",
    "CustomName": "Jelly Test Tubes",
    "Facing": "N",
    "IsMoveAble": "",
    "IsSurfaceOffset": "",
    "IsTableTop": "",
    "Material": "Electric",
    "PickUpWeight": "50",
    "Surface": "34",
}
# Six observed rims form two rows of three; do not infer count from occluded bases.
TUBE_CENTERS = tuple(
    (i * (0.09375 / 0.49), j * (0.09375 / 0.49)) for i in range(3) for j in range(2)
)
SIDES = 16
SURFACE_LIFT = 34 / 96 * 2.4494896
FIT_XY = 0.49
FIT_Z = 0.76
FIT_TRANSLATION = (-0.02120488169698831, 0.03348261830301169)


def _median_color(pixels):
    if not pixels:
        raise ValueError("Required original test-tube palette samples are absent")
    return tuple(
        int(median(sorted(pixel[channel] for pixel in pixels))) for channel in range(3)
    )


def _palette(source_art):
    image = source_art[NAME][1].convert("RGBA")
    opaque = [pixel[:3] for pixel in image.getdata() if pixel[3] > 180]
    teal = lambda p: p[1] > p[0] + 20 and p[2] > p[0] + 18
    saturated = [pixel for pixel in opaque if teal(pixel)]
    neutral = [pixel for pixel in opaque if max(pixel) - min(pixel) < 50]
    dark_teal = [pixel for pixel in saturated if sum(pixel) < 390]
    bright_teal = [pixel for pixel in saturated if sum(pixel) > 500]
    palette = {
        "gel": _median_color(saturated),
        "dark": _median_color(dark_teal),
        "bright": _median_color(bright_teal),
        "rim": _median_color([p for p in neutral if sum(p) > 370]),
        "inner": _median_color([p for p in neutral if sum(p) < 390]),
    }
    return palette


def _flat(images, key, rgb):
    material = PREFIX + key
    if material not in images:
        image = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
        images[material] = image
    return material


def _outer_texture(images, palette):
    material = PREFIX + "vessel_surface"
    if material not in images:
        texture = Image.new("RGBA", (SIDES, 8))
        for column in range(SIDES):
            angle = tau * (column + 0.5) / SIDES
            facing = cos(angle - pi / 4)
            if facing > 0.94:
                color = palette["bright"]
            elif facing < -0.18:
                color = palette["dark"]
            else:
                color = palette["gel"]
            for row in range(8):
                vertical = (row - 3.5) / 7
                factor = 1.0 + vertical * 0.045
                texture.putpixel(
                    (column, row),
                    tuple(max(0, min(255, int(channel * factor))) for channel in color)
                    + (255,),
                )
        images[material] = texture
    return material


def _disk(mesh, center, radius, z, material, upward):
    cx, cy = center
    ring = [
        (cx + radius * cos(tau * i / SIDES), cy + radius * sin(tau * i / SIDES), z)
        for i in range(SIDES)
    ]
    uv = [
        (0.5 + 0.5 * cos(tau * i / SIDES), 0.5 + 0.5 * sin(tau * i / SIDES))
        for i in range(SIDES)
    ]
    middle = (cx, cy, z)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        points = [middle, ring[i], ring[j]] if upward else [middle, ring[j], ring[i]]
        tex = [(0.5, 0.5), uv[i], uv[j]] if upward else [(0.5, 0.5), uv[j], uv[i]]
        mesh.face(points, material, tex)


def _perimeter_disk(mesh, center, radius, z, material, upward):
    ring = _ring(center, radius, z)
    for i in range(1, SIDES - 1):
        points = (
            [ring[0], ring[i], ring[i + 1]]
            if upward
            else [ring[0], ring[i + 1], ring[i]]
        )
        mesh.face(points, material)


def _ring(center, radius, z):
    cx, cy = center
    return [
        (cx + radius * cos(tau * i / SIDES), cy + radius * sin(tau * i / SIDES), z)
        for i in range(SIDES)
    ]


def _uv_side(i, j, lo_z, hi_z, height):
    return [
        (i / SIDES, lo_z / height),
        (j / SIDES, lo_z / height),
        (j / SIDES, hi_z / height),
        (i / SIDES, hi_z / height),
    ]


def _vessel(mesh, center, palette, images):
    outer = _outer_texture(images, palette)
    bottom = _flat(images, "sealed_bottom", palette["dark"])
    rim = _flat(images, "glass_rim", palette["rim"])
    inner = _flat(images, "inner_glass", palette["inner"])
    liquid = _flat(images, "jelly_fill", palette["gel"])
    liquid_top = _flat(images, "jelly_surface", palette["bright"])
    radius = 0.029 / FIT_XY
    top_z = 0.25
    inner_floor_z = 0.02
    inner_radius = 0.020 / FIT_XY

    profile = (
        (radius * 0.84, 0.0),
        (radius * 0.96, 0.008),
        (radius, 0.025),
        (radius, 0.232),
        (radius * 1.08, top_z),
    )
    outer_rings = [_ring(center, r, z) for r, z in profile]
    _disk(mesh, center, profile[0][0], profile[0][1], bottom, upward=False)
    for index, (lower, upper) in enumerate(zip(profile, profile[1:])):
        lo, hi = outer_rings[index], outer_rings[index + 1]
        material = outer if index > 0 else bottom
        for i in range(SIDES):
            j = (i + 1) % SIDES
            points = [lo[i], lo[j], hi[j], hi[i]]
            uv = _uv_side(i, j, lower[1], upper[1], top_z)
            mesh.face(points, material, uv)

    top_outer = outer_rings[-1]
    top_inner = _ring(center, inner_radius, top_z)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        mesh.face(
            [top_outer[i], top_outer[j], top_inner[j], top_inner[i]],
            rim,
            [(i / SIDES, 0), (j / SIDES, 0), (j / SIDES, 1), (i / SIDES, 1)],
        )

    inner_profile = (
        (inner_radius, top_z),
        (inner_radius, 0.04),
        (inner_radius * 0.86, inner_floor_z),
    )
    inner_rings = [
        top_inner,
        _ring(center, inner_radius, 0.04),
        _ring(center, inner_radius * 0.86, inner_floor_z),
    ]
    for index, (upper, lower) in enumerate(zip(inner_profile, inner_profile[1:])):
        top, bottom_ring = inner_rings[index], inner_rings[index + 1]
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mesh.face(
                [top[i], top[j], bottom_ring[j], bottom_ring[i]],
                inner,
                [
                    (i / SIDES, upper[1] / top_z),
                    (j / SIDES, upper[1] / top_z),
                    (j / SIDES, lower[1] / top_z),
                    (i / SIDES, lower[1] / top_z),
                ],
            )
    _disk(mesh, center, inner_profile[-1][0], inner_floor_z, inner, upward=True)

    fill_radius = inner_profile[-1][0] - 0.001
    fill_top = top_z - 0.012
    fill_bottom = inner_floor_z
    low, high = _ring(center, fill_radius, fill_bottom), _ring(
        center, fill_radius, fill_top
    )
    _perimeter_disk(mesh, center, fill_radius, fill_bottom, liquid, upward=False)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        mesh.face(
            [low[i], low[j], high[j], high[i]],
            liquid,
            [(i / SIDES, 0), (j / SIDES, 0), (j / SIDES, 1), (i / SIDES, 1)],
        )
    _disk(mesh, center, fill_radius, fill_top, liquid_top, upward=True)


def _fit_source(mesh):
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        fitted.face(
            [
                (
                    FIT_TRANSLATION[0] + x * FIT_XY,
                    FIT_TRANSLATION[1] + y * FIT_XY,
                    z * FIT_Z + SURFACE_LIFT,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != SOURCE_PROPERTIES or list(values) != SOURCE_VALUES:
        raise ValueError(f"Unexpected audited jelly test-tube source: {props}/{values}")
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(f"Unexpected source packing: {values}/{image.size}")
    if not source_art or NAME not in source_art:
        raise ValueError("Exact original jelly test-tube artwork is required")

    if (
        hashlib.sha256(image.tobytes()).hexdigest()
        != "25bfda775af1c83a77d14955dc2198b5c16a8beb5374d081600f1f220f3b75dd"
    ):
        raise ValueError("Original jelly test-tube artwork changed")
    palette = _palette(source_art)
    mesh = Mesh()
    for center in TUBE_CENTERS:
        _vessel(mesh, center, palette, images)
    mesh = _fit_source(mesh)
    mesh.smooth({_outer_texture(images, palette)})
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    finish_source_surfaces(mesh, canvas, images, PREFIX + "finish_")
    return (
        mesh,
        f"Six jelly-filled test tubes in a measured 3x2 arrangement; finite closed glass shells, recessed teal fills, real annular openings and Surface34-compensated bases; {mesh.triangles()} triangles",
    )
