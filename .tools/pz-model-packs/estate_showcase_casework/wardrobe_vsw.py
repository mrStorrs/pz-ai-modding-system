"""Finite Ro-Miku VSW glass-door wardrobe for Estate 39."""

import math
import sys
from collections import deque
from pathlib import Path
from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture01_16", "robin_furniture01_18"}
PREFIX = "estate_wardrobe_vsw_"
TAU = math.tau
CAMERA_SLOPE = 78.383666
DEPTH_SCALE = 0.75
WIDTH_SCALE = 1.30


def component_bbox(image):
    alpha = image.getchannel("A")
    width, height = image.size
    visited = set()
    components = []
    for y in range(height):
        for x in range(width):
            if alpha.getpixel((x, y)) == 0 or (x, y) in visited:
                continue
            queue = deque(((x, y),))
            visited.add((x, y))
            component_size = 0
            left = right = x
            top = bottom = y
            while queue:
                cx, cy = queue.popleft()
                component_size += 1
                left, right = min(left, cx), max(right, cx)
                top, bottom = min(top, cy), max(bottom, cy)
                for nx, ny in (
                    (cx - 1, cy),
                    (cx + 1, cy),
                    (cx, cy - 1),
                    (cx, cy + 1),
                    (cx - 1, cy - 1),
                    (cx + 1, cy + 1),
                    (cx - 1, cy + 1),
                    (cx + 1, cy - 1),
                ):
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and alpha.getpixel((nx, ny)) > 0
                        and (nx, ny) not in visited
                    ):
                        visited.add((nx, ny))
                        queue.append((nx, ny))
            components.append((component_size, (left, top, right + 1, bottom + 1)))
    if not components:
        raise ValueError("source artwork has no visible connected component")
    return max(components, key=lambda item: item[0])[1]


def volume(mesh):
    result = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            result += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return result


def edge_errors(mesh):
    edges = {}
    for points, _, _ in mesh.faces:
        for i, point in enumerate(points):
            a = tuple(round(value, 6) for value in point)
            b = tuple(round(value, 6) for value in points[(i + 1) % len(points)])
            edges[a, b] = edges.get((a, b), 0) + 1
    return sum(count != edges.get((b, a), 0) for (a, b), count in edges.items())


def field(rgb, alpha=255):
    image = Image.new("RGBA", (24, 24))
    for y in range(24):
        for x in range(24):
            shade = round(1.1 * math.sin(x * 0.7 + y * 0.2))
            image.putpixel(
                (x, y),
                tuple(max(0, min(255, channel + shade)) for channel in rgb) + (alpha,),
            )
    return image


def palette(source):
    pixels = [
        pixel[:3] for pixel in source.convert("RGBA").getdata() if pixel[3] >= 180
    ]
    targets = {
        "black": (50, 49, 48),
        "shadow": (27, 26, 26),
        "teal": (44, 144, 139),
        "highlight": (53, 153, 148),
        "glass": (67, 88, 86),
        "interior": (67, 88, 86),
        "shelf": (99, 112, 109),
        "metal": (36, 39, 38),
    }
    factors = {
        "black": 1.15,
        "shadow": 1.0,
        "teal": 1.12,
        "highlight": 1.0,
        "glass": 1.3,
        "interior": 1.0,
        "shelf": 1.15,
        "metal": 1.0,
    }
    return {
        name: tuple(
            min(255, round(channel * factors[name]))
            for channel in min(
                pixels, key=lambda p: sum((p[i] - color[i]) ** 2 for i in range(3))
            )
        )
        for name, color in targets.items()
    }


