"""Eleven original KFC wall prints in finite beveled frames on the confirmed wall plane."""

from pathlib import Path
import sys, math
from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_kfc_" + str(i) for i in range(32, 36)}
PREFIX = "kfc_photo_wall_"
PAPER_DEPTH = -0.481
FRAME_BACK = -0.497
FRAME_FRONT = -0.476
WALL = -0.5
K = 78.383666
# Rectified coordinates retain the original wall collage's spacing and each printed field.
FRAMES = {
    "S": [
        (20, 53, 37, 77, 1.5),
        (38, 39, 62, 77, 2.0),
        (63, 49, 80, 76, 1.5),
        (82, 55, 103, 76, 1.7),
        (105, 57, 118, 76, 1.3),
        (28, 78, 52, 115, 2.0),
        (53, 78, 90, 118, 3.0),
        (91, 78, 118, 118, 2.1),
        (119, 87, 142, 118, 2.0),
        (80, 120, 102, 141, 1.3),
        (104, 120, 121, 146, 1.3),
    ],
    "E": [
        (18, 52, 35, 76, 1.4),
        (36, 38, 60, 76, 2.0),
        (61, 49, 78, 76, 1.5),
        (79, 54, 101, 75, 1.7),
        (103, 56, 117, 76, 1.3),
        (26, 77, 50, 114, 2.0),
        (51, 77, 89, 118, 3.0),
        (90, 77, 117, 118, 2.1),
        (118, 86, 140, 118, 2.0),
        (78, 119, 100, 140, 1.3),
        (102, 119, 119, 146, 1.3),
    ],
}
LABELS = (
    "blue OK",
    "checker composition",
    "color dots",
    "blue portrait",
    "red bud",
    "green bowl",
    "red poster",
    "lime portrait",
    "green graphic",
    "red glyph",
    "black text",
)


