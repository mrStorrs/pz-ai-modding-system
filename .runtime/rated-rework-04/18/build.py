"""Build the six local exports for one two-tile voltage-converter assembly."""
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / ".tools/pz-model-packs"
CATALOGUE = ROOT / ".runtime/all-model-family-review"
sys.path.insert(0, str(TOOLS))
from model_geometry import Atlas, Mesh
from source_fit import project, render, source_silhouette

PACK = "cjsRaccoonCity3DModels"
NAMES = tuple(f"shisan_rpd7_{i}" for i in range(110, 116))
# Each row gives the canonical rotation, tile-grid offset and packed sprite offset.
SPECS = (
    (180, (0, 0), (3, 79)),
    (180, (1, 0), (1, 66)),
    (0, (0, 0), (21, 61)),
    (0, (1, 0), (21, 56)),
    (270, (0, 1), (0, 56)),
    (270, (0, 0), (12, 83)),
)
ORIGINS = {0: (0, 0), 180: (1, 0), 270: (0, 1)}
PAIRS = ((2, 3), (0, 1), (5, 4))
PAD = (80, 24)
CANVAS = (352, 328)

# Shared world dimensions. The two cabinets sit side by side on separate pads.
PARAMS = dict(
    left=-.443, joint=.83, right=1.475, rear=-.44, front=.010,
    high=1.659, low=1.368, ridge=.168, lip=.212, flare=-.052,
    pad_front=.123, pad_height=.112,
)


def specimen(index):
    source = Image.open(CATALOGUE / "refs" / PACK / f"{NAMES[index]}.png").convert("RGBA")
    _, _, (ox, oy) = SPECS[index]
    return (0, 0, *source.size, ox, oy, 128, 256), source


def orient(mesh, degrees, tile=(0, 0)):
    ox, oy = ORIGINS[degrees]
    gx, gy = tile
    return mesh.transformed(degrees, ox - gx, oy - gy)


def prism(mesh, x0, x1, section, materials):
    left = [(x0, y, z) for y, z in section]
    right = [(x1, y, z) for y, z in section]
    # The roof section has sloped and stepped edges, so cap UVs follow Y/Z.
    ymin = min(y for y, _ in section)
    ymax = max(y for y, _ in section)
    zmin = min(z for _, z in section)
    zmax = max(z for _, z in section)
    cap = [((y-ymin)/(ymax-ymin), (zmax-z)/(zmax-zmin)) for y,z in section]
    for indices in ((0,1,4), (0,4,5), (1,2,3), (1,3,4)):
        mesh.face([left[i] for i in indices[::-1]], materials[0], [cap[i] for i in indices[::-1]])
        mesh.face([right[i] for i in indices], materials[1], [cap[i] for i in indices])
    for i, material in enumerate(materials[2:]):
        j = (i + 1) % len(section)
        mesh.face([left[i], left[j], right[j], right[i]], material,
                  [(0, 1), (0, 0), (1, 0), (1, 1)])


def box(mesh, bounds, materials):
    if isinstance(materials, str):
        materials = (materials,) * 6
    first = len(mesh.faces)
    mesh.box(*bounds, materials[0])
    for i, (points, _, _) in enumerate(mesh.faces[first:]):
        # U runs along the cabinet, and V runs from top to bottom on vertical faces.
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if i in (3, 4):
            uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
        mesh.faces[first+i] = points, materials[i], uv


