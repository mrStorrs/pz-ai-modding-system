"""Source-fitted two-level wooden produce counter for HavenFall."""

from math import cos, radians, sin

from PIL import ImageEnhance

from authored_models import project_front
from model_geometry import Mesh


TASK = "havenfall_storage01_12"
FACING_ROTATION = {"S": 0, "E": 270, "W": 90, "N": 180}
SOURCE_EXPOSURE = {"S": 1.24, "E": 1.24, "W": 1.40, "N": 1.23}
SOURCE_FACINGS = {
    "HavenFall-Storage-01_12": "S",
    "HavenFall-Storage-01_13": "E",
    "HavenFall-Storage-01_14": "W",
    "HavenFall-Storage-01_15": "N",
}


def hollow_tray(mesh, bounds, z0, z1, wall, base, color):
    x0, x1, y0, y1 = bounds
    zf = z0 + base
    outer_bottom = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
    ]
    outer_top = [(x, y, z1) for x, y, _ in outer_bottom]
    inner_top = [
        (x0 + wall, y0 + wall, z1),
        (x1 - wall, y0 + wall, z1),
        (x1 - wall, y1 - wall, z1),
        (x0 + wall, y1 - wall, z1),
    ]
    inner_floor = [(x, y, zf) for x, y, _ in inner_top]
    mesh.face(list(reversed(outer_bottom)), color)
    mesh.face(inner_floor, color)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]], color)
        mesh.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], color)
        mesh.face([inner_top[i], inner_top[j], inner_floor[j], inner_floor[i]], color)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or props.get("GroupName") != "ESHF_green_02":
        return None
    if (
        props.get("CustomName") != "Counter"
        or not name.startswith("HavenFall-Storage-01_")
        or name.rsplit("_", 1)[-1]
        not in {
            "12",
            "13",
            "14",
            "15",
        }
    ):
        return None
    facing = props.get("Facing")
    if facing != SOURCE_FACINGS[name]:
        raise ValueError(f"Source facing changed for {name}: {facing}")
    if facing not in FACING_ROTATION:
        raise ValueError(f"Unexpected source facing for {name}: {facing}")

    source_art = source_art or {name: (values, image)}
    canonical = Mesh()

    # The source's upper tray is offset toward local -Y above the centered lower tray.
    hollow_tray(
        canonical,
        (-0.40, 0.40, -0.40, 0.40),
        0.000,
        0.350,
        0.035,
        0.045,
        "wood",
    )
    hollow_tray(
        canonical,
        (-0.33, 0.33, -0.48, 0.12),
        0.700,
        0.960,
        0.032,
        0.040,
        "wood",
    )

    # These supports sit on the lower tray's inner floor and meet the upper tray's underside.
    canonical.box(0.255, 0.305, -0.440, 0.080, 0.040, 0.700, "darkwood")
    canonical.box(-0.360, -0.310, 0.065, 0.115, 0.040, 0.700, "lightwood")

    projected = {}
    for view_name in sorted(source_art):
        if not view_name.startswith("HavenFall-Storage-01_") or view_name.rsplit(
            "_", 1
        )[-1] not in {"12", "13", "14", "15"}:
            continue
        view_values, view_image = source_art[view_name]
        view_facing = SOURCE_FACINGS[view_name]
        turn = FACING_ROTATION[view_facing]
        texture_source = ImageEnhance.Brightness(view_image.convert("RGBA")).enhance(
            SOURCE_EXPOSURE[view_facing]
        )
        alpha = texture_source.getchannel("A").point(lambda a: 255 if a > 128 else 0)
        texture_source.putalpha(alpha)
        view_mesh = project_front(
            canonical.transformed(turn),
            view_name,
            view_values,
            texture_source,
            images,
        ).transformed(-turn)
        projected[view_name] = view_mesh

    assembled = Mesh()
    camera = (0.6123724357, 0.6123724357, 0.5)
    for index, (points, material, uv) in enumerate(canonical.faces):
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        chosen = None
        best = -1.0
        for source_name in sorted(projected):
            candidate = projected[source_name]
            candidate_material = candidate.faces[index][1]
            turn = FACING_ROTATION[SOURCE_FACINGS[source_name]]
            angle = radians(turn)
            rotated = (
                normal[0] * cos(angle) - normal[1] * sin(angle),
                normal[0] * sin(angle) + normal[1] * cos(angle),
                normal[2],
            )
            score = sum(rotated[k] * camera[k] for k in range(3))
            if candidate_material == source_name + "_opaque" and score > best:
                chosen, best = candidate.faces[index], score
            elif (
                candidate_material == source_name + "_opaque"
                and abs(score - best) < 1e-9
                and source_name.endswith("_" + name.rsplit("_", 1)[-1])
            ):
                chosen = candidate.faces[index]
        if chosen:
            assembled.face(points, chosen[1], chosen[2])
        else:
            assembled.face(points, material, uv)

    mesh = assembled.transformed(FACING_ROTATION[facing])
    return mesh, (
        "two open wooden trays with an offset upper tray, one full-height side "
        "support panel and one opposite upright; four source views supply "
        "facing-specific surface finishes"
    )
