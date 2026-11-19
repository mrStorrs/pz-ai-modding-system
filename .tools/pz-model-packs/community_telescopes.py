"""Build the four audited views of a finite tripod-mounted refracting telescope."""

import math
import hashlib
from PIL import Image

from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(f"DylansRandomFurniture03_{i}" for i in range(8, 12))
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
SOURCE_ANCHOR = {
    "N": (-0.03, 0.15),
    "W": (0.06, 0.03),
    "S": (-0.01, 0.0),
    "E": (-0.15, 0.07),
}
PREFIX = "community_telescope_"
VALUES = {
    "DylansRandomFurniture03_8": (642, 808, 67, 152, 23, 86, 128, 256),
    "DylansRandomFurniture03_9": (886, 753, 58, 152, 29, 84, 128, 256),
    "DylansRandomFurniture03_10": (886, 622, 67, 129, 26, 114, 128, 256),
    "DylansRandomFurniture03_11": (955, 615, 63, 130, 28, 112, 128, 256),
}
PROPS = {
    "DylansRandomFurniture03_8": {
        "BlocksPlacement": "",
        "CustomName": "Telescopes",
        "Facing": "N",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "80",
        "solidtrans": "",
    },
    "DylansRandomFurniture03_9": {
        "BlocksPlacement": "",
        "CustomName": "Telescopes",
        "Facing": "W",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "80",
        "solidtrans": "",
    },
    "DylansRandomFurniture03_10": {
        "BlocksPlacement": "",
        "CustomName": "Telescopes",
        "Facing": "S",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "80",
        "solidtrans": "",
    },
    "DylansRandomFurniture03_11": {
        "BlocksPlacement": "",
        "CustomName": "Telescopes",
        "Facing": "E",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "80",
        "solidtrans": "",
    },
}

LINES = {
    "DylansRandomFurniture03_8": ((8, 62), (59, 7), 7.4),
    "DylansRandomFurniture03_9": ((52, 64), (7, 7), 7.4),
    "DylansRandomFurniture03_10": ((59, 13), (6, 7), 7.0),
    "DylansRandomFurniture03_11": ((6, 14), (57, 7), 7.0),
}