def body(p, clip=None, details=False):
    a, b, c = p["left"], p["joint"], p["right"]
    rear, front, high, low = (p[k] for k in ("rear", "front", "high", "low"))
    foot = p["pad_height"]
    mesh = Mesh()
    mesh.solids = []

    def clamp(x0, x1):
        if clip is None:
            return x0, x1
        return max(x0, clip[0]), min(x1, clip[1])

    def block(x0, x1, y0, y1, z0, z1, mats):
        lo, hi = clamp(x0, x1)
        if lo >= hi:
            return
        materials = [mats] * 6 if isinstance(mats, str) else list(mats)
        if lo != x0:
            materials[4] = "join"
        if hi != x1:
            materials[5] = "join"
        first = len(mesh.faces)
        box(mesh, (lo, hi, y0, y1, z0, z1), materials)
        mesh.solids.append((first, len(mesh.faces)))
        if (lo, hi) != (x0, x1):
            u0, u1 = (lo-x0)/(x1-x0), (hi-x0)/(x1-x0)
            for i in range(first, first + 4):
                points, material, uv = mesh.faces[i]
                if i == first:
                    continue
                mesh.faces[i] = points, material, [(u0+(u1-u0)*u, v) for u, v in uv]

    def hood(x0, x1, section, materials):
        lo, hi = clamp(x0, x1)
        if lo >= hi:
            return
        mats = list(materials)
        if lo != x0:
            mats[0] = "join"
        if hi != x1:
            mats[1] = "join"
        first = len(mesh.faces)
        prism(mesh, lo, hi, section, mats)
        mesh.solids.append((first, len(mesh.faces)))
        if (lo, hi) != (x0, x1):
            u0, u1 = (lo-x0)/(x1-x0), (hi-x0)/(x1-x0)
            for i in range(first + 8, len(mesh.faces)):
                points, material, uv = mesh.faces[i]
                mesh.faces[i] = points, material, [(u0+(u1-u0)*u, v) for u, v in uv]

    block(a-.045, b+.026, rear-.050, p["pad_front"], 0, foot, "concrete")
    block(b+.028, c+.042, rear-.045, front+.067, 0, foot*.72, "concrete")
    block(a, b, rear, front, foot-.006, high-.026,
          ("join", "join", "back_high", "front_high", "left_high", "right_high"))
    block(b+.018, c, rear+.014, front-.019, foot*.72-.006, low-.019,
          ("join", "join", "back_low", "front_low", "paint", "right_low"))
    block(b-.007, c+.039, rear-.026, front+.014, low-.027, low+.029,
          ("join", "low_roof", "roof_edge", "roof_edge", "roof_edge", "roof_edge"))
    # A bent sheet-metal hood has a raised front fascia and a sloped transition.
    y0, y1 = rear-.039, p["lip"]
    z0, z1, z2 = high-.032, high+.014, high+p["ridge"]
    shoulder = front-p["flare"]
    hood(a-.050, b+.029, [
        (y0, z0), (y1, z0), (y1, z2-.025), (y1-.086, z2),
        (shoulder-.047, z1), (y0, z1),
    ], ("roof_edge", "roof_edge", "join", "fascia", "ridge_top", "ridge_slope", "high_roof", "roof_edge"))
    if details:
        detail_parts(mesh, p, block, clip)
    return mesh


def source_pair(pair):
    combined = Image.new("RGBA", CANVAS)
    mask = np.zeros(CANVAS[::-1], bool)
    for i in pair:
        values, source = specimen(i)
        gx, gy = SPECS[i][1]
        dx = PAD[0] + 64*(gx-gy)
        dy = PAD[1] + 32*(gx+gy)
        combined.alpha_composite(source, (values[4]+dx, values[5]+dy))
        mask[dy:dy+256, dx:dx+128] |= source_silhouette(values, source)
    return combined, mask


def silhouette(mesh):
    image = Image.new("1", CANVAS)
    draw = ImageDraw.Draw(image)
    for points, _, _ in mesh.faces:
        pixels = [(x+PAD[0]-.5, y+PAD[1]-.5) for x,y in map(project, points)]
        assert all(0 <= x < CANVAS[0] and 0 <= y < CANVAS[1] for x, y in pixels)
        draw.polygon(pixels, fill=1)
    return np.asarray(image)


