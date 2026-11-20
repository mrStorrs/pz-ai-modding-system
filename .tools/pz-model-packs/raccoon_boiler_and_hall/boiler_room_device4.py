"""Build the wall-mounted boiler control and its hanging metal line assembly."""
import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd5_20", "shisan_rpd5_21"}
PREFIX = "boiler_room_device4_"
K = 78.383666
CAM = (0.519615, 0.69282, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
Y_FRONT = -0.34
Y_WALL = -0.50
Y_PIPE = -0.31
CASE_BOUNDS = (-0.24625, 0.19125, 1.673, 2.095)
S_LOOPS = [
    [(75, 70, -0.42), (73, 81, -0.36), (71, 87, -0.31), (69, 96, -0.34), (68, 106, -0.39), (69, 116, -0.42), (72, 122, -0.42), (76, 125, -0.42), (80, 122, -0.42), (79, 112, -0.40), (78, 103, -0.37), (81, 92, -0.33), (84, 70, -0.42)],
    [(83, 70, -0.42), (81, 85, -0.36), (80, 92, -0.31), (78, 101, -0.34), (77, 111, -0.39), (80, 119, -0.42), (84, 123, -0.42), (88, 125, -0.42), (91, 122, -0.42), (89, 113, -0.40), (88, 104, -0.37), (90, 96, -0.33), (92, 70, -0.42)],
    [(91, 70, -0.42), (89, 88, -0.36), (87, 95, -0.31), (85, 104, -0.34), (84, 114, -0.39), (88, 122, -0.42), (92, 125, -0.42), (96, 127, -0.42), (99, 124, -0.42), (97, 115, -0.40), (96, 107, -0.37), (98, 99, -0.33), (100, 70, -0.42)],
    [(100, 70, -0.42), (97, 91, -0.36), (94, 104, -0.31), (92, 112, -0.35), (91, 120, -0.40), (95, 125, -0.42), (100, 127, -0.42), (104, 124, -0.42), (106, 120, -0.42), (103, 112, -0.40), (103, 103, -0.37), (105, 93, -0.33), (100, 74, -0.42)],
]
S_CONNECTORS = [(71, 87, -0.31), (80, 92, -0.31), (87, 95, -0.31), (94, 104, -0.31)]
S_BRACES = [((68, 106, -0.39), (99, 124, -0.42)), ((72, 122, -0.42), (106, 120, -0.42))]
S_RAIL = [(76, 78, -0.36), (83, 81, -0.36), (91, 85, -0.36), (99, 89, -0.36)]
E_LOOPS = [
    [(27, 78, -0.42), (30, 91, -0.36), (32, 99, -0.31), (30, 106, -0.33), (27, 116, -0.36), (25, 127, -0.39), (28, 134, -0.40), (32, 137, -0.40), (36, 134, -0.38), (36, 124, -0.36), (34, 114, -0.34), (38, 106, -0.32), (40, 99, -0.31), (39, 78, -0.42)],
    [(36, 78, -0.42), (39, 87, -0.36), (40, 94, -0.31), (39, 102, -0.33), (37, 112, -0.36), (38, 121, -0.39), (41, 128, -0.40), (45, 132, -0.40), (48, 129, -0.38), (47, 120, -0.36), (45, 111, -0.34), (48, 103, -0.32), (49, 94, -0.31), (48, 78, -0.42)],
    [(44, 78, -0.42), (46, 85, -0.36), (47, 92, -0.31), (46, 100, -0.33), (44, 109, -0.36), (43, 118, -0.39), (46, 125, -0.40), (50, 129, -0.40), (53, 126, -0.38), (51, 117, -0.36), (50, 108, -0.34), (53, 100, -0.32), (54, 93, -0.31), (54, 78, -0.42)],
    [(53, 78, -0.42), (54, 87, -0.36), (54, 94, -0.31), (52, 102, -0.33), (51, 111, -0.36), (51, 118, -0.39), (54, 124, -0.40), (57, 126, -0.40), (59, 123, -0.38), (57, 115, -0.36), (58, 107, -0.34), (57, 100, -0.32), (57, 90, -0.31), (57, 78, -0.42)],
]
E_CONNECTORS = [(32, 99, -0.31), (40, 94, -0.31), (47, 92, -0.31), (54, 94, -0.31)]
E_BRACES = [((27, 116, -0.36), (50, 129, -0.40)), ((28, 134, -0.40), (59, 123, -0.38))]
E_RAIL = [(29, 82, -0.36), (37, 85, -0.36), (46, 88, -0.36), (54, 92, -0.36)]
S_TAIL = [(100, 127, -0.42), (98, 131, -0.42), (96, 133, -0.42)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    size = math.sqrt(dot(a, a))
    if size < 1e-12:
        raise ValueError("Cannot normalize a zero vector")
    return tuple(v / size for v in a)


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def screen_point(px, py, y):
    x = y + (px - 64) / 64
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def face(mesh, points, material, uv=None):
    if uv is None:
        uv = [(0.5, 0.5)] * len(points)
    for j in range(1, len(points) - 1):
        tri = [points[0], points[j], points[j + 1]]
        if dot(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])), cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))) > 1e-18:
            mesh.face(tri, material, [uv[0], uv[j], uv[j + 1]])


