"""Open wall-mounted flower boxes with source foliage and distinct decorative contents."""

from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect, superellipse
from source_foliage import make as foliage


def make(owner, name, props, values, image, images):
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
    bbox = image.getchannel("A").point(lambda a: 255 if a > 100 else 0).getbbox()
    shift = (173 - values[5] - bbox[3]) / 78.383666
    z0, z1 = 0.64 + shift, 0.86 + shift
    lower = superellipse(0.33, 0.065, z0, cy=-0.38, power=0.25)
    top = superellipse(0.385, 0.105, z1, cy=-0.38, power=0.25)
    inner = superellipse(0.36, 0.080, z1, cy=-0.38, power=0.25)
    floor = superellipse(0.34, 0.065, z1 - 0.045, cy=-0.38, power=0.25)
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
            for finger in range(5):
                dx = (finger - 2) * 0.022
                m.segment(
                    (x + 0.04 + dx, -0.38, z1 + height - 0.07),
                    (
                        x + 0.04 + dx * 1.7,
                        -0.38,
                        z1 + height + 0.05 - abs(finger - 2) * 0.025,
                    ),
                    0.010,
                    bone,
                    6,
                )
    if i == 100:
        for x in (-0.22, 0, 0.22):
            m.ellipsoid(x, -0.37, z1 + 0.015, 0.055, 0.035, 0.04, "orange", 8, 4)
            m.ellipsoid(x + 0.03, -0.37, z1 + 0.055, 0.027, 0.025, 0.03, "yellow", 8, 4)
            m.segment(
                (x + 0.05, -0.37, z1 + 0.06),
                (x + 0.08, -0.37, z1 + 0.06),
                0.009,
                "orange",
                6,
            )
    m = orient(m, props)
    if i not in (0, 12, 96, 100):
        m.add(
            foliage(
                name,
                values,
                image,
                images,
                z1 - 0.04,
                roots=(),
                plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
                plant_plane=-0.38,
                trailing=i in (64, 65),
                white_flowers=True,
            )
        )
    return m, "Rocco reference wall planter " + str(i)
