"""Preview actual generated OBJ files, including their atlas UVs."""

from pathlib import Path
import argparse, json
from PIL import Image, ImageDraw
from model_geometry import Mesh
from render_preview import render


class Texture:
    normalized_uv = True

    def __init__(self, image):
        self.image = image
        self.rects = {"texture": (0, 0, image.width, image.height)}


def read_obj(path):
    vertices = []
    uv = []
    normals = []
    mesh = Mesh()
    library = None
    for line in path.read_text().splitlines():
        if line.startswith("v "):
            vertices.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("vt "):
            a, b = map(float, line.split()[1:3])
            uv.append((a, 1 - b))
        elif line.startswith("vn "):
            normals.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("mtllib "):
            library = path.parent / line.split(maxsplit=1)[1]
        elif line.startswith("f "):
            ids = [list(map(int, part.split("/"))) for part in line.split()[1:]]
            mesh.face(
                [vertices[item[0] - 1] for item in ids],
                "texture",
                [uv[item[1] - 1] for item in ids],
                (
                    [normals[item[2] - 1] for item in ids]
                    if all(len(item) == 3 for item in ids)
                    else None
                ),
            )
    texture = next(
        l.split(maxsplit=1)[1]
        for l in library.read_text().splitlines()
        if l.startswith("map_Kd ")
    )
    return mesh, Texture(Image.open(library.parent / texture).convert("RGBA"))


def main(root, output):
    coverage = json.loads((root / "coverage.json").read_text())
    items = coverage["sprites"]
    chosen = []
    for word in (
        "counter",
        "bed",
        "chair",
        "shelves",
        "fridge",
        "cabinet",
        "bath",
        "table",
    ):
        for name, entry in items.items():
            props = entry.get("properties", entry)
            label = (
                props.get("GroupName", "") + " " + props.get("CustomName", "")
            ).lower()
            if word in label and name not in chosen:
                chosen.append(name)
                break
    if not chosen:
        chosen = list(items)[:8]
    sheet = Image.new("RGB", (880, ((len(chosen) + 1) // 2) * 245), (33, 38, 45))
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(chosen):
        mesh, atlas = read_obj(root / "42.22/media/models" / (name + ".obj"))
        for j, rear in enumerate((False, True)):
            x = i % 2 * 440 + j * 220
            y = i // 2 * 245
            sheet.paste(render(mesh, atlas, rear), (x, y))
            draw.text(
                (x + 4, y + 222), name + (" rear" if rear else " front"), fill="white"
            )
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.root, args.output)
