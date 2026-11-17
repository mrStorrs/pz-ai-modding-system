"""Camouflage military locker with a closed door and open right-hand shelves."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_90", "shisan_furniture_2_91"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "raccoon_gun_locker1_"
    if pre + "camo" not in images:
        if source_art and "shisan_furniture_2_90" in source_art:
            v, im = source_art["shisan_furniture_2_90"]
        else:
            v, im = values, image
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        if name.endswith("_91") and not (
            source_art and "shisan_furniture_2_90" in source_art
        ):
            c = c.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        camo = c.transform(
            (128, 128),
            Image.Transform.QUAD,
            (19, 51, 77, 79, 117, 62, 59, 33),
            Image.Resampling.BICUBIC,
        )
        camo.putalpha(255)
        images[pre + "camo"] = camo
        # A clear side panel retains source pattern density on tall faces.
        side = c.transform(
            (64, 256),
            Image.Transform.QUAD,
            (82, 87, 82, 239, 120, 220, 120, 69),
            Image.Resampling.BICUBIC,
        )
        side.putalpha(255)
        images[pre + "side"] = side
        front = c.transform(
            (128, 320),
            Image.Transform.QUAD,
            (15, 53, 15, 213, 78, 245, 78, 84),
            Image.Resampling.BICUBIC,
        )
        door = front.copy()
        for bounds in ((4, 9, 64, 56), (4, 135, 26, 180)):
            door.paste(
                side.resize(
                    (bounds[2] - bounds[0], bounds[3] - bounds[1]),
                    Image.Resampling.BICUBIC,
                ),
                bounds,
            )
        images[pre + "door"] = door.crop((5, 7, 82, 253)).resize(
            (96, 256), Image.Resampling.BICUBIC
        )
        images[pre + "door"].putalpha(255)
        emblem = front.crop((4, 9, 64, 56))
        emblem.putdata(
            [
                (
                    r,
                    g,
                    b,
                    (
                        255
                        if min(r, g, b) > 170 and max(r, g, b) - min(r, g, b) < 46
                        else 0
                    ),
                )
                for r, g, b, a in emblem.getdata()
            ]
        )
        images[pre + "emblem"] = emblem
    images.setdefault(pre + "silver", Image.new("RGBA", (8, 8), (143, 149, 130, 255)))
    images.setdefault(pre + "dark", Image.new("RGBA", (8, 8), (49, 57, 39, 255)))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, key="side"):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + key)
        for i in range(start, len(m.faces)):
            ps, ma, _ = m.faces[i]
            spans = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            axes = [a for a in range(3) if spans[a] > 1e-8]
            aa, bb = axes
            lows = [min(p[a] for p in ps) for a in range(3)]
            m.faces[i] = (
                ps,
                ma,
                [
                    ((p[aa] - lows[aa]) / spans[aa], 1 - (p[bb] - lows[bb]) / spans[bb])
                    for p in ps
                ],
            )

    # The upper door covers only the left section; the low cubby spans the full width.
    box(-0.56, 0.44, -0.46, -0.425, 0, 2.05)
    box(-0.56, -0.525, -0.425, 0.21, 0, 2.05)
    box(0.405, 0.44, -0.425, 0.21, 0, 2.05)
    box(-0.525, 0.405, -0.425, 0.21, 0, 0.035, "camo")
    box(-0.525, 0.405, -0.425, 0.21, 2.015, 2.05, "camo")
    box(-0.525, 0.405, -0.425, 0.21, 0.38, 0.415, "camo")
    box(0.085, 0.115, -0.425, 0.185, 0.415, 2.015)
    for z in (0.81, 1.23, 1.65):
        box(0.115, 0.405, -0.425, 0.185, z, z + 0.027, "camo")
    # Closed solid door plus shallow reveal and finite pull handle.
    box(-0.525, 0.085, 0.174, 0.197, 0.415, 2.015, "dark")
    box(-0.517, 0.077, 0.197, 0.224, 0.427, 2.005)
    points, _, uv = m.faces[-3]
    m.faces[-3] = (points, pre + "door", uv)
    for z in (0.54, 1.78):
        box(0.063, 0.092, 0.225, 0.239, z, z + 0.07, "silver")
    box(-0.493, -0.394, 0.225, 0.243, 0.91, 1.16, "silver")
    box(-0.482, -0.405, 0.243, 0.261, 0.925, 1.145, "silver")
    # Only the white printed insignia is alpha art, mounted on a real door volume.
    ps = [
        (-0.495, 0.225, 1.68),
        (-0.015, 0.225, 1.68),
        (-0.015, 0.225, 1.985),
        (-0.495, 0.225, 1.985),
    ]
    m.face(ps[::-1], pre + "emblem", [(0, 1), (1, 1), (1, 0), (0, 0)][::-1])
    if props.get("Facing") == "E":
        m.faces = [
            ([(y, x, z) for x, y, z in ps][::-1], mat, uv[::-1])
            for ps, mat, uv in m.faces
        ]
    return (
        m,
        "Camouflage gun locker with emblem door, silver pull, right shelving and open low cubby",
    )