def tune():
    import random
    rng = random.Random(18)
    refs = [(SPECS[pair[0]][0], source_pair(pair)[1]) for pair in PAIRS]

    def objective(params):
        mesh = body(params)
        return sum(np.count_nonzero(silhouette(orient(mesh, deg)) ^ ref) for deg, ref in refs)

    p = PARAMS.copy()
    best = objective(p)
    keys = list(p)
    for step in (.100, .057, .032, .018, .010, .005):
        for _ in range(8):
            rng.shuffle(keys)
            changed = False
            for key in keys:
                for sign in (-1, 1):
                    trial = p | {key: p[key]+sign*step}
                    if trial["flare"] < -.080 or not .05 < trial["ridge"] < .27:
                        continue
                    if not .04 < trial["pad_height"] < .19 or trial["lip"] < trial["front"]+.02:
                        continue
                    value = objective(trial)
                    if value < best:
                        p, best, changed = trial, value, True
            if not changed:
                break
        print(step, best, {k: round(v, 4) for k,v in p.items()})
    return p


def sample_face(mesh, key, degree, size):
    from source_fit import rectify
    (points, _, uv), = [face for face in mesh.faces if face[1] == key]
    corners = [points[uv.index(t)] for t in ((0, 1), (1, 1), (1, 0), (0, 0))]
    corners = orient_points(corners, degree)
    pair = next(pair for pair in PAIRS if SPECS[pair[0]][0] == degree)
    image, opaque = source_pair(pair)
    art = rectify(image, (0, 0, *CANVAS, 0, 0, 128, 256),
                  corners, opaque, *size, min_coverage=0, nearest=True,
                  fill=Image.new("RGBA", (1, 1), (45, 68, 53, 255)))
    return art


def orient_points(points, degrees):
    m = Mesh()
    m.face(points, "sample")
    corners, _, _ = orient(m, degrees).faces[0]
    return [(x+(PAD[0]+2*PAD[1])/128, y+(-PAD[0]+2*PAD[1])/128, z) for x,y,z in corners]


if __name__ == "__main__" and "--fields" in sys.argv:
    keys = {
        "front_high": (0, (128, 156)),
        "front_low": (0, (66, 126)),
        "left_high": (270, (56, 156)),
        "right_low": (0, (56, 126)),
        "back_high": (180, (128, 156)),
        "back_low": (180, (66, 126)),
    }
    sheet = Image.new("RGB", (sum(size[0] for _, size in keys.values())*2, 340))
    x = 0
    for key, (deg, size) in keys.items():
        m = body(PARAMS)
        img = sample_face(m, key, deg, size)
        sheet.paste(img.resize((size[0]*2,size[1]*2), Image.Resampling.NEAREST), (x, 20))
        ImageDraw.Draw(sheet).text((x+2,2),key,fill="white")
        x += size[0]*2
    sheet.save(HERE/"rectified-source.png")


def panel_point(p, bay, u, v):
    foot = p["pad_height"]
    if bay == "high":
        x0, x1 = p["left"], p["joint"]
        z0, z1 = foot-.006, p["high"]-.026
        width, height = 128, 156
    else:
        x0, x1 = p["joint"]+.018, p["right"]
        z0, z1 = foot*.72-.006, p["low"]-.019
        width, height = 66, 126
    return x0+(x1-x0)*u/width, z1-(z1-z0)*v/height


PRINTS = {
    "notice": ("high", (4, 54, 31, 80)),
    "warning_small": ("high", (111, 114, 124, 123)),
    "glass_left": ("high", (43, 27, 71, 58)),
    "glass_right": ("high", (87, 26, 116, 58)),
    "gauge_glass": ("low", (11, 29, 55, 52)),
    "gauge_caption": ("low", (16, 17, 52, 24)),
    "stripe_plate": ("low", (13, 55, 52, 74)),
}


