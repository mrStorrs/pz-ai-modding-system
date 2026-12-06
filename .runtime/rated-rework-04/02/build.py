"""Build the two-tile Raccoon City display rack and its four facing pieces."""

import json
from math import cos, sin, tau
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Atlas, Mesh
import source_fit
from source_assets import texturepack

PACK = "cjsRaccoonCity3DModels"
NAMES = tuple(f"shisan_resident_{i}" for i in range(4, 8))
PLACEMENT = ((0, 0, 0), (0, 1, 0), (270, 0, 1), (270, 0, 0))
FRAME = {
    "outer": 0.465,
    "base_back": -0.43,
    "base_front": -0.12,
    "top_back": -0.423,
    "top_front": -0.218,
    "height": 1.355,
    "base_height": 0.10,
    "rail": 0.044,
    "cheek": 0.052,
}


def checked_source(group, filename):
    coverage = json.loads((ROOT / PACK / "coverage.json").read_text())
    entry = next(
        item for item in coverage[group] if Path(item["path"]).name == filename
    )
    path = Path(entry["path"])
    if sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"Source atlas or tile catalogue changed: {path}")
    return path


def references():
    art = texturepack(checked_source("source_packs", "shisantiles.pack"), set(NAMES))
    return {name: art[name] for name in NAMES}


def finishes(art):
    # Sample visible pixels within the broad outer end board of the E facing.
    crop = np.asarray(art[NAMES[2]][1].crop((10, 160, 18, 218)))
    wood = np.median(crop[crop[..., 3] > 200, :3], axis=0)
    palette = {
        "oak": wood * 1.13,
        "cut": wood * 1.65,
        "plinth": wood * 0.94,
        "slot": wood * 0.72,
        "rail": wood * 1.24,
        "dark_iron": (59, 61, 54),
        "silver": (131, 145, 147),
        "edge": (136, 140, 126),
        "patina": (77, 72, 53),
        "rust": (115, 76, 58),
        "shaft": (83, 55, 35),
        "black": (22, 23, 21),
        "ivory": (163, 159, 122),
        "oxide": (134, 108, 70),
        "leather": (89, 70, 48),
    }
    images = {}
    for i, (key, color) in enumerate(palette.items()):
        timber = i < 5
        rows, cols = (96, 40) if timber else (64, 24)
        rng = np.random.default_rng(974 + i)
        y, x = np.mgrid[0:rows, 0:cols].astype(float)
        grain = (
            (
                0.10 * np.sin(x * 1.16 + 0.51 * np.sin(y / 22))
                + 0.05 * np.sin(x * 2.91 + y * 0.043)
            )
            if timber
            else 0.05 * np.sin(x * 1.1 + y * 0.15)
        )
        stain = -0.27 * np.exp(
            -(((x - cols * 0.67) / (cols * 0.29)) ** 2)
            - ((y - rows * 0.63) / (rows * 0.41)) ** 2
        )
        scuff = (
            0.23
            * np.exp(-(((x - cols * 0.12) / (cols * 0.11)) ** 2))
            * (0.5 + 0.5 * np.sin(y * 0.39))
        )
        value = 1 + grain + stain + scuff + rng.normal(0, 0.065, x.shape)
        rgb = np.clip(value[..., None] * color, 0, 255).astype("uint8")
        images[key] = Image.fromarray(rgb).convert("RGBA")
    for key, core, band, count, tilt, strength in (
        ("twisted", "silver", "dark_iron", 12, 1.0, 0.86),
        ("lacquer", "black", "silver", 8, 0.11, 0.96),
        ("pitted", "shaft", "oxide", 11, 0.88, 0.50),
        ("wrapped", "shaft", "leather", 9, 0.74, 0.73),
    ):
        width, height = 32, 128
        base = np.asarray(images[core].resize((width, height))).copy()
        strip = np.asarray(images[band].resize((width, height)))
        y, x = np.mgrid[0:height, 0:width]
        t = y / height
        phase = (t * count + x / width * tilt) % 1
        mask = phase < (0.23 + 0.065 * np.sin(17 * t + x / 8))
        if key == "lacquer":
            mask &= (t < 0.14) | ((t > 0.45) & (t < 0.53)) | (t > 0.89)
        base[mask] = np.rint(
            base[mask] * (1 - strength) + strip[mask] * strength
        ).astype("uint8")
        images[key] = Image.fromarray(base)
    return images


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangulate(loop):
    remaining = list(range(len(loop)))
    while len(remaining) > 3:
        for k, b in enumerate(remaining):
            a, c = remaining[k - 1], remaining[(k + 1) % len(remaining)]
            p, q, r = loop[a], loop[b], loop[c]
            if cross(p, q, r) <= 1e-10:
                continue
            if any(
                min(cross(p, q, loop[j]), cross(q, r, loop[j]), cross(r, p, loop[j]))
                >= -1e-10
                for j in remaining
                if j not in (a, b, c)
            ):
                continue
            yield a, b, c
            remaining.pop(k)
            break
        else:
            raise ValueError(f"Invalid display profile: {loop}")
    yield tuple(remaining)


