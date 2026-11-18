"""Source-corner office cabinet with supported navy pull handles."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh
from raccoon_west_office_cabinet1 import cabinet_mesh, source_point

NAME = "shisan_rpd6_98"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Verified cabinet source required")
    if props.get("Facing") != "S":
        raise ValueError("Unexpected cabinet facing")
    mesh = cabinet_mesh(name, images, image, values)
    navy = [
        p[:3]
        for p in image.getdata()
        if p[3] > 128 and p[2] > p[0] + 4 and max(p[:3]) < 90
    ]
    if not navy:
        raise ValueError("No observed navy handle pixels")
    start = source_point(11, 217, 0)
    end = source_point(62, 254, 0)
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    tangent = (dx / length, dy / length)
    normal = (-tangent[1], tangent[0])
    shade = 0.65 + 0.35 * max(0, normal[0] * 0.3 + normal[1] * 0.4)
    rgb = tuple(min(255, round(median(p[i] for p in navy) / shade)) for i in range(3))
    key = "office_cabinet98_navy_pulls"
    images.setdefault(key, Image.new("RGBA", (1, 1), rgb + (255,)))
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    for root_u, top_v, bottom_v, depth, width in (
        (29.0, 117.0, 140.0, 0.045, 0.100),
        (18.5, 111.0, 129.0, 0.025, 0.025),
    ):
        fraction = (root_u - 11) / 51
        cx = start[0] + fraction * dx
        cy = start[1] + fraction * dy
        floor_v = 217 + fraction * 37
        high = (floor_v - top_v) / 78.383666
        low = (floor_v - bottom_v) / 78.383666
        patch = canvas.crop((23, 113, 33, 120) if root_u > 20 else (15, 107, 21, 114))
        bright = [
            p[:3]
            for p in patch.getdata()
            if p[3] > 128
            and min(p[:3]) > 80
            and p[0] > p[1] * 1.02
            and p[1] > p[2] * 1.05
        ]
        if not bright:
            raise ValueError("Missing observed handle cap finish")
        bright.sort(key=sum)
        cap_color = bright[-1]
        cap_key = key + str(root_u) + "_cap"
        images.setdefault(
            cap_key,
            Image.new(
                "RGBA",
                (1, 1),
                tuple(min(255, round(c / (0.65 + 0.35 * 0.8660254))) for c in cap_color)
                + (255,),
            ),
        )

        def box(t0, t1, n0, n1, z0, z1, cap=False):
            part = Mesh()
            part.box(t0, t1, n0, n1, z0, z1, key)
            for ps, mat, uv in part.faces:
                if cap and all(abs(p[2] - z1) < 1e-9 for p in ps):
                    mat = cap_key
                mesh.face(
                    [
                        (
                            cx + t * tangent[0] + n * normal[0],
                            cy + t * tangent[1] + n * normal[1],
                            z,
                        )
                        for t, n, z in ps
                    ],
                    mat,
                    uv,
                )

        box(-width / 2, width / 2, depth - 0.010, depth + 0.010, low, high, True)
        box(-width / 2, width / 2, -0.012, depth + 0.005, low - 0.004, low + 0.024)
        box(-width / 2, width / 2, -0.012, depth + 0.005, high - 0.024, high + 0.004)
    return (
        mesh,
        "source-corner metal cabinet with two real supported navy pull handles and an empty open receptacle",
    )
