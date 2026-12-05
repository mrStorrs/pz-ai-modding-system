"""Source-matched Ro-Miku MA-VM01 vending machine."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from match_semantics import art_hash
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_furniture_light01_0", "robin_furniture_light01_2")
PREFIX = "estate_light_vending_vm01_"
EXPECTED = {
    "robin_furniture_light01_0": (
        "2a35320989f72c44b73616ec26cb16684fc2b731e2ac84abb14cfc026e52a88c",
        (501, 0, 105, 196, 5, 50, 128, 256),
    ),
    "robin_furniture_light01_2": (
        "f89fc5dd307310e49188923891b45b0ab04e0e37fb241df68c53a96e9a09cdc1",
        (608, 0, 105, 196, 16, 50, 128, 256),
    ),
}
EXPECTED_PROPERTIES = {
    "robin_furniture_light01_0": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "ContainerCapacity": "100",
        "CustomName": "Machine",
        "Facing": "E",
        "GroupName": "Ro-Miku MA-VM01",
        "IsLow": "",
        "IsMoveAble": "",
        "LightRadius": "1",
        "PickUpWeight": "10",
        "Surface": "74",
        "container": "shelves",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "solidtrans": "",
    },
    "robin_furniture_light01_2": {
        "BlocksPlacement": "",
        "CanBreak": "",
        "ContainerCapacity": "100",
        "CustomName": "Machine",
        "Facing": "S",
        "GroupName": "Ro-Miku MA-VM01",
        "IsLow": "",
        "IsMoveAble": "",
        "LightRadius": "1",
        "PickUpWeight": "10",
        "Surface": "74",
        "container": "shelves",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "solidtrans": "",
    },
}
CAMERA = np.array((0.6123724357, 0.6123724357, 0.5))
K = 78.383666
BOUNDS = (-0.4145, 0.1855, -0.4718, 0.4776, 0.0, 1.9)


def material(images, label, rgb, alpha=255, size=(8, 8)):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", size, tuple(rgb) + (alpha,))
    return key


def box(mesh, bounds, key):
    mesh.box(*bounds, key)


def rounded_prism(mesh, x0, x1, y0, y1, z0, z1, r, key):
    corners = [
        (x0 + r, y0 + r),
        (x1 - r, y0 + r),
        (x1 - r, y1 - r),
        (x0 + r, y1 - r),
    ]
    ring = []
    for (cx, cy), start in zip(corners, (math.pi, 1.5 * math.pi, 0, 0.5 * math.pi)):
        for i in range(3):
            a = start + math.pi / 2 * i / 2
            ring.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    low = [(x, y, z0) for x, y in ring]
    high = [(x, y, z1) for x, y in ring]
    mesh.face(low[::-1], key)
    mesh.face(high, key)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        mesh.face([low[i], low[j], high[j], high[i]], key)


def source_texture(name, values, image, images):
    key = PREFIX + "source_" + name.rsplit("_", 1)[1]
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (18, 19, 19, 255))
        canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        images[key] = canvas
    return key


def project_front(mesh, key, skip):
    out = Mesh()
    for points, mat, uv in mesh.faces:
        a = np.asarray(points[1]) - points[0]
        b = np.asarray(points[2]) - points[0]
        n = np.cross(a, b)
        length = float(np.linalg.norm(n))
        if length < 1e-10:
            raise ValueError("degenerate vending-machine face")
        n /= length
        if mat not in skip and float(n @ CAMERA) > 0.04:
            coords = []
            for x, y, z in points:
                px = 64 + 64 * (x - y)
                py = 224 + 32 * (x + y) - K * z
                coords.append(
                    (max(0, min(127, px - 0.5)) / 127, max(0, min(255, py - 0.5)) / 255)
                )
            out.face(points, key, coords)
        else:
            out.face(points, mat, uv)
    return out


TRAY_HEIGHTS = (0.354, 0.603, 0.852, 1.101, 1.350)


def build_e(images, glass):
    black = material(images, "charcoal", (24, 24, 25))
    side = material(images, "side", (30, 30, 31))
    teal = material(images, "teal", (24, 133, 134))
    dark_teal = material(images, "inside", (36, 70, 69))
    shelf = material(images, "shelf", (94, 115, 107))
    gold = material(images, "shelf_edge", (176, 156, 93))
    magenta = material(images, "magenta", (190, 28, 112))
    vent = material(images, "vent", (13, 14, 14))
    white = material(images, "button", (179, 201, 191))
    m = Mesh()
    x0, x1, y0, y1, _, z1 = BOUNDS

    # Six cabinet panels form an actual hollow housing; the front remains open around the glass and shelves.
    rounded_prism(m, x0, x1, y0, y1, 0, 0.18, 0.027, black)
    box(m, (x0, x0 + 0.042, y0 - 0.003, y1 + 0.003, 0.15, z1 - 0.035), side)
    box(m, (x0 - 0.003, x1, y0, y0 + 0.04, 0.15, z1 - 0.035), black)
    box(m, (x0 - 0.003, x1, y1 - 0.04, y1, 0.15, z1 - 0.035), black)
    box(m, (x0 + 0.018, x1 - 0.018, y0 + 0.025, y1 - 0.025, z1 - 0.06, z1), teal)
    box(m, (x0 + 0.03, x1 - 0.035, y0 + 0.035, y1 - 0.035, 0.15, 0.205), black)

    # Four framed display edges surround a real opening, with a closed, lightly tinted pane in front.
    ylo, yhi = -0.318, 0.365
    zlo, zhi = 0.335, 1.58
    box(m, (x1 - 0.03, x1 + 0.012, ylo - 0.045, ylo, zlo - 0.025, zhi + 0.035), teal)
    box(m, (x1 - 0.03, x1 + 0.012, yhi, yhi + 0.045, zlo - 0.025, zhi + 0.035), teal)
    box(m, (x1 - 0.03, x1 + 0.014, ylo - 0.045, yhi + 0.045, zhi, zhi + 0.066), teal)
    box(
        m,
        (x1 - 0.03, x1 + 0.014, ylo - 0.045, yhi + 0.045, zlo - 0.035, zlo + 0.005),
        teal,
    )
    box(m, (x1 - 0.012, x1 + 0.002, ylo, yhi, zlo, zhi), glass)
    # Dark inner back and continuous side liners provide genuine depth behind the viewing pane.
    box(m, (x0 + 0.035, x0 + 0.095, ylo - 0.005, yhi + 0.005, zlo, zhi), dark_teal)
    box(m, (x0 + 0.09, x1 - 0.04, ylo - 0.018, ylo + 0.005, zlo, zhi), dark_teal)
    box(m, (x0 + 0.09, x1 - 0.04, yhi - 0.005, yhi + 0.018, zlo, zhi), dark_teal)

    # Five product trays, with real lips and separate support rails at both sides.
    for z in TRAY_HEIGHTS:
        box(m, (x0 + 0.105, x1 - 0.029, ylo - 0.005, yhi + 0.005, z, z + 0.022), shelf)
        box(
            m,
            (x1 - 0.031, x1 - 0.016, ylo + 0.008, yhi - 0.008, z + 0.012, z + 0.035),
            dark_teal,
        )
        for y in (ylo + 0.015, yhi - 0.043):
            box(m, (x0 + 0.11, x1 - 0.075, y, y + 0.028, z - 0.008, z + 0.012), gold)
        for y in (-0.20, -0.06, 0.08, 0.22):
            box(m, (x1 - 0.029, x1 - 0.017, y, y + 0.018, z + 0.020, z + 0.036), gold)

    # Upper brand/control fascia and front key-selection pad.
    box(m, (x1 - 0.025, x1 + 0.018, ylo - 0.05, yhi + 0.05, 1.638, 1.755), black)
    box(m, (x1 - 0.004, x1 + 0.022, ylo - 0.045, yhi + 0.045, 1.683, 1.735), magenta)
    for i in range(8):
        y = ylo - 0.032 + i * 0.049
        box(
            m,
            (x1 + 0.022, x1 + 0.029, y, y + 0.023, 1.691, 1.727),
            teal if i % 2 else white,
        )
    # Keypad sits at the source-visible right edge of the display (negative Y in E view).
    box(m, (x1 - 0.034, x1 + 0.02, -0.447, -0.333, 0.755, 1.35), black)
    box(m, (x1 + 0.018, x1 + 0.026, -0.431, -0.349, 0.78, 1.32), teal)
    for row in range(8):
        for col in range(2):
            y = -0.421 + col * 0.042
            z = 0.805 + row * 0.061
            box(
                m,
                (x1 + 0.026, x1 + 0.034, y, y + 0.021, z, z + 0.025),
                magenta if (row + col) % 3 else white,
            )

    # Lower retrieval bay is recessed, with a shelf/floor and a projecting lip.
    box(m, (x1 - 0.024, x1 + 0.018, -0.29, 0.25, 0.225, 0.31), black)
    box(m, (x1 - 0.02, x1 + 0.035, -0.265, 0.225, 0.24, 0.27), dark_teal)
    box(m, (x1 - 0.01, x1 + 0.045, -0.29, 0.25, 0.205, 0.228), teal)
    box(m, (x1 + 0.012, x1 + 0.048, -0.29, 0.25, 0.27, 0.31), teal)

    # The source has a magenta lower pinstripe and dark air slots on both side panels.
    box(m, (x0, x1, y0, y1, 0.045, 0.065), magenta)
    for sign in (-1, 1):
        ya, yb = (y0 - 0.002, y0 + 0.006) if sign < 0 else (y1 - 0.006, y1 + 0.002)
        box(m, (x0 + 0.12, x1 - 0.09, ya, yb, 0.14, 0.38), black)
        for i in range(7):
            x = x0 + 0.145 + i * 0.051
            box(
                m,
                (
                    x,
                    x + 0.016,
                    ya - 0.001 if sign < 0 else yb - 0.001,
                    ya + 0.001 if sign < 0 else yb + 0.001,
                    0.17,
                    0.35,
                ),
                vent,
            )

    if m.triangles() > 5000:
        raise ValueError("vending machine triangle budget exceeded")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both exact vending-machine facings are required")
    if props != EXPECTED_PROPERTIES[name]:
        raise ValueError("Source properties changed: " + name)
    digest, expected_values = EXPECTED[name]
    if tuple(values) != expected_values or art_hash(values, image) != digest:
        raise ValueError("Approved vending-machine source changed: " + name)
    source_key = source_texture(name, values, image, images)
    glass = material(images, "glass", (90, 128, 123), 18, (16, 16))
    mesh = build_e(images, glass)
    if props["Facing"] == "S":
        mesh = mesh.transformed(90)
    mesh = project_front(
        mesh, source_key, {glass, PREFIX + "shelf", PREFIX + "shelf_edge"}
    )
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded: " + name)
    return (
        mesh,
        "Ro-Miku MA-VM01 vending cabinet with five supported product shelves behind a glass front, source-facing selection keypad, side mascot panels and lower retrieval bay.",
    )
