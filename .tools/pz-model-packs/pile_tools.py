"""Fit and review one rebuilt Community junk pile generator.

A pile generator (see community_filing_cabinet_pile.py) exposes NAME, CANVAS,
P, masks(canvas), labelled(p) and make(...). This tool fits its P against the
source sprite and renders what the shipped mesh will look like.

Run from the workspace root; OUT is a scratch directory for this pile.

    python3 .tools/pz-model-packs/pile_tools.py MODULE OUT masks
    python3 .tools/pz-model-packs/pile_tools.py MODULE OUT show
    python3 .tools/pz-model-packs/pile_tools.py MODULE OUT fit GROUPS [WEIGHTS]
    python3 .tools/pz-model-packs/pile_tools.py MODULE OUT bake
    python3 .tools/pz-model-packs/pile_tools.py MODULE OUT preview
    python3 .tools/pz-model-packs/pile_tools.py OUT before-after NAME...

masks    OUT/classes.png: source beside the part masks, one colour each.
show     scores (per-part IoU, fit, iou) and OUT/overlay.png (whole silhouette
         then each part; red model only, blue source only).
fit      fits P in parameter groups, e.g. '[["x0","x1"],["h"]]', then all of
         them finely. WEIGHTS ('{"legs": 2}') weights part IoUs; overall fit
         always counts 3x. Starts from OUT/fit.json if present and writes it.
bake     writes OUT/fit.json values into the module's P literal.
preview  OUT/close.png (source, front, rear at 600 px) and OUT/views.png
         (source, front, rear, both sides) of the mesh make() returns
         through community_salvage_reference, i.e. what the build ships.
before-after  OUT/before_after.png: source, the live pack's model, then
         the model the generators produce now, front, rear and sides.
"""

import importlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))

import source_fit as sf  # noqa: E402

OWNER = "UnofficialMappersCommunityTilePack"
PACK = WORKSPACE / "mods" / "cjsCommunityTilePack3DModels"
AUDIT = WORKSPACE / ".runtime/model-map-audit/audit.json"
PALETTE = [(230, 60, 60), (60, 200, 60), (70, 110, 255), (240, 220, 60), (250, 250, 250),
           (200, 90, 230), (60, 220, 220), (255, 150, 40), (150, 150, 150), (120, 70, 30)]


def art(names):
    from match_semantics import load_art

    return load_art(json.loads(AUDIT.read_text()), OWNER, set(names))


def source(mod):
    values, image = art([mod.NAME])[mod.NAME]
    if list(values) != list(mod.CANVAS):
        print(f"note: packed values {list(values)} differ from CANVAS {mod.CANVAS}")
    return values, image.convert("RGBA")


def load_fit(mod, out):
    f = out / "fit.json"
    if f.exists():
        mod.P.update(json.loads(f.read_text()))


class _Faces:
    def __init__(self, faces):
        self.faces = faces


def scorer(mod, values, image):
    canvas = sf.source_canvas(values, image)
    masks = mod.masks(canvas)
    parts = list(masks)
    silhouette = sf.source_silhouette(values, image)

    def render():
        return sf.render(_Faces(mod.labelled(mod.P)), values,
                         lambda part: parts.index(part) if part in parts else len(parts))

    def scores():
        sil, lab = render()
        out = {k: sf.iou(lab == parts.index(k), masks[k]) for k in parts}
        out["fit"] = sf.tolerant_fit(sil, silhouette)
        out["iou"] = sf.iou(sil, silhouette)
        return out

    return canvas, masks, parts, silhouette, render, scores


def overlay(out, canvas, masks, parts, silhouette, render):
    sil, lab = render()

    def diff(model, src, both):
        o = np.full(model.shape + (3,), 30, np.uint8)
        o[model & src] = both
        o[model & ~src] = (230, 40, 40)
        o[~model & src] = (40, 90, 230)
        return o

    panels = [canvas[..., :3].astype(np.uint8), diff(sil, silhouette, (200, 200, 200))]
    panels += [diff(lab == parts.index(k), masks[k], (230, 210, 40)) for k in parts]
    o = Image.fromarray(np.concatenate(panels, 1)[40:256])
    o.resize((o.width * 2, o.height * 2), Image.Resampling.NEAREST).save(out / "overlay.png")
    print(out / "overlay.png", "panels: source, silhouette,", ", ".join(parts))


def cmd_masks(mod, out):
    values, image = source(mod)
    canvas = sf.source_canvas(values, image)
    o = np.zeros(canvas.shape[:2] + (3,), np.uint8)
    for i, (k, m) in enumerate(mod.masks(canvas).items()):
        o[m] = PALETTE[i % len(PALETTE)]
        print(i, k, PALETTE[i % len(PALETTE)], int(m.sum()))
    o = np.concatenate([canvas[..., :3].astype(np.uint8), o], 1)[40:256]
    Image.fromarray(o).resize((o.shape[1] * 3, o.shape[0] * 3),
                              Image.Resampling.NEAREST).save(out / "classes.png")
    print(out / "classes.png")


