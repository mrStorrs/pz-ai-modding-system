"""Generate the two orientations of Willowbrook's four-tile wooden bar."""

import json
import hashlib
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / ".tools/pz-model-packs"
REFERENCE = ROOT / ".runtime/all-model-family-review"
sys.path[:0] = [str(TOOLS), str(REFERENCE)]

os.chdir(ROOT)

import previews
import source_fit
from model_geometry import Mesh
from willow_cabinet.source import SOURCE

PACK = "cjsWillowbrookBastion3DModels"
PREVIOUS = ROOT / PACK / "42.22/media/models"
NAMES = [
    row[0] for row in json.loads((HERE / "assignment.json").read_text())["variants"]
]


def reference_art(name):
    crop = Image.open(REFERENCE / "refs" / PACK / f"{name}.png").convert("RGBA")
    px, py, _, _, x, y, width, height = SOURCE[name][0]
    return (px, py, *crop.size, x, y, width, height), crop


ART = {name: reference_art(name) for name in NAMES}
ASSETS = HERE / "assets"
NEW = HERE / "new"

# The same joinery fits both cohorts; their source silhouettes use different overhangs.
SOUTH = dict(
    start=-0.173,
    end=3.228,
    back=-0.474,
    front=0.5,
    rail=0.907,
    work=0.685,
    wing=0.379,
    rail_depth=0.29,
    toe=0.0,
    work_front=0.36,
    shelf_front=0.126,
    overhang=0.012,
)
WEST = dict(
    start=0.162,
    end=2.910,
    back=-0.492,
    front=0.499,
    rail=0.929,
    work=0.751,
    wing=0.305,
    rail_depth=0.29,
    toe=0.0,
    work_front=0.322,
    shelf_front=0.13,
    overhang=0.028,
)