def side_art(source, values, name, x0=-0.40, x1=0.40, y=0.415, z0=0.12, z1=1.84):
    image = Image.new("RGBA", (96, 192), (50, 49, 48, 255))
    for py in range(image.height):
        for px in range(image.width):
            x = (x0 + (px + 0.5) / image.width * (x1 - x0)) * DEPTH_SCALE
            z = z1 - (py + 0.5) / image.height * (z1 - z0)
            if name.endswith("_18"):
                world_x, world_y = y * WIDTH_SCALE, x
            else:
                world_x, world_y = x, y * WIDTH_SCALE
            screen_x = 64 + 64 * (world_x - world_y)
            screen_y = 224 + 32 * (world_x + world_y) - CAMERA_SLOPE * z
            ix = round(screen_x - values[4] - 0.5)
            iy = round(screen_y - values[5] - 0.5)
            if 0 <= ix < source.width and 0 <= iy < source.height:
                pixel = source.getpixel((ix, iy))
                if pixel[3] >= 128:
                    image.putpixel((px, py), pixel)
    return image


def pane_art(source, values, name, y0, y1, x=0.441, z0=0.2425, z1=1.7975):
    image = Image.new("RGBA", (64, 160), (67, 88, 86, 255))
    for py in range(image.height):
        for px in range(image.width):
            y = (y0 + (px + 0.5) / image.width * (y1 - y0)) * WIDTH_SCALE
            z = z1 - (py + 0.5) / image.height * (z1 - z0)
            if name.endswith("_18"):
                world_x, world_y = y, x * DEPTH_SCALE
            else:
                world_x, world_y = x * DEPTH_SCALE, y
            screen_x = 64 + 64 * (world_x - world_y)
            screen_y = 224 + 32 * (world_x + world_y) - CAMERA_SLOPE * z
            ix = round(screen_x - values[4] - 0.5)
            iy = round(screen_y - values[5] - 0.5)
            if 0 <= ix < source.width and 0 <= iy < source.height:
                pixel = source.getpixel((ix, iy))
                handle_x = (
                    (28 <= ix <= 43) if name.endswith("_18") else (64 <= ix <= 79)
                )
                handle_color = (
                    pixel[1] - pixel[0] >= 30 and pixel[2] - pixel[0] >= 25
                ) or max(pixel[:3]) < 55
                if pixel[3] >= 128 and not (
                    handle_x and 124 <= iy <= 149 and handle_color
                ):
                    image.putpixel(
                        (px, py),
                        tuple(min(255, round(channel * 1.25)) for channel in pixel[:3])
                        + (255,),
                    )
    return image