def solid(mesh, outline, depth, axis, face, edge):
    """Extrude a closed profile in its own construction plane."""
    loop = list(outline)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1]))
    if area < 0:
        loop.reverse()
    if axis == "x":
        points = lambda a, b, c: (c, a, b)
        low, high = depth
    else:
        points = lambda a, b, c: (a, c, b)
        high, low = depth
    back = [points(a, b, low) for a, b in loop]
    front = [points(a, b, high) for a, b in loop]
    u0, v0 = map(min, zip(*loop))
    u1, v1 = map(max, zip(*loop))
    uv = [((u - u0) / (u1 - u0), (v1 - v) / (v1 - v0)) for u, v in loop]
    for triangle in triangulate(loop):
        for ring, ids in ((front, triangle), (back, triangle[::-1])):
            mesh.face([ring[i] for i in ids], face, [uv[i] for i in ids])
    for i in range(len(loop)):
        j = (i + 1) % len(loop)
        mesh.face(
            [back[i], back[j], front[j], front[i]],
            edge,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )


def timber(mesh, x0, x1, y0, y1, z0, z1, key, top=None):
    block = Mesh()
    block.box(x0, x1, y0, y1, z0, z1, key)
    for i, (p, _, _) in enumerate(block.faces):
        # Put the long grain along each rail, slat, or base's long axis.
        u, v = (1, 0) if i < 2 else ((2, 0) if i < 4 else (2, 1))
        a, b = min(q[u] for q in p), max(q[u] for q in p)
        c, d = min(q[v] for q in p), max(q[v] for q in p)
        mesh.face(
            p,
            top if i == 1 and top else key,
            [((q[u] - a) / (b - a), (d - q[v]) / (d - c)) for q in p],
        )


def frame(mesh, half, p):
    left, right = (-p["outer"], 0.49995) if half == 0 else (0.50005, 1 + p["outer"])
    back, front, z, t = p["base_back"], p["base_front"], p["height"], p["rail"]
    lip = p["base_height"]
    tb, tf = p["top_back"], p["top_front"]
    cheek = p["cheek"]
    low, high = (left, left + cheek) if half == 0 else (right - cheek, right)
    solid(
        mesh, [(back, 0), (front, 0), (tf, z), (tb, z)], (low, high), "x", "oak", "cut"
    )
    inside0 = left + cheek - 0.006 if half == 0 else left
    inside1 = right if half == 0 else right - cheek + 0.006
    timber(
        mesh, inside0, inside1, back + 0.014, front - 0.008, 0, lip, "plinth", "slot"
    )
    timber(
        mesh,
        inside0,
        inside1,
        front - 0.027,
        front,
        lip * 0.42,
        lip * 1.20,
        "rail",
        "cut",
    )
    timber(
        mesh,
        inside0,
        inside1,
        back + 0.003,
        back + 0.050,
        lip * 0.50,
        lip * 1.10,
        "rail",
        "cut",
    )
    timber(mesh, inside0, inside1, tf - t, tf, z - t, z, "rail", "cut")
    timber(mesh, inside0, inside1, tb, tb + t, z - t, z, "rail", "cut")
    timber(
        mesh,
        inside0,
        inside1,
        back + 0.013,
        back + 0.046,
        z - 0.50,
        z - 0.41,
        "oak",
        "rail",
    )
    for x in (
        (-0.27, -0.105, 0.08, 0.24, 0.39)
        if half == 0
        else (0.62, 0.80, 0.97, 1.14, 1.32)
    ):
        timber(
            mesh,
            x - 0.018,
            x + 0.018,
            back + 0.031,
            front - 0.012,
            lip - 0.005,
            lip + 0.018,
            "rail",
            "cut",
        )
        timber(
            mesh,
            x - 0.013,
            x + 0.013,
            tb + t - 0.004,
            tf - t + 0.004,
            z - t,
            z - 0.007,
            "rail",
            "cut",
        )


