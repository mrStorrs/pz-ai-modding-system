"""Source-fitted folded USA Flag3 with an actual wall-supported pole bracket."""

import hashlib
import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd2_19"
VALUES = (600, 0, 88, 199, 8, 22, 128, 256)
PIXEL_HASH = "078bc93e2f4d17f0fcb9049a9d1526ff9d51d9423c47ff4a112a85f75fd32225"
P = "usa_flag3_"
K = 78.383666
WALL = -0.5
FOOT = (31.0, 203.0)
FINIAL = (86.0, 24.0)
POLE_X = -0.33


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def from_screen(u, v, x):
    y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def pole_u(v):
    t = max(0.0, min(1.0, (FOOT[1] - v) / (FOOT[1] - FINIAL[1])))
    return FOOT[0] + (FINIAL[0] - FOOT[0]) * t


def cloth_mask(source, values):
    ox, oy = values[4], values[5]
    out = Image.new("L", source.size, 0)
    src = source.convert("RGBA").load()
    m = out.load()
    for y in range(source.height):
        v = oy + y
        staff = pole_u(v)
        for x in range(source.width):
            u = ox + x
            r, g, b, a = src[x, y]
            m[x, y] = 255 if a > 0 and u >= staff + 2.0 and 32 <= v <= 231 else 0
    return out


