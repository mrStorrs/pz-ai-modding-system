"""Reference-shaped East District Office copier for the Raccoon City tile."""

from PIL import Image, ImageDraw
from collections import deque
from model_geometry import Mesh

NAMES = {"shisan_rpd7_12"}
OWNER = "RaccoonCityB42"
PREFIX = "east_office_printer_"


def projection(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def source_uv(point, material):
    u, v = projection(point)
    y0, height = (105, 70) if material in FEEDER_KEYS else (107, 149)
    return ((u - 0.5) / 127, (v - y0 - 0.5) / (height - 1))


SOURCE_KEYS = (PREFIX + "source_x", PREFIX + "source_y", PREFIX + "source_z")
HOUSING_KEYS = tuple(PREFIX + "housing_" + axis for axis in "xyz")
FEEDER_KEYS = tuple(PREFIX + "feeder_" + axis for axis in "xyz")
SOURCE_FIELDS = {
    PREFIX + "source": SOURCE_KEYS,
    PREFIX + "housing": HOUSING_KEYS,
    PREFIX + "feeder_source": FEEDER_KEYS,
}


def projected(material):
    return material in SOURCE_KEYS + HOUSING_KEYS + FEEDER_KEYS


def finish(images, art):
    source_key = PREFIX + "source"
    if source_key in images:
        return
    values, crop = art["shisan_rpd7_12"]
    source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    source.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    observed = source.copy()
    # Keep physical housing opaque; transparent source margins supply no paint.
    samples = [q[:3] for q in source.crop((74, 175, 86, 189)).getdata() if q[3] >= 240]
    if not samples:
        raise ValueError("Missing observed cream housing paint")
    cream = tuple(round(sum(q[c] for q in samples) / len(samples)) for c in range(3))
    filled = Image.new("RGBA", source.size, cream + (255,))
    filled.alpha_composite(source)
    filled.putalpha(255)
    source = filled
    images[source_key] = source
    for key, gain in zip(SOURCE_KEYS, (1.32, 1.27, 1.05)):
        pixels = source.crop((0, 107, 128, 256))
        pixels.putdata(
            [
                (
                    min(255, round(r * gain)),
                    min(255, round(g * gain)),
                    min(255, round(b * gain)),
                    a,
                )
                for r, g, b, a in pixels.getdata()
            ]
        )
        images[key] = pixels

    foreground = Image.new("L", (128, 256))
    draw = ImageDraw.Draw(foreground)
    for polygon in [
        [(37, 133), (64, 116), (112, 136), (112, 147), (75, 164), (37, 146)],
        [(7, 188), (54, 207), (54, 238), (7, 222)],
        [(5, 178), (55, 196), (55, 203), (5, 185)],
        [(110, 157), (125, 159), (125, 178), (110, 175)],
        [(88, 155), (98, 152), (108, 158), (98, 168)],
    ]:
        draw.polygon(polygon, fill=255)
    for keys, brown in [(HOUSING_KEYS, False), (FEEDER_KEYS, True)]:
        field = source.copy()
        owners = {}
        queue = deque()
        for y in range(256):
            for x in range(128):
                r, g, b, a = source.getpixel((x, y))
                ok = (
                    (118 <= y <= 159 and r - g > 14 and g - b > 3)
                    if brown
                    else (145 <= y <= 246 and (abs(r - g) < 18 and r >= b and r > 75))
                )
                if ok and (brown or not foreground.getpixel((x, y))):
                    owners[x, y] = (r, g, b)
                    queue.append((x, y))
        if not queue:
            raise ValueError("No own-surface copier finish seeds")
        while queue:
            x, y = queue.popleft()
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= q[0] < 128 and 0 <= q[1] < 256 and q not in owners:
                    owners[q] = owners[x, y]
                    queue.append(q)
        for q, c in owners.items():
            field.putpixel(q, c + (255,))
        for key, gain in zip(keys, (1.32, 1.27, 1.05)):
            pixels = field.crop((0, 105, 128, 175) if brown else (0, 107, 128, 256))
            pixels.putdata(
                [
                    tuple(min(255, round(c * gain)) for c in q[:3]) + (255,)
                    for q in pixels.getdata()
                ]
            )
            images[key] = pixels

    samples = {
        "cream": (84, 163, 89, 168),
        "feeder": (73, 135, 78, 139),
        "tray": (20, 204, 26, 210),
        "dark": (29, 198, 35, 200),
    }
    for key, rect in samples.items():
        patch = observed.crop(rect)
        colors = [p[:3] for p in patch.getdata() if p[3] > 240]
        if not colors:
            raise ValueError("Missing observed copier finish: " + key)
        avg = tuple(round(sum(p[i] for p in colors) / len(colors)) for i in range(3))
        images[PREFIX + key] = Image.new("RGBA", (8, 8), avg + (255,))


def face(mesh, points, material, projected=False, uv=None):
    if uv is None:
        uv = (
            [source_uv(p, material) for p in points]
            if projected
            else [(0.5, 0.5)] * len(points)
        )
    mesh.face(points, material, uv)


def vector_normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def box(mesh, bounds, surface, finish_key=None, skip=()):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    for points in faces:
        n = vector_normal(points)
        axis = max(range(3), key=lambda i: abs(n[i]))
        sign = 1 if n[axis] > 0 else -1
        if (axis, sign) in skip:
            continue
        is_source = surface in SOURCE_FIELDS and sign > 0
        material = SOURCE_FIELDS[surface][axis] if is_source else finish_key or surface
        face(mesh, points, material, projected=is_source)


def y_face(mesh, x0, x1, z0, z1, y, material, reverse=False):
    pts = [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]
    if reverse:
        pts.reverse()
    key = SOURCE_KEYS[1] if material == PREFIX + "source" else material
    face(mesh, pts, key, projected=projected(key))


def x_face(mesh, y0, y1, z0, z1, x, material, reverse=False):
    pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    if reverse:
        pts.reverse()
    key = SOURCE_KEYS[0] if material == PREFIX + "source" else material
    face(mesh, pts, key, projected=projected(key))


def face_grid(mesh, axis, fixed, umin, umax, zmin, zmax, holes):
    cuts = {umin, umax}
    zcuts = {zmin, zmax}
    for lo, hi, bottom, top in holes:
        cuts.update((max(umin, lo), min(umax, hi)))
        zcuts.update((max(zmin, bottom), min(zmax, top)))
    us, zs = sorted(cuts), sorted(zcuts)
    for u0, u1 in zip(us, us[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            cx, cz = (u0 + u1) / 2, (z0 + z1) / 2
            if any(lo < cx < hi and bottom < cz < top for lo, hi, bottom, top in holes):
                continue
            if axis == "y":
                y_face(mesh, u0, u1, z0, z1, fixed, PREFIX + "source")
            else:
                x_face(mesh, u0, u1, z0, z1, fixed, PREFIX + "source")


def cavity_y(mesh, x0, x1, z0, z1, yfront, yback):
    center = ((x0 + x1) / 2, (yfront + yback) / 2, (z0 + z1) / 2)

    def paint(points, material, projected=False):
        n = vector_normal(points)
        mid = [sum(p[i] for p in points) / len(points) for i in range(3)]
        if sum(n[i] * (center[i] - mid[i]) for i in range(3)) < 0:
            points = points[::-1]
        face(mesh, points, material, projected=projected)

    # Recess wall normals point from the housing into the paper opening.
    paint(
        [(x0, yback, z1), (x1, yback, z1), (x1, yfront, z1), (x0, yfront, z1)],
        SOURCE_KEYS[2],
        projected=True,
    )
    paint(
        [(x0, yback, z0), (x0, yfront, z0), (x1, yfront, z0), (x1, yback, z0)],
        SOURCE_KEYS[2],
        projected=True,
    )
    paint(
        [(x0, yback, z0), (x0, yback, z1), (x0, yfront, z1), (x0, yfront, z0)],
        SOURCE_KEYS[0],
        projected=True,
    )
    paint(
        [(x1, yback, z0), (x1, yfront, z0), (x1, yfront, z1), (x1, yback, z1)],
        SOURCE_KEYS[0],
        projected=True,
    )
    paint(
        [(x0, yback, z0), (x0, yback, z1), (x1, yback, z1), (x1, yback, z0)],
        SOURCE_KEYS[1],
        projected=True,
    )


def cavity_x(mesh, y0, y1, z0, z1, xfront, xback, material):
    center = ((xfront + xback) / 2, (y0 + y1) / 2, (z0 + z1) / 2)

    def paint(points, material, projected=False):
        n = vector_normal(points)
        mid = [sum(p[i] for p in points) / len(points) for i in range(3)]
        if sum(n[i] * (center[i] - mid[i]) for i in range(3)) < 0:
            points = points[::-1]
        face(mesh, points, material, projected=projected)

    paint(
        [(xback, y0, z1), (xfront, y0, z1), (xfront, y1, z1), (xback, y1, z1)], material
    )
    paint(
        [(xback, y0, z0), (xback, y1, z0), (xfront, y1, z0), (xfront, y0, z0)], material
    )
    paint(
        [(xback, y0, z0), (xfront, y0, z0), (xfront, y0, z1), (xback, y0, z1)], material
    )
    paint(
        [(xback, y1, z0), (xback, y1, z1), (xfront, y1, z1), (xfront, y1, z0)], material
    )
    paint(
        [(xback, y0, z0), (xback, y1, z0), (xback, y1, z1), (xback, y0, z1)], material
    )


def conform_faces(mesh):
    """Split shared T-junction edges before triangulating convex surfaces."""
    points = sorted({tuple(p) for face_data in mesh.faces for p in face_data[0]})
    out = Mesh()
    for polygon, material, uv in mesh.faces:
        expanded = []
        expanded_uv = []
        for i, a in enumerate(polygon):
            b = polygon[(i + 1) % len(polygon)]
            ua, ub = uv[i], uv[(i + 1) % len(polygon)]
            vector = tuple(b[j] - a[j] for j in range(3))
            length2 = sum(v * v for v in vector)
            interior = []
            for p in points:
                if p == tuple(a) or p == tuple(b):
                    continue
                t = sum((p[j] - a[j]) * vector[j] for j in range(3)) / length2
                if t <= 1e-8 or t >= 1 - 1e-8:
                    continue
                projected = tuple(a[j] + t * vector[j] for j in range(3))
                if sum((p[j] - projected[j]) ** 2 for j in range(3)) <= 1e-14:
                    interior.append(
                        (t, p, tuple(ua[k] + t * (ub[k] - ua[k]) for k in range(2)))
                    )
            expanded.append(tuple(a))
            expanded_uv.append(tuple(ua))
            for _t, p, texcoord in sorted(interior):
                expanded.append(p)
                expanded_uv.append(texcoord)
        center = tuple(sum(p[j] for p in expanded) / len(expanded) for j in range(3))
        center_uv = tuple(
            sum(q[j] for q in expanded_uv) / len(expanded_uv) for j in range(2)
        )
        for i, a in enumerate(expanded):
            nxt = (i + 1) % len(expanded)
            b = expanded[nxt]
            if a == b:
                continue
            out.face(
                [center, a, b], material, [center_uv, expanded_uv[i], expanded_uv[nxt]]
            )
    return out


def wedge(mesh, bounds, heights, surface, finish_key):
    x0, x1, y0, y1, z0 = bounds
    bottom = (
        tuple(h - 0.004 for h in heights) if surface == PREFIX + "tray" else (z0,) * 4
    )
    a, b, c, d = (
        (x0, y0, bottom[0]),
        (x1, y0, bottom[1]),
        (x1, y1, bottom[2]),
        (x0, y1, bottom[3]),
    )
    e, f, g, h = (
        (x0, y0, heights[0]),
        (x1, y0, heights[1]),
        (x1, y1, heights[2]),
        (x0, y1, heights[3]),
    )
    for points in [
        (a, d, c, b),
        (e, f, g),
        (e, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]:
        n = vector_normal(points)
        axis = max(range(3), key=lambda i: abs(n[i]))
        is_source = n[axis] > 0 and surface in SOURCE_FIELDS
        face(
            mesh,
            points,
            SOURCE_FIELDS[surface][axis] if is_source else finish_key,
            projected=is_source,
        )


def open_receiver(mesh):
    x0, x1, y0, y1 = -0.334, 0.275, 0.30, 0.4785
    t = 0.015
    bottom = lambda x: 0.15 + 0.07 * (x - x0) / (x1 - x0)
    top = lambda x: 0.454 + 0.046 * (x - x0) / (x1 - x0)
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        points = [
            (*a, bottom(a[0])),
            (*b, bottom(b[0])),
            (*b, top(b[0])),
            (*a, top(a[0])),
        ]
        n = vector_normal(points)
        axis = max(range(3), key=lambda k: abs(n[k]))
        source = n[axis] > 0
        face(
            mesh,
            points,
            SOURCE_KEYS[axis] if source else PREFIX + "tray",
            projected=source,
        )
        face(
            mesh,
            [
                (*c, bottom(c[0]) + t),
                (*c, top(c[0])),
                (*d, top(d[0])),
                (*d, bottom(d[0]) + t),
            ],
            PREFIX + "dark",
        )
        face(
            mesh,
            [(*a, top(a[0])), (*b, top(b[0])), (*d, top(d[0])), (*c, top(c[0]))],
            PREFIX + "tray",
        )
    face(mesh, [(*q, bottom(q[0])) for q in outer[::-1]], PREFIX + "tray")
    face(mesh, [(*q, bottom(q[0]) + t) for q in inner], PREFIX + "dark")


def feeder(mesh, x0, x1, y0, y1):
    z0 = 1.025
    floor = 1.038
    holes = (-0.15, 0.27, -0.32, -0.28)
    height = lambda y: 1.05 + 0.07 * (y - y0) / (y1 - y0)
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (
        (x0, y0, height(y0)),
        (x1, y0, height(y0)),
        (x1, y1, height(y1)),
        (x0, y1, height(y1)),
    )
    for ps in [(a, d, c, b), (a, b, f, e), (d, h, g, c), (a, e, h, d), (b, c, g, f)]:
        n = vector_normal(ps)
        axis = max(range(3), key=lambda i: abs(n[i]))
        visible = n[axis] > 0
        face(
            mesh,
            ps,
            FEEDER_KEYS[axis] if visible else PREFIX + "feeder",
            projected=visible,
        )
    xa, xb, ya, yb = holes
    for left, right in zip([x0, xa, xb], [xa, xb, x1]):
        for back, front in zip([y0, ya, yb], [ya, yb, y1]):
            if left == xa and back == ya:
                continue
            ps = [
                (left, back, height(back)),
                (right, back, height(back)),
                (right, front, height(front)),
                (left, front, height(front)),
            ]
            face(mesh, ps, FEEDER_KEYS[2], projected=True)
    ring = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    face(mesh, [(*q, floor) for q in ring], PREFIX + "dark")
    for i, q in enumerate(ring):
        r = ring[(i + 1) % 4]
        face(
            mesh,
            [(*q, floor), (*q, height(q[1])), (*r, height(r[1])), (*r, floor)],
            PREFIX + "feeder",
        )


def control_board(mesh):
    # A finite sloped console carries the observed white bezel and teal control face.
    a = -0.75 / 0.6614378278
    c = 0.95 - a * 0.43

    def point(u, v):
        d = (u - 64) / 64
        z = (a * (v - 224) / 64 + a * d / 2 + c) / (1 - a * 78.383666 / 64)
        ss = (v - 224 + 78.383666 * z) / 32
        return (ss + d) / 2, (ss - d) / 2, z

    normal = (-a, 0, 1)
    length = sum(q * q for q in normal) ** 0.5
    normal = tuple(q / length for q in normal)
    front = [
        point(u, v)
        for u, v in [(74, 165), (110, 147), (114, 152), (114, 161), (74, 181)]
    ]
    if sum(x * y for x, y in zip(vector_normal(front), normal)) < 0:
        front.reverse()
    back = [tuple(p[i] - 0.012 * normal[i] for i in range(3)) for p in front]
    face(mesh, front, SOURCE_KEYS[2], projected=True)
    face(mesh, back[::-1], PREFIX + "cream")
    for i in range(len(front)):
        j = (i + 1) % len(front)
        face(mesh, [front[i], back[i], back[j], front[j]], PREFIX + "cream")
    top0 = a * 0.38 + c - 0.006
    top1 = a * 0.44 + c - 0.006
    wedge(
        mesh,
        (0.38, 0.44, -0.16, -0.07, 0.84),
        (top0, top1, top1, top0),
        PREFIX + "cream",
        PREFIX + "cream",
    )


def molded_foot(mesh, x0, x1, back, toe, front):
    profile = [
        (back, 0.07),
        (toe, 0.07),
        (toe, 0),
        (front, 0),
        (front, 0.105),
        (back, 0.125),
    ]
    left = [(x0, y, z) for y, z in profile]
    right = [(x1, y, z) for y, z in profile]
    for a, b, c in [(0, 1, 5), (1, 4, 5), (1, 2, 3), (1, 3, 4)]:
        face(mesh, [right[a], right[b], right[c]], PREFIX + "cream")
        face(mesh, [left[c], left[b], left[a]], PREFIX + "cream")
    for i in range(6):
        j = (i + 1) % 6
        face(mesh, [left[i], left[j], right[j], right[i]], PREFIX + "cream")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Original copier artwork required")
    finish(images, source_art)
    m = Mesh()
    source = PREFIX + "source"
    cream = PREFIX + "cream"
    brown = PREFIX + "feeder"
    x0, x1, y0, y1 = -0.4325, 0.4075, -0.3875, 0.3125
    box(m, (x0, x1, y0, y1, 0.10, 0.843), source, cream, skip=((0, 1), (1, 1)))
    # Large observed paper bay is open in the solid housing, behind the output trays.
    face_grid(m, "y", y1, x0, x1, 0.10, 0.843, [(-0.25, 0.109375, 0.34, 0.82)])
    cavity_y(m, -0.25, 0.109375, 0.34, 0.82, y1, y1 - 0.045)
    vents = [(-0.18, 0.035, z - 0.014, z + 0.014) for z in (0.32, 0.41, 0.50)]
    face_grid(m, "x", x1, y0, y1, 0.10, 0.843, vents)
    for lo, hi, bottom, top in vents:
        cavity_x(m, lo, hi, bottom, top, x1, x1 - 0.035, PREFIX + "dark")
    # A closed cover rises toward the control corner; source corners fix its slope.
    wedge(
        m,
        (x0 + 0.002, x1 - 0.002, y0 + 0.002, y1 - 0.002, 0.83),
        (0.93, 0.845, 0.93, 0.845),
        PREFIX + "housing",
        cream,
    )
    for x in (x0 + 0.075, x1 - 0.075):
        y = y0 + 0.075
        box(m, (x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0, 0.125), cream, cream)
    molded_foot(m, -0.405, -0.345, 0.30, 0.375, 0.445)
    molded_foot(m, 0.189, 0.279, 0.29, 0.315, 0.445)
    control_board(m)
    open_receiver(m)
    for z in (0.81, 0.68):
        box(m, (0.40, 0.54, -0.3875, -0.20, z, z + 0.02), source, PREFIX + "tray")
    # Thin upper receiver spans the front posts and projects visibly to the left.
    tray_z = lambda x: 0.541 + (0.60445 - 0.541) * (x + 0.4706) / (0.216875 + 0.4706)
    wedge(
        m,
        (-0.25, 0.216875, 0.30, 0.42, 0.53),
        (tray_z(-0.25), tray_z(0.216875), tray_z(0.216875), tray_z(-0.25)),
        PREFIX + "tray",
        PREFIX + "tray",
    )
    wedge(
        m,
        (-0.4706, -0.245, 0.414, 0.422, 0.53),
        (tray_z(-0.4706), tray_z(-0.245), tray_z(-0.245), tray_z(-0.4706)),
        PREFIX + "tray",
        PREFIX + "tray",
    )
    box(m, (-0.2325, 0.3475, -0.3975, 0.1825, 0.91, 1.035), PREFIX + "housing", cream)
    # Sloped feeder roof and real recessed paper throat.
    fx0, fx1, fy0, fy1 = -0.2225, 0.3275, -0.3875, 0.1625
    feeder(m, fx0, fx1, fy0, fy1)
    # Two finite paper-guide fins are supported by the feeder surface.
    for x in (-0.13, 0.04):
        wedge(
            m,
            (x, x + 0.022, -0.34, -0.02, 1.045),
            (1.155, 1.155, 1.12, 1.12),
            PREFIX + "feeder_source",
            brown,
        )
    return (
        conform_faces(m),
        "Opaque cream copier with observed sloped cover, large paper bay, open output bin, supported upper tray, floor feet and finite brown feeder",
    )
