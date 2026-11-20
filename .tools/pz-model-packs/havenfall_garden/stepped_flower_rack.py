"""Three-tier freestanding planted rack for HavenFall ESHF flower bad05."""

import math
import random
from statistics import median
from PIL import Image
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_fwallvines02_72_"
NAMES = {"HavenFall-f_wallvines-02_72": "E", "HavenFall-f_wallvines-02_73": "S"}
K = 78.383666


def _sample_materials(name, image, images):
    pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 96]
    wood, green, soil = [], [], []
    for r, g, b in pixels:
        if 38 < r < 190 and r >= g * 0.94 and g > b * 1.02:
            wood.append((r, g, b))
        if g > r * 1.07 and g > b * 1.02:
            green.append((r, g, b))
        if 18 < r < 112 and r > g * 1.03 and g >= b * 0.86:
            soil.append((r, g, b))

    def med(values, fallback):
        return (
            tuple(round(median(p[i] for p in values)) for i in range(3))
            if values
            else fallback
        )

    def brighten(rgb, factor):
        return tuple(min(245, round(c * factor)) for c in rgb)

    def leaf_lighten(rgb, factor):
        return tuple(
            min(245, round(c * s)) for c, s in zip(rgb, (factor, factor * 1.035, 0.78))
        )

    greens = sorted(green, key=sum)
    colors = {
        "wood": brighten(med(wood, (116, 105, 72)), 1.36),
        "wood_light": brighten(
            med(sorted(wood, key=sum)[max(0, 4 * len(wood) // 5) :], (164, 150, 105)),
            1.12,
        ),
        "soil": med(soil, (47, 39, 27)),
        "leaf_dark": leaf_lighten(
            med(sorted(green, key=sum)[: max(1, len(green) // 3)], (43, 62, 31)), 1.35
        ),
        "leaf_mid": leaf_lighten(med(green, (73, 103, 43)), 1.38),
        "leaf_light": leaf_lighten(
            med(sorted(green, key=sum)[max(0, 2 * len(green) // 3) :], (131, 152, 66)),
            1.35,
        ),
    }
    out = {}
    palettes = {
        "wood": wood or [colors["wood"]],
        "wood_light": sorted(wood, key=sum)[max(0, 4 * len(wood) // 5) :]
        or [colors["wood_light"]],
        "soil": soil or [colors["soil"]],
        "leaf_dark": greens[: max(1, len(greens) // 3)] or [colors["leaf_dark"]],
        "leaf_mid": greens[max(0, len(greens) // 3) : max(1, 2 * len(greens) // 3)]
        or [colors["leaf_mid"]],
        "leaf_light": greens[max(0, 2 * len(greens) // 3) :] or [colors["leaf_light"]],
    }
    for key, rgb in colors.items():
        mat = PREFIX + name.rsplit("_", 1)[1] + "_" + key
        palette = palettes[key]
        rng = random.Random(
            (72 if name.endswith("_72") else 73) + sum(ord(c) for c in key)
        )
        texture = Image.new("RGBA", (8, 8))
        for y in range(8):
            for x in range(8):
                sample = palette[rng.randrange(len(palette))]
                texture.putpixel(
                    (x, y),
                    tuple(min(255, round((a + b) * 0.5)) for a, b in zip(sample, rgb))
                    + (255,),
                )
        images.setdefault(mat, texture)
        out[key] = mat
    return out


def _beam_yz(mesh, x0, x1, a, b, width, mat):
    """Closed rectangular timber along a line in the YZ plane."""
    dy, dz = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dy, dz)
    py, pz = -dz / length * width / 2, dy / length * width / 2
    a0 = (a[0] + py, a[1] + pz)
    a1 = (a[0] - py, a[1] - pz)
    b0 = (b[0] + py, b[1] + pz)
    b1 = (b[0] - py, b[1] - pz)
    lo = [
        (x0, a0[0], a0[1]),
        (x0, a1[0], a1[1]),
        (x0, b1[0], b1[1]),
        (x0, b0[0], b0[1]),
    ]
    hi = [(x1, p[1], p[2]) for p in lo]
    mesh.face(list(reversed(lo)), mat)
    mesh.face(hi, mat)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lo[i], lo[j], hi[j], hi[i]], mat)


def _plant_cluster(mesh, cx, cy, z, mats, seed):
    # Rounded lobes form compact source-observed clumps; the basal stem enters soil.
    angle = seed * 2.399963
    cx += math.cos(angle) * 0.008
    cy += math.sin(angle) * 0.010
    scale = (0.68, 0.86, 1.08, 1.23, 0.96)[seed % 5]
    z += (-0.025, 0.015, 0.04, -0.01, 0.025)[seed % 5]
    mesh.segment((cx, cy, z - 0.16), (cx, cy, z + 0.09), 0.006, mats["leaf_dark"], 5)
    mesh.ellipsoid(
        cx,
        cy,
        z + 0.060,
        0.054 * scale,
        0.040 * scale,
        0.048 * scale,
        mats["leaf_mid"],
        4,
        3,
    )
    mesh.ellipsoid(
        cx + math.cos(angle) * 0.034,
        cy + math.sin(angle) * 0.025,
        z + 0.072,
        0.046 * scale,
        0.034 * scale,
        0.039 * scale,
        mats["leaf_light"],
        4,
        3,
    )
    mesh.ellipsoid(
        cx - math.sin(angle) * 0.030,
        cy + math.cos(angle) * 0.026,
        z + 0.057,
        0.044 * scale,
        0.033 * scale,
        0.037 * scale,
        mats["leaf_dark"],
        4,
        3,
    )
    mesh.ellipsoid(
        cx + math.cos(angle + 2.2) * 0.037,
        cy + math.sin(angle + 2.2) * 0.029,
        z + 0.066,
        0.041 * scale,
        0.031 * scale,
        0.036 * scale,
        mats["leaf_light"],
        4,
        3,
    )


def _build(mesh, facing, mats, seed):
    # Canonical rack uses X for its long axis; alternate source facing rotates it.
    def tr(p):
        x, y, z = p
        if facing == "E":
            return (y, x, z)
        return (x, y, z)

    def box(x0, x1, y0, y1, z0, z1, mat):
        mesh.box(x0, x1, y0, y1, z0, z1, mat)

    def beam(x0, x1, a, b, w, mat):
        _beam_yz(mesh, x0, x1, a, b, w, mat)

    # Side-frame rails are grounded and support all three planter tiers.
    for x in (-0.34, 0.29):
        beam(x, x + 0.035, (0.18, 0.025), (-0.16, 1.15), 0.038, mats["wood"])
        box(x, x + 0.035, -0.28, -0.245, 0.98, 1.19, mats["wood"])
        for yy in (-0.13, 0.15):
            box(x - 0.02, x + 0.055, yy - 0.04, yy + 0.04, 0, 0.055, mats["wood"])
    # A crown tie joins the side frames behind the top tier.
    box(-0.34, 0.325, -0.28, -0.245, 1.10, 1.15, mats["wood"])
    # Three shallow open troughs step upward toward the rear. Closed boards form real sides and base.
    tiers = [(0.08, 0.035, 0.40), (-0.055, 0.405, 0.37), (-0.19, 0.775, 0.36)]
    for ti, (cy, z, w) in enumerate(tiers):
        halfw = w
        depth = 0.205
        bottom = z
        top = z + 0.12
        # finite trough floor and four boards; the open interior stays exposed above the soil
        box(
            -halfw,
            halfw,
            cy - depth / 2,
            cy + depth / 2,
            bottom,
            bottom + 0.03,
            mats["wood"],
        )
        box(
            -halfw,
            halfw,
            cy - depth / 2,
            cy - depth / 2 + 0.028,
            bottom + 0.02,
            top,
            mats["wood"],
        )
        box(
            -halfw,
            halfw,
            cy + depth / 2 - 0.028,
            cy + depth / 2,
            bottom + 0.02,
            top,
            mats["wood"],
        )
        box(
            -halfw,
            -halfw + 0.028,
            cy - depth / 2 + 0.02,
            cy + depth / 2 - 0.02,
            bottom + 0.02,
            top,
            mats["wood"],
        )
        box(
            halfw - 0.028,
            halfw,
            cy - depth / 2 + 0.02,
            cy + depth / 2 - 0.02,
            bottom + 0.02,
            top,
            mats["wood"],
        )
        # Dark finite soil slab closes the tray contents and supports each plant cluster.
        soil_z = top - 0.012
        box(
            -halfw + 0.035,
            halfw - 0.035,
            cy - depth / 2 + 0.035,
            cy + depth / 2 - 0.035,
            top - 0.04,
            soil_z,
            mats["soil"],
        )
        # The lighter top edge is visible as a narrow weathered board lip in both source facings.
        box(
            -halfw,
            halfw,
            cy + depth / 2 - 0.029,
            cy + depth / 2 + 0.003,
            top - 0.008,
            top + 0.012,
            mats["wood_light"],
        )
        # The original rack uses an open timber lattice behind each planted tier.
        lattice_y = cy - depth / 2 - 0.012
        for j in range(6):
            lx = -halfw + 0.025 + j * (2 * halfw - 0.05) / 5
            box(
                lx,
                lx + 0.012,
                lattice_y - 0.012,
                lattice_y + 0.012,
                top - 0.005,
                top + 0.16,
                mats["wood"],
            )
        for row_z in (top + 0.015, top + 0.075, top + 0.15):
            box(
                -halfw + 0.02,
                halfw - 0.02,
                lattice_y - 0.018,
                lattice_y + 0.018,
                row_z,
                row_z + 0.014,
                mats["wood"],
            )
        for pi in range(8):
            px = -halfw + 0.095 + pi * (2 * halfw - 0.19) / 7
            for depth_i, py in enumerate((cy - 0.04, cy + 0.04)):
                _plant_cluster(
                    mesh, px, py, soil_z + 0.12, mats, seed + ti * 19 + pi * 2 + depth_i
                )
    mesh.faces = [
        (
            transformed if facing == "S" else list(reversed(transformed)),
            key,
            uv if facing == "S" else list(reversed(uv)),
        )
        for points, key, uv in mesh.faces
        for transformed in [[tr(p) for p in points]]
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if (
        props.get("Facing") != facing
        or props.get("GroupName") != "ESHF_flower bad05"
        or props.get("CustomName") != "case"
        or values[-2:] != [128, 256]
    ):
        raise ValueError(
            f"Unexpected wall-vines source metadata: {name} {props} {values}"
        )
    mats = _sample_materials(name, image, images)
    mesh = Mesh()
    _build(mesh, facing, mats, 72 if facing == "E" else 73)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Three-tier freestanding wood herb rack with grounded side rails, three finite troughs/soil beds and closed rooted leaf solids; source-facing "
        + facing,
    )