def detail_parts(mesh, p, block, clip):
    front = p["front"]

    def face(bay, rect, material, relief=.012, offset=0):
        x0, z1 = panel_point(p, bay, *rect[:2])
        x1, z0 = panel_point(p, bay, *rect[2:])
        y = front - (.019 if bay == "low" else 0)
        materials = ("edge", "edge", "edge", material, "edge", "edge")
        block(x0, x1, y+offset-.003, y+offset+relief, z0, z1, materials)

    def bezel(bay, rect, material, rim, thick):
        x0, y0, x1, y1 = rect
        face(bay, (x0+thick, y0+thick, x1-thick, y1-thick), material, .005)
        face(bay, (x0, y0, x1, y0+thick), rim, .018)
        face(bay, (x0, y1-thick, x1, y1), rim, .017)
        face(bay, (x0, y0+thick, x0+thick, y1-thick), rim, .017)
        face(bay, (x1-thick, y0+thick, x1, y1-thick), rim, .017)

    for x in (35, 78):
        face("high", (x, 10, x+1.25, 140), "seam", .005)
    for key, (bay, rect) in PRINTS.items():
        if "glass" in key:
            x0, y0, x1, y1 = rect
            rim = "gauge_edge" if bay == "low" else "edge"
            bezel(bay, (x0-2, y0-2, x1+2, y1+2), key, rim, 2)
        else:
            face(bay, rect, key, .0025)

    for x, sign in ((69, -1), (85, 1)):
        for y in (77, 96):
            face("high", (x-2, y-2, x+2, y+3), "edge")
        track = [(x+1.8*sign, 78, .009), (x, 83, .033), (x, 102, .034),
                 (x+1.3*sign, 108, .012)]
        points = [(u, front+off, z) for px, py, off in track for u, z in [panel_point(p, "high", px, py)]]
        if clip is None or all(clip[0]+.009 < x < clip[1]-.009 for x, _, _ in points):
            for start, end in zip(points, points[1:]):
                first = len(mesh.faces)
                mesh.segment(start, end, .008, "handle", sides=4)
                mesh.solids.append((first, len(mesh.faces)))
    for z in (30, 80, 135):
        face("high", (122, z, 125, z+3), "handle", .010)
    bezel("high", (114, 126, 123, 141), "seam", "edge", 1)
    face("high", (7, 138, 123, 141), "skirt", .019)

    # The regulator's grille uses a dark backing behind individual louvers.
    face("low", (2, 1, 64, 15), "seam", .003)
    for x in range(3, 64, 6):
        face("low", (x, 2, x+1.4, 14), "vent", .016)
    face("low", (2, 14, 64, 16), "front_low", .013)
    for x in (9, 22):
        bezel("low", (x, 95, x+11, 109), "seam", "edge", 1.25)
    face("low", (3, 110, 64, 115), "skirt", .012)


FIELDS = {
    "front_high": (0, (128, 156)),
    "front_low": (0, (66, 126)),
    "left_high": (270, (56, 156)),
    "right_low": (0, (56, 126)),
    "back_high": (180, (128, 156)),
    "back_low": (180, (66, 126)),
}


