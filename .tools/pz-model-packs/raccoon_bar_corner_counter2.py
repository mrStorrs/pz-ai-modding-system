"""Original purple corner bar counter with rounded top, foot shelf and props."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_bar_{i}" for i in (4, 12, 20, 28)}
ORDER = ["shisan_bar_4", "shisan_bar_12", "shisan_bar_20", "shisan_bar_28"]
PREFIX = "bar_corner_counter2_"
TURN = {"S": 0, "E": 270, "N": 180, "W": 90}
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
STEP = 22 / 78.383666
ROIS = [(31, 0, 41, 28), (35, 0, 45, 28), (38, 0, 48, 28), (29, 0, 39, 28)]
BOTTLE = (-0.21875, -0.0859375)
ASHTRAY = (-0.359375, -0.0859375)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


def rotate(x, y, turn):
    a = math.radians(turn)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def project(point, index, art):
    x, y = rotate(point[0], point[1], (0, 270, 180, 90)[index])
    v = art[ORDER[index]][0]
    return (64 * (x - y) + 64 - v[4], 224 + 32 * (x + y) - 78.383666 * point[2] - v[5])


def outline(x0, x1, y0, y1, front=0.15625, cut=0.15625, bevel=0.0078125):
    points = []
    corners = [
        (x1 - bevel, y0 + bevel, bevel, 270, False),
        (x1 - front, y1 - front, front, 0, False),
        (x0 + bevel, y1 - bevel, bevel, 90, False),
        (x0 + cut, y0 + cut, cut, 180, True),
    ]
    for cx, cy, r, start, chamfer in corners:
        for j in range(7):
            t = j / 6
            if chamfer:
                points.append((x0 + cut * t, y0 + cut * (1 - t)))
            else:
                a = math.radians(start + 90 * t)
                points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return points


def tri(m, points, key, uv=None):
    if len(points) < 3:
        return
    if uv is None:
        uv = [(0, 1), (1, 1), (1, 0)]
    if (
        sum(v * v for v in cross(sub(points[1], points[0]), sub(points[2], points[0])))
        > 1e-18
    ):
        m.face(points, key, uv)


def cap(m, poly, z, key, reverse=False):
    center = (
        sum(p[0] for p in poly) / len(poly),
        sum(p[1] for p in poly) / len(poly),
        z,
    )
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        ps = [center, (a[0], a[1], z), (b[0], b[1], z)]
        tri(m, ps[::-1] if reverse else ps, key)


def loft(m, sections, key, bottom, top, body=False):
    cap(m, sections[0][1], sections[0][0], bottom, True)
    for row, ((za, a), (zb, b)) in enumerate(zip(sections, sections[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            p = [(*a[i], za), (*a[j], za), (*b[j], zb), (*b[i], zb)]
            material = PREFIX + "bevel" if body and row == 1 and i >= 21 else key
            tri(m, p[:3], material)
            tri(m, [p[0], p[2], p[3]], material)
    cap(m, sections[-1][1], sections[-1][0], top)


def sampled_fill(image, predicate, gain):
    from collections import deque

    out = Image.new("RGBA", image.size)
    queue = deque()
    known = set()
    for y in range(image.height):
        for x in range(image.width):
            p = image.getpixel((x, y))
            if predicate(x, y, p):
                out.putpixel(
                    (x, y), tuple(min(255, round(c * gain)) for c in p[:3]) + (255,)
                )
                queue.append((x, y))
                known.add((x, y))
    if not known:
        raise ValueError("No valid original finish pixels")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < image.width
                and 0 <= yy < image.height
                and (xx, yy) not in known
            ):
                known.add((xx, yy))
                out.putpixel((xx, yy), out.getpixel((x, y)))
                queue.append((xx, yy))
    return out


def purple(p):
    return p[3] >= 180 and p[0] > p[1] * 1.20 and p[2] > p[1] * 0.75


def materials(images, art):
    if PREFIX + "wood0" in images:
        return
    for index, name in enumerate(ORDER):
        source = art[name][1]
        v = art[name][0]
        wood = source.copy()
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                tan = a >= 220 and r > g + 10 and g > b + 15 and r > 145
                d = (x + v[4] - 64) / 64
                s = (y + v[5] - 137) / 32
                X, Y = rotate((s + d) / 2, (s - d) / 2, -(0, 270, 180, 90)[index])
                edge = (
                    min(
                        abs(X + 0.5),
                        abs(X - 0.125),
                        abs(Y + 0.421875),
                        abs(Y - 0.203125),
                    )
                    < 0.035
                )
                in_prop = (
                    ROIS[index][0] - 1 <= x <= ROIS[index][2] + 1
                    and y <= ROIS[index][3] + 1
                ) or ((X - ASHTRAY[0]) / 0.075) ** 2 + (
                    (Y - ASHTRAY[1]) / 0.065
                ) ** 2 < 1
                color = (
                    (r, g, b)
                    if not in_prop
                    and (tan or (edge and y < 50 and purple((r, g, b, a))))
                    else (199, 163, 122)
                )
                wood.putpixel(
                    (x, y),
                    tuple(min(255, round(c / 0.9531089)) for c in color) + (255,),
                )
        images[PREFIX + "wood" + str(index)] = wood
        images[PREFIX + "step" + str(index)] = sampled_fill(
            source,
            lambda x, y, p: y > 65
            and p[3] >= 220
            and max(p[:3]) - min(p[:3]) < 24
            and max(p[:3]) > 65,
            1.06,
        )
        bottle = source.crop(ROIS[index])
        images[PREFIX + "bottle" + str(index)] = sampled_fill(
            bottle,
            lambda x, y, p: p[3] >= 150 and not (p[0] > p[1] + 8 and p[1] > p[2] + 12),
            1.22,
        )
    for key, rgb in [
        ("metal", (190, 192, 187)),
        ("purple", (75, 40, 93)),
        ("bevel", (110, 70, 130)),
        ("post", (49, 34, 39)),
        ("green", (17, 43, 14)),
        ("ash", (84, 89, 85)),
        ("paper", (230, 232, 225)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))


def recover_body_albedo(mesh, images, art):
    if PREFIX + "albedo0front" in images:
        return
    for view, name in enumerate(ORDER):
        source = art[name][1]
        w, h = source.size
        depth = [-1e9] * (w * h)
        shade = [None] * (w * h)
        visible = [False] * (w * h)
        turn = (0, 270, 180, 90)[view]
        camera = rotate(0.612372, 0.612372, -turn) + (0.5,)
        for face_index, (ps, key, uv) in enumerate(mesh.faces):
            is_body = key in (PREFIX + "purple", PREFIX + "bevel")
            n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
            norm = math.sqrt(sum(q * q for q in n))
            n = tuple(q / norm for q in n)
            if sum(a * b for a, b in zip(n, camera)) <= 0:
                continue
            points = []
            for p, normal in zip(ps, mesh.face_normals.get(face_index, [n] * 3)):
                x, y = project(p, view, art)
                nx, ny = rotate(normal[0], normal[1], turn)
                light = 0.65 + 0.35 * max(
                    0, 0.3 * nx + 0.4 * ny + 0.8660254 * normal[2]
                )
                points.append((x, y, sum(a * b for a, b in zip(p, camera)), light))
            a, b, c = points
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            for yy in range(
                max(0, math.floor(min(a[1], b[1], c[1]))),
                min(h, math.ceil(max(a[1], b[1], c[1])) + 1),
            ):
                for xx in range(
                    max(0, math.floor(min(a[0], b[0], c[0]))),
                    min(w, math.ceil(max(a[0], b[0], c[0])) + 1),
                ):
                    u = (
                        (b[1] - c[1]) * (xx + 0.5 - c[0])
                        + (c[0] - b[0]) * (yy + 0.5 - c[1])
                    ) / den
                    v = (
                        (c[1] - a[1]) * (xx + 0.5 - c[0])
                        + (a[0] - c[0]) * (yy + 0.5 - c[1])
                    ) / den
                    t = 1 - u - v
                    if min(u, v, t) < -1e-8:
                        continue
                    z = u * a[2] + v * b[2] + t * c[2]
                    index = yy * w + xx
                    if z > depth[index]:
                        depth[index] = z
                        shade[index] = (
                            (u * a[3] + v * b[3] + t * c[3]) if is_body else None
                        )
                        visible[index] = (1 if n[0] + n[1] > 0 else 2) if is_body else 0
        from collections import deque

        queue = deque(i for i, v in enumerate(shade) if v is not None)
        while queue:
            i = queue.popleft()
            x, y = i % w, i // w
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < w and 0 <= yy < h and shade[yy * w + xx] is None:
                    shade[yy * w + xx] = shade[i]
                    queue.append(yy * w + xx)
        from PIL import ImageFilter

        for category, label in ((1, "front"), (2, "back")):
            has_samples = any(
                visible[y * w + x] == category and purple(source.getpixel((x, y)))
                for y in range(h)
                for x in range(w)
            )
            raw = sampled_fill(
                source,
                lambda x, y, p: (
                    visible[y * w + x] == category
                    if has_samples
                    else bool(visible[y * w + x])
                )
                and purple(p),
                1.0,
            )
            for yy in range(30, h - 2):
                for xx in range(1, w - 1):
                    r, g, b, a = source.getpixel((xx, yy))
                    nearby = sum(
                        purple(source.getpixel((x, y)))
                        for x, y in (
                            (xx - 1, yy),
                            (xx + 1, yy),
                            (xx, yy - 1),
                            (xx, yy + 1),
                        )
                    )
                    if (
                        visible[yy * w + xx] == category
                        and a > 220
                        and 60 < r < 160
                        and r > g + 5
                        and g > b + 8
                        and nearby >= 2
                    ):
                        raw.putpixel((xx, yy), (r, g, b, 255))
            out = raw.copy()
            for y in range(h):
                for x in range(w):
                    out.putpixel(
                        (x, y),
                        tuple(
                            min(255, round(c / shade[y * w + x]))
                            for c in raw.getpixel((x, y))[:3]
                        )
                        + (255,),
                    )
            images[PREFIX + "albedo" + str(view) + label] = out.filter(
                ImageFilter.GaussianBlur(2.5)
            )


def roundrect(cx, cy, rx, ry, r):
    points = []
    for x, y, a in (
        (rx - r, ry - r, 0),
        (-rx + r, ry - r, 90),
        (-rx + r, -ry + r, 180),
        (rx - r, -ry + r, 270),
    ):
        for j in range(5):
            angle = math.radians(a + j * 22.5)
            points.append((cx + x + r * math.cos(angle), cy + y + r * math.sin(angle)))
    return points


def bottle(m):
    profile = [
        (0, 0),
        (0.026, 0),
        (0.038, 0.006),
        (0.040, 0.012),
        (0.040, 0.175),
        (0.032, 0.200),
        (0.019, 0.220),
        (0.014, 0.240),
        (0.014, 0.272),
        (0.019, 0.276),
        (0.019, 0.289),
        (0.015, 0.293),
        (0, 0.293),
    ]
    rows = []
    count = 24
    for r, z in profile:
        z *= 0.313 / 0.293
        rows.append(
            [
                (
                    BOTTLE[0] + r * math.cos(i * math.tau / count),
                    BOTTLE[1] + r * math.sin(i * math.tau / count),
                    TOP + z,
                )
                for i in range(count)
            ]
            if r
            else [(BOTTLE[0], BOTTLE[1], TOP + z)]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(count):
            n = (i + 1) % count
            if len(a) == 1:
                tri(m, [a[0], b[n], b[i]], PREFIX + "green")
            elif len(b) == 1:
                tri(m, [a[i], a[n], b[0]], PREFIX + "green")
            else:
                tri(m, [a[i], a[n], b[n]], PREFIX + "green")
                tri(m, [a[i], b[n], b[i]], PREFIX + "green")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All original corner-counter facings are required")
    materials(images, source_art)
    m = Mesh()
    metal = PREFIX + "metal"
    plum = PREFIX + "purple"
    idx = ORDER.index(name)
    poly = outline(-0.5, 0.125, -0.421875, 0.203125)
    inset = lambda d: outline(
        -0.5 + d, 0.125 - d, -0.421875 + d, 0.203125 - d, 0.15625, 0.15625, 0.0078125
    )
    loft(
        m,
        [(UNDER, inset(0.008)), ((86.2) / 78.383666, poly), (TOP, inset(0.0078125))],
        metal,
        metal,
        PREFIX + "woodraw",
    )
    low = outline(-0.4921875, -0.29125, -0.40625, -0.2265625, 0.070, 0, 0)
    mid = outline(-0.4921875, -0.064, -0.40625, 0.014, 0.101, 0, 0)
    high = outline(-0.4609375, 0.07625, -0.375, 0.1503125, 0.120, 0.1171875, 0)
    loft(m, [(0.200, low), (SHOULDER, mid), (UNDER, high)], plum, plum, plum, True)

    def postpoly(half):
        return [
            (-0.46875 - half, -0.390625 - half),
            (-0.46875 + half, -0.390625 - half),
            (-0.46875 + half, -0.390625 + half),
            (-0.46875 - half, -0.390625 + half),
        ]

    loft(
        m,
        [(0, postpoly(0.0234375)), (0.205, postpoly(0.03125))],
        PREFIX + "post",
        PREFIX + "post",
        PREFIX + "post",
    )
    step = outline(-0.5, -0.15625, -0.421875, -0.0625, 0.140, 0.140, 0.006)
    loft(m, [(STEP - 0.032, step), (STEP, step)], metal, metal, PREFIX + "stepraw")
    bottle(m)
    cx, cy = ASHTRAY
    floor = TOP + 0.008
    profiles = [
        (TOP, roundrect(cx, cy, 0.050, 0.040, 0.014)),
        (TOP + 0.035, roundrect(cx, cy, 0.055, 0.045, 0.016)),
        (TOP + 0.035, roundrect(cx, cy, 0.045, 0.035, 0.012)),
        (floor, roundrect(cx, cy, 0.042, 0.032, 0.010)),
    ]
    loft(m, profiles, PREFIX + "ash", PREFIX + "ash", PREFIX + "ash")
    for x, y, angle, length in [
        (-0.017, -0.010, 45, 0.032),
        (0.012, -0.010, 85, 0.030),
        (0.004, 0.017, -15, 0.028),
    ]:
        chip = Mesh()
        chip.box(
            -length / 2,
            length / 2,
            -0.007,
            0.007,
            floor,
            floor + 0.006,
            PREFIX + "paper",
        )
        chip = chip.transformed(angle, dx=cx + x, dy=cy + y)
        for ps, k, uv in chip.faces:
            for j in range(1, len(ps) - 1):
                tri(m, [ps[0], ps[j], ps[j + 1]], k, [uv[0], uv[j], uv[j + 1]])
    m.smooth({metal, plum, PREFIX + "green"})
    for i, (ps, key, uv) in enumerate(m.faces):
        normal = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        length = math.sqrt(sum(q * q for q in normal))
        normal = tuple(q / length for q in normal)
        if i not in m.face_normals:
            m.face_normals[i] = [normal] * 3
        elif any(sum(a * b for a, b in zip(normal, n)) <= 0 for n in m.face_normals[i]):
            m.face_normals[i] = [normal] * 3
    recover_body_albedo(m, images, source_art)
    cameras = []
    for turn in (0, 270, 180, 90):
        x, y = rotate(0.612372, 0.612372, -turn)
        cameras.append((x, y, 0.5))
    for i, (ps, key, uv) in enumerate(m.faces):
        normal = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        length = math.sqrt(sum(q * q for q in normal))
        normal = tuple(q / length for q in normal)
        if i in m.face_normals and any(
            sum(a * b for a, b in zip(normal, n)) <= 0 for n in m.face_normals[i]
        ):
            m.face_normals[i] = [normal] * 3
        view = (
            idx
            if sum(a * b for a, b in zip(normal, cameras[idx])) > 0.001
            else max(
                range(4), key=lambda v: sum(a * b for a, b in zip(normal, cameras[v]))
            )
        )
        if i not in m.face_normals:
            m.face_normals[i] = [normal] * 3
        photo = None
        crop = None
        if key == PREFIX + "woodraw":
            view = idx
            photo = PREFIX + "wood" + str(view)
        elif key == PREFIX + "stepraw":
            view = idx
            photo = PREFIX + "step" + str(view)
        elif key in (plum, PREFIX + "bevel"):
            photo = (
                PREFIX
                + "albedo"
                + str(view)
                + ("front" if normal[0] + normal[1] > 0 else "back")
            )
        elif key == PREFIX + "green":
            photo = PREFIX + "bottle" + str(view)
            crop = ROIS[view]
        if photo is None:
            continue
        coords = []
        for p in ps:
            x, y = project(p, view, source_art)
            if crop:
                x -= crop[0]
                y -= crop[1]
                w, h = crop[2] - crop[0], crop[3] - crop[1]
            else:
                w, h = source_art[ORDER[view]][1].size
            coords.append(((x - 0.5) / (w - 1), (y - 0.5) / (h - 1)))
        m.faces[i] = (
            ps,
            photo,
            [(max(0, min(1, u)), max(0, min(1, v))) for u, v in coords],
        )
    return (
        m.transformed(TURN[props["Facing"]]),
        "Rounded tan/silver corner bar top, purple tapered chamfered body, grounded rear post, silver foot shelf, green labeled bottle and hollow dark ashtray with pale fragments",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        ORDER,
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