def cmd_fit(mod, out, groups=None, weights=None):
    values, image = source(mod)
    load_fit(mod, out)
    canvas, masks, parts, silhouette, render, scores = scorer(mod, values, image)
    rounded = lambda s: {k: round(v, 3) for k, v in s.items()}  # noqa: E731
    if groups is None:
        print(rounded(scores()))
    else:
        weights = weights or {}

        def objective():
            s = scores()
            return sum(weights.get(k, 1.0) * s[k] for k in parts) + 3 * s["fit"]

        print("start", rounded(scores()))
        for g in groups:
            sf.fit(objective, mod.P, g, step=0.03, rounds=3)
        sf.fit(objective, mod.P, sum(groups, []), step=0.01, rounds=2)
        print("end", rounded(scores()))
        (out / "fit.json").write_text(json.dumps(mod.P))
        print(json.dumps({k: round(v, 4) for k, v in mod.P.items()}))
    overlay(out, canvas, masks, parts, silhouette, render)


def cmd_bake(mod, out):
    fitted = json.loads((out / "fit.json").read_text())
    path = Path(mod.__file__)
    text = path.read_text()
    for k, v in fitted.items():
        text, n = re.subn(r'("%s": )-?[0-9.]+(e-?[0-9]+)?' % re.escape(k),
                          lambda m: m.group(1) + repr(round(v, 4)), text, count=1)
        if n != 1:
            raise SystemExit(f"bake: {k} not found once in {path.name}'s P")
    path.write_text(text)
    print(f"baked {len(fitted)} values into {path.name}")


def built(name):
    import community_salvage_reference as csr
    from model_geometry import Atlas

    values, image = art([name])[name]
    images = {}
    mesh, _ = csr.make(name, values, image, images)
    return image, mesh, Atlas(images)


def cmd_preview(mod, out):
    from render_preview import render

    image, mesh, atlas = built(mod.NAME)
    src = image.crop(image.getbbox())
    src = src.resize((src.width * 540 // src.height, 540), Image.Resampling.NEAREST)
    close = Image.new("RGB", (1800, 600), (33, 38, 45))
    close.paste(src, ((600 - src.width) // 2, 30), src)
    close.paste(render(mesh, atlas, size=600), (600, 0))
    close.paste(render(mesh, atlas, True, size=600), (1200, 0))
    close.save(out / "close.png")
    views = [("Source", None), ("Front", (0, False)), ("Rear", (0, True)),
             ("Side", (90, False)), ("Other side", (270, False))]
    sheet = Image.new("RGB", (220 * len(views), 240), (33, 38, 45))
    d = ImageDraw.Draw(sheet)
    thumb = image.crop(image.getbbox())
    thumb.thumbnail((210, 205))
    for i, (label, v) in enumerate(views):
        if v is None:
            sheet.paste(thumb, (i * 220 + (220 - thumb.width) // 2, (220 - thumb.height) // 2),
                        thumb)
        else:
            sheet.paste(render(mesh.transformed(v[0]), atlas, v[1]), (i * 220, 0))
        d.text((i * 220 + 6, 224), label, fill="white")
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.Resampling.LANCZOS).save(
        out / "views.png")
    print(out / "close.png", out / "views.png", mesh.triangles(), "triangles")


def cmd_before_after(out, names):
    from preview_assembly import assemble
    from render_preview import render

    sources = art(names)
    sheet = Image.new("RGB", (6 * 300, len(names) * 320), (33, 38, 45))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        values, image = sources[n]
        s = image.crop(image.getbbox())
        s = s.resize((s.width * 2, s.height * 2), Image.Resampling.NEAREST)
        s.thumbnail((290, 300))
        sheet.paste(s, (5, i * 320 + 5), s)
        live, live_atlas = assemble(PACK, [n])
        sheet.paste(render(live, live_atlas).resize((290, 290)), (300, i * 320))
        _, mesh, atlas = built(n)
        for j, (deg, rear) in enumerate(((0, False), (0, True), (90, False), (270, False))):
            sheet.paste(render(mesh.transformed(deg), atlas, rear).resize((290, 290)),
                        (300 * (j + 2), i * 320))
        d.text((10, i * 320 + 300), f"{n}  source | live | new front, rear, sides",
               fill="white")
    sheet.save(out / "before_after.png")
    print(out / "before_after.png")


def main(argv):
    if len(argv) >= 3 and argv[1] == "before-after":
        out = Path(argv[0])
        out.mkdir(parents=True, exist_ok=True)
        return cmd_before_after(out, argv[2:])
    module, out, command = argv[0], Path(argv[1]), argv[2]
    out.mkdir(parents=True, exist_ok=True)
    mod = importlib.import_module(module)
    if command == "masks":
        cmd_masks(mod, out)
    elif command == "show":
        cmd_fit(mod, out)
    elif command == "fit":
        cmd_fit(mod, out, json.loads(argv[3]), json.loads(argv[4]) if len(argv) > 4 else None)
    elif command == "bake":
        cmd_bake(mod, out)
    elif command == "preview":
        cmd_preview(mod, out)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
