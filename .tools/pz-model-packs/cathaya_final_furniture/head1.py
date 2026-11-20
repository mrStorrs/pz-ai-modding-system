"""Rounded, source-painted Cathaya head floor models."""

import hashlib
import json
import math
from collections import Counter

from PIL import Image, ImageFilter

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_30", "cathaya_furniture_03_31"}
PREFIX = "cathaya_head1_"
VALUES = {
    "cathaya_furniture_03_30": (368, 210, 22, 21, 53, 206, 128, 256),
    "cathaya_furniture_03_31": (392, 210, 22, 21, 51, 206, 128, 256),
}
HASHES = {
    "cathaya_furniture_03_30": "c511f34bba555604b085ebf272e8e75b5704eb779a95d71de8b2efc0ece16f4a",
    "cathaya_furniture_03_31": "418398fcd156cbbc1caac0ddee0fdaaf85bfdbdb00c59c52ba9a11c6bd837439",
}
PROPS = {
    "cathaya_furniture_03_30": {
        "CustomName": "1",
        "Facing": "S",
        "GroupName": "head",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
    "cathaya_furniture_03_31": {
        "CustomName": "1",
        "Facing": "E",
        "GroupName": "head",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
}
PIXEL_HEIGHT = 78.383666
SEGMENTS = 24
PROFILE = (
    (0.000, 0.012, 0.015, 0.075, -0.027, 0.031),
    (0.012, 0.026, 0.032, 0.082, -0.018, 0.021),
    (0.036, 0.040, 0.050, 0.060, -0.009, 0.010),
    (0.074, 0.080, 0.092, 0.032, -0.003, 0.004),
    (0.119, 0.107, 0.129, 0.006, 0.000, 0.000),
    (0.164, 0.103, 0.124, 0.000, 0.000, 0.000),
    (0.198, 0.084, 0.101, -0.003, 0.000, 0.000),
    (0.221, 0.045, 0.055, -0.005, 0.000, 0.000),
    (0.232, 0.008, 0.012, -0.006, 0.000, 0.000),
)
TOP_Z = 0.236
RING_SCALE = 1.04
HEIGHT_SCALE = 0.94


def source_canvas(values, image):
    canvas = Image.new("RGBA", (values[-2], values[-1]))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def median_rgb(image, predicate):
    pixels = [p[:3] for p in image.getdata() if p[3] > 160 and predicate(p)]
    if not pixels:
        pixels = [p[:3] for p in image.getdata() if p[3] > 160]
    return tuple(sorted(channel)[len(pixels) // 2] for channel in zip(*pixels))


def face_masks(canvas):
    hair, skin, blood = (
        Image.new("L", canvas.size),
        Image.new("L", canvas.size),
        Image.new("L", canvas.size),
    )
    src, ha, sk, bl = canvas.load(), hair.load(), skin.load(), blood.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a < 32:
                continue
            ha[x, y] = 255 if max(r, g, b) < 72 else 0
            sk[x, y] = (
                255
                if r > 145 and g > 110 and b > 45 and r - g < 75 and g - b > 12
                else 0
            )
            bl[x, y] = 255 if r > 55 and r > g * 1.28 and g > b * 1.12 else 0
    return tuple(
        mask.filter(ImageFilter.GaussianBlur(1.25)) for mask in (hair, skin, blood)
    )


def projection(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - PIXEL_HEIGHT * z


def profile_point(lat, forward, z, cx, cy, facing):
    if facing == "S":
        return cx + lat, cy + forward, z
    return cx + forward, cy - lat, z


def sample_mask(mask, u, v):
    x = min(mask.width - 1, max(0, int(round(u))))
    y = min(mask.height - 1, max(0, int(round(v))))
    return mask.getpixel((x, y)) / 255


def surface_key(face_normal, facing, art_key, hair_key, stump_key):
    front_axis = (0.0, 1.0, 0.0) if facing == "S" else (1.0, 0.0, 0.0)
    if sum(face_normal[i] * front_axis[i] for i in range(3)) > 0.12:
        return art_key
    if face_normal[2] < -0.75:
        return stump_key
    return hair_key


def normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(c * c for c in n))
    if length < 1e-12:
        raise ValueError("Degenerate head surface triangle")
    return tuple(c / length for c in n)


def signed_volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def validate_closed(mesh):
    directed, triangles = Counter(), []
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            a, b = tuple(round(c, 7) for c in a), tuple(round(c, 7) for c in b)
            directed[a, b] += 1
        for i in range(1, len(points) - 1):
            triangles.append(
                tuple(
                    sorted(
                        tuple(round(c, 7) for c in p)
                        for p in (points[0], points[i], points[i + 1])
                    )
                )
            )
    undirected = Counter(tuple(sorted(edge)) for edge in directed)
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError(
            "Head shell has an open edge or inconsistent directed face pair"
        )
    if len(triangles) != len(set(triangles)) or signed_volume(mesh) <= 0:
        raise ValueError("Head shell has duplicate triangles or non-positive volume")


def anchor(values, facing):
    x0, y0, x1, y1 = values[4], values[5], values[4] + values[2], values[5] + values[3]
    u, v = (x0 + x1) / 2, (y0 + y1) / 2
    dx = (u - 64) / 64
    center_z = PROFILE[4][0] * HEIGHT_SCALE
    total_xy = (v - 224 + PIXEL_HEIGHT * center_z) / 32
    x, y = (total_xy + dx) / 2, (total_xy - dx) / 2
    center_offset = PROFILE[4][3] * RING_SCALE
    if facing == "S":
        y -= center_offset
    else:
        x -= center_offset
    return x, y


def skin_height(point, masks):
    u, v = projection(point)
    hair, skin, blood = (sample_mask(mask, u, v) for mask in masks)
    # The slight relief follows the sampled hairline and cheek, not a flat photo slab.
    relief = 0.0035 * hair + 0.0025 * skin - 0.0015 * blood
    return relief


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        tuple(values) != VALUES[name]
        or props != PROPS[name]
        or source_hash(values, image) != HASHES[name]
    ):
        raise ValueError(f"{name}: source metadata or artwork changed")
    if props.get("IsLow") != "" or props.get("Facing") not in ("S", "E"):
        raise ValueError(f"{name}: unsupported head placement or orientation")

    canvas = source_canvas(values, image)
    prefix = PREFIX + name + "_"
    art_key, hair_key, stump_key = prefix + "paint", PREFIX + "hair", PREFIX + "stump"
    hair_rgb = median_rgb(canvas, lambda p: max(p[0], p[1], p[2]) < 72)
    solid_canvas = canvas.copy()
    solid_pixels = solid_canvas.load()
    for py in range(solid_canvas.height):
        for px in range(solid_canvas.width):
            red, green, blue, alpha = solid_pixels[px, py]
            coverage = alpha / 255
            solid_pixels[px, py] = tuple(
                round(channel * coverage + hair * (1 - coverage))
                for channel, hair in zip((red, green, blue), hair_rgb)
            ) + (255,)
    images.setdefault(art_key, solid_canvas)
    blood_rgb = median_rgb(
        canvas, lambda p: p[0] > 55 and p[0] > p[1] * 1.28 and p[1] > p[2] * 1.12
    )
    images.setdefault(hair_key, Image.new("RGBA", (8, 8), hair_rgb + (255,)))
    images.setdefault(stump_key, Image.new("RGBA", (8, 8), blood_rgb + (255,)))
    masks = face_masks(canvas)
    cx, cy = anchor(values, props["Facing"])

    rings = []
    for z, rlat, rforward, center_offset, lat_s, lat_e in PROFILE:
        ring = []
        for i in range(SEGMENTS):
            angle = i * math.tau / SEGMENTS
            lat_offset = lat_s if props["Facing"] == "S" else lat_e
            lat = RING_SCALE * (lat_offset + rlat * math.cos(angle))
            forward = RING_SCALE * (center_offset + rforward * math.sin(angle))
            point = profile_point(
                lat, forward, z * HEIGHT_SCALE, cx, cy, props["Facing"]
            )
            relief = skin_height(point, masks)
            # A shallow nose bridge provides head form at this source scale without inventing facial markings.
            nose = math.exp(-((lat / 0.018) ** 2 + ((z - 0.108) / 0.028) ** 2)) * max(
                0.0, math.sin(angle)
            )
            push = relief + 0.0045 * nose
            if props["Facing"] == "S":
                point = (point[0], point[1] + push, point[2])
            else:
                point = (point[0] + push, point[1], point[2])
            ring.append(point)
        rings.append(ring)

    mesh = Mesh()
    for row, next_row in zip(rings, rings[1:]):
        for i in range(SEGMENTS):
            j = (i + 1) % SEGMENTS
            points = [row[i], row[j], next_row[j], next_row[i]]
            n = normal(points[:3])
            key = surface_key(n, props["Facing"], art_key, hair_key, stump_key)
            uv = []
            for point in points:
                u, v = projection(point)
                uv.append(
                    (max(0.0, min(1.0, u / 128)), max(0.0, min(1.0, v / 256)))
                    if key == art_key
                    else (0.5, 0.5)
                )
            mesh.face(points, key, uv)

    bottom = rings[0]
    mesh.face(bottom[::-1], stump_key, [(0.5, 0.5)] * SEGMENTS)
    apex = profile_point(0, 0, TOP_Z * HEIGHT_SCALE, cx, cy, props["Facing"])
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        pts = [rings[-1][i], rings[-1][j], apex]
        n = normal(pts)
        key = surface_key(n, props["Facing"], art_key, hair_key, stump_key)
        uv = []
        for point in pts:
            u, v = projection(point)
            uv.append(
                (max(0.0, min(1.0, u / 128)), max(0.0, min(1.0, v / 256)))
                if key == art_key
                else (0.5, 0.5)
            )
        mesh.face(pts, key, uv)

    mesh.smooth({art_key, hair_key})
    validate_closed(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name}: exceeded 5000 triangle budget")
    if any(min(p[2] for p in face) < -1e-9 for face, _, _ in mesh.faces):
        raise ValueError("Head geometry extends below its floor support plane")
    if any(abs(p[2]) <= 1e-8 for p in bottom) is False:
        raise ValueError("Neck-stump base does not contact the floor")
    return (
        mesh,
        "Rounded hair-covered skull with tapered lower neck stump, source-mapped face and shallow cheek/nose relief; one closed grounded volume",
    )