def finish(rgb, seed, size=(56, 60), streaking=True):
    w, h = size
    rng = np.random.default_rng(seed)

    def grain(sw, sh):
        reduced = np.uint8(rng.integers(0, 256, (sh, sw)))
        return np.asarray(Image.fromarray(reduced).resize(size, Image.Resampling.BILINEAR))/255-.5

    broad = grain(9, 8)*13 + grain(27, 17)*8 + rng.normal(0, 1.6, (h, w))
    if streaking:
        streak = grain(23, 3)*9*np.linspace(.25, 1, h)[:, None]
        bottom = np.maximum(0, np.linspace(-3.4, 1, h))[:, None]*(grain(19, 6)*12-8)
        broad = broad + streak + bottom
    pixels = np.clip(np.asarray(rgb)[None, None, :] + broad[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(pixels).convert("RGBA")


def lighten(image, exposure=1.11):
    return image.point([min(255, round(i*exposure)) for i in range(256)]*3 + list(range(256)))


def materials():
    base = body(PARAMS)
    textures = {key: sample_face(base, key, deg, size) for key, (deg, size) in FIELDS.items()}
    for key, (bay, rect) in PRINTS.items():
        textures[key] = textures["front_"+bay].crop(rect)
    # Replace the visible fixture pixels under the relief parts using paint from
    # the same bay. The actual markings remain on their individual raised pieces.
    repairs = {
        "front_high": [
            ((0, 0, 128, 12), (0, 12, 128, 24)),
            ((4, 54, 32, 81), (4, 83, 32, 110)),
            ((39, 23, 75, 63), (36, 105, 72, 134)),
            ((83, 22, 120, 63), (52, 105, 89, 134)),
            ((56, 74, 94, 114), (37, 79, 56, 119)),
            ((111, 113, 124, 142), (93, 113, 106, 142)),
            ((0, 143, 128, 156), (0, 130, 128, 143)),
        ],
        "front_low": [
            ((0, 0, 66, 16), (0, 74, 66, 90)),
            ((7, 16, 59, 74), (7, 73, 59, 94)),
            ((8, 94, 36, 110), (30, 92, 58, 108)),
            ((0, 114, 66, 126), (0, 104, 66, 114)),
        ],
        "left_high": [((0, 0, 56, 11), (0, 11, 56, 22))],
        "right_low": [((0, 109, 56, 126), (0, 92, 56, 109))],
        "back_high": [((0, 0, 128, 12), (0, 12, 128, 24)),
                      ((99, 10, 102, 146), (96, 10, 99, 146))],
        "back_low": [((0, 0, 66, 9), (0, 10, 66, 19)), ((0, 113, 66, 126), (0, 98, 66, 111))],
    }
    for key, patches in repairs.items():
        original = textures[key].copy()
        for target, crop in patches:
            x0, y0, x1, y1 = target
            texture = original.crop(crop).resize((x1-x0, y1-y0), Image.Resampling.BILINEAR)
            textures[key].paste(texture, (x0, y0))
    for key in textures:
        textures[key] = lighten(textures[key])
    for seed, (key, color) in enumerate({
        "edge": (53, 68, 51), "paint": (51, 78, 58), "join": (47, 70, 55),
        "right_high": (56, 79, 66), "seam": (17, 25, 20), "skirt": (41, 55, 44),
        "gauge_edge": (124, 127, 106), "handle": (116, 112, 88),
        "vent": (57, 73, 59), "concrete": (66, 65, 56),
        "roof_edge": (79, 99, 84), "fascia": (65, 90, 69),
        "low_roof": (115, 138, 128), "high_roof": (109, 130, 120),
        "ridge_top": (114, 139, 129), "ridge_slope": (98, 121, 109),
    }.items(), 18):
        size = (56, 60) if key in {"right_high", "join", "high_roof", "low_roof", "fascia"} else (24, 28)
        textures[key] = finish(color, seed, size=size, streaking="roof" not in key)
    fascia = textures["fascia"]
    ink = ImageDraw.Draw(fascia)
    for left in (4, 20, 38):
        ink.rectangle((left, 12, left+10, 47), outline=(48, 74, 50, 255))
        ink.line((left+1, 13, left+9, 13), fill=(78, 98, 77, 255))
    return textures


def render_strip(renderer, obj, angle, scale, source, factor, size):
    width, height = size
    tex = renderer.texture(renderer.atlas(obj))
    output = np.empty((4, height, width, 3), np.uint8)
    output[:] = (43, 49, 55)
    limit = min((width-18)*factor/source.width, (height-18)*factor/source.height)*scale
    zoom = renderer.native(
        os.fsencode(obj), angle, tex.ctypes.data, tex.shape[1], tex.shape[0],
        output.ctypes.data, width, height, limit,
    )
    if zoom <= 0:
        raise ValueError(f"Renderer failed for {obj}: {zoom}")
    out = Image.new("RGB", (width*5, height), (43, 49, 55))
    source = source.resize(
        tuple(max(1, round(n*zoom/scale/factor)) for n in source.size),
        Image.Resampling.NEAREST,
    )
    out.paste(source, ((width-source.width)//2, (height-source.height)//2), source)
    for i, view in enumerate(output, 1):
        if np.count_nonzero(np.any(view != (43, 49, 55), axis=2)) < 200:
            raise ValueError(f"Empty or incomplete view {i} for {obj}")
        out.paste(Image.fromarray(view), (i*width, 0))
    return out


def export():
    os.chdir(ROOT)
    spec = importlib.util.spec_from_file_location("catalogue_previews", CATALOGUE/"previews.py")
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    jobs = {job[-1]: job for job in json.loads((CATALOGUE/"jobs.json").read_text()) if job[-2] == PACK}
    assets = HERE/"assets"
    new = HERE/"new"
    fits = HERE/"source-fit"
    for directory in (assets, new, fits):
        directory.mkdir(exist_ok=True)
    atlas = Atlas(materials(), width=512, gutter=8)
    atlas.image.save(assets/"voltage-converter.png")
    (assets/"placeables.mtl").write_text(
        "newmtl atlas\nKd 1.0 1.0 1.0\nmap_Kd voltage-converter.png\n"
    )
    contact = Image.new("RGB", (900, 6*422), (43, 49, 55))
    labels = ImageDraw.Draw(contact)
    metadata = {}
    manifest = ["id=converter-family-18", "name=Voltage converter review", "format=1"]
    for index, name in enumerate(NAMES):
        deg, tile, _ = SPECS[index]
        primary_tile = tile == ORIGINS[deg]
        clip = (-2, .5) if primary_tile else (.5, 3)
        partition = body(PARAMS, clip, details=True)
        mesh = orient(partition, deg, tile)
        obj = assets/f"{name}.obj"
        mesh.write(obj, atlas)
        exported = read_obj(obj)
        audit_solids(exported, partition.solids)
        values, source = specimen(index)
        _, angle, scale, _, factor, _, _ = jobs[name]
        row = render_strip(renderer, obj, angle, scale, source, factor, (180, 200))
        row.save(new/f"{name}.webp", "WEBP", quality=89, method=0)
        y = index * 422
        current = CATALOGUE/"images"/PACK/f"{name}.webp"
        contact.paste(Image.open(current), (0, y+20))
        contact.paste(Image.open(new/f"{name}.webp"), (0, y+220))
        labels.text((6, y+3), f"{name}  |  Before / below: after  |  Source / 0 / 90 / 180 / 270", fill="white")

        # Pad both the packed texture and projection origin so scoring cannot
        # quietly discard geometry outside the native sprite canvas.
        px, py = PAD
        padded_source = Image.new("RGBA", CANVAS)
        padded_source.paste(source, (values[4]+px, values[5]+py))
        actual = exact_silhouette(exported)
        reference = np.zeros(CANVAS[::-1], bool)
        reference[py:py+256, px:px+128] = source_silhouette(values, source)
        metadata[name] = {
            "triangles": mesh.triangles(),
            "bounds": [
                [round(func(point[axis] for face, _, _ in mesh.faces for point in face), 5)
                 for axis in range(3)] for func in (min, max)
            ],
            **fit_report(actual, reference),
        }
        save_overlay(padded_source, actual, reference, fits/f"{name}.png")
        manifest.extend((f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"))
    contact.save(HERE/"comparison.png")
    (assets/"package.properties").write_text("\n".join(manifest)+"\n")

    full = Image.new("RGB", (1500, 3*320), (43, 49, 55))
    for i, pair in enumerate(PAIRS):
        renderer.atlas.cache_clear()
        degree = SPECS[pair[0]][0]
        obj = assets/"assembly-review.obj"
        join_exports(assets, pair, obj)
        original, ref = source_pair(pair)
        row = render_strip(renderer, obj, 0, 1, original.crop(original.getbbox()), 1, (300, 320))
        full.paste(row, (0, i*320))
        actual = exact_silhouette(read_obj(obj))
        metadata["assembly_"+str(degree)] = fit_report(actual, ref)
        save_overlay(original, actual, ref, fits/f"assembly_{degree}.png")
    (assets/"assembly-review.obj").unlink()
    full.save(HERE/"assembly-comparison.png")
    (HERE/"checks.json").write_text(json.dumps(metadata, indent=2)+"\n")


def read_obj(path):
    positions = []
    uv = []
    mesh = Mesh()
    for line in path.read_text().splitlines():
        code, *fields = line.split()
        if code == "v":
            positions.append(tuple(map(float, fields)))
        elif code == "vt":
            uv.append(tuple(map(float, fields)))
        elif code == "f":
            corners = [tuple(map(int, token.split("/"))) for token in fields]
            mesh.face([positions[i-1] for i, _ in corners], "atlas", [uv[j-1] for _, j in corners])
    return mesh


def audit_solids(mesh, spans):
    from collections import Counter
    assert spans[0][0] == 0 and spans[-1][1] == len(mesh.faces)
    assert all(a[1] == b[0] for a,b in zip(spans, spans[1:]))
    for first, last in spans:
        edges = Counter()
        volume = 0.0
        for points, _, uv in mesh.faces[first:last]:
            assert np.isfinite(points).all() and all(0 < v < 1 for pair in uv for v in pair)
            for a, b in zip(points, points[1:]+points[:1]):
                assert a != b
                edges[a,b] += 1
            a = np.asarray(points[0])
            for b, c in zip(points[1:-1], points[2:]):
                assert np.linalg.norm(np.cross(b-a, c-a)) > 1e-8
                volume += np.dot(a, np.cross(b, c))/6
        assert volume > 0 and all(n == edges[b,a] == 1 for (a,b), n in edges.items())


def exact_silhouette(mesh):
    scale = CANVAS[0]/128
    difference = (PAD[0]+64-64*scale)/(64*scale)
    total = (PAD[1]+224-224*scale)/(32*scale)
    padded = mesh.transformed(dx=(total+difference)/2, dy=(total-difference)/2, scale=1/scale)
    for points, _, _ in padded.faces:
        assert all(0 <= x < CANVAS[0] and 0 <= y < CANVAS[1]
                   for x, y in (project(p, (0, 0, 0, 0, 0, 0, *CANVAS)) for p in points))
    return render(padded, (0, 0, 0, 0, 0, 0, *CANVAS))[0]


def join_exports(assets, pair, destination):
    """Restore the tile translations on the exported streams for assembly QA."""
    lines = ["mtllib placeables.mtl", "usemtl atlas"]
    vertices = texcoords = 0
    for i in pair:
        _, (gx, gy), _ = SPECS[i]
        nv = nt = 0
        for line in (assets/f"{NAMES[i]}.obj").read_text().splitlines():
            values = line.split()
            match values[0]:
                case "v":
                    x, y, z = map(float, values[1:])
                    lines.append(f"v {x+gx:.7f} {y+gy:.7f} {z:.7f}")
                    nv += 1
                case "vt":
                    lines.append(line)
                    nt += 1
                case "f":
                    indices = [tuple(map(int, v.split("/"))) for v in values[1:]]
                    lines.append("f " + " ".join(f"{v+vertices}/{t+texcoords}" for v,t in indices))
        vertices += nv
        texcoords += nt
    destination.write_text("\n".join(lines)+"\n")


def fit_report(actual, reference):
    from source_fit import iou, tolerant_fit
    return {"fit": round(tolerant_fit(actual, reference), 4), "iou": round(iou(actual, reference), 4)}


def save_overlay(original, actual, reference, path):
    diff = np.full(reference.shape + (3,), 35, dtype=np.uint8)
    diff[actual & reference] = (180, 180, 180)
    diff[actual & ~reference] = (230, 55, 40)
    diff[~actual & reference] = (50, 100, 235)
    sheet = Image.new("RGB", (2*CANVAS[0], CANVAS[1]), (35,35,35))
    sheet.paste(original, (0, 0), original)
    sheet.paste(Image.fromarray(diff), (CANVAS[0], 0))
    sheet.save(path)


if __name__ == "__main__" and "--fields" not in sys.argv:
    if "--tune" in sys.argv:
        tune()
    else:
        export()
