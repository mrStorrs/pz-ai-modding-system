"""Build the four facing views of HavenFall's open cardboard gun crate."""

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

NAMES = {f"HavenFall-Storage-01_{n}" for n in (88, 90, 92, 94)}
PREFIX = "havenfall_gb01_crate_"
FACING_YAW = {"S": 0, "E": 270, "N": 180, "W": 90}
FACING_OFFSET = {
    "E": (-0.078125, 0.046875),
    "S": (0.046875, -0.078125),
    "W": (0.234375, 0.109375),
    "N": (0.140625, 0.265625),
}


def _signed_area(points):
    return (
        sum(
            points[i][0] * points[(i + 1) % len(points)][1]
            - points[(i + 1) % len(points)][0] * points[i][1]
            for i in range(len(points))
        )
        / 2
    )


def _closed_shell(mesh, outer_half, inner_half, base_thickness, top):
    def ring(half, z):
        return [
            (-half, -half, z),
            (half, -half, z),
            (half, half, z),
            (-half, half, z),
        ]

    bottom_outer = ring(outer_half, 0.0)
    wall_bottom = ring(outer_half, base_thickness)
    wall_top = ring(outer_half, top)
    inside_top = ring(inner_half, top)
    inside_bottom = ring(inner_half, base_thickness)

    # Each ring transition closes one continuous hollow carton shell.
    mesh.face(list(reversed(bottom_outer)), "UNDER")
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [bottom_outer[i], bottom_outer[j], wall_bottom[j], wall_bottom[i]],
            "EDGE",
        )
        mesh.face(
            [wall_bottom[i], wall_bottom[j], wall_top[j], wall_top[i]],
            "OUTER",
        )
        mesh.face(
            [wall_top[i], wall_top[j], inside_top[j], inside_top[i]],
            "RIM",
        )
        mesh.face(
            [inside_top[i], inside_top[j], inside_bottom[j], inside_bottom[i]],
            "INNER",
        )
    mesh.face(inside_bottom, "FLOOR")


def _flap(mesh, side, half, length, top, material):
    inner = half - 0.006
    end = half - 0.008
    if side == 0:
        outline = [
            (-end, -inner),
            (end, -inner),
            (end, -half - length),
            (-end, -half - length),
        ]
    elif side == 1:
        outline = [
            (inner, -end),
            (inner, end),
            (half + length, end),
            (half + length, -end),
        ]
    elif side == 2:
        outline = [
            (end, inner),
            (-end, inner),
            (-end, half + length),
            (end, half + length),
        ]
    else:
        outline = [
            (-inner, end),
            (-inner, -end),
            (-half - length, -end),
            (-half - length, end),
        ]
    if _signed_area(outline) < 0:
        outline.reverse()
    bottom_z, top_z = top - 0.006, top + 0.006
    upper = [(x, y, top_z) for x, y in outline]
    lower = [(x, y, bottom_z) for x, y in outline]
    mesh.face(upper, material)
    mesh.face(list(reversed(lower)), material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([upper[j], upper[i], lower[i], lower[j]], "EDGE")


def _sampled_cardboard(image, material):
    rgba = image.convert("RGBA")
    chosen = [p[:3] for p in rgba.getdata() if p[3] >= 180 and material(p[:3])]
    if not chosen:
        raise ValueError("Source contains no cardboard finish samples")
    chosen.sort(key=sum)
    return tuple(chosen[len(chosen) // 2])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None

    source_id = name.rsplit("_", 1)[1]
    prefix = PREFIX + source_id + "_"
    cardboard = prefix + "cardboard"
    if cardboard not in images:
        color = _sampled_cardboard(
            image,
            lambda p: p[0] > 80 and p[0] > p[1] * 0.98 and p[1] > p[2] * 1.02,
        )
        images[cardboard] = Image.new("RGBA", (8, 8), color + (255,))
    inner = prefix + "inside"
    if inner not in images:
        color = _sampled_cardboard(
            image,
            lambda p: 25 < p[0] < 130 and p[0] > p[1] * 1.02 and p[1] > p[2] * 1.02,
        )
        images[inner] = Image.new("RGBA", (8, 8), color + (255,))

    materials = {
        "OUTER": cardboard,
        "EDGE": cardboard,
        "RIM": cardboard,
        "UNDER": cardboard,
        "INNER": inner,
        "FLOOR": inner,
    }
    mesh = Mesh()
    outer_half, inner_half = 0.297, 0.274
    wall_height, floor_thickness = 0.475, 0.032
    _closed_shell(mesh, outer_half, inner_half, floor_thickness, wall_height)
    for side in range(4):
        length = 0.2705 if side in (1, 3) else 0.1875
        _flap(mesh, side, outer_half, length, wall_height, materials["RIM"])
    mesh.faces = [
        (points, materials.get(key, key), uv) for points, key, uv in mesh.faces
    ]

    facing = props.get("Facing", "S")
    if facing not in FACING_YAW:
        raise ValueError(f"Unexpected crate Facing={facing!r}")
    mesh = mesh.transformed(FACING_YAW[facing], *FACING_OFFSET[facing])
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    finish_source_surfaces(mesh, canvas, images, prefix)
    return (
        mesh,
        "Open corrugated cardboard crate with four splayed top flaps, thick finite walls, dark empty interior, floor and source-projected side labels/wear",
    )