def _median(colors):
    if not colors:
        raise ValueError("Missing inspected telescope material pixels")
    return tuple(sorted(row[k] for row in colors)[len(colors) // 2] for k in range(3))


def _sample_parts(source_art):
    samples = {
        "tube": [],
        "tripod": [],
        "mount": [],
        "boot": [],
        "ring": [],
        "glass": [],
    }
    for name in NAMES:
        image = source_art[name][1].convert("RGBA")
        w, h = image.size
        start, end, radius = LINES[name]
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        den = dx * dx + dy * dy
        length = math.sqrt(den)
        for y in range(h):
            for x in range(w):
                red, green, blue, alpha = image.getpixel((x, y))
                if alpha < 128:
                    continue
                t = ((x - start[0]) * dx + (y - start[1]) * dy) / den
                q = ((x - start[0]) * (-dy) + (y - start[1]) * dx) / (length * radius)
                near = (x - (start[0] + max(0, min(1, t)) * dx)) ** 2 + (
                    y - (start[1] + max(0, min(1, t)) * dy)
                ) ** 2
                if (
                    0.10 < t < 0.84
                    and abs(q) < 0.82
                    and near < radius * radius
                    and max(red, green, blue) > 65
                ):
                    color = (red, green, blue)
                    samples["tube"].append(color)
                if (
                    y > int(h * 0.55)
                    and max(red, green, blue) > 35
                    and max(red, green, blue) - min(red, green, blue) < 90
                ):
                    if y < h - 10:
                        samples["tripod"].append((red, green, blue))
                if (
                    y > int(h * 0.30)
                    and y < int(h * 0.62)
                    and x > w * 0.28
                    and x < w * 0.88
                    and max(red, green, blue) > 45
                ):
                    samples["mount"].append((red, green, blue))
                if y > int(h * 0.72) and max(red, green, blue) < 95:
                    samples["boot"].append((red, green, blue))
                if 0.25 < t < 0.82 and abs(q) > 0.72 and max(red, green, blue) < 105:
                    samples["ring"].append((red, green, blue))
        if name.endswith("_10"):
            lens = image.crop((0, 8, min(12, w), min(24, h)))
            samples["glass"].extend(
                px[:3] for px in lens.getdata() if px[3] > 128 and px[1] > px[0] * 1.2
            )
        if name.endswith("_11"):
            lens = image.crop((max(0, w - 12), 8, w, min(24, h)))
            samples["glass"].extend(
                px[:3] for px in lens.getdata() if px[3] > 128 and px[1] > px[0] * 1.2
            )
    palette = {
        "tube": _median(samples["tube"]),
        "tripod": _median(samples["tripod"]),
        "mount": _median(samples["mount"]),
        "boot": _median(samples["boot"]),
        "ring": _median(samples["ring"]),
        "glass": _median(samples["glass"]),
    }
    return palette


def _cylinder(m, a, b, r, key, sides=14, uv=False, radius_end=None):
    axis = tuple(b[i] - a[i] for i in range(3))
    ln = math.sqrt(sum(q * q for q in axis))
    axis = tuple(q / ln for q in axis)
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    q = math.sqrt(sum(v * v for v in u))
    u = tuple(v / q for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    first = []
    last = []
    for i in range(sides):
        ang = i * math.tau / sides
        off = tuple(r * (u[k] * math.cos(ang) + v[k] * math.sin(ang)) for k in range(3))
        end_off = tuple(
            (r if radius_end is None else radius_end)
            * (u[k] * math.cos(ang) + v[k] * math.sin(ang))
            for k in range(3)
        )
        first.append(tuple(a[k] + off[k] for k in range(3)))
        last.append(tuple(b[k] + end_off[k] for k in range(3)))
    m.face(list(reversed(first)), key)
    m.face(last, key)
    for i in range(sides):
        j = (i + 1) % sides
        tex = (
            [(0, i / sides), (0, (i + 1) / sides), (1, (i + 1) / sides), (1, i / sides)]
            if uv
            else None
        )
        m.face([first[i], first[j], last[j], last[i]], key, tex)


def _seg(m, a, b, r, key, sides=12):
    _cylinder(m, a, b, r, key, sides)


def _lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rim(m, a, b, outer, inner, outermat, innermat, sides=20):
    axis = tuple(b[i] - a[i] for i in range(3))
    ln = math.sqrt(sum(v * v for v in axis))
    axis = tuple(v / ln for v in axis)
    u = (0.0, axis[2], -axis[1])
    length = math.sqrt(sum(q * q for q in u))
    u = tuple(q / length for q in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for c, r in ((a, outer), (b, outer), (a, inner), (b, inner)):
        rows.append(
            [
                tuple(
                    c[k]
                    + r
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    ao, bo, ai, bi = rows
    for i in range(sides):
        j = (i + 1) % sides
        m.face([ao[i], ao[j], bo[j], bo[i]], outermat)
        m.face([ai[i], bi[i], bi[j], ai[j]], innermat)
        m.face([ao[i], ai[i], ai[j], ao[j]], outermat)
        m.face([bo[i], bo[j], bi[j], bi[i]], outermat)


AXIS_PIXELS = {
    "N": ((30.5, 147.5), (82.5, 93.0)),
    "W": ((80.5, 147.5), (35.5, 91.0)),
    "S": ((84.5, 126.5), (34.5, 121.5)),
    "E": ((34.5, 126.5), (81.5, 121.5)),
}


def _tube_axis(facing):
    a, b = AXIS_PIXELS[facing]
    return _unproject(*a, 1.10, facing), _unproject(*b, 1.51, facing)


def _scope(m, mat, facing):
    rear, front = _tube_axis(facing)
    _cylinder(
        m,
        _lerp(rear, front, 0.02),
        _lerp(rear, front, 0.995),
        0.04968,
        mat["tube"],
        20,
        True,
        0.06768,
    )
    for t in (0.49, 0.83):
        _cylinder(
            m,
            _lerp(rear, front, t - 0.009),
            _lerp(rear, front, t + 0.009),
            0.05368 + 0.018 * t,
            mat["ring"],
            20,
        )
    _rim(
        m,
        _lerp(rear, front, 0.99),
        _lerp(rear, front, 1.035),
        0.080,
        0.065,
        mat["tube"],
        mat["ring"],
    )
    _cylinder(
        m, _lerp(rear, front, 0.989), _lerp(rear, front, 1.012), 0.066, mat["glass"], 20
    )
    _cylinder(
        m,
        _lerp(rear, front, -0.065),
        _lerp(rear, front, 0.075),
        0.033,
        mat["mount"],
        14,
    )
    _cylinder(
        m, _lerp(rear, front, -0.08), _lerp(rear, front, -0.04), 0.039, mat["ring"], 14
    )
    _cylinder(
        m,
        _lerp(rear, front, -0.083),
        _lerp(rear, front, -0.077),
        0.026,
        mat["glass"],
        12,
    )


def _finder(m, mat, facing):
    rear, front = _tube_axis(facing)
    offset = {"N": 0.10, "W": -0.10, "S": 0.01, "E": -0.01}[facing]
    height = {"N": 0.12, "W": 0.12, "S": 0.13, "E": 0.14}[facing]
    t0, t1 = {
        "N": (0.04, 0.22),
        "W": (0.04, 0.22),
        "S": (0.0, 0.14),
        "E": (0.02, 0.18),
    }[facing]

    def centre(t):
        p = _lerp(rear, front, t)
        return (p[0] + offset, p[1], p[2] + height)

    a, b = centre(t0), centre(t1)
    _cylinder(m, a, b, 0.013, mat["tripod"], 12)
    _cylinder(m, _lerp(a, b, -0.05), _lerp(a, b, 0.10), 0.019, mat["ring"], 12)
    for t in (t0 + 0.2 * (t1 - t0), t0 + 0.8 * (t1 - t0)):
        axis = _lerp(rear, front, t)
        start = (axis[0], axis[1], axis[2] + 0.02)
        _seg(m, start, centre(t), 0.009, mat["mount"], 10)


FOOT_PIXELS = {
    "N": [(37.1, 236), (84.7857, 229), (50.5, 212)],
    "W": [(31.3333, 227), (77.25, 235), (68.5, 211)],
    "S": [(31.2143, 225), (65.5, 242), (78.3, 219)],
    "E": [(38.5, 218), (50.75, 241), (85.6667, 224)],
}
HUB_PIXELS = {"N": (57.5, 159), "W": (58, 157), "S": (57.5, 159), "E": (57, 158)}


def _unproject(u, v, z, facing):
    total = (v - 224 + 78.383666 * z) / 32
    difference = (u - 64) / 64
    x, y = (total + difference) / 2, (total - difference) / 2
    dx, dy = SOURCE_ANCHOR[facing]
    x -= dx
    y -= dy
    angle = math.radians(-ROTATION[facing])
    c, ss = math.cos(angle), math.sin(angle)
    return (x * c - y * ss, x * ss + y * c, z)


def _ground_shoe(m, a, b, r, key, sides=12):
    axis = tuple(b[k] - a[k] for k in range(3))
    ln = math.sqrt(sum(v * v for v in axis))
    axis = tuple(v / ln for v in axis)
    u = (0, axis[2], -axis[1])
    ln = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ln for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    bottom = []
    top = []
    for i in range(sides):
        q = tuple(
            r
            * (
                u[k] * math.cos(i * math.tau / sides)
                + v[k] * math.sin(i * math.tau / sides)
            )
            for k in range(3)
        )
        bottom.append(tuple(a[k] + q[k] - axis[k] * q[2] / axis[2] for k in range(3)))
        top.append(tuple(b[k] + q[k] for k in range(3)))
    m.face(bottom[::-1], key)
    m.face(top, key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([bottom[i], bottom[j], top[j], top[i]], key)


def _tripod(m, mat, facing):
    cx, cy, _ = _unproject(*HUB_PIXELS[facing], 0.91, facing)
    for u, v in FOOT_PIXELS[facing]:
        foot = _unproject(u, v, 0, facing)
        axis = (foot[0] - cx, foot[1] - cy)
        length = math.hypot(*axis)
        direction = tuple(v / length for v in axis)
        top = (cx + 0.075 * direction[0], cy + 0.075 * direction[1], 0.92)
        boot_end = _lerp(foot, top, 0.105 / 0.92)
        knee = _lerp(foot, top, 0.46 / 0.92)
        _ground_shoe(m, foot, boot_end, 0.025, mat["boot"])
        _cylinder(m, _lerp(foot, top, 0.098 / 0.92), knee, 0.0228, mat["tripod"], 12)
        _cylinder(m, _lerp(foot, top, 0.45 / 0.92), top, 0.018, mat["tripod"], 12)
        _cylinder(
            m,
            _lerp(foot, top, 0.449 / 0.92),
            _lerp(foot, top, 0.467 / 0.92),
            0.022,
            mat["mount"],
            12,
        )
    _cylinder(m, (cx, cy, 0.84), (cx, cy, 1.03), 0.026, mat["tripod"], 16)
    _cylinder(m, (cx, cy, 0.86), (cx, cy, 0.94), 0.080, mat["mount"], 16)
    _cylinder(m, (cx, cy, 0.92), (cx, cy, 1.04), 0.05, mat["mount"], 16)
    return cx, cy


def _mount(m, mat, cx, cy, facing):
    _seg(m, (cx, cy, 1.00), (-0.03, 0.03, 1.19), 0.034, mat["mount"], 14)
    _cylinder(m, (-0.08, 0.03, 1.17), (0.08, 0.03, 1.17), 0.043, mat["tripod"], 16)
    a, b = _tube_axis(facing)
    centre = _lerp(a, b, 0.49)
    mount_top = (centre[0], centre[1], centre[2] - 0.045)
    _seg(m, (-0.03, 0.03, 1.17), mount_top, 0.026, mat["mount"], 14)
    _cylinder(m, (-0.12, 0.03, 1.17), (-0.075, 0.03, 1.17), 0.025, mat["ring"], 12)
    _cylinder(m, (0.075, 0.03, 1.17), (0.12, 0.03, 1.17), 0.025, mat["ring"], 12)
    ax, ay, _ = _lerp((cx, cy, 1.00), (-0.03, 0.03, 1.19), 0.06 / 0.19)
    for side in (-1, 1):
        _seg(
            m,
            (ax + side * 0.015, ay, 1.06),
            (ax + side * 0.14, ay, 1.06),
            0.010,
            mat["tripod"],
            10,
        )
        _cylinder(
            m,
            (ax + side * 0.125, ay, 1.06),
            (ax + side * 0.15, ay, 1.06),
            0.024,
            mat["mount"],
            12,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or any(n not in source_art for n in NAMES):
        raise ValueError("All four telescope source views are required")
    if tuple(values) != VALUES[name] or image.size != (values[2], values[3]):
        raise ValueError(f"Unexpected source packing: {name} {values}/{image.size}")
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != PROPS[name]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE_RGBA[name]
    ):
        raise ValueError(f"Unexpected telescope original metadata/RGBA: {name}")
    palette = _sample_parts(source_art)
    mats = {}
    for k, color in palette.items():
        key = PREFIX + name + "_" + k
        images[key] = Image.new("RGBA", (1, 1), tuple(color) + (255,))
        mats[k] = key
    m = Mesh()
    cx, cy = _tripod(m, mats, props["Facing"])
    _scope(m, mats, props["Facing"])
    _mount(m, mats, cx, cy, props["Facing"])
    _finder(m, mats, props["Facing"])
    m.smooth({mats["tube"], mats["tripod"], mats["mount"]})
    facing = props["Facing"]
    out = m.transformed(
        degrees=ROTATION[facing],
        dx=SOURCE_ANCHOR[facing][0],
        dy=SOURCE_ANCHOR[facing][1],
    )
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    coating_facets = set()
    faces = []
    for fi, (points, material, uv) in enumerate(out.faces):
        if material == mats["tube"]:
            alias = material + "_part_" + str(fi)
            images[alias] = images[material].copy()
            coating_facets.add(alias)
            material = alias
        faces.append((points, material, uv))
    out.faces = faces
    finish_source_surfaces(
        out,
        canvas,
        images,
        PREFIX + name + "_finish_",
        uniform_materials={mats[k] for k in ("boot", "ring", "tube", "tripod")}
        | coating_facets,
        accept_source_pixel=_own_color,
    )
    out.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in out.faces
    ]
    return (
        out,
        f"Telescopes {facing}: sampled-finish refractor, objective and eyepiece, inclined bearing head, three splayed rubber-footed tripod legs; {out.triangles()} triangles",
    )


def _own_color(key, pixel):
    key = key.split("_part_", 1)[0]
    r, g, b, a = pixel
    if a < 128:
        return False
    if key.endswith(("_boot", "_ring")):
        return max(r, g, b) < 120
    if key.endswith("_glass"):
        return g > r * 0.95 and g >= b * 0.8 and max(r, g, b) < 150
    if key.endswith("_tube"):
        return max(r, g, b) > 85 and max(r, g, b) - min(r, g, b) < 100
    return max(r, g, b) > 60 and max(r, g, b) - min(r, g, b) < 100


SOURCE_RGBA = {
    "DylansRandomFurniture03_10": "3eba5b49290d29dbcfb03b82b8fcd3519eccc0ffdb9cb16373f4f6acdb1145fd",
    "DylansRandomFurniture03_11": "98e14947fddff36773cd6543b6bd0c24162ab243a357e903707d19d2c10eb43d",
    "DylansRandomFurniture03_8": "515791ed9d62c5d3f5df913b412496609ef3c65040ac49c5694c31c4953af26b",
    "DylansRandomFurniture03_9": "5763a8b199cc38690c6f6f84ef859989870c230b5f98841731775b1168f58e7a",
}