def piece(name, params=None):
    props = SOURCE[name][3]
    west = props["Facing"] == "W"
    if params is None:
        params = WEST if west else SOUTH
    (
        start,
        end,
        back,
        front,
        rail,
        work,
        wing,
        rail_depth,
        toe,
        work_front,
        shelf_front,
        overhang,
    ) = (params[key] for key in SOUTH)
    cell = int(props["SpriteGridPos"].split(",")[int(west)])
    inner = back + rail_depth
    model = Mesh()

    def box(a, b, c, d, lo, hi, material):
        a, b = max(a, cell - 0.5), min(b, cell + 0.5)
        if b - a < 0.0001:
            return
        faces = len(model.faces)
        model.box(a - cell, b - cell, c, d, lo, hi, material)
        for i, (points, key, _) in enumerate(model.faces[faces:]):
            uv = (
                [(0, 0), (0, 1), (1, 1), (1, 0)]
                if i in (0, 3, 4)
                else [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
            if i == 1 and material.startswith("return"):
                uv = [(v, 1 - u) for u, v in uv]
            model.faces[faces + i] = (points, key, uv)

    # The lower worktop slides underneath the raised rail and the end returns.
    box(start - overhang, end + overhang, back, inner, rail - 0.046, rail, "rail")
    box(
        start - overhang,
        start + wing,
        inner,
        front,
        rail - 0.046,
        rail,
        "return_worn" if west else "return",
    )
    box(end - wing, end + overhang, inner, front, rail - 0.046, rail, "return_worn")
    box(
        start + 0.016,
        end - 0.016,
        inner - 0.026,
        inner + 0.001,
        work - 0.023,
        rail - 0.045,
        "riser",
    )
    box(start + wing, end - wing, inner - 0.001, work_front, work - 0.037, work, "work")
    box(
        start + 0.017,
        end - 0.017,
        back + 0.011,
        inner - 0.008,
        rail - 0.070,
        rail - 0.046,
        "lip",
    )
    box(
        start + 0.017,
        start + wing - 0.017,
        inner - 0.008,
        front - 0.011,
        rail - 0.070,
        rail - 0.046,
        "lip",
    )
    box(
        end - wing + 0.017,
        end - 0.017,
        inner - 0.008,
        front - 0.011,
        rail - 0.070,
        rail - 0.046,
        "lip",
    )
    # Solid customer side and end returns, open on the staff side.
    box(
        start + 0.032,
        end - 0.032,
        back + 0.025,
        back + 0.102,
        toe + 0.041,
        rail - 0.070,
        "upright",
    )
    box(
        start + 0.034,
        start + 0.107,
        back + 0.102,
        front - 0.033,
        toe + 0.041,
        rail - 0.070,
        "upright",
    )
    box(
        end - 0.107,
        end - 0.034,
        back + 0.102,
        front - 0.033,
        toe + 0.041,
        rail - 0.070,
        "upright",
    )
    for z, h in ((toe, 0.027), (toe + 0.027, 0.019)):
        box(start + 0.018, end - 0.018, back + 0.012, back + 0.113, z, z + h, "lip")
        box(start + 0.018, start + 0.120, back + 0.113, front - 0.019, z, z + h, "lip")
        box(end - 0.120, end - 0.018, back + 0.113, front - 0.019, z, z + h, "lip")
    box(
        start + 0.100,
        end - 0.100,
        shelf_front - 0.057,
        shelf_front - 0.001,
        toe,
        toe + 0.044,
        "riser",
    )
    for z, h in ((toe + 0.018, 0.031), (0.361, 0.026)):
        box(start + 0.105, end - 0.105, back + 0.101, shelf_front, z, z + h, "shelf")
        for a, b in ((start + 0.105, start + wing), (end - wing, end - 0.105)):
            box(a, b, shelf_front, front - 0.052, z, z + h, "shelf")
        box(
            start + wing,
            end - wing,
            shelf_front - 0.006,
            shelf_front + 0.002,
            z + 0.003,
            z + h - 0.001,
            "shelf_edge",
        )
    for x in (0.412, 1.476, 2.495):
        if start + 0.14 < x < end - 0.14:
            box(
                x - 0.012,
                x + 0.012,
                back + 0.103,
                shelf_front - 0.002,
                toe + 0.049,
                work - 0.037,
                "shelf",
            )

    # Chevron boarding is recessed behind individual rails and stiles.
    def panel(a, b, c, d, reverse):
        panel_left = max(a, cell - 0.5)
        panel_right = min(b, cell + 0.5)
        if panel_right - panel_left < 0.008 or d - c < 0.055:
            return
        board = "chevron_reverse" if reverse else "chevron"
        z, h = toe + 0.064, rail - 0.090
        box(a, b, c, d, z, h, board)
        if d - c >= b - a:
            for y in (c, d - 0.022):
                box(a - 0.009, b + 0.009, y, y + 0.022, z, h, "stile")
            for floor in (z, h - 0.021):
                box(
                    a - 0.009,
                    b + 0.009,
                    c + 0.022,
                    d - 0.022,
                    floor,
                    floor + 0.021,
                    "lip",
                )
        else:
            for x in (a, b - 0.022):
                box(x, x + 0.022, c - 0.009, d + 0.009, z, h, "stile")
            for floor in (z, h - 0.021):
                box(
                    a + 0.022,
                    b - 0.022,
                    c - 0.009,
                    d + 0.009,
                    floor,
                    floor + 0.021,
                    "lip",
                )

    for n in range(4):
        a = max(start + 0.062, n - 0.492)
        b = min(end - 0.062, n + 0.492)
        if b - a > 0.15:
            mid = (a + b) / 2
            for j, (lo, hi) in enumerate(((a, mid - 0.006), (mid + 0.006, b))):
                # The fascia is thin, so assign the broad face after the frame.
                if hi - lo > 0.08:
                    board = "chevron_reverse" if j else "chevron"
                    box(
                        lo,
                        hi,
                        back + 0.019,
                        back + 0.026,
                        toe + 0.066,
                        rail - 0.086,
                        board,
                    )
                    for x in (lo, hi - 0.021):
                        box(
                            x,
                            x + 0.021,
                            back + 0.011,
                            back + 0.023,
                            toe + 0.061,
                            rail - 0.085,
                            "stile",
                        )
                    for z in (toe + 0.061, rail - 0.107):
                        box(
                            lo + 0.021,
                            hi - 0.021,
                            back + 0.011,
                            back + 0.023,
                            z,
                            z + 0.021,
                            "lip",
                        )

    for a, b, flip in (
        (start + 0.024, start + 0.039, False),
        (end - 0.039, end - 0.024, True),
    ):
        middle = (back + front) / 2
        panel(a, b, back + 0.100, middle - 0.006, flip)
        panel(a, b, middle + 0.006, front - 0.046, not flip)

    return model.transformed(90) if west else model


def sample(name, box):
    values, image = ART[name]
    x, y = values[4:6]
    a, b, c, d = box
    pixels = np.array(image.crop((a - x, b - y, c - x, d - y)))
    return np.median(pixels[pixels[:, :, 3] >= 230, :3], axis=0)


def rectified_top(name, x_low, x_high, y_low, y_high, z, flip=False):
    values, image = ART[name]
    region = source_fit.row_span_mask(
        values, image, lambda r, g, b: r > 70 and r > b * 1.25
    )
    corners = [
        (x_low, y_low, z),
        (x_high, y_low, z),
        (x_high, y_high, z),
        (x_low, y_high, z),
    ]
    result = source_fit.rectify(
        image, values, corners, region, 60, 60, min_coverage=0.98, nearest=True
    ).convert("RGB")
    return result.transpose(Image.Transpose.ROTATE_90) if flip else result


def texture():
    palettes = {
        "rail": sample("zhb8_5", (95, 147, 106, 150)),
        "return": sample("zhb8_3", (29, 162, 40, 167)),
        "work": sample("zhb8_5", (29, 156, 39, 163)),
        "upright": sample("zhb8_3", (25, 190, 32, 205)),
        "stile": sample("zhb8_8", (84, 183, 92, 201)),
        "chevron": sample("zhb8_8", (100, 196, 110, 205)),
        "lip": sample("zhb8_6", (40, 188, 49, 195)),
        "shelf": sample("zhb8_5", (30, 193, 48, 201)),
    }
    palettes["chevron_reverse"] = palettes["chevron"]
    palettes["return_worn"] = palettes["return"]
    palettes["shelf"] = np.maximum(palettes["shelf"], (51, 32, 20))
    palettes["riser"] = np.maximum(palettes["shelf"] * 0.85, (44, 27, 16))
    palettes["shelf_edge"] = palettes["upright"] * 0.99
    observed = {
        "rail": rectified_top("zhb8_5", 0.13, 0.39, -0.444, -0.325, 0.907),
        "return_worn": rectified_top(
            "zhb8_6", 0.127, 0.201, -0.34, 0.36, 0.907, flip=True
        ),
    }
    atlas = Image.new("RGB", (256, 256))
    regions = {}
    y, x = np.mgrid[:60, :60] / 59
    rng = np.random.default_rng(41)
    for i, (material, color) in enumerate(palettes.items()):
        u, v = x, y
        grime = -0.13 * np.exp(-((u - 0.22) ** 2 + (v - 0.65) ** 2) * 31)
        if material in ("upright", "stile"):
            u, v = y, x
            grime -= 0.20 * y**8
        if material.startswith("chevron"):
            direction = -1 if material.endswith("reverse") else 1
            board = (y + direction * 0.48 * x) * 8
            v, u = board, x
            grime -= 0.28 * ((board % 1) < 0.085) + 0.14 * y**6
            grime += 0.046 * (2 * (np.floor(board) % 2) - 1)
        grain = (
            0.103 * np.sin(34 * v + 1.9 * np.sin(5 * u))
            + 0.073 * np.sin(89 * v + 3 * u + 1.5 * np.sin(8 * u))
            + 0.025 * rng.normal(size=x.shape)
        )
        if material in ("rail", "return", "return_worn", "work"):
            grime += 0.19 * np.exp(-((u - 0.78) ** 2 + (v - 0.34) ** 2) * 17)
        if material == "return_worn":
            grime += 0.28 * np.exp(-((u - 0.58) ** 2 + (v - 0.17) ** 2) * 25)
            grime += 0.36 * np.exp(-((u - 0.62) ** 2 + (v - 0.13) ** 2) * 68)
        if material in ("shelf", "lip"):
            color = color * (0.87 if material == "shelf" else 0.82)
        rgb = np.clip(color * (1 + grime + grain)[..., None], 0, 255).astype("uint8")
        if material in observed:
            observed_rgb = np.asarray(observed[material])
            weight = 0.74
            if material == "return_worn":
                # The source has a polished streak near the join, fading back into wood.
                weight = (
                    0.78
                    * np.exp(-((x - 0.29) ** 2 * 24 + (y - 0.48) ** 2 * 2.5))[..., None]
                )
            rgb = np.round(weight * observed_rgb + (1 - weight) * rgb).astype("uint8")
        xx, yy = (i % 4) * 64, (i // 4) * 64
        padded = Image.fromarray(np.pad(rgb, ((2, 2), (2, 2), (0, 0)), mode="edge"))
        atlas.paste(padded, (xx, yy))
        regions[material] = (xx + 2.5, yy + 2.5)
    return atlas, regions


def export(path, mesh, regions):
    lines = ["mtllib bar.mtl", "usemtl wood"]
    vertices, uvs, normals, faces = [], [], [], []
    vertex_indices = {}

    for index, (points, material, uv) in enumerate(mesh.faces):
        if index % 6 == 0:
            vertex_indices.clear()
        assert len(points) == 4
        start_u, start_v = regions[material]
        axis_u = np.array(points[1]) - points[0]
        axis_v = np.array(points[2]) - points[0]
        normal = np.cross(axis_u, axis_v)
        normal /= np.linalg.norm(normal)
        normals.append("vn " + " ".join(f"{n:.6f}" for n in normal))
        corner_indices = []
        for p, (u, v) in zip(points, uv):
            p = tuple(round(x, 6) + 0.0 for x in p)
            if p not in vertex_indices:
                vertex_indices[p] = len(vertices) + 1
                vertices.append("v " + " ".join(f"{x:.6f}" for x in p))
            uvs.append(
                f"vt {(start_u + 59 * u) / 256:.7f} {1 - (start_v + 59 * (1 - v)) / 256:.7f}"
            )
            corner_indices.append(f"{vertex_indices[p]}/{len(uvs)}/{len(normals)}")
        for indices in ((0, 1, 2), (0, 2, 3)):
            faces.append("f " + " ".join(corner_indices[i] for i in indices))

    path.write_text("\n".join(lines + vertices + uvs + normals + faces) + "\n")


def strip(obj, job, width=180, height=200):
    _, angle, scale, ref, factor, _, _ = job
    tex = previews.texture(previews.atlas(obj))
    arr = np.full((4, height, width, 3), (43, 49, 55), np.uint8)
    src = Image.open(ROOT / ref).convert("RGBA")
    limit = (
        min((width - 18) * factor / src.width, (height - 18) * factor / src.height)
        * scale
    )
    zoom = previews.native(
        os.fsencode(obj),
        angle,
        tex.ctypes.data,
        tex.shape[1],
        tex.shape[0],
        arr.ctypes.data,
        width,
        height,
        limit,
    )
    assert zoom > 0 and all(np.any(view != (43, 49, 55)) for view in arr)
    out = Image.new("RGB", (5 * width, height), (43, 49, 55))
    src = src.resize(
        tuple(max(1, round(i * zoom / scale / factor)) for i in src.size),
        Image.Resampling.NEAREST,
    )
    out.paste(src, ((width - src.width) // 2, (height - src.height) // 2), src)
    for j, view in enumerate(arr, 1):
        out.paste(Image.fromarray(view), (j * width, 0))
    return out


def report_fit(name, mesh):
    values, image = ART[name]
    bounds = [
        source_fit.project(p, values) for points, *_ in mesh.faces for p in points
    ]
    pad = 32
    assert all(-pad <= x < 128 + pad and -pad <= y < 256 + pad for x, y in bounds)
    padded = tuple(
        values[i] + (pad if 4 <= i < 6 else 2 * pad if i >= 6 else 0) for i in range(8)
    )
    # The stock projection scales with canvas width. Shift its coordinate grid
    # back to the original pixel density on a larger raster.
    projected = Mesh()
    scale = padded[6] / values[6]
    delta = (pad - 224 * (scale - 1)) / (64 * scale)
    for points, material in mesh.faces:
        projected.face(
            [(x / scale + delta, y / scale + delta, z / scale) for x, y, z in points],
            material,
        )
    result = source_fit.score(projected, padded, image)
    source_fit.overlay(projected, padded, image, HERE / "fit" / f"{name}.png", zoom=1)
    return result


def assembly(names, west, params=None):
    mesh = Mesh()
    canvas = Image.new("RGBA", (448, 400))
    origin_x = 288 if west else 96
    origin_y = 256
    for index, name in enumerate(names):
        values, sprite = ART[name]
        dx, dy = (0, index) if west else (index, 0)
        for points, material, uv in piece(name, params).transformed(dx=dx, dy=dy).faces:
            mesh.face(points, material, uv)
        canvas.alpha_composite(
            sprite,
            (
                origin_x - 64 + 64 * (dx - dy) + values[4],
                origin_y - 224 + 32 * (dx + dy) + values[5],
            ),
        )
    return mesh, canvas, origin_x, origin_y


def assembly_fit(mesh, canvas, origin_x, origin_y, overlay=None):
    width, height = canvas.size
    values = (0, 0, width, height, 0, 0, width, height)
    scale = width / 128
    sum_offset = (origin_y - 224 * scale) / (32 * scale)
    diff_offset = (origin_x - 64 * scale) / (64 * scale)
    dx, dy = (sum_offset + diff_offset) / 2, (sum_offset - diff_offset) / 2
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        fitted.face(
            [(x / scale + dx, y / scale + dy, z / scale) for x, y, z in points],
            material,
            uv,
        )
    assert all(
        0 <= x < width and 0 <= y < height
        for points, *_ in fitted.faces
        for x, y in map(lambda p: source_fit.project(p, values), points)
    )
    if overlay:
        source_fit.overlay(fitted, values, canvas, overlay, zoom=1)
    return source_fit.score(fitted, values, canvas)


def assembly_reviews(regions):
    results = {}
    for first, west in ((3, False), (7, True)):
        names = [f"zhb8_{n}" for n in range(first, first + 4)]
        mesh, canvas, origin_x, origin_y = assembly(names, west)
        exported = Mesh()
        for index, name in enumerate(names):
            dx, dy = (0, index) if west else (index, 0)
            for points, _ in source_fit.ObjMesh(
                ASSETS / f"{name}.obj", dx=dx, dy=dy
            ).faces:
                # Fixed-projection mask uses the rounded, exported coordinates.
                exported.face(points, "obj")
        results[names[0]] = assembly_fit(
            exported, canvas, origin_x, origin_y, HERE / "fit" / f"assembly-{first}.png"
        )
        obj = ASSETS / f"assembly-{first}.obj"
        export(obj, mesh, regions)
        tex = previews.texture(ASSETS / "bar.png")
        images = np.full((4, 240, 370, 3), (43, 49, 55), np.uint8)
        previews.native(
            os.fsencode(obj),
            0,
            tex.ctypes.data,
            tex.shape[1],
            tex.shape[0],
            images.ctypes.data,
            370,
            240,
            1.35,
        )
        sheet = Image.new("RGB", (1110, 480), (43, 49, 55))
        crop = canvas.crop(canvas.getbbox())
        sheet.paste(crop, ((370 - crop.width) // 2, (240 - crop.height) // 2), crop)
        for j, view in enumerate(images, 1):
            sheet.paste(Image.fromarray(view), ((j % 3) * 370, (j // 3) * 240))
        draw = ImageDraw.Draw(sheet)
        for idx, label in enumerate(
            ("Source assembly", "Export 0°", "Export 90°", "Export 180°", "Export 270°")
        ):
            draw.text(((idx % 3) * 370 + 8, (idx // 3) * 240 + 8), label)
        sheet.save(HERE / f"assembled-{first}.png")
        obj.unlink()
    return results


def main():
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    ASSETS.mkdir(exist_ok=True)
    NEW.mkdir(exist_ok=True)
    image, regions = texture()
    image.save(ASSETS / "bar.png")
    (ASSETS / "bar.mtl").write_text("newmtl wood\nKd 1 1 1\nmap_Kd bar.png\n")
    manifest = [
        "id=willowbrook-bar-family41",
        "name=Willowbrook bar family 41",
        "format=1",
    ]
    jobs = {
        job[-1]: job
        for job in json.loads((REFERENCE / "jobs.json").read_text())
        if job[-2] == PACK
    }
    scores = {}
    for name in NAMES:
        obj = ASSETS / f"{name}.obj"
        export(obj, piece(name), regions)
        manifest += [f"model.{name}={obj.name}", f"bind.{name}={name},0,0,0,0,1"]
        strip(obj, jobs[name]).save(NEW / f"{name}.webp", quality=91, method=4)
        scores[name] = {
            "new": report_fit(name, source_fit.ObjMesh(obj)),
            "before": source_fit.score(
                source_fit.ObjMesh(PREVIOUS / obj.name), *ART[name]
            ),
        }
    (ASSETS / "package.properties").write_text("\n".join(manifest) + "\n")
    scores["assemblies"] = assembly_reviews(regions)
    (HERE / "fit.json").write_text(json.dumps(scores, indent=2) + "\n")
    assert source_hash == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    for indices in (range(3, 7), range(7, 11)):
        sheet = Image.new("RGB", (900, 4 * 424), (32, 36, 42))
        draw = ImageDraw.Draw(sheet)
        for row, index in enumerate(indices):
            name = f"zhb8_{index}"
            y = row * 424
            draw.text(
                (5, y + 4), f"{name}   SOURCE / PREVIOUS 0, 90, 180, 270", fill="white"
            )
            sheet.paste(
                Image.open(REFERENCE / "images" / PACK / f"{name}.webp"), (0, y + 20)
            )
            draw.text(
                (5, y + 223),
                f"{name}   SOURCE / EXPORTED 0, 90, 180, 270",
                fill="white",
            )
            sheet.paste(Image.open(NEW / f"{name}.webp"), (0, y + 241))
        sheet.save(HERE / f"compare-{indices.start}.png")


if __name__ == "__main__":
    main()