def curved_path(nodes, steps=1):
    if len(nodes) < 3:
        return nodes
    out = [nodes[0]]
    for index in range(len(nodes) - 1):
        p0 = nodes[max(0, index - 1)]
        p1 = nodes[index]
        p2 = nodes[index + 1]
        p3 = nodes[min(len(nodes) - 1, index + 2)]
        for step in range(1, steps + 1):
            t = step / (steps + 1)
            t2 = t * t
            t3 = t2 * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in range(3)
            ))
        out.append(p2)
    return out


def tube(mesh, nodes, radius, material, sides=8):
    if len(nodes) < 2:
        raise ValueError("A tube needs at least two path points")
    nodes = curved_path(nodes)
    rows = []
    u = None
    for index, point in enumerate(nodes):
        tangent = unit(sub(nodes[min(index + 1, len(nodes) - 1)], nodes[max(0, index - 1)]))
        if u is None:
            reference = (0, 0, 1) if abs(tangent[2]) < 0.9 else (0, 1, 0)
            u = unit(cross(tangent, reference))
        else:
            u = unit(tuple(u[k] - tangent[k] * dot(u, tangent) for k in range(3)))
        v = cross(tangent, u)
        rows.append([
            tuple(point[k] + radius * (u[k] * math.cos(i * math.tau / sides) + v[k] * math.sin(i * math.tau / sides)) for k in range(3))
            for i in range(sides)
        ])
    face(mesh, rows[0][::-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for index in range(sides):
            nxt = (index + 1) % sides
            face(mesh, [lower[index], lower[nxt], upper[nxt], upper[index]], material)
    face(mesh, rows[-1], material)


def ellipsoid(mesh, center, radii, material, sides=12, rings=6):
    part = Mesh()
    part.ellipsoid(*center, *radii, material, sides, rings)
    for points, key, _uv in part.faces:
        face(mesh, points, key)


def screen_point_e(px, py, x):
    y = x - (px - 64) / 64
    z = (224 + 32 * (x + y) - py) / K
    return (-y, x, z)


def line_points(points, depth=Y_PIPE, view="S"):
    if view == "E":
        return [screen_point_e(point[0], point[1], point[2] if len(point) == 3 else depth) for point in points]
    return [screen_point(point[0], point[1], point[2] if len(point) == 3 else depth) for point in points]


def source_box(mesh):
    x0, x1, z0, z1 = CASE_BOUNDS
    first = len(mesh.faces)
    mesh.box(x0, x1, Y_WALL, Y_FRONT, z0, z1, "case")
    for index in range(first, len(mesh.faces)):
        points, _key, uv = mesh.faces[index]
        if all(abs(point[1] - Y_WALL) < 1e-9 for point in points):
            mesh.faces[index] = (points, "back", uv)


def geometry(name):
    mesh = Mesh()
    parts = []
    view = "E" if name == "shisan_rpd5_21" else "S"
    loops = E_LOOPS if view == "E" else S_LOOPS
    connectors = E_CONNECTORS if view == "E" else S_CONNECTORS
    braces = E_BRACES if view == "E" else S_BRACES
    rail = E_RAIL if view == "E" else S_RAIL

    def part(label, callback):
        start = len(mesh.faces)
        callback()
        parts.append((label, start, len(mesh.faces)))

    part("case", lambda: source_box(mesh))
    part("under_case_rail", lambda: tube(mesh, line_points(rail, view=view), 0.012, "metal", 5))
    for index, path in enumerate(loops):
        part("loop_" + str(index), lambda path=path: tube(mesh, line_points(path, view=view), 0.005, "metal", 6))
    for index, point in enumerate(connectors):
        center = screen_point_e(*point) if view == "E" else screen_point(*point)
        radii = (0.011, 0.014, 0.013) if view == "E" else (0.014, 0.011, 0.013)
        part("connector_" + str(index), lambda center=center, radii=radii: ellipsoid(mesh, center, radii, "bright", 7, 3))
    for index, (start, end) in enumerate(braces):
        part("brace_" + str(index), lambda start=start, end=end: tube(mesh, line_points([start, end], view=view), 0.0038, "metal", 5))
    if view == "S":
        part("lower_tail", lambda: tube(mesh, line_points(S_TAIL), 0.0028, "metal", 5))

    mesh.parts = parts
    return mesh


def sampled_base(image, values, name):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    if name == "shisan_rpd5_20":
        region = (70, 42, 98, 86)
    else:
        region = (26, 42, 54, 92)
    case_pixels = []
    pipe_pixels = []
    for y in range(region[1], region[3]):
        for x in range(region[0], region[2]):
            r, g, b, a = canvas.getpixel((x, y))
            if a < 80:
                continue
            if r > 65 and g > 55 and r >= g * 0.92 and g > b * 1.08 and b < 170:
                case_pixels.append((r, g, b))
    lower = (78, 142) if name == "shisan_rpd5_20" else (78, 143)
    for y in range(lower[0], lower[1]):
        for x in range(128):
            r, g, b, a = canvas.getpixel((x, y))
            if a > 64 and max(r, g, b) - min(r, g, b) < 90 and max(r, g, b) > 70:
                pipe_pixels.append((r, g, b))
    case = tuple(round(median([p[c] for p in case_pixels])) for c in range(3)) if case_pixels else (143, 136, 92)
    metal = tuple(round(median([p[c] for p in pipe_pixels])) for c in range(3)) if pipe_pixels else (128, 123, 112)
    caps = E_CONNECTORS if name == "shisan_rpd5_21" else S_CONNECTORS
    highlight_pixels = []
    for px, py, _depth in caps:
        for y in range(max(0, py - 2), min(256, py + 3)):
            for x in range(max(0, px - 2), min(128, px + 3)):
                r, g, b, a = canvas.getpixel((x, y))
                if a > 50 and min(r, g, b) > 115 and max(r, g, b) - min(r, g, b) < 110:
                    highlight_pixels.append((r, g, b))
    highlight = tuple(round(median([p[c] for p in highlight_pixels])) for c in range(3)) if highlight_pixels else (172, 166, 147)
    return canvas, case, metal, highlight


def texture(canvas, base, gain=1.0):
    out = Image.new("RGBA", canvas.size, base + (255,))
    out.alpha_composite(canvas)
    if gain != 1.0:
        pixels = out.load()
        for y in range(out.height):
            for x in range(out.width):
                r, g, b, _a = pixels[x, y]
                pixels[x, y] = (min(255, round(r * gain)), min(255, round(g * gain)), min(255, round(b * gain)), 255)
    out.putalpha(Image.new("L", canvas.size, 255))
    return out


def materials(images, image, values, name):
    case_key = PREFIX + name + "_case"
    metal_key = PREFIX + name + "_metal"
    bright_key = PREFIX + name + "_bright"
    back_key = PREFIX + name + "_back"
    if case_key in images:
        return case_key, metal_key, bright_key, back_key
    canvas, case_rgb, metal_rgb, highlight_rgb = sampled_base(image, values, name)
    images[case_key] = texture(canvas, case_rgb, 1.08)
    images[metal_key] = texture(canvas, metal_rgb, 1.16)
    images[bright_key] = Image.new("RGBA", (2, 2), highlight_rgb + (255,))
    images[back_key] = Image.new("RGBA", (4, 4), case_rgb + (255,))
    return case_key, metal_key, bright_key, back_key


def material_uv(point):
    x, y = project(point)
    return (max(0.0, min(1.0, x / 127)), max(0.0, min(1.0, y / 255)))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    canonical = geometry(name)
    degrees = 270 if name == "shisan_rpd5_21" else 0
    mesh = canonical.transformed(degrees)
    mesh.parts = canonical.parts
    case_key, metal_key, bright_key, back_key = materials(images, image, values, name)
    output = Mesh()
    case_end = next(end for label, start, end in mesh.parts if label == "case")
    for index, (points, _key, _uv) in enumerate(mesh.faces):
        if index < case_end:
            is_back = all(abs((p[1] if degrees == 0 else p[0]) - Y_WALL) < 1e-8 for p in points)
            key = back_key if is_back else case_key
        elif _key == "bright":
            key = bright_key
        else:
            key = metal_key
        uv = [material_uv(point) for point in points] if key != back_key else [(0.5, 0.5)] * len(points)
        output.face(points, key, uv, mesh.face_normals.get(index))
    output.parts = mesh.parts
    return output, "Two-facing wall-mounted olive control cabinet with sampled panel finish, bright indicators and switches, four capped looping metal lines, and crossed lower braces"
