"""Render every generated OBJ from front/rear and flag empty views for review."""

from pathlib import Path
import argparse, json
from PIL import Image, ImageDraw
from preview_pack import read_obj
from render_preview import render


def main(root, output):
    coverage = json.loads((root / "coverage.json").read_text())
    names = sorted(coverage["sprites"])
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for start in range(0, len(names), 8):
        sheet = Image.new("RGB", (880, 980), (33, 38, 45))
        draw = ImageDraw.Draw(sheet)
        for i, name in enumerate(names[start : start + 8]):
            mesh, atlas = read_obj(root / "42.22/media/models" / (name + ".obj"))
            visible = []
            for j, rear in enumerate((False, True)):
                picture = render(mesh, atlas, rear)
                visible.append(sum(rgb != (33, 38, 45) for rgb in picture.getdata()))
                x = i % 2 * 440 + j * 220
                y = i // 2 * 245
                sheet.paste(picture, (x, y))
                draw.text((x + 3, y + 221), name[:31], fill="white")
                draw.text((x + 3, y + 234), "rear" if rear else "front", fill="white")
            results[name] = {
                "front_pixels": visible[0],
                "rear_pixels": visible[1],
                "needs_review": min(visible) < 32,
            }
        sheet.save(output / f"{start//8:03d}.png")
        print(
            root.name,
            start + len(names[start : start + 8]),
            "/",
            len(names),
            flush=True,
        )
    (output / "visibility.json").write_text(json.dumps(results, indent=2) + "\n")
    print(
        "Empty/near-empty view flags:", sum(e["needs_review"] for e in results.values())
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.root, args.output)