def rod(mesh, origin, end, radius, mat):
    mesh.segment(origin, end, radius, mat, sides=6)


def shaft(mesh, x, y, z0, z1, radius, mat):
    sides = 8
    rings = [
        [
            (x + rad * cos(i * tau / sides), y + rad * sin(i * tau / sides), z)
            for i in range(sides)
        ]
        for rad, z in ((radius * 1.16, z0), (radius, z1))
    ]
    bottom, top = rings
    mesh.face(bottom[::-1], mat)
    mesh.face(top, mat)
    for i in range(sides):
        j = (i + 1) % sides
        a, b = i / sides, (i + 1) / sides
        mesh.face(
            [bottom[i], bottom[j], top[j], top[i]],
            mat,
            [(a, 1), (b, 1), (b, 0), (a, 0)],
        )


def plaque(mesh, x, y, width, height, origin, profile, face, edge, thickness, turn=0):
    outline = [(width * a, origin + height * b) for a, b in profile]
    panel = Mesh()
    solid(panel, outline, (-thickness / 2, thickness / 2), "y", face, edge)
    mesh.add(panel.transformed(turn, dx=x, dy=y))


SPIKE = ((-0.40, 0), (0.39, 0), (0.46, 0.38), (0.07, 1), (-0.36, 0.43))
PADDLE = (
    (-0.21, 0),
    (0.33, 0.02),
    (0.50, 0.18),
    (0.37, 0.57),
    (0.26, 0.81),
    (0.17, 1),
    (-0.11, 0.98),
    (-0.23, 0.65),
    (-0.49, 0.22),
)
CRESCENT = (
    (-0.23, 0),
    (-0.41, 0.20),
    (-0.47, 0.58),
    (-0.22, 0.90),
    (0.02, 0.81),
    (0.16, 0.55),
    (0.42, 0.71),
    (0.48, 1),
    (0.54, 0.84),
    (0.49, 0.54),
    (0.31, 0.36),
    (0.02, 0.35),
    (-0.12, 0.17),
    (-0.08, 0),
)
RUSTED = (
    (-0.36, 0.03),
    (-0.43, 0.25),
    (-0.56, 0.54),
    (-0.45, 0.91),
    (-0.18, 1),
    (0.30, 0.93),
    (0.47, 0.94),
    (0.45, 0.70),
    (0.31, 0.53),
    (0.45, 0.42),
    (0.18, 0.18),
    (0.10, 0),
)
HOOK = (
    (-0.48, 0),
    (-0.50, 0.22),
    (-0.19, 0.41),
    (0.21, 0.49),
    (0.36, 0.76),
    (0.45, 1),
    (0.53, 0.87),
    (0.43, 0.42),
    (0.14, 0.15),
    (-0.14, 0.08),
)
WING = (
    (-0.53, 0.41),
    (-0.26, 0.31),
    (0.20, 0.37),
    (0.52, 0.63),
    (0.48, 0.85),
    (0.11, 0.67),
    (-0.24, 0.66),
    (-0.45, 0.54),
)