def materials(images, source_art):
    if PREFIX + "front_S_0" in images:
        return
    if not source_art or not NAMES.issubset(source_art):
        raise ValueError("Photo wall requires all4 original sprites")
    for facing in ("S", "E"):
        source = Image.new("RGBA", (384, 256))
        for index in range(32, 34) if facing == "S" else range(34, 36):
            name = "shisan_kfc_" + str(index)
            values, pixels = source_art[name]
            gx, gy = (index - 32, 0) if facing == "S" else (0, 35 - index)
            source.alpha_composite(
                pixels,
                (96 + values[4] + 64 * (gx - gy), 20 + values[5] + 32 * (gx + gy)),
            )
        depth = -0.48
        coeff = (
            (1, 0, 112 - 64 * depth, 0.5, 1, -10 + 32 * depth)
            if facing == "S"
            else (1, 0, 48 + 64 * depth, -0.5, 1, 70 + 32 * depth)
        )
        rect = source.transform(
            (160, 170), Image.Transform.AFFINE, coeff, Image.Resampling.BICUBIC
        )
        for i, (x0, y0, x1, y1, border) in enumerate(FRAMES[facing]):
            crop = rect.crop((x0, y0, x1, y1))
            swatches = []
            for y in range(crop.height):
                for x in range(crop.width):
                    r, g, b, a = crop.getpixel((x, y))
                    if (
                        min(x, y, crop.width - 1 - x, crop.height - 1 - y) <= border
                        and a >= 220
                        and r > g * 1.08
                        and g > b * 1.10
                        and g > 60
                    ):
                        swatches.append((r, g, b))
            if not swatches:
                raise ValueError("No original opaque frame paint: " + facing + str(i))
            paint = tuple(
                sorted(c[j] for c in swatches)[len(swatches) // 2] for j in range(3)
            )
            back = tuple(round(c * 0.65) for c in paint)
            # Only the known front crop carries imagery; no photo is continued across a hidden surface.
            crop.putdata(
                [
                    c[:3] + (255,) if c[3] >= 200 else paint + (255,)
                    for c in crop.getdata()
                ]
            )
            images[PREFIX + f"front_{facing}_{i}"] = crop
            images[PREFIX + f"wood_{facing}_{i}"] = Image.new(
                "RGBA", (4, 4), paint + (255,)
            )
            images[PREFIX + f"back_{facing}_{i}"] = Image.new(
                "RGBA", (4, 4), back + (255,)
            )
    images[PREFIX + "hanger"] = Image.new("RGBA", (4, 4), (66, 54, 39, 255))


def point(x, y, depth):
    return ((x - 48) / 64, depth, (230 - y) / K)


def clipped(mesh, nx, ny, limit):
    result = Mesh()
    for ps, ma, uv in mesh.faces:
        data = clean_polygon(clip_polygon(list(zip(ps, uv)), nx, ny, limit))
        if len(data) >= 3:
            result.face([p for p, t in data], ma, [t for p, t in data])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    facing = props["Facing"]
    mesh = Mesh()
    for i, (x0, y0, x1, y1, border) in enumerate(FRAMES[facing]):
        front = PREFIX + f"front_{facing}_{i}"
        wood = PREFIX + f"wood_{facing}_{i}"
        back = PREFIX + f"back_{facing}_{i}"

        def ring(inset, depth):
            return [
                point(x, y, depth)
                for x, y in (
                    (x0 + inset, y0 + inset),
                    (x1 - inset, y0 + inset),
                    (x1 - inset, y1 - inset),
                    (x0 + inset, y1 - inset),
                )
            ]

        outerback = ring(0.75, FRAME_BACK)
        outerfront = ring(0.30, FRAME_FRONT)
        innerfront = ring(border, FRAME_FRONT - 0.002)
        innerback = ring(border, FRAME_BACK)

        def tex(ps):
            return [
                ((p[0] * 64 + 48 - x0) / (x1 - x0), (230 - p[2] * K - y0) / (y1 - y0))
                for p in ps
            ]

        for j in range(4):
            k = (j + 1) % 4
            mesh.face(
                [outerback[j], outerback[k], outerfront[k], outerfront[j]],
                wood,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
            ps = [outerfront[j], outerfront[k], innerfront[k], innerfront[j]]
            mesh.face(ps, front, tex(ps))
            mesh.face(
                [innerfront[j], innerfront[k], innerback[k], innerback[j]],
                back,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
            mesh.face(
                [innerback[j], innerback[k], outerback[k], outerback[j]],
                back,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
        # Recessed backing/print and real rear wall-contact pads close each mounted frame.
        left, bottom = point(x0 + border, y1 - border, PAPER_DEPTH)[::2]
        right, top = point(x1 - border, y0 + border, PAPER_DEPTH)[::2]
        board = Mesh()
        board.box(left, right, FRAME_BACK, PAPER_DEPTH, bottom, top, back)
        for ps, ma, uv in board.faces:
            if all(abs(p[1] - PAPER_DEPTH) < 1e-10 for p in ps):
                mesh.face(ps, front, tex(ps))
            else:
                mesh.face(ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])
        z = top - (top - bottom) * 0.18
        positions = (
            [(left + right) / 2]
            if right - left < 0.3
            else [left + (right - left) * 0.25, left + (right - left) * 0.75]
        )
        for x in positions:
            mesh.box(
                x - 0.010,
                x + 0.010,
                WALL,
                FRAME_BACK,
                z - 0.018,
                z + 0.018,
                PREFIX + "hanger",
            )
    # The measured original source split is exclusive even where a frame straddles two tiles.
    cut = 0.45625 if facing == "S" else 0.51250
    if facing == "S":
        mesh = (
            clipped(mesh, 1, 0, cut)
            if name.endswith("_32")
            else clipped(mesh, -1, 0, -cut)
        )
    else:
        mesh = (
            clipped(mesh, 1, 0, cut)
            if name.endswith("_34")
            else clipped(mesh, -1, 0, -cut)
        )
        mesh = mesh.transformed(270, dy=1)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    return (
        mesh,
        "Eleven original KFC wall prints in separate finite beveled wood frames, recessed prints and real wall-contact hangers",
    )
