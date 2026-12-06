"""Reference-shaped compact binocular microscope for exact original sprites."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_46", "shisan_otherfurniture_47"}
PREFIX = "microscope_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def connect(mesh, rows, key):
    count = len(rows[0])
    for ring, flip in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(p[j] for p in ring) / count for j in range(3))
        for i in range(count):
            points = [center, ring[i], ring[(i + 1) % count]]
            mesh.face(points[::-1] if flip else points, key)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(count):
            n = (i + 1) % count
            mesh.face(
                [a[i], a[n], b[n], b[i]],
                key,
                [
                    (i / count, j / (len(rows) - 1)),
                    ((i + 1) / count, j / (len(rows) - 1)),
                    ((i + 1) / count, (j + 1) / (len(rows) - 1)),
                    (i / count, (j + 1) / (len(rows) - 1)),
                ],
            )


def rounded_rect(x, y, rx, ry, z, radius):
    out = []
    for cx, cy, start in (
        (rx - radius, ry - radius, 0),
        (-rx + radius, ry - radius, 90),
        (-rx + radius, -ry + radius, 180),
        (rx - radius, -ry + radius, 270),
    ):
        for j in range(5):
            a = math.radians(start + j * 22.5)
            out.append(
                (x + cx + radius * math.cos(a), y + cy + radius * math.sin(a), z)
            )
    return out


def tube(mesh, start, end, profiles, key, sides=20):
    axis = tuple(end[j] - start[j] for j in range(3))
    length = math.sqrt(sum(q * q for q in axis))
    axis = tuple(q / length for q in axis)
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)

    def cross(a, b):
        return (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )

    u = cross(ref, axis)
    norm = math.sqrt(sum(q * q for q in u))
    u = tuple(q / norm for q in u)
    v = cross(axis, u)
    rings = []
    for t, r in profiles:
        p = tuple(start[j] + t * (end[j] - start[j]) for j in range(3))
        rings.append(
            [
                tuple(
                    p[j]
                    + r
                    * (
                        u[j] * math.cos(i * math.tau / sides)
                        + v[j] * math.sin(i * math.tau / sides)
                    )
                    for j in range(3)
                )
                for i in range(sides)
            ]
        )
    connect(mesh, rings, key)


def finish(images, art):
    if PREFIX + "cream" in images:
        return
    source = art["shisan_otherfurniture_46"][1]
    for key, box in [
        ("cream", (10, 22, 13, 26)),
        ("bright", (18, 27, 21, 30)),
        ("black", (21, 6, 23, 8)),
        ("stage", (14, 60, 18, 62)),
        ("metal", (23, 59, 26, 62)),
        ("support", (28, 44, 31, 47)),
        ("eyepiece", (19, 9, 23, 10)),
    ]:
        crop = source.crop(box).convert("RGBA")
        if crop.getchannel("A").getextrema()[0] < 235:
            raise ValueError("Source finish crossed transparent boundary: " + key)
        crop.putalpha(255)
        images[PREFIX + key] = crop.resize((12, 12), Image.Resampling.BILINEAR)
    images[PREFIX + "glass"] = Image.new("RGBA", (8, 8), source.getpixel((23, 2)))


def observed_finish(mesh, images, art, preferred):
    from PIL import ImageFilter, ImageStat

    keys = (PREFIX + "cream", PREFIX + "bright")
    for view, name in enumerate(sorted(NAMES)):
        if all(key + "_observed" + str(view) in images for key in keys):
            continue
        values, pixels = art[name]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(pixels, (values[4], values[5]))
        # Reject dark optical hardware, silhouette margins and foreground fixtures.
        mask = Image.new("L", canvas.size)
        mask.putdata(
            [
                255 if a >= 235 and max(r, g, b) > 35 else 0
                for r, g, b, a in canvas.getdata()
            ]
        )
        mask = mask.filter(ImageFilter.GaussianBlur(0.40))
        for key in keys:
            target = key + "_observed" + str(view)
            if target in images:
                continue
            color = tuple(round(c) for c in ImageStat.Stat(images[key]).mean[:3]) + (
                255,
            )
            pale = Image.new("RGBA", canvas.size, color)
            # Source shading is compensated for the offline diffuse preview.
            lifted = canvas.copy()
            lifted.putdata(
                [
                    tuple(min(255, round(c * 1.07)) for c in (r, g, b)) + (255,)
                    for r, g, b, a in canvas.getdata()
                ]
            )
            images[target] = Image.composite(lifted, pale, mask)
    cameras = ((0.612372, 0.612372, 0.5), (-0.612372, 0.612372, 0.5))
    for i, (points, key, uv) in enumerate(mesh.faces):
        if key not in keys:
            continue
        a, b, c = points
        u = tuple(b[j] - a[j] for j in range(3))
        v = tuple(c[j] - a[j] for j in range(3))
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in normal))
        normal = tuple(q / length for q in normal)
        if normal[1] < 0.15 and normal[2] < 0.70:
            continue
        dots = [sum(n * c for n, c in zip(normal, camera)) for camera in cameras]
        view = (
            preferred
            if dots[preferred] > 0.20
            else (
                1 - preferred
                if dots[preferred] <= 0 and dots[1 - preferred] > 0.40
                else None
            )
        )
        if view is None:
            continue
        coords = []
        for x, y, z in points:
            if view:
                x, y = y + 0.01, -x + 0.06
            else:
                x += 0.06
                y += 0.01
            coords.append(
                ((64 * (x - y) + 64) / 127, (224 + 32 * (x + y) - 78.383666 * z) / 255)
            )
        if any(c < 0 or c > 1 for p in coords for c in p):
            continue
        mesh.faces[i] = (points, key + "_observed" + str(view), coords)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original microscope facings are required")
    finish(images, source_art)
    cream = PREFIX + "cream"
    bright = PREFIX + "bright"
    black = PREFIX + "black"
    metal = PREFIX + "metal"
    stage = PREFIX + "stage"
    glass = PREFIX + "glass"
    support = PREFIX + "support"
    eye = PREFIX + "eyepiece"
    m = Mesh()
    # Rounded base and its beveled upper shoulder are one closed volume.
    connect(
        m,
        [
            rounded_rect(0, 0, rx, ry, z, r)
            for rx, ry, z, r in (
                (0.114, 0.201, 0.010, 0.025),
                (0.127, 0.212, 0.024, 0.033),
                (0.127, 0.212, 0.075, 0.033),
                (0.108, 0.193, 0.114, 0.025),
            )
        ],
        cream,
    )
    for x in (-0.103, 0.103):
        for y in (-0.122, 0.122):
            m.frustum(x, y, 0, 0.027, 0.027, 0.017, black, 12)
    # The source plate is a low insert, not a raised generic compound stage.
    for levels, key in [((0.114, 0.131), metal), ((0.131, 0.137), stage)]:
        rx, ry = (0.085, 0.145) if key == metal else (0.073, 0.128)
        connect(
            m,
            [
                [
                    (
                        rx * math.cos(i * math.tau / 32),
                        0.075 + ry * math.sin(i * math.tau / 32),
                        z,
                    )
                    for i in range(32)
                ]
                for z in levels
            ],
            key,
        )
    for x in (-0.057, 0.057):
        tube(
            m, (x, 0.027, 0.142), (x, 0.132, 0.148), [(0, 0.006), (1, 0.006)], bright, 8
        )
        m.frustum(x, 0.026, 0.137, 0.010, 0.010, 0.009, metal, 10)
    # Rear support rises into the focusing saddle and leaves the light path open.
    tube(
        m,
        (0, -0.119, 0.089),
        (0, -0.119, 0.492),
        [(0, 0.029), (0.10, 0.032), (0.83, 0.029), (1, 0.031)],
        cream,
        20,
    )
    m.box(-0.050, 0.050, -0.145, -0.065, 0.240, 0.402, support)
    m.frustum(0, -0.119, 0.177, 0.035, 0.035, 0.055, black, 20)
    tube(
        m,
        (-0.105, -0.090, 0.350),
        (0.105, -0.090, 0.350),
        [
            (0, 0.044),
            (0.10, 0.047),
            (0.20, 0.036),
            (0.80, 0.036),
            (0.90, 0.047),
            (1, 0.044),
        ],
        black,
        20,
    )
    for sign in (-1, 1):
        tube(
            m,
            (sign * 0.104, -0.090, 0.350),
            (sign * 0.111, -0.090, 0.350),
            [(0, 0.031), (1, 0.031)],
            black,
            16,
        )
    # Swept rounded housing, broad toward its front and narrower at the tube seats.
    connect(
        m,
        [
            rounded_rect(0, y, rx, ry, z, r)
            for y, rx, ry, z, r in (
                (0.032, 0.090, 0.100, 0.411, 0.046),
                (0.034, 0.120, 0.125, 0.445, 0.060),
                (0.012, 0.122, 0.115, 0.490, 0.060),
                (0.015, 0.100, 0.060, 0.535, 0.030),
            )
        ],
        cream,
    )
    connect(
        m,
        [rounded_rect(0, -0.080, 0.085, 0.035, z, 0.022) for z in (0.475, 0.515)],
        black,
    )
    # The observed dark underside is a common rounded objective housing.
    tube(
        m,
        (0, 0.090, 0.260),
        (0, 0.090, 0.433),
        [(0, 0.027), (0.12, 0.050), (0.50, 0.080), (1, 0.087)],
        black,
        24,
    )
    m.frustum(0, 0.090, 0.258, 0.019, 0.019, 0.004, glass, 16)
    for x in (-0.060, 0.060):
        start = (x, 0.064, 0.485)
        end = (x, -0.017, 0.640)
        tube(
            m,
            start,
            end,
            [(0, 0.052), (0.07, 0.058), (0.92, 0.058), (1, 0.052)],
            bright,
            24,
        )
        start_face = len(m.faces)
        tube(
            m,
            end,
            (x, -0.120, 0.764),
            [
                (0, 0.037),
                (0.08, 0.039),
                (0.84, 0.037),
                (0.93, 0.037),
                (1, 0.034),
                (1, 0.023),
                (0.965, 0.023),
            ],
            eye,
            20,
        )
        for i in range(start_face + 20, start_face + 40):
            points, key, uv = m.faces[i]
            m.faces[i] = (points, glass, uv)
    # A small dark front fastener is observed, without invented text or labels.
    tube(m, (0, 0.176, 0.477), (0, 0.186, 0.477), [(0, 0.012), (1, 0.012)], metal, 12)
    out = Mesh()
    for points, key, uv in m.faces:
        for j in range(1, len(points) - 1):
            out.face(
                [points[0], points[j], points[j + 1]], key, [uv[0], uv[j], uv[j + 1]]
            )
    out.smooth({cream, bright, black, metal, stage, glass, support, eye})
    for i, (ps, key, uv) in enumerate(out.faces):
        a, b, c = ps
        u = tuple(b[j] - a[j] for j in range(3))
        v = tuple(c[j] - a[j] for j in range(3))
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        if any(sum(n[j] * nn[j] for j in range(3)) <= 0 for nn in out.face_normals[i]):
            out.face_normals[i] = [n] * 3
    observed_finish(out, images, source_art, 0 if props["Facing"] == "S" else 1)
    out = out.transformed(0 if props["Facing"] == "S" else 270, dx=0.060, dy=0.010)
    if props["Facing"] == "E":
        out = out.transformed(dx=-0.050, dy=0.050)
    return (
        out,
        "Compact pale binocular microscope with inclined twin eyepieces, rounded head, rounded objective housing, focusing saddle, low specimen plate and beveled base",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        sorted(NAMES),
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
