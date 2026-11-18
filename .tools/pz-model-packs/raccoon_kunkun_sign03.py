"""Original three-cell printed sign on finite wall-supported paper, retaining source overhang."""

from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = tuple(f"shisan_poster_{i}" for i in range(21, 24))
P = "kunkun_sign03_"
K = 78.383666
BACK_Y = -0.5
FRONT_Y = BACK_Y + 0.0008
SOURCE_U = (25, 88, 153, 215.5)
BETA_TOP = 29.0
BETA_BOTTOM = 151.5
Z0 = (192 + 64 * FRONT_Y - BETA_BOTTOM) / K
Z1 = (192 + 64 * FRONT_Y - BETA_TOP) / K


def source_sheet(art):
    im = Image.new("RGBA", (320, 360))
    for i, n in enumerate(NAMES):
        v, src = art[n]
        im.alpha_composite(src, (64 * i + v[4], 32 * i + v[5]))
    return im


def rectified(art):
    raw = source_sheet(art)
    seen = set()
    queue = deque()
    for y in range(raw.height):
        for x in range(raw.width):
            if raw.getpixel((x, y))[3] >= 128:
                seen.add((x, y))
                queue.append((x, y))
    assert queue, "Missing original sign artwork"
    # Only original print pixels extend across its antialiased paper edge.
    while queue:
        x, y = queue.popleft()
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= a < raw.width and 0 <= b < raw.height and (a, b) not in seen:
                raw.putpixel((a, b), raw.getpixel((x, y)))
                seen.add((a, b))
                queue.append((a, b))
    rect = raw.transform(
        (192, 124),
        Image.Transform.AFFINE,
        (1, 0, 25, 0.5, (BETA_BOTTOM - BETA_TOP) / 123, 25 * 0.5 + BETA_TOP),
        Image.Resampling.BICUBIC,
    )
    return rect


def finishes(images, art):
    if P + "print" in images:
        return
    rect = rectified(art)
    light = 0.65 + 0.35 * 0.4
    rect.info["clipped_pixels"] = sum(
        any(v > 255 * light for v in c[:3]) for c in rect.getdata()
    )
    rect.info["source_pixels"] = rect.width * rect.height
    rect.info["diffuse_light"] = light
    rect.putdata(
        [
            tuple(min(255, round(v / light)) for v in c[:3]) + (255,)
            for c in rect.getdata()
        ]
    )
    images[P + "print"] = rect
    images[P + "paper"] = Image.new("RGBA", (4, 4), (184, 182, 176, 255))


def whole():
    m = Mesh()
    owners = []

    def face(ps, key, uv, owner):
        m.face(ps, P + key, uv)
        owners.append(owner)

    square = [(0, 1), (1, 1), (1, 0), (0, 0)]
    for i, (u0, u1) in enumerate(zip(SOURCE_U, SOURCE_U[1:])):
        x0 = FRONT_Y + (u0 - 64) / 64
        x1 = FRONT_Y + (u1 - 64) / 64
        a = (u0 - 25) / 191
        b = (u1 - 25) / 191
        face(
            [
                (x0, FRONT_Y, Z0),
                (x0, FRONT_Y, Z1),
                (x1, FRONT_Y, Z1),
                (x1, FRONT_Y, Z0),
            ],
            "print",
            [(a, 1), (a, 0), (b, 0), (b, 1)],
            i,
        )
        face(
            [(x0, BACK_Y, Z0), (x1, BACK_Y, Z0), (x1, BACK_Y, Z1), (x0, BACK_Y, Z1)],
            "paper",
            square,
            i,
        )
        face(
            [(x0, BACK_Y, Z0), (x0, FRONT_Y, Z0), (x1, FRONT_Y, Z0), (x1, BACK_Y, Z0)],
            "paper",
            square,
            i,
        )
        face(
            [(x0, BACK_Y, Z1), (x1, BACK_Y, Z1), (x1, FRONT_Y, Z1), (x0, FRONT_Y, Z1)],
            "paper",
            square,
            i,
        )
        if i == 0:
            face(
                [
                    (x0, BACK_Y, Z0),
                    (x0, BACK_Y, Z1),
                    (x0, FRONT_Y, Z1),
                    (x0, FRONT_Y, Z0),
                ],
                "paper",
                square,
                i,
            )
        if i == 2:
            face(
                [
                    (x1, BACK_Y, Z0),
                    (x1, FRONT_Y, Z0),
                    (x1, FRONT_Y, Z1),
                    (x1, BACK_Y, Z1),
                ],
                "paper",
                square,
                i,
            )
    return m, owners


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("All three original sign cells are required")
    finishes(images, source_art)
    m, owners = whole()
    index = NAMES.index(name)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    out = Mesh()
    for (ps, key, uv), cell in zip(m.faces, owners):
        if cell == index:
            out.face([(x - gx, y - gy, z) for x, y, z in ps], key, uv)
    return (
        out,
        "Original continuous three-cell KunKun sign03 graphic on 0.8mm paper, exact raw-source wall projection and observed lateral overhang, opaque unprinted reverse; supported on true Y=-.5 wall plane, exclusive source-strip ownership without internal caps.",
    )