def display(mesh, half, p):
    floor = p["base_height"] - 0.004
    u = float(half)
    # Both source halves end in the tall rust-streaked narrow upright.
    shaft(mesh, u + 0.29, -0.29, floor, 2.14, 0.021, "pitted")
    plaque(mesh, u + 0.29, -0.29, 0.057, 0.50, 2.13, SPIKE, "silver", "rust", 0.025)
    shaft(mesh, u + 0.145, -0.31, floor, 2.03, 0.022, "lacquer")
    plaque(mesh, u + 0.145, -0.31, 0.090, 0.18, 1.93, PADDLE, "ivory", "oxide", 0.041)
    plaque(
        mesh,
        u + 0.24,
        -0.35,
        0.45,
        0.36,
        1.43,
        WING,
        "silver" if half else "rust",
        "edge",
        0.045,
    )
    if half == 0:
        shaft(mesh, -0.173, -0.28, floor, 1.80, 0.031, "twisted")
        plaque(
            mesh,
            -0.174,
            -0.28,
            0.49,
            0.61,
            1.38,
            CRESCENT,
            "dark_iron",
            "patina",
            0.055,
        )
        plaque(
            mesh, -0.025, -0.24, 0.22, 1.57, floor, PADDLE, "patina", "dark_iron", 0.050
        )
        for i in range(5):
            x = -0.282 + i * 0.044
            y = -0.26 - i * 0.012
            tip_z = 1.92 + i * 0.043
            rod(
                mesh,
                (x, y, 1.74),
                (x - 0.043, y - 0.014, tip_z - 0.10),
                0.012,
                "dark_iron",
            )
            rod(
                mesh,
                (x - 0.043, y - 0.014, tip_z - 0.10),
                (x - 0.096, y - 0.044, tip_z),
                0.009,
                "silver",
            )
        # This broad antique sits crosswise just inside the first tile's inner end.
        shaft(mesh, 0.405, -0.205, floor, 1.83, 0.020, "shaft")
        plaque(
            mesh, 0.405, -0.205, 0.35, 0.53, 1.52, RUSTED, "rust", "patina", 0.044, 48
        )
        rod(mesh, (-0.174, -0.312, 1.757), (-0.174, -0.250, 1.757), 0.045, "oxide")
    else:
        plaque(mesh, 0.776, -0.23, 0.24, 1.57, floor, PADDLE, "rust", "leather", 0.06)
        plaque(mesh, 0.840, -0.19, 0.34, 0.65, 1.47, RUSTED, "rust", "edge", 0.069)
        shaft(mesh, 0.921, -0.245, floor, 1.80, 0.029, "wrapped")
        plaque(mesh, 0.968, -0.23, 0.34, 0.51, 1.40, HOOK, "dark_iron", "silver", 0.068)
        plaque(mesh, 0.89, -0.178, 0.36, 0.35, 1.45, WING, "patina", "oxide", 0.050)
        plaque(mesh, 0.83, -0.28, 0.28, 0.58, 1.50, HOOK, "black", "oxide", 0.042)
        plaque(
            mesh,
            0.651,
            -0.255,
            0.38,
            0.44,
            1.41,
            WING,
            "dark_iron",
            "oxide",
            0.050,
            -38,
        )
        rod(mesh, (0.83, -0.323, 1.65), (0.83, -0.21, 1.65), 0.054, "oxide")
    for x, y in ((u + 0.29, -0.29), (u + 0.145, -0.31)):
        timber(
            mesh,
            x - 0.027,
            x + 0.027,
            p["top_back"] + 0.030,
            p["top_front"] - 0.026,
            p["height"] - 0.066,
            p["height"] - 0.031,
            "slot",
        )


def piece(half, parameters=FRAME):
    mesh = Mesh()
    frame(mesh, half, parameters)
    display(mesh, half, parameters)
    return mesh


def oriented(pieces, index):
    degrees, gx, gy = PLACEMENT[index]
    half = index % 2
    return pieces[half].transformed(degrees, dx=-gx, dy=(1 if degrees else 0) - gy)


def padded_art(art):
    values, image = art
    return (*values[:4], values[4] + 64, values[5] + 64, 256, 384), image


def padded_obj(path):
    # Double the scorer's canvas and preserve exactly the original pixel scale.
    obj = source_fit.ObjMesh(path, scale=0.5, dz=80 / source_fit.K)
    for points, _ in obj.faces:
        assert all(
            0 <= x < 256 and 0 <= y < 384
            for x, y in (
                source_fit.project(point, (0,) * 6 + (256, 384)) for point in points
            )
        ), path
    return obj


def build():
    art = references()
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    atlas = Atlas(finishes(art), width=256, gutter=8)
    atlas.image.save(assets / "placeables.png")
    (assets / "placeables.mtl").write_text(
        "newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd placeables.png\n"
    )
    manifest = [
        "id=raccoon-knife-shelf-review",
        "name=Raccoon Knife Shelf Review",
        "format=1",
    ]
    pieces = [piece(half) for half in range(2)]
    report = {}
    for index, (name, (values, im)) in enumerate(art.items()):
        obj = assets / f"{name}.obj"
        oriented(pieces, index).write(obj, atlas)
        manifest.extend((f"model.{name}={obj.name}", f"bind.{name}={name},0,0,0,0,1"))
        actual = padded_obj(obj)
        values, im = padded_art((values, im))
        report[name] = source_fit.score(actual, values, im)
        report[name]["triangles"] = oriented(pieces, index).triangles()
        old = ROOT / PACK / "42.22/media/models" / obj.name
        report[name]["before"] = source_fit.score(padded_obj(old), values, im)
        source_fit.overlay(actual, values, im, HERE / "fit" / f"{name}.png", zoom=2)
    (assets / "package.properties").write_text("\n".join(manifest) + "\n")
    (HERE / "fit.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build()
