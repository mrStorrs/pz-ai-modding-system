"""Source-shaped camcorder, fluid head and genuinely open three-leg telescoping tripod."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "reception_camera_"
NAMES = {f"shisan_rpd4_{i}" for i in range(84, 88)}
TURNS = {
    "shisan_rpd4_84": 0,
    "shisan_rpd4_85": 270,
    "shisan_rpd4_86": 180,
    "shisan_rpd4_87": 90,
}
OFFSETS = {
    "shisan_rpd4_84": (0, 0),
    "shisan_rpd4_85": (-0.03125, 0),
    "shisan_rpd4_86": (-0.015625, 0.03125),
    "shisan_rpd4_87": (0.08203125, 0.01171875),
}
ROOT = (-0.005100853920060314, 0.0021452924648298934)
AXIS_APEX = 1.1978533636392183
FEET = [
    [-0.004740960990986859, 0.4045438718735276],
    [0.32734553741903943, -0.18385315533281418],
    [-0.3483695211861423, -0.17689294398922228],
]
K = 78.383666
FINDER_POSES = {
    "shisan_rpd4_85": (0, 0, -0.07),
    "shisan_rpd4_86": (-0.035, 0.055, -0.04),
}


def turn(p, a):
    a = math.radians(a)
    x, y, z = p
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def place(p, n):
    x, y, z = turn(p, TURNS[n])
    dx, dy = OFFSETS[n]
    return x + dx, y + dy, z


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def box(x0, x1, y0, y1, z0, z1, key="body"):
    m = Mesh()
    m.box(x0, x1, y0, y1, z0, z1, key)
    return m


def rod(a, b, r, key="stand", sides=10):
    m = Mesh()
    m.segment(a, b, r, key, sides)
    m.smooth({key})
    return m


def disk(y0, y1, r, z, key):
    m = Mesh()
    rows = [
        [
            (r * math.cos(i * math.tau / 32), y, z + r * math.sin(i * math.tau / 32))
            for i in range(32)
        ]
        for y in (y0, y1)
    ]
    m.face(rows[0], key)
    m.face(rows[1][::-1], key)
    for i in range(32):
        j = (i + 1) % 32
        m.face([rows[0][i], rows[1][i], rows[1][j], rows[0][j]], key)
    return m


def hood():
    m = Mesh()
    n = 24
    rows = []
    for y, r in [(0.10, 0.044), (0.22, 0.045), (0.22, 0.026), (0.19, 0.026)]:
        rows.append(
            [
                (
                    r * math.cos(i * math.tau / n),
                    y,
                    1.28 + r * math.sin(i * math.tau / n),
                )
                for i in range(n)
            ]
        )
    for j in range(len(rows)):
        a, b = rows[j], rows[(j + 1) % len(rows)]
        for i in range(n):
            k = (i + 1) % n
            m.face([a[i], b[i], b[k], a[k]], "hood")
    return m


def viewfinder_hood():
    m = Mesh()
    rows = []
    n = 20
    for y, r in [(0.02, 0.023), (0.075, 0.021), (0.045, 0.014), (0.02, 0.014)]:
        rows.append(
            [
                (
                    0.115 + r * math.cos(i * math.tau / n),
                    y,
                    1.4 + r * math.sin(i * math.tau / n),
                )
                for i in range(n)
            ]
        )
    for j in range(4):
        a, b = rows[j], rows[(j + 1) % 4]
        for i in range(n):
            k = (i + 1) % n
            m.face([a[i], b[i], b[k], a[k]], "viewfinder")
    return m


def leg_point(i, z):
    x, y = FEET[i]
    t = 1 - z / AXIS_APEX
    return (ROOT[0] + (x - ROOT[0]) * t, ROOT[1] + (y - ROOT[1]) * t, z)


def parts(name=None):
    out = []

    def add(tag, m):
        out.append((tag, m))

    for i, (x, y) in enumerate(FEET):
        vx, vy = x - ROOT[0], y - ROOT[1]
        length = math.hypot(vx, vy)
        px, py = -vy / length, vx / length
        for side in (-1, 1):
            a = leg_point(i, 1.075)
            b = leg_point(i, 0.31)
            a = (a[0] + px * 0.016 * side, a[1] + py * 0.016 * side, a[2])
            b = (b[0] + px * 0.016 * side, b[1] + py * 0.016 * side, b[2])
            add(f"leg{i}_upper{side}", rod(a, b, 0.0075))
        add(f"leg{i}_inner", rod(leg_point(i, 0.75), leg_point(i, 0.135), 0.0105))
        add(f"leg{i}_pin", rod(leg_point(i, 0.27), leg_point(i, 0.004), 0.005))
        for j, z in enumerate((1.05, 0.74, 0.32)):
            c = leg_point(i, z)
            a = (c[0] + px * 0.025, c[1] + py * 0.025, c[2])
            b = (c[0] - px * 0.025, c[1] - py * 0.025, c[2])
            add(f"leg{i}_clamp{j}", rod(a, b, 0.013, sides=8))
        c = leg_point(i, 0.004)
        foot = Mesh()
        foot.frustum(c[0], c[1], 0, 0.006, 0.005, 0.011, "stand", 10)
        add(f"leg{i}_foot", foot)
    nodes = [leg_point(i, z) for i, z in enumerate((0.45, 0.45, 0.44))]
    for i in range(3):
        add(f"spreader{i}", rod((ROOT[0], ROOT[1], 0.45), nodes[i], 0.007, sides=8))
    center = Mesh()
    center.frustum(ROOT[0], ROOT[1], 0.438, 0.018, 0.018, 0.025, "stand", 12)
    add("spreader_hub", center)
    hub = Mesh()
    hub.frustum(ROOT[0], ROOT[1], 1.065, 0.05, 0.056, 0.065, "stand", 20)
    add("hinge_hub", hub)
    add(
        "fluid_head",
        box(
            ROOT[0] - 0.055,
            ROOT[0] + 0.055,
            ROOT[1] - 0.046,
            ROOT[1] + 0.055,
            1.115,
            1.17,
            "stand",
        ),
    )
    stem = Mesh()
    stem.frustum(ROOT[0], ROOT[1], 1.16, 0.024, 0.024, 0.055, "stand", 16)
    add("mount_stem", stem)
    add("mount_plate", box(-0.062, 0.062, -0.065, 0.09, 1.202, 1.225, "stand"))
    # Eight-sided body cross-section preserves the beveled silver camera casing rather than a square depth proxy.
    profile = [
        (-0.069, 1.23),
        (-0.054, 1.215),
        (0.054, 1.215),
        (0.069, 1.23),
        (0.069, 1.325),
        (0.052, 1.342),
        (-0.052, 1.342),
        (-0.069, 1.325),
    ]
    rows = [[(x, y, z) for x, z in profile] for y in (-0.125, 0.115)]
    body = Mesh()
    body.face(rows[0], "body")
    body.face(rows[1][::-1], "body")
    for i in range(8):
        j = (i + 1) % 8
        body.face([rows[0][i], rows[1][i], rows[1][j], rows[0][j]], "body")
    add("camera_body", body)
    for j, (y0, y1) in enumerate([(-0.035, -0.008), (0.088, 0.115)]):
        add(f"handle_post{j}", box(-0.024, 0.024, y0, y1, 1.335, 1.369, "handle"))
    add("handle_grip", box(-0.026, 0.026, -0.04, 0.12, 1.36, 1.382, "handle"))
    add("lens_hood", hood())
    add("optic", disk(0.198, 0.201, 0.027, 1.28, "optic"))
    add("lens_back", disk(0.19, 0.194, 0.027, 1.28, "black"))
    add("viewfinder_bracket", box(0.06, 0.12, 0.035, 0.067, 1.326, 1.39, "stand"))
    add("viewfinder_hood", viewfinder_hood())
    add(
        "viewfinder_optic",
        disk(0.027, 0.030, 0.0148, 1.4, "optic").transformed(dx=0.115),
    )
    add(
        "viewfinder_back",
        disk(0.042, 0.046, 0.0148, 1.4, "black").transformed(dx=0.115),
    )
    # The source E/N finder sits folded down/inward; retain its observed static pose.
    shift = FINDER_POSES.get(name, (0, 0, 0))
    return [
        (
            tag,
            (
                m.transformed(dx=shift[0], dy=shift[1], dz=shift[2])
                if tag.startswith("viewfinder")
                else m
            ),
        )
        for tag, m in out
    ]


def mask(part, n):
    out = Image.new("L", (128, 256))
    d = ImageDraw.Draw(out)
    for ps, k, u in part.faces:
        d.polygon([project(place(p, n)) for p in ps], fill=255)
    return out


def finish(part, tag, n, art, images, exclude=None):
    ps = [project(place(p, n)) for f, k, u in part.faces for p in f]
    x0 = math.floor(min(x for x, y in ps)) - 1
    y0 = math.floor(min(y for x, y in ps)) - 1
    x1 = math.ceil(max(x for x, y in ps)) + 1
    y1 = math.ceil(max(y for x, y in ps)) + 1
    key = P + n + "_" + tag
    if key in images:
        return key, (x0, y0, x1, y1)
    v, im = art[n]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    physical = mask(part, n)
    tex = can.crop((x0, y0, x1, y1))
    q = deque()
    seen = set()
    for y in range(tex.height):
        for x in range(tex.width):
            sx, sy = x + x0, y + y0
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                0 <= sx < 128
                and 0 <= sy < 256
                and physical.getpixel((sx, sy))
                and a > 110
                and (exclude is None or not exclude.getpixel((sx, sy)))
            )
            if valid:
                seen.add((x, y))
                q.append((x, y))
                tex.putpixel((x, y), (r, g, b, 255))
    if not q:
        # Fully hidden tiny surfaces continue a source-sampled clean casing/stand finish.
        samples = []
        for y in range(138, 149):
            for x in range(57, 68):
                r, g, b, a = can.getpixel((x, y))
                if a > 180:
                    samples.append((r, g, b))
        if not samples:
            raise ValueError("No actual camera finish")
        color = tuple(
            sorted(s[j] for s in samples)[len(samples) // 2] for j in range(3)
        )
        tex = Image.new("RGBA", tex.size, color + (255,))
    else:
        while q:
            x, y = q.popleft()
            c = tex.getpixel((x, y))
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= nx < tex.width
                    and 0 <= ny < tex.height
                    and (nx, ny) not in seen
                ):
                    seen.add((nx, ny))
                    q.append((nx, ny))
                    tex.putpixel((nx, ny), c)
    images[key] = tex
    return key, (x0, y0, x1, y1)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original camera facings required")
    items = parts(name)
    result = Mesh()
    deg = TURNS[name]
    accessory = {}
    finder_masks = {}
    for n in NAMES:
        acc = Image.new("L", (128, 256))
        d = ImageDraw.Draw(acc)
        eye = Image.new("L", (128, 256))
        ed = ImageDraw.Draw(eye)
        for tag, m in parts(n):
            if (
                tag.startswith("handle")
                or tag.startswith("viewfinder")
                or tag == "lens_hood"
            ):
                for ps, k, u in m.faces:
                    d.polygon([project(place(p, n)) for p in ps], fill=255)
            if tag.startswith("viewfinder"):
                for ps, k, u in m.faces:
                    ed.polygon([project(place(p, n)) for p in ps], fill=255)
        accessory[n] = acc
        finder_masks[n] = eye
    for tag, m in items:
        contexts = {}
        for i, (ps, k, u) in enumerate(m.faces):
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            normal = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            nw = turn(normal, deg)
            n = (
                name
                if nw[0] + nw[1] + nw[2] * 0.816 > 0
                else max(
                    sorted(NAMES),
                    key=lambda q: sum(turn(normal, TURNS[q])[:2])
                    + turn(normal, TURNS[q])[2] * 0.816,
                )
            )
            if n not in contexts:
                contexts[n] = finish(
                    m,
                    tag + name if tag.startswith("viewfinder") else tag,
                    n,
                    source_art,
                    images,
                    (
                        accessory[n]
                        if tag == "camera_body"
                        else finder_masks[n] if tag == "lens_hood" else None
                    ),
                )
            key, (x0, y0, x1, y1) = contexts[n]
            uv = [
                (
                    (project(place(p, n))[0] - x0) / (x1 - x0 - 1),
                    (project(place(p, n))[1] - y0) / (y1 - y0 - 1),
                )
                for p in ps
            ]
            normals = m.face_normals.get(i)
            result.face(
                [place(p, name) for p in ps],
                key,
                uv,
                [turn(v, deg) for v in normals] if normals else None,
            )
    return (
        result,
        "Source camcorder with carry handle, side viewfinder and recessed lens on a grounded open three-leg telescoping tripod with mid-level spreaders; source shadow omitted",
    )