def rectified(source, corners, size, staff_mask=False):
    width, height = size
    image = Image.new("RGBA", size)
    pix = image.load()
    valid = Image.new("L", size, 255)
    vp = valid.load()
    src = source.convert("RGBA").load()
    for y in range(height):
        v = 1 - (y + 0.5) / height
        for x in range(width):
            u = (x + 0.5) / width
            weights = ((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v)
            sx = sum(corners[i][0] * weights[i] for i in range(4))
            sy = sum(corners[i][1] * weights[i] for i in range(4))
            ix = max(0, min(source.width - 1, int(sx)))
            iy = max(0, min(source.height - 1, int(sy)))
            pix[x, y] = src[ix, iy]
            if pix[x, y][3] < 16 or (staff_mask and abs(sx - pole_u(sy)) < 2.5):
                vp[x, y] = 0
    q = deque(
        (x, y)
        for y in range(height)
        for x in range(width)
        if vp[x, y] and pix[x, y][3] >= 16
    )
    if not q:
        raise ValueError("No source surface samples")
    while q:
        x, y = q.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < width and 0 <= yy < height and not vp[xx, yy]:
                pix[xx, yy] = pix[x, y]
                vp[xx, yy] = 255
                q.append((xx, yy))
    return image


def materials(source, canvas, values, images):
    if P + "flag" in images:
        return
    mask = cloth_mask(source, values)
    flag = source.convert("RGBA")
    src = flag.load()
    mp = mask.load()
    for y in range(flag.height):
        for x in range(flag.width):
            if not mp[x, y]:
                src[x, y] = (0, 0, 0, 0)
    images[P + "flag"] = flag
    reverse = Image.new("RGBA", flag.size, (0, 0, 0, 0))
    f = flag.load()
    r = reverse.load()
    for y in range(flag.height):
        xs = [x for x in range(flag.width) if f[x, y][3] > 0]
        if xs:
            left, right = min(xs), max(xs)
            for x in xs:
                r[x, y] = f[left + right - x, y]
    images[P + "flag_back"] = reverse
    # Base/front face follows four source-observed corners; this keeps the shaded finish on its own surface.
    images[P + "baseface"] = rectified(
        canvas, ((13, 206), (31, 202), (48, 208), (30, 214)), (64, 32), True
    )
    # Sample the painted metal staff away from its finial and the mount plate.
    samples = []
    sp = source.convert("RGBA").load()
    for v in range(28, 194):
        cx = pole_u(v)
        for u in range(max(0, int(cx - 2)), min(source.width, int(cx + 3))):
            c = (
                sp[u - values[4], v - values[5]]
                if values[4] <= u < values[4] + source.width
                and values[5] <= v < values[5] + source.height
                else (0, 0, 0, 0)
            )
            if c[3] > 64 and max(c[:3]) - min(c[:3]) < 55:
                samples.append(c[:3])
    if not samples:
        raise ValueError("No original staff-finish samples")
    steel = tuple(round(sum(c[i] for c in samples) / len(samples)) for i in range(3))
    images[P + "steel"] = Image.new("RGBA", (16, 16), (*steel, 255))
    # Hidden bracket back/edges use the source mount's own muted gray.
    cp = canvas.convert("RGBA").load()
    base_pixels = [
        cp[x, y][:3] for y in range(205, 219) for x in range(10, 50) if cp[x, y][3] > 64
    ]
    base = tuple(
        round(sum(c[i] for c in base_pixels) / max(1, len(base_pixels)))
        for i in range(3)
    )
    images[P + "base"] = Image.new("RGBA", (16, 16), (*base, 255))


def oriented_prism(mesh, front, back, front_key, side_key):
    # front/back are corresponding convex quadrilaterals, ordered for outward +X front.
    center = tuple(sum(p[i] for p in front + back) / 8 for i in range(3))

    def add(points, key, uv=None):
        n = cross(
            tuple(points[1][j] - points[0][j] for j in range(3)),
            tuple(points[2][j] - points[0][j] for j in range(3)),
        )
        mid = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
        if dot(n, tuple(mid[i] - center[i] for i in range(3))) < 0:
            points = list(reversed(points))
            uv = list(reversed(uv)) if uv else None
        mesh.face(points, key, uv)

    add(front, front_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    add(list(reversed(back)), side_key)
    for i in range(4):
        add([front[i], back[i], back[(i + 1) % 4], front[(i + 1) % 4]], side_key)


def add_flag(mesh, image, values):
    mask = cloth_mask(image, values).load()
    w, h = image.size
    step = 2
    active = set()
    for y in range(0, h, step):
        for x in range(0, w, step):
            if mask[min(w - 1, x + 1), min(h - 1, y + 1)]:
                active.add((x, y))
    for y in range(0, h - step, step):
        for x in range(0, w - step, step):
            corners = ((x, y), (x + step, y), (x, y + step), (x + step, y + step))
            a, b, c, d = (corner in active for corner in corners)
            if a == d and b == c and a != b:
                candidate = [corner for corner in corners if corner not in active]
                selected = max(
                    candidate,
                    key=lambda p: bool(
                        mask[min(w - 1, p[0] + 1), min(h - 1, p[1] + 1)]
                    ),
                )
                active.add(selected)
    ox, oy = values[4], values[5]

    def depth(u, v):
        t = max(0.0, min(1.0, (FOOT[1] - v) / (FOOT[1] - FINIAL[1])))
        pole_x = POLE_X
        # The attachment edge bites into the staff; bulges leave the wall and vary across cloth width.
        frac = max(0.0, min(1.0, (u - pole_u(v)) / 42))
        return (
            pole_x
            - 0.004
            + 0.012 * math.sin(math.tau * (1.1 * frac + 0.27 * t))
            + 0.009 * math.sin(math.tau * (2.8 * frac - 0.18 * t))
            + 0.018 * frac
        )

    def point(x, y, back=False):
        u = ox + x
        v = oy + y
        d = depth(u, v) - (0.006 if back else 0)
        return from_screen(u, v, d)

    def uv(x, y):
        return (x / w, y / h)

    for x, y in sorted(active, key=lambda q: (q[1], q[0])):
        x1 = min(x + step, w)
        y1 = min(y + step, h)
        p00, p10, p11, p01 = point(x, y), point(x1, y), point(x1, y1), point(x, y1)
        b00, b10, b11, b01 = (
            point(x, y, True),
            point(x1, y, True),
            point(x1, y1, True),
            point(x, y1, True),
        )
        u00, u10, u11, u01 = uv(x, y), uv(x1, y), uv(x1, y1), uv(x, y1)
        mesh.face([p00, p10, p11], P + "flag", [u00, u10, u11])
        mesh.face([p00, p11, p01], P + "flag", [u00, u11, u01])
        mesh.face([b11, b10, b00], P + "flag_back", [uv(x1, y1), uv(x1, y), uv(x, y)])
        mesh.face([b01, b11, b00], P + "flag_back", [uv(x, y1), uv(x1, y1), uv(x, y)])
        edges = (
            (("top", (x, y), (x1, y)), (0, -step)),
            (("right", (x1, y), (x1, y1)), (step, 0)),
            (("bottom", (x1, y1), (x, y1)), (0, step)),
            (("left", (x, y1), (x, y)), (-step, 0)),
        )
        for (_, a, b), (dx, dy) in edges:
            if (x + dx, y + dy) in active:
                continue
            fa, fb = point(*a), point(*b)
            ba, bb = point(*a, True), point(*b, True)
            mesh.face([fb, fa, ba, bb], P + "flag", [uv(*b), uv(*a), uv(*a), uv(*b)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if (
        tuple(values) != VALUES
        or hashlib.sha256(image.tobytes()).hexdigest() != PIXEL_HASH
    ):
        raise ValueError("USA Flag3 source identity changed")
    if props.get("CustomName") != "USA Flag3" or props.get("MoveType") != "WallObject":
        raise ValueError("Unexpected USA Flag3 properties")
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    materials(image, canvas, values, images)
    m = Mesh()
    add_flag(m, image, values)
    # A thick backplate contacts the tile-center wall at X=-0.5; its visible front is source-fitted.
    face_pixels = ((13, 206), (31, 202), (48, 208), (30, 214))
    front_x = -0.35
    front = [from_screen(u, v, front_x) for u, v in face_pixels]
    back = [(WALL, p[1], p[2]) for p in front]
    oriented_prism(m, front, back, P + "baseface", P + "base")
    # Source staff is a continuous steel pole seated in the bracket and capped by a rounded finial.
    a = from_screen(*FOOT, POLE_X)
    b = from_screen(*FINIAL, POLE_X)
    m.segment(a, b, 0.030, P + "steel", 12)
    m.ellipsoid(*b, 0.050, 0.050, 0.050, P + "steel", 12, 6)
    # Reinforcing collar enters the base body and the staff wall foot.
    collar_end = tuple(a[i] + 0.12 * (b[i] - a[i]) for i in range(3))
    m.segment(a, collar_end, 0.035, P + "base", 12)
    if m.triangles() > 5000:
        raise ValueError(f"triangle budget: {m.triangles()}")
    return (
        m,
        "USA Flag3 folded flag and continuous metal staff seated in a thick wall-contacting mount plate",
    )