class Builder:
    def __init__(self, name, source, values, images):
        self.name = name
        self.mesh = Mesh()
        self.materials = {}
        for label, color in palette(source).items():
            key = PREFIX + name + "_" + label
            self.materials[label] = key
            alpha = 112 if label == "glass" else 255
            images.setdefault(key, field(color, alpha))
        self.materials["sideart"] = PREFIX + name + "_sideart"
        images.setdefault(self.materials["sideart"], side_art(source, values, name))
        self.pane_images = images
        self.source = source
        self.values = values

    def pane_material(self, y0, y1, z0, z1):
        label = "glass_left" if y1 < 0 else "glass_right"
        key = PREFIX + self.name + "_" + label
        self.materials[label] = key
        self.materials[key] = key
        self.pane_images.setdefault(
            key, pane_art(self.source, self.values, self.name, y0, y1, z0=z0, z1=z1)
        )
        return key

    def face(self, mesh, points, material, uv=None):
        points = [(x * DEPTH_SCALE, y * WIDTH_SCALE, z) for x, y, z in points]
        mesh.face(points, self.materials[material], uv)

    def add(self, part):
        if edge_errors(part):
            raise ValueError("component has inconsistent directed edge pairs")
        signed = volume(part)
        if abs(signed) < 1e-9:
            raise ValueError("component has zero volume")
        if signed < 0:
            part.faces = [
                (list(reversed(points)), material, list(reversed(uv)))
                for points, material, uv in part.faces
            ]
        self.mesh.add(part)

    def box(self, center, size, material, side_art=False, front_art=None):
        x, y, z = center
        dx, dy, dz = size
        x0, x1 = x - dx / 2, x + dx / 2
        y0, y1 = y - dy / 2, y + dy / 2
        z0, z1 = z - dz / 2, z + dz / 2
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        faces = (
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        )
        part = Mesh()
        for index, points in enumerate(faces):
            if side_art and index == 3:
                self.face(part, points, "sideart", ((0, 1), (0, 0), (1, 0), (1, 1)))
            elif front_art is not None and index == 5:
                self.face(part, points, front_art, ((0, 1), (1, 1), (1, 0), (0, 0)))
            else:
                self.face(part, points, material)
        self.add(part)

    def beam(self, start, end, radius, material, sides=7):
        axis = tuple(end[i] - start[i] for i in range(3))
        length = math.sqrt(sum(value * value for value in axis))
        if length < 1e-8:
            return
        direction = tuple(value / length for value in axis)
        reference = (1, 0, 0) if abs(direction[0]) < 0.85 else (0, 1, 0)
        side = (
            direction[1] * reference[2] - direction[2] * reference[1],
            direction[2] * reference[0] - direction[0] * reference[2],
            direction[0] * reference[1] - direction[1] * reference[0],
        )
        norm = math.sqrt(sum(value * value for value in side))
        side = tuple(value / norm for value in side)
        depth = (
            direction[1] * side[2] - direction[2] * side[1],
            direction[2] * side[0] - direction[0] * side[2],
            direction[0] * side[1] - direction[1] * side[0],
        )
        rings = []
        for point in (start, end):
            rings.append(
                [
                    tuple(
                        point[k]
                        + radius
                        * (
                            side[k] * math.cos(i * TAU / sides)
                            + depth[k] * math.sin(i * TAU / sides)
                        )
                        for k in range(3)
                    )
                    for i in range(sides)
                ]
            )
        part = Mesh()
        for i in range(sides):
            j = (i + 1) % sides
            self.face(
                part, [rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material
            )
            self.face(part, [start, rings[0][j], rings[0][i]], material)
            self.face(part, [end, rings[1][i], rings[1][j]], material)
        self.add(part)


def build(b):
    # Dark cabinet carcass: back, paired side walls, structural floor and crown shelf.
    b.box((-0.385, 0, 0.98), (0.07, 0.74, 1.72), "black")
    b.box((-0.335, 0, 0.98), (0.018, 0.67, 1.60), "interior")
    b.box((0, -0.375, 0.98), (0.78, 0.07, 1.72), "black")
    b.box((0, 0.375, 0.98), (0.78, 0.07, 1.72), "black", side_art=True)
    b.box((0, 0, 0.16), (0.78, 0.70, 0.08), "shadow")
    b.box((0, 0, 1.82), (0.82, 0.78, 0.07), "black")

    # Floor plinth, teal crown and matching front lip follow the source silhouette.
    b.box((0, 0, 0.08), (0.88, 0.84, 0.16), "shadow")
    for x in (-0.22, 0, 0.22):
        b.box((x, 0.423, 0.14), (0.10, 0.015, 0.025), "teal")
    b.box((0, 0, 1.88), (0.91, 0.87, 0.06), "teal")
    b.box((0.414, 0, 1.805), (0.026, 0.76, 0.042), "highlight")

    # Two interior shelves and their short side supports are real, supported boards.
    shelf_z, shelf_depth = 0.98, 0.50
    b.box((-0.04, 0, shelf_z), (shelf_depth, 0.62, 0.028), "shelf")
    for y in (-0.32, 0.32):
        b.box((-0.04, y, shelf_z - 0.031), (shelf_depth, 0.060, 0.035), "shadow")
    # Front sliding doors have finite tinted glazing, dark seals and cyan edge rails.
    door_z = 1.02
    door_h = 1.61
    for lo, hi in ((-0.355, -0.008), (0.008, 0.355)):
        center = (lo + hi) / 2
        width = hi - lo
        for y in (lo + 0.016, hi - 0.016):
            b.box((0.415, y, door_z), (0.050, 0.041, 1.762), "shadow")
        for z in (door_z - 0.789, door_z + 0.787):
            b.box((0.421, center, z), (0.047, width + 0.002, 0.054), "shadow")
        pane_y0, pane_y1 = lo + 0.0275, hi - 0.0275
        pane_z0, pane_z1 = door_z - (door_h - 0.055) / 2, door_z + (door_h - 0.055) / 2
        b.box(
            (0.436, center, door_z),
            (0.023, width - 0.050, door_h - 0.055),
            "glass",
            front_art=b.pane_material(pane_y0, pane_y1, pane_z0, pane_z1),
        )
        for y in (lo + 0.012, hi - 0.012):
            if abs(y) < 0.03:
                continue
            b.box((0.444, y, door_z), (0.022, 0.023, door_h + 0.006), "teal")
        for z in (door_z - door_h / 2, door_z + door_h / 2):
            b.box((0.444, center, z), (0.024, width - 0.016, 0.037), "teal")

    b.box((0.433, 0, door_z), (0.041, 0.031, 1.760), "teal")

    # Paired center pulls and mounting plates join the sliding leaves at the meeting stile.
    for y in (-0.021, 0.021):
        b.box((0.454, y, 0.99), (0.024, 0.022, 0.19), "shadow")
        b.box((0.474, y, 0.99), (0.020, 0.014, 0.16), "metal")
        b.beam((0.482, y, 0.91), (0.482, y, 1.07), 0.010, "highlight", 7)

    # Front jambs and bottom/top cross rails keep the glazing in its actual frame.
    for y in (-0.385, 0.385):
        b.box((0.421, y, 1.02), (0.055, 0.036, 1.73), "shadow")
    for z in (0.155, 1.865):
        b.box((0.421, 0, z), (0.055, 0.78, 0.040), "shadow")

    if b.mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {b.mesh.triangles()}")


def fit_source(mesh, image, values):
    left, top, right, bottom = component_bbox(image)
    target = (values[4] + left, values[5] + top, values[4] + right, values[5] + bottom)
    vertices = [point for points, _, _ in mesh.faces for point in points]
    px = [64 + 64 * (point[0] - point[1]) for point in vertices]
    py = [
        224 + 32 * (point[0] + point[1]) - CAMERA_SLOPE * point[2] for point in vertices
    ]
    sx = (target[2] - target[0]) / (max(px) - min(px)) * 0.985
    sy = (target[3] - target[1]) / (max(py) - min(py)) * 0.985
    dx = (target[0] + target[2]) / 2 - (64 + sx * ((min(px) + max(px)) / 2 - 64))
    dy = (target[1] + target[3]) / 2 - (224 + sy * ((min(py) + max(py)) / 2 - 224))
    dd, ds = dx / 64, dy / 32
    adjusted = []
    for points, material, uv in mesh.faces:
        fitted = []
        for x, y, z in points:
            d = (x - y) * sx + dd
            s = (x + y) * sy + ds
            fitted.append(((s + d) / 2, (s - d) / 2, z * sy))
        adjusted.append((fitted, material, uv))
    mesh.faces = adjusted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("both VSW wardrobe source facings are required")
    builder = Builder(name, image, values, images)
    build(builder)
    if name.endswith("_18"):
        builder.mesh.faces = [
            (
                [(point[1], point[0], point[2]) for point in reversed(points)],
                material,
                list(reversed(uv)),
            )
            for points, material, uv in builder.mesh.faces
        ]
    fit_source(builder.mesh, image, values)
    return (
        builder.mesh,
        "Floor-supported Ro-Miku VSW wardrobe with source-art side emblem, twin framed tinted-glass doors, central paired pulls and one source-visible interior shelf.",
    )
