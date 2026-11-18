"""Preview actual bound OBJ grid sections in their shared world coordinates."""

import argparse, hashlib, json
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
from model_geometry import Mesh
from preview_pack import read_obj
from render_preview import render


def assemble(root, names):
    coverage = json.loads((root / "coverage.json").read_text())
    mesh = Mesh()
    pages = {}
    for name in names:
        part, atlas = read_obj(root / "42.22/media/models" / (name + ".obj"))
        key = hashlib.sha256(atlas.image.tobytes()).hexdigest()
        pages.setdefault(key, atlas.image)
        entry = coverage["sprites"][name]
        props = entry.get("render_properties", entry["properties"])
        gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
        part = part.transformed(dx=gx, dy=gy)
        for index, (ps, material, uv) in enumerate(part.faces):
            mesh.face(ps, key, uv, part.face_normals.get(index))
    image = Image.new(
        "RGBA",
        (max(p.width for p in pages.values()), sum(p.height for p in pages.values())),
    )
    rects = {}
    y = 0
    for key, page in pages.items():
        image.paste(page, (0, y))
        rects[key] = (0, y, page.width, page.height)
        y += page.height
    return mesh, SimpleNamespace(image=image, rects=rects, normalized_uv=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("sprites", nargs="+")
    args = parser.parse_args()
    mesh, atlas = assemble(args.root, args.sprites)
    image = Image.new("RGB", (660, 245), (33, 38, 45))
    for index, (degrees, rear) in enumerate(((0, False), (0, True), (90, False))):
        image.paste(render(mesh.transformed(degrees), atlas, rear), (index * 220, 0))
    ImageDraw.Draw(image).text((5, 224), ", ".join(args.sprites), fill="white")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output)
