"""Two-cell seated military flight arcade with original facet-mapped artwork."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import partition

NAMES = {"shisan_furniture_5_" + str(i) for i in range(88, 92)}
PREFIX = "arcade_machine2_"
POSITIONS = {88: (0, 0), 89: (1, 0), 90: (0, 1), 91: (0, 0)}
GROUPS = {"S": (88, 89), "E": (90, 91)}


def art(facing, name, values, image, images, source_art):
    names = ["shisan_furniture_5_" + str(i) for i in GROUPS[facing]]
    complete = source_art is not None and all(n in source_art for n in names)
    entries = {n: source_art[n] for n in names} if complete else {name: (values, image)}
    bounds = []
    for n, (v, im) in entries.items():
        gx, gy = POSITIONS[int(n.rsplit("_", 1)[1])]
        bounds.append(
            (v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy), im.width, im.height)
        )
    x0 = min(x for x, y, w, h in bounds)
    y0 = min(y for x, y, w, h in bounds)
    x1 = max(x + w for x, y, w, h in bounds)
    y1 = max(y + h for x, y, w, h in bounds)
    key = PREFIX + ("whole_" + facing if complete else name)
    if key not in images:
        # Opaque cabinet art has neutral backing wherever the source gives no pixels.
        out = Image.new("RGBA", (x1 - x0, y1 - y0), (57, 62, 59, 255))
        for (n, (v, im)), (x, y, w, h) in zip(entries.items(), bounds):
            out.alpha_composite(im, (x - x0, y - y0))
        images[key] = out
    return key, (x0, y0, x1 - x0, y1 - y0)


def cap_x(m, x, profile, key, positive):
    points = [(x, y, z) for y, z in profile]
    # Counterclockwise Y/Z outline points outward toward +X.
    m.face(points if positive else points[::-1], key)


def extrude_x(m, x0, x1, profile, key):
    cap_x(m, x0, profile, key, False)
    cap_x(m, x1, profile, key, True)
    for i, (y, z) in enumerate(profile):
        a, b = profile[(i + 1) % len(profile)]
        m.face([(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)], key)


def whole(metal, dark, artkey, red, seat, badge):
    m = Mesh()
    # Shared low chassis; only real exterior wall faces carry the source livery.
    m.box(-0.46, 1.30, -0.43, 0.43, 0, 0.14, dark)
    for i in (-3, -4, -5):
        if i == -5:
            continue
        ps, _, uv = m.faces[i]
        m.faces[i] = (ps, artkey, uv)
    # Hollow instrument arch, with shark-painted outer metal and a clear entry below.
    sides = 20
    outer = [
        (
            0.43 * math.cos(i * math.pi / sides),
            0.61 + 0.39 * math.sin(i * math.pi / sides),
        )
        for i in range(sides + 1)
    ]
    inner = [
        (
            0.398 * math.cos(i * math.pi / sides),
            0.61 + 0.358 * math.sin(i * math.pi / sides),
        )
        for i in range(sides + 1)
    ]
    for i in range(sides):
        a, b = outer[i : i + 2]
        c, d = inner[i : i + 2]
        m.face([(-0.44, *a), (-0.44, *b), (0.26, *b), (0.26, *a)], artkey)
        m.face([(-0.41, *c), (0.26, *c), (0.26, *d), (-0.41, *d)], dark)
        m.face([(0.26, *a), (0.26, *b), (0.26, *d), (0.26, *c)], artkey)
    for sign in (-1, 1):
        y0, y1 = (0.398, 0.43) if sign > 0 else (-0.43, -0.398)
        m.box(-0.44, 0.26, y0, y1, 0.14, 0.61, artkey)
    back_profile = [(-0.43, 0.14), (0.43, 0.14)] + outer
    cap_x(m, -0.44, back_profile, metal, False)
    cap_x(m, -0.41, [(-0.398, 0.14), (0.398, 0.14)] + inner, dark, True)
    # Interior instrument console and its physical control details.
    m.box(0.18, 0.265, -0.18, 0.18, 0.14, 0.72, artkey)
    for y in (-0.11, 0.11):
        knob = Mesh()
        knob.frustum(0, 0, 0, 0.014, 0.014, 0.012, red, 8)
        knob.faces = [
            ([(z + 0.272, x + y, yy + 0.59) for x, yy, z in ps], mat, uv)
            for ps, mat, uv in knob.faces
        ]
        m.add(knob)
    # Both screen assemblies are finite housings, with illustrations on the real fronts.
    m.box(-0.05, 0.05, -0.48, 0.52, 0.99, 1.61, metal)
    m.face(
        [
            (0.051, 0.49, 1.03),
            (0.051, 0.49, 1.55),
            (0.051, -0.45, 1.55),
            (0.051, -0.45, 1.03),
        ],
        artkey + "__screen",
    )
    for y in (-0.29, 0.29):
        m.box(-0.09, -0.025, y - 0.025, y + 0.025, 0.96, 1.10, metal)
        m.box(-0.09, -0.025, y - 0.025, y + 0.025, 1.58, 1.65, metal)
    # Leaning marquee shell is a four-corner prism across its width.
    yz = [(-0.50, 1.60), (0.54, 1.60), (0.54, 2.00), (-0.50, 2.00)]
    front = [(-0.10 + 0.1125 * (z - 1.60), y, z) for y, z in yz]
    rear = [(x - 0.10, y, z) for x, y, z in front]
    m.face(front, metal)
    m.face(rear[::-1], metal)
    for i in range(4):
        j = (i + 1) % 4
        m.face([front[i], rear[i], rear[j], front[j]], metal)
    m.face(
        [
            (-0.09225, 0.445, 1.66),
            (-0.06075, 0.445, 1.94),
            (-0.06075, -0.45, 1.94),
            (-0.09225, -0.45, 1.66),
        ],
        artkey + "__screen",
    )
    # Raised side cases and arched illustrated seat-back enclose an actual seat recess.
    for y in (-0.43, 0.43):
        m.box(0.46, 1.26, y - 0.023, y + 0.023, 0.14, 0.59, artkey)
    end_profile = [(-0.43, 0.14), (0.43, 0.14)] + [
        (0.43 * math.cos(i * math.pi / 20), 0.67 + 0.28 * math.sin(i * math.pi / 20))
        for i in range(21)
    ]
    extrude_x(m, 1.235, 1.30, end_profile, artkey)
    m.box(0.72, 1.19, -0.30, 0.30, 0.25, 0.40, dark)
    m.box(0.74, 1.19, -0.29, 0.29, 0.40, 0.46, seat)
    back = Mesh()
    back.box(1.115, 1.16, -0.275, 0.275, 0, 0.29, seat)
    for ps, key, uv in back.faces:
        m.face([(x + 0.15 * z, y, z + 0.44) for x, y, z in ps], key, uv)
    # Source control mast beside the seat, including its observed small red tip.
    m.box(0.79, 1.00, -0.26, -0.11, 0.44, 0.86, metal)
    m.box(0.77, 1.03, -0.28, -0.09, 0.86, 0.945, metal)
    for y in (-0.265, -0.105):
        m.segment((0.81, y, 0.94), (0.84, y, 1.01), 0.024, metal, 12)
    m.face(
        [
            (1.031, -0.11, 0.88),
            (1.031, -0.11, 0.94),
            (1.031, -0.25, 0.94),
            (1.031, -0.25, 0.88),
        ],
        badge,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    m.segment((0.81, -0.265, 0.965), (0.81, -0.265, 1.015), 0.012, dark, 8)
    m.ellipsoid(0.81, -0.265, 1.022, 0.016, 0.016, 0.016, red, 8, 4)
    for y in (-0.43, 0.43):
        m.box(0.46, 1.24, y - 0.025, y + 0.025, 0.59, 0.625, metal)
    for y, sign in ((-0.431, -1), (0.431, 1)):
        for x in (-0.22, 0.20, 0.63, 1.07):
            m.segment((x, y, 0.068), (x, y + sign * 0.008, 0.068), 0.036, metal, 12)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Military flight arcade requires both complete source facings")
    facing = props["Facing"]
    fields = {}
    for view in ("S", "E"):
        fields[view] = art(view, name, values, image, images, source_art)
    key, rect = fields[facing]
    metal = material(images, PREFIX + "gray_metal", (72, 77, 73))
    dark = material(images, PREFIX + "dark_structure", (29, 34, 30))
    red = material(images, PREFIX + "red_controls", (145, 35, 31))
    seat = material(images, PREFIX + "seat", (66, 71, 66))
    badge = PREFIX + "badge_" + facing
    if badge not in images:
        seat_name = (
            "shisan_furniture_5_89" if facing == "S" else "shisan_furniture_5_90"
        )
        badge_source = source_art[seat_name][1]
        quad = (
            (69, 17, 69, 24, 78, 20, 78, 13)
            if facing == "S"
            else (30, 13, 30, 20, 39, 24, 39, 17)
        )
        patch = badge_source.transform(
            (12, 8), Image.Transform.QUAD, quad, Image.Resampling.BILINEAR
        ).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Control badge crosses source alpha")
        patch.putalpha(255)
        images[badge] = patch
    m = whole(metal, dark, key, red, seat, badge)
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat in (key, key + "__screen"):
            is_screen = mat.endswith("__screen")
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            normal = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            cx, cy, cz = [sum(p[j] for p in ps) / len(ps) for j in range(3)]
            views = (
                (facing,)
                if is_screen
                else sorted(
                    ("S", "E"),
                    key=lambda v: normal[0]
                    + (1 if v == "S" else -1) * normal[1]
                    + 0.81649658 * normal[2],
                    reverse=True,
                )
            )
            chosen = None
            for view in views:
                sign = 1 if view == "S" else -1
                visible = normal[0] + sign * normal[1] + 0.81649658 * normal[2] > 1e-10
                distance = 0.05 - cx
                cross_y = cy + sign * distance
                cross_z = cz + 0.81649658 * distance
                occluded = (
                    not is_screen
                    and distance > 0
                    and -0.48 < cross_y < 0.52
                    and 0.99 < cross_z < 1.61
                )
                if visible and not occluded:
                    chosen = view
                    break
            if chosen is None:
                mat = metal
                uv = [(0.5, 0.5)] * len(ps)
            else:
                mat, (x0, y0, w, h) = fields[chosen]
                uv = []
                for x, y, z in ps:
                    if chosen == "E":
                        x, y = -y, x
                    uv.append(
                        (
                            max(0, min(1, (64 * (x - y) + 64 - x0) / w)),
                            max(
                                0, min(1, (224 + 32 * (x + y) - 78.383666 * z - y0) / h)
                            ),
                        )
                    )
        elif mat != badge:
            uv = [(0.5, 0.5)] * len(ps)
        m.faces[i] = (ps, mat, uv)
    if facing == "E":
        m = m.transformed(90)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    m = partition(m.transformed(dx=-gx, dy=-gy), p)
    m.smooth([fields["S"][0], fields["E"][0]])
    return (
        m,
        "Two-cell military flight arcade with both observed livery sides, illustrated monitor/marquee, real shark arch/footwell, molded seat and physical yoke controls",
    )
