"""Source-mapped AC-03 equipment chests with framed panels and lift handles."""

from PIL import Image
from model_geometry import Mesh
from estate_furnishings.furniture04_24 import FACINGS, HEIGHT, _donor_xy, _uv

NAMES = tuple(f"robin_furniture04_{i}" for i in range(16, 20))
XS = (0, 0.065, 0.23, 0.30, 0.70, 0.77, 0.935, 1)
YS = (0, 0.10, 0.30, 0.37, 0.52, 0.58, 0.90, 1)
# Panel coordinates proceed left to right as seen from each outward face.
SIDES = ("long", "rear", "near", "far")


def xyz(side, u, v):
    return {
        "long": (1, 1 - u, 1 - v),
        "rear": (0, u, 1 - v),
        "near": (u, 1, 1 - v),
        "far": (1 - u, 0, 1 - v),
        "lid": (u, v, 1),
    }[side]


def materials(name, facing, source_art, images):
    result = {}
    turns = FACINGS[FACINGS.index(facing) :] + FACINGS[: FACINGS.index(facing)]
    for side in (*SIDES, "lid"):
        x, y, z = xyz(side, 0.5, 0.5)
        donor = next(f for f in turns if side == "lid" or 1 in _donor_xy(x, y, f))
        packing, art = source_art[NAMES[FACINGS.index(donor)]]
        if tuple(packing[2:4]) != (94, 85):
            raise ValueError("Unexpected chest source crop")
        patch = Image.new("RGBA", (64, 64))
        for u in range(64):
            for v in range(64):
                a, b = _uv(*xyz(side, u / 63, v / 63), donor)
                sx = round(97 * a) - (4 if donor in ("S", "N") else 0)
                sy = round(82 * b)
                patch.putpixel(
                    (u, v),
                    (
                        *art.getpixel((max(0, min(93, sx)), max(0, min(84, sy))))[:3],
                        255,
                    ),
                )
        key = f"estate_ac03_{name}_{side}"
        result[side] = key
        if side != "rear" and side != "lid":
            # Remove only the baked grip. Its metal is carried by the raised mesh.
            handle = key + "_handle"
            result[side + "_handle"] = handle
            box = (16, 17, 48, 32) if side == "long" else (16, 15, 49, 29)
            x0, y0, x1, y1 = box
            samples = []
            for sx in range(x0, x1):
                for sy in range(y0, y1):
                    red, green, blue, _ = patch.getpixel((sx, sy))
                    metal = (
                        min(red, green, blue) > 72
                        if side == "long"
                        else green - red > 10 and green > 42
                    )
                    if metal:
                        samples.append((sx, sy))
            if not samples:
                raise ValueError(f"Missing source handle surface: {name}/{side}")
            finish = Image.new("RGBA", (12, 4))
            for a in range(12):
                for b in range(4):
                    target = (x0 + (x1 - x0) * a / 11, y1 - 4 + b)
                    nearest = min(
                        samples,
                        key=lambda p: (p[0] - target[0]) ** 2 + (p[1] - target[1]) ** 2,
                    )
                    finish.putpixel((a, b), patch.getpixel(nearest))
            images[handle] = finish
            patch.paste(patch.crop((x0, y0 + 18, x1, y1 + 18)), (x0, y0))
        images[key] = patch
    result["bottom"] = f"estate_ac03_{name}_underside"
    images[result["bottom"]] = images[result["rear"]].crop((12, 28, 52, 51))
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = FACINGS[NAMES.index(name)]
    if (
        (
            props.get("Facing"),
            props.get("GroupName"),
            props.get("Surface"),
            props.get("CustomName"),
        )
        != (facing, "Ro-MG AC-03", "17", "Chest")
        or not source_art
        or set(NAMES) - set(source_art)
    ):
        raise ValueError(f"AC-03 source or metadata mismatch: {name}")
    mats = materials(name, facing, source_art, images)
    mesh = Mesh()

    def point(x, y, z):
        x, y = -0.4245 + 0.5876 * x, -0.4322 + 0.8676 * y
        for _ in range(FACINGS.index(facing)):
            x, y = -y, x
        return x, y, z * HEIGHT

    def foot(x):
        return 0.115 if 0.30 <= x <= 0.70 else 0

    def top(x, y):
        if x in (0, 1) or y <= 0.1 or y >= 0.9:
            return 1
        if 0.065 <= x <= 0.77 and 0.30 <= y <= 0.58:
            return 0.998 if 0.23 <= x <= 0.70 and 0.37 <= y <= 0.52 else 0.967
        return 0.990

    def emit(pts, side, uv):
        mesh.face([point(*p) for p in pts], mats[side], uv)

    for side, steps in (
        ("long", tuple(1 - y for y in YS[::-1])),
        ("rear", YS),
        ("near", XS),
        ("far", tuple(1 - x for x in XS[::-1])),
    ):
        for a, b in zip(steps, steps[1:]):

            def levels(u):
                x, y, _ = xyz(side, u, 0)

                def at(z, offset):
                    return (
                        x + offset * (1 if x == 0 else -1 if x == 1 else 0),
                        y + offset * (1 if y == 0 else -1 if y == 1 else 0),
                        z,
                    )

                return [
                    at(foot(x), 0),
                    at(0.14, 0),
                    at(0.17, 0.013),
                    at(0.84, 0.013),
                    at(0.87, 0),
                    at(1, 0),
                ]

            l, r = levels(a), levels(b)
            for i in range(len(l) - 1):
                pts = [l[i], l[i + 1], r[i + 1], r[i]]
                emit(pts, side, [(t, 1 - p[2]) for t, p in zip((a, a, b, b), pts)])
    for x, xx in zip(XS, XS[1:]):
        for y, yy in zip(YS, YS[1:]):
            xy = [(x, y), (xx, y), (xx, yy), (x, yy)]
            emit([(a, b, top(a, b)) for a, b in xy], "lid", xy)
            emit([(a, b, foot(a)) for a, b in reversed(xy)], "bottom", xy[::-1])
    for side in ("long", "near", "far"):
        a, b, t, d = (
            (0.40, 0.69, 0.30, 0.44) if side == "long" else (0.30, 0.70, 0.24, 0.41)
        )
        nx, ny = {"long": (1, 0), "near": (0, 1), "far": (0, -1)}[side]

        def grip_vertex(u, v, lift):
            x, y, z = xyz(side, u, v)
            return point(x + lift * nx, y + lift * ny, z)

        # End shanks pass through the inset sheet and support a clear finger opening.
        centers = [
            (a, t, -0.017),
            (a, t, 0.024),
            (a, d, 0.033),
            (b, d, 0.033),
            (b, t, 0.024),
            (b, t, -0.017),
        ]
        for p, q in zip(centers, centers[1:]):
            mesh.segment(
                grip_vertex(*p),
                grip_vertex(*q),
                0.010 if side == "long" else 0.012,
                mats[side + "_handle"],
                8,
            )
        mesh.segment(
            grip_vertex(a, t, 0.006),
            grip_vertex(b, t, 0.006),
            0.008,
            mats[side + "_handle"],
            8,
        )
    return (
        mesh,
        f"{facing}-facing AC-03 steel chest with lift handles, notched feet and a stack-bearing lid.",
    )
