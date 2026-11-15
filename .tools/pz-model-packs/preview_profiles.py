"""Compare source artwork with front, rear and side views of each authored profile."""

import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw
from match_semantics import load_art
from preview_pack import read_obj
from render_preview import render


def main(root, output):
    coverage = json.loads((root / "coverage.json").read_text())
    report = json.loads(
        (
            Path(__file__).resolve().parents[2] / ".runtime/model-map-audit/audit.json"
        ).read_text()
    )
    groups = {}
    for name, entry in coverage["sprites"].items():
        label = entry.get("authored_shape") or entry.get("solid_furniture_template")
        if label:
            groups.setdefault(label, name)
    art = load_art(report, coverage["source_owner"], set(groups.values()))
    output.mkdir(parents=True, exist_ok=True)
    entries = sorted(groups.items())
    for start in range(0, len(entries), 4):
        sheet = Image.new("RGB", (880, 980), (33, 38, 45))
        draw = ImageDraw.Draw(sheet)
        for i, (label, name) in enumerate(entries[start : start + 4]):
            y = i * 245
            original = art[name][1].copy()
            original.thumbnail((210, 210))
            sheet.paste(
                original,
                ((220 - original.width) // 2, y + (220 - original.height) // 2),
                original,
            )
            mesh, atlas = read_obj(root / "42.22/media/models" / (name + ".obj"))
            for j, (degrees, rear) in enumerate(
                ((0, False), (0, True), (90, False)), 1
            ):
                sheet.paste(
                    render(mesh.transformed(degrees), atlas, rear), (j * 220, y)
                )
            draw.text((3, y + 222), label[:130], fill="white")
            draw.text((3, y + 235), name, fill="white")
        sheet.save(output / f"{start//4:03d}.png")
    (output / "profiles.json").write_text(json.dumps(groups, indent=2) + "\n")
    print(root.name, len(entries), "profile comparisons")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.root, args.output)
