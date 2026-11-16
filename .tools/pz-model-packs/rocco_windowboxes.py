"""Open wall-mounted flower boxes with source foliage and distinct decorative contents."""

from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect, superellipse
from source_foliage import make as foliage, subtract_container


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Roccos_Tiles" or not name.startswith("Roccos_Tiles_Plants_03_"):
        return None
    i = int(name.rsplit("_", 1)[1])
    m = Mesh()
    color = ((164, 156, 129), (104, 120, 131), (97, 119, 90), (153, 131, 69))[
        (i // 4) % 4
    ]
    body = material(images, "windowbox_" + str((i // 4) % 4), color)
    rim = material(
        images,
        "windowbox_rim_" + str((i // 4) % 4),
        tuple(min(255, c + 17) for c in color),
    )
    # Their opaque container pixels are 36px lower; the packed frames include padding.
    lowered = i in (22, 30, 38, 42)
    shift = -36 / 78.383666 if lowered else 0
    z0, z1 = 0.65 + shift, 0.87 + shift
    wall = -0.375 if props.get("Facing") == "E" else -0.344
    lower = superellipse(0.30, 0.060, z0, cy=wall, power=0.25)
    top = superellipse(0.34, 0.095, z1, cy=wall, power=0.25)
    inner = superellipse(0.318, 0.076, z1, cy=wall, power=0.25)
    floor = superellipse(0.305, 0.060, z1 - 0.045, cy=wall, power=0.25)
    connect(m, lower, top, body)
    connect(m, top, inner, rim)
    connect(m, floor, inner, body, False)
    m.face(lower[::-1], body)
    m.face(floor, "soil")
    if i == 96:
        bone = material(images, "withered_hand", (145, 123, 87))
        for x, height in ((-0.23, 0.52), (0, 0.30), (0.20, 0.56)):
            m.segment(
                (x, -0.38, z1 - 0.03),
                (x + 0.04, -0.38, z1 + height - 0.13),
                0.037,
                bone,
                8,
            )
            m.ellipsoid(
                x + 0.04, -0.38, z1 + height - 0.10, 0.060, 0.028, 0.075, bone, 8, 4
            )
            for finger in range(4):
                dx = (finger - 1.5) * 0.022
                m.segment(
                    (x + 0.04 + dx, -0.38, z1 + height - 0.07),
                    (
                        x + 0.04 + dx * 1.7,
                        -0.38,
                        z1 + height + 0.05 - abs(finger - 1.5) * 0.025,
                    ),
                    0.010,
                    bone,
                    6,
                )
            m.segment(
                (x - 0.005, -0.38, z1 + height - 0.11),
                (x - 0.065, -0.395, z1 + height - 0.025),
                0.013,
                bone,
                6,
            )
    if i == 100:
        yellow = material(images, "windowbox_duck_gold", (185, 136, 56))
        head = material(images, "windowbox_duck_head", (212, 175, 71))
        for x, angle in ((-0.22, 180), (0, 20), (0.22, 0)):
            duck = Mesh()
            duck.ellipsoid(0, 0, z1 - 0.005, 0.055, 0.035, 0.04, yellow, 10, 4)
            duck.ellipsoid(0.03, 0, z1 + 0.035, 0.027, 0.025, 0.03, head, 10, 4)
            duck.segment((0.05, 0, z1 + 0.04), (0.08, 0, z1 + 0.04), 0.009, "orange", 6)
            for side in (-1, 1):
                duck.ellipsoid(
                    0.042, side * 0.023, z1 + 0.045, 0.004, 0.002, 0.004, "black", 6, 2
                )
            m.add(duck.transformed(angle, dx=x, dy=wall))
    m = orient(m, props)
    if i not in (0, 12, 96, 100):
        reference = (source_art or {}).get(
            "Roccos_Tiles_Plants_03_"
            + str(4 * ((i // 4) % 4) + (1 if props.get("Facing") == "S" else 0))
        )
        if reference is not None and lowered:
            reference_values = list(reference[0])
            reference_values[5] += 36
            reference = (reference_values, reference[1])
        leaves = (
            subtract_container(values, image, reference)
            if reference is not None
            else image
        )
        m.add(
            foliage(
                name,
                values,
                leaves,
                images,
                z1 - 0.04,
                roots=(
                    tuple((x, wall) for x in (-0.22, 0, 0.22))
                    if props.get("Facing") == "S"
                    else tuple((wall, y) for y in (-0.22, 0, 0.22))
                ),
                plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
                plant_plane=wall,
                pre_masked=reference is not None,
                min_leaf_z=None if i in (64, 65) else z1 - 0.035,
                trailing=i in (64, 65),
                white_flowers=True,
            )
        )
    return m, "Rocco reference wall planter " + str(i)
