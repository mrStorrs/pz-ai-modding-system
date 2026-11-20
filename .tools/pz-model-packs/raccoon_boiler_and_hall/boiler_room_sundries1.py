"""Two-cell boiler-room barrels with loose equipment, a chair and covers."""
from collections import deque
import hashlib
import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "boiler_room_sundries1_"
NAMES = {"shisan_rpd5_14", "shisan_rpd5_15"}
GROUPS = {"E": ("shisan_rpd5_15", "shisan_rpd5_14")}
K = 78.383666
CAMERA = (0.6123724, 0.6123724, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
SOURCE = {
    "shisan_rpd5_14": ((88, 699, 85, 135, 20, 99, 128, 256),
                       "a83f2c69e3ea6cd6bae55c19d1ad35a824c3e3af4ddf02986a36224f71d8f53a"),
    "shisan_rpd5_15": ((867, 606, 57, 118, 19, 124, 128, 256),
                       "5bec2edc39b5601df7fbf13657d81533bb076fdcbaca3dc40635aa6433422767"),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def unit(v):
    length = math.sqrt(dot(v, v))
    if length < 1e-12:
        raise ValueError("degenerate direction")
    return tuple(x / length for x in v)


def normal(points):
    return unit(cross(tuple(points[1][i] - points[0][i] for i in range(3)),
                      tuple(points[2][i] - points[0][i] for i in range(3))))


def project(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def lit(n):
    return 0.65 + 0.35 * max(0, dot(n, LIGHT))


def triangle(mesh, points, material):
    mesh.face(points, material)


def quad(mesh, points, material):
    for i in range(1, len(points) - 1):
        triangle(mesh, [points[0], points[i], points[i + 1]], material)


def box(mesh, center, size, material):
    x, y, z = center
    hx, hy, hz = (value / 2 for value in size)
    a, b, c, d = ((x - hx, y - hy, z - hz), (x + hx, y - hy, z - hz),
                  (x + hx, y + hy, z - hz), (x - hx, y + hy, z - hz))
    e, f, g, h = ((x - hx, y - hy, z + hz), (x + hx, y - hy, z + hz),
                  (x + hx, y + hy, z + hz), (x - hx, y + hy, z + hz))
    for points in ((a, d, c, b), (e, f, g, h), (a, b, f, e),
                   (d, h, g, c), (a, e, h, d), (b, c, g, f)):
        quad(mesh, points, material)


def oriented_box(mesh, center, axes, size, material):
    center = tuple(center)
    axis_x, axis_y, axis_z = axes
    hx, hy, hz = (value / 2 for value in size)
    def p(a, b, c):
        return tuple((center[j] + a * hx * axis_x[j] + b * hy * axis_y[j]
                      + c * hz * axis_z[j]) for j in range(3))
    a, b, c, d = p(-1, -1, -1), p(1, -1, -1), p(1, 1, -1), p(-1, 1, -1)
    e, f, g, h = p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)
    for points in ((a, d, c, b), (e, f, g, h), (a, b, f, e),
                   (d, h, g, c), (a, e, h, d), (b, c, g, f)):
        quad(mesh, points, material)


def rounded_panel(mesh, center, right, front, width, bottom, top, radius, depth, material):
    x, y = center
    profile = [(-width/2, bottom), (width/2, bottom), (width/2, top-radius)]
    for step in range(1, 5):
        angle = step * math.pi / 8
        profile.append((width/2-radius + radius*math.cos(angle),
                        top-radius + radius*math.sin(angle)))
    profile.append((-width/2+radius, top))
    for step in range(1, 5):
        angle = math.pi/2 + step * math.pi / 8
        profile.append((-width/2+radius + radius*math.cos(angle),
                        top-radius + radius*math.sin(angle)))
    front_side, back_side = [], []
    for lateral, z in profile:
        px, py = (x + lateral*right[0], y + lateral*right[1])
        front_side.append((px + front[0]*depth/2, py + front[1]*depth/2, z))
        back_side.append((px - front[0]*depth/2, py - front[1]*depth/2, z))
    front_center = tuple(sum(point[axis] for point in front_side)/len(front_side) for axis in range(3))
    back_center = tuple(sum(point[axis] for point in back_side)/len(back_side) for axis in range(3))
    for i in range(len(profile)):
        j = (i+1) % len(profile)
        triangle(mesh, [front_center, front_side[j], front_side[i]], material)
        triangle(mesh, [back_center, back_side[i], back_side[j]], material)
        quad(mesh, [front_side[i], front_side[j], back_side[j], back_side[i]], material)


def barrel(mesh, cx, cy, radius, height, key):
    sides = 16
    profile = [
        (0.0, radius * 0.90), (0.035, radius * 0.98),
        (0.08, radius), (0.18, radius * 1.015), (0.195, radius * 1.045),
        (0.215, radius * 1.015), (0.39, radius), (0.405, radius * 1.04),
        (0.425, radius * 1.015), (0.67, radius * 0.985),
        (0.685, radius * 1.035), (0.705, radius * 1.005),
        (height - 0.06, radius * 0.985), (height - 0.035, radius),
        (height, radius * 0.98),
    ]
    rows = [[(cx + r * math.cos(i * math.tau / sides),
              cy + r * math.sin(i * math.tau / sides), z)
             for i in range(sides)] for z, r in profile]
    bottom = rows[0]
    quad(mesh, list(reversed(bottom)), key + "_bottom")
    bands = ((0.18, 0.215), (0.39, 0.425), (0.67, 0.705))
    for row, (a, b) in enumerate(zip(rows, rows[1:])):
        zmid = (profile[row][0] + profile[row + 1][0]) / 2
        kind = key + "_band" if any(lo <= zmid <= hi for lo, hi in bands) else key + "_body"
        for i in range(sides):
            j = (i + 1) % sides
            quad(mesh, [a[i], a[j], b[j], b[i]], kind)
    top = rows[-1]
    inner_radius = radius * 0.80
    inner = [(cx + inner_radius * math.cos(i * math.tau / sides),
              cy + inner_radius * math.sin(i * math.tau / sides), height)
             for i in range(sides)]
    for i in range(sides):
        j = (i + 1) % sides
        quad(mesh, [top[i], top[j], inner[j], inner[i]], key + "_rim")
    inner_rows = [inner,
                  [(cx + inner_radius * math.cos(i * math.tau / sides),
                    cy + inner_radius * math.sin(i * math.tau / sides), height - 0.08)
                   for i in range(sides)],
                  [(cx + inner_radius * 0.95 * math.cos(i * math.tau / sides),
                    cy + inner_radius * 0.95 * math.sin(i * math.tau / sides), 0.08)
                   for i in range(sides)]]
    for a, b in zip(inner_rows, inner_rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad(mesh, [a[i], a[j], b[j], b[i]], key + "_inside")
    quad(mesh, inner_rows[-1], key + "_inside")


def tube(mesh, path, radius, material, sides=8):
    rows = []
    for i, point in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = unit(cross(axis, ref)); v = cross(axis, u)
        rows.append([tuple(point[j] + radius * (
            u[j] * math.cos(k * math.tau / sides)
            + v[j] * math.sin(k * math.tau / sides)) for j in range(3))
            for k in range(sides)])
    quad(mesh, list(reversed(rows[0])), material)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad(mesh, [a[i], a[j], b[j], b[i]], material)
    quad(mesh, rows[-1], material)


def scrap(mesh, name):
    if name == "shisan_rpd5_14":
        barrel(mesh, 0.48, 0.20, 0.30, 0.88, "barrel")
        mesh.ellipsoid(0.48, 0.20, 0.84, 0.21, 0.19, 0.055,
                       "top_rust", sides=12, rings=4)
        oriented_box(mesh, (0.40, 0.12, 1.014),
                     ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                     (0.24, 0.055, 0.34), "green_scrap")
        box(mesh, (0.62, 0.19, 0.958), (0.10, 0.13, 0.219), "scrap_dark")
        tube(mesh, [(0.61, 0.09, 0.849), (0.69, 0.10, 1.16),
                    (0.57, 0.20, 1.34)], 0.012, "scrap_metal", 6)

        right = (0.70710678, -0.70710678, 0)
        front = (0.70710678, 0.70710678, 0)
        chair = (0.38, 0.73)
        seat_z = 0.43
        oriented_box(mesh, (chair[0], chair[1], seat_z),
                     (right, front, (0, 0, 1)), (0.37, 0.24, 0.045), "chair_seat")
        rounded_panel(mesh, (chair[0] - front[0] * 0.075,
                             chair[1] - front[1] * 0.075),
                      right, front, 0.337, seat_z - .008, 1.10, 0.10, 0.035, "chair_pad")
        oriented_box(mesh, (chair[0] - front[0] * 0.025,
                            chair[1] - front[1] * 0.043, 0.72),
                     (right, front, (0, 0, 1)), (.322,.053,.022), "chair_frame")
        for side in (-1, 1):
            x = chair[0] + right[0] * side * 0.15
            y = chair[1] + right[1] * side * 0.15
            for foot in (y+front[1]*.07,y-front[1]*.08):
                mesh.box(x-.014,x+.014,foot-.014,foot+.014,0,.021,"chair_frame")
            tube(mesh, [(x, y + front[1] * 0.07, .005),
                        (x + front[0] * 0.10, y + front[1] * 0.10, seat_z),
                        (x - front[0] * 0.06, y - front[1] * 0.06, 1.08)],
                 0.009, "chair_frame", 6)
            tube(mesh, [(x, y - front[1] * 0.08, .006),
                        (x - front[0] * 0.10, y - front[1] * 0.10, seat_z)],
                 0.009, "chair_frame", 6)
    else:
        barrel(mesh, 0.18, 0.33, 0.26, 0.97, "barrel")
        mesh.box(0.107, 0.253, 0.262, 0.398, 0.85, 0.937, "black_cover")
        mesh.ellipsoid(0.18, 0.33, 0.996, 0.242, 0.224, 0.121,
                       "black_cover", sides=12, rings=4)
        for side in (-1, 1):
            x = 0.18 + side * 0.14
            tube(mesh, [(x, 0.269, .907), (x + side * 0.035, 0.24, 1.22),
                        (x + side * 0.045, 0.34, 1.31),
                        (x, 0.39, 1.16)], 0.012, "top_hardware", 6)
        tube(mesh, [(.047, .252, .894), (0.02, 0.20, 1.28),
                    (0.12, 0.21, 1.37)], 0.009, "top_hardware", 6)


def geometry(name):
    mesh = Mesh()
    scrap(mesh, name)
    smooth = {"barrel_body", "barrel_band", "top_hardware", "chair_frame",
              "top_rust", "black_cover"}
    mesh.smooth(smooth)
    shifts = {
        "shisan_rpd5_14": (-0.42, -0.42),
        "shisan_rpd5_15": (-0.14, 0.02),
    }
    dx, dy = shifts[name]
    mesh = mesh.transformed(dx=dx, dy=dy)
    points = [point for face, _, _ in mesh.faces for point in face]
    center_x = (min(point[0] for point in points) + max(point[0] for point in points)) / 2
    center_y = (min(point[1] for point in points) + max(point[1] for point in points)) / 2
    mesh.faces = [
        ([(center_x + (x - center_x) * 1.08,
           center_y + (y - center_y) * 1.08,
           z * 0.92) for x, y, z in face], material, uv)
        for face, material, uv in mesh.faces
    ]
    mesh.face_normals.clear()
    return mesh


def canvas_source(name, source_art):
    values, image = source_art[name]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def raster(mesh):
    labels = [""] * (128 * 256)
    depths = [-1e9] * (128 * 256)
    for polygon, material, _ in mesh.faces:
      for fan in range(1, len(polygon)-1):
        points = (polygon[0], polygon[fan], polygon[fan+1])
        n = normal(points)
        if dot(n, CAMERA) <= 1e-9:
            continue
        projected = [project(p) + (dot(p, CAMERA),) for p in points]
        a, b, c = projected
        ax, ay, az = a; bx, by, bz = b; cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-10:
            continue
        for y in range(max(0, math.floor(min(ay, by, cy))),
                       min(256, math.ceil(max(ay, by, cy)))):
            for x in range(max(0, math.floor(min(ax, bx, cx))),
                           min(128, math.ceil(max(ax, bx, cx)))):
                px, py = x + 0.5, y + 0.5
                wa = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                wb = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
                wc = 1 - wa - wb
                if min(wa, wb, wc) < -1e-9:
                    continue
                depth = wa * az + wb * bz + wc * cz
                index = y * 128 + x
                if depth > depths[index]:
                    depths[index] = depth
                    labels[index] = material
    return labels


def fill(seeds, rect):
    x0, y0, x1, y1 = rect
    pixels = {(x, y): color for x, y, color in seeds
              if x0 <= x < x1 and y0 <= y < y1}
    if not pixels:
        raise ValueError("material has no physical source samples")
    queue = deque(pixels)
    while queue:
        x, y = queue.popleft()
        for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if x0 <= point[0] < x1 and y0 <= point[1] < y1 and point not in pixels:
                pixels[point] = pixels[x, y]
                queue.append(point)
    texture = Image.new("RGBA", (x1 - x0, y1 - y0))
    texture.putdata([pixels[x, y] for y in range(y0, y1) for x in range(x0, x1)])
    return texture


def materialize(name, mesh, source_art, images):
    prefix = PREFIX + name + "_"
    if prefix + "barrel_body" in images:
        return
    canvas = canvas_source(name, source_art)
    labels = raster(mesh)
    kinds = sorted({material for _, material, _ in mesh.faces})
    source_seeds = {}
    for kind in kinds:
        selected = []
        for index, label in enumerate(labels):
            if label != kind:
                continue
            x, y = index % 128, index // 128
            rgba = canvas.getpixel((x, y))
            if rgba[3] < 32:
                continue
            red, green, blue = rgba[:3]
            if kind == "top_rust" and not (red > green * 1.03 and green > blue * 1.02):
                continue
            if kind == "green_scrap" and not (green > red * 1.08 and green > blue * 1.02 and max(rgba[:3]) < 150):
                continue
            if kind in ("chair_pad", "chair_seat", "black_cover", "scrap_dark") and max(rgba[:3]) > 100:
                continue
            shade = lit(normal(next(points for points, material, _ in mesh.faces
                                    if material == kind)))
            color = tuple(min(255, round(channel / shade)) for channel in rgba[:3]) + (255,)
            selected.append((x, y, color))
        source_seeds[kind] = selected
    inferred_finish = {
        "barrel_bottom": "barrel_body",
        "barrel_inside": "barrel_body",
        "chair_frame": "scrap_metal",
        "top_hardware": "scrap_metal",
    }
    for kind in kinds:
        bounds = [project(point) for points, material, _ in mesh.faces if material == kind
                  for point in points]
        rect = (math.floor(min(p[0] for p in bounds)) - 2,
                math.floor(min(p[1] for p in bounds)) - 2,
                math.ceil(max(p[0] for p in bounds)) + 3,
                math.ceil(max(p[1] for p in bounds)) + 3)
        seeds = source_seeds[kind]
        inferred_from = None
        if not seeds:
            inferred_from = inferred_finish.get(kind)
            observed = source_seeds.get(inferred_from, [])
            if not seeds and observed:
                colors = sorted(seed[2] for seed in observed)
                seeds = [((rect[0] + rect[2] - 1) // 2,
                          (rect[1] + rect[3] - 1) // 2,
                          colors[len(colors) // 2])]
        try:
            texture = fill(seeds, rect)
        except ValueError as error:
            counts = {key: len(value) for key, value in source_seeds.items()}
            raise ValueError(f"{kind}: {error}; available source seed counts {counts}") from error
        if source_seeds[kind] and kind in {
            "green_scrap", "chair_pad", "chair_seat", "black_cover", "scrap_dark"
        }:
            colors = [sorted(seed[2][channel] for seed in source_seeds[kind])
                      for channel in range(3)]
            sampled = tuple(channel[len(channel) // 2] for channel in colors) + (255,)
            texture.paste(sampled, (0, 0, *texture.size))
        texture.info.update(rect=rect, source_seeds=[(x, y) for x, y, _ in source_seeds[kind]],
                            kind=kind, observed=bool(source_seeds[kind]),
                            inferred_from=inferred_from)
        images[prefix + kind] = texture


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected, digest = SOURCE[name]
    assert tuple(values) == expected
    assert hashlib.sha256(image.tobytes()).hexdigest() == digest
    assert props["Facing"] == "E" and props["CustomName"] == "Sundries1"
    assert source_art is not None
    mesh = geometry(name)
    materialize(name, mesh, source_art, images)
    prefix = PREFIX + name + "_"
    painted = Mesh()
    bounds = {}
    for kind in {material for _, material, _ in mesh.faces}:
        bounds[kind] = tuple((min(point[axis] for points, material, _ in mesh.faces
                                       if material == kind for point in points),
                              max(point[axis] for points, material, _ in mesh.faces
                                       if material == kind for point in points))
                             for axis in range(3))
    for points, kind, _ in mesh.faces:
        rect = images[prefix + kind].info["rect"]
        x0, y0, x1, y1 = rect
        uvs = [((project(point)[0] - x0 - 0.5) / max(1, x1 - x0 - 1),
                (project(point)[1] - y0 - 0.5) / max(1, y1 - y0 - 1))
               for point in points]
        n = normal(points)
        painted.face(points, prefix + kind, uvs, normals=[n] * 3)
    painted.smooth({prefix + kind for kind in ("barrel_body", "barrel_band", "top_hardware", "chair_frame", "top_rust", "black_cover")})
    return painted, "Two E-facing boiler-room sundries: weathered open steel drum with loose scrap and a separate barrel with cover and hardware"
