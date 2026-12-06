"""Inspect complete source furniture assemblies instead of isolated grid slices."""

from pathlib import Path
import argparse, collections, json, re
from PIL import Image, ImageDraw
from match_semantics import load_art

WORKSPACE = Path(__file__).resolve().parents[2]


def main(owner, pattern, output):
    report = json.loads((WORKSPACE / ".runtime/model-map-audit/audit.json").read_text())
    display, modid = json.loads((Path(__file__).parent / "owners.json").read_text())[
        owner
    ]
    coverage = json.loads((WORKSPACE / "mods" / modid / "coverage.json").read_text())
    groups = collections.defaultdict(list)
    for name in coverage["requested_candidates"]:
        p = report["custom_moveables"][name]["properties"]
        label = p.get("GroupName", "") + " " + p.get("CustomName", "")
        if re.search(pattern, name + " " + label, re.I):
            groups[(name.rsplit("_", 1)[0], label, p.get("Facing", ""))].append(name)
    wanted = {n for names in groups.values() for n in names}
    art = load_art(report, owner, wanted)
    assemblies = []
    for key, names in sorted(groups.items()):
        chunks = []
        current = {}
        for name in sorted(names, key=lambda n: int(n.rsplit("_", 1)[1])):
            p = report["custom_moveables"][name]["properties"]
            pos = tuple(map(int, p.get("SpriteGridPos", "0,0").split(",")))
            if pos in current:
                chunks.append(current)
                current = {}
            current[pos] = name
        if current:
            chunks.append(current)
        for chunk in chunks:
            layers = []
            for (gx, gy), name in sorted(
                chunk.items(), key=lambda item: (sum(item[0]), item[0][0])
            ):
                if name not in art:
                    continue
                v, im = art[name]
                scale = 1 if tuple(v[6:]) == (64, 128) else 2
                x = round(v[4] - v[6] / 2 + 32 * scale * (gx - gy))
                y = round(v[5] - (v[7] - 16 * scale) + 16 * scale * (gx + gy))
                layers.append((x, y, im))
            if not layers:
                continue
            x0 = min(x for x, y, im in layers)
            y0 = min(y for x, y, im in layers)
            x1 = max(x + im.width for x, y, im in layers)
            y1 = max(y + im.height for x, y, im in layers)
            canvas = Image.new("RGBA", (x1 - x0, y1 - y0))
            for x, y, im in layers:
                canvas.alpha_composite(im, (x - x0, y - y0))
            bbox = canvas.getbbox()
            if bbox:
                canvas = canvas.crop(bbox)
            assemblies.append((key, chunk, canvas))
    output.mkdir(parents=True, exist_ok=True)
    index = []
    for start in range(0, len(assemblies), 12):
        sheet = Image.new("RGB", (1080, 4 * 300), (40, 45, 52))
        draw = ImageDraw.Draw(sheet)
        for i, (key, chunk, canvas) in enumerate(assemblies[start : start + 12]):
            canvas.thumbnail((350, 235))
            x = i % 3 * 360
            y = i // 3 * 300
            sheet.paste(canvas, (x + (350 - canvas.width) // 2, y), canvas)
            label = (key[1] + " " + key[2]).strip()
            draw.text((x + 3, y + 238), label[:49], fill="white")
            draw.text((x + 3, y + 252), next(iter(chunk.values()))[:49], fill="white")
            draw.text((x + 3, y + 266), f"{len(chunk)} sections", fill="white")
            index.append({"family": key, "sections": list(chunk.values())})
        sheet.save(output / f"{start//12:03d}.png")
    (output / "assemblies.json").write_text(json.dumps(index, indent=2) + "\n")
    print(owner, len(assemblies), "source assemblies", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("owner")
    parser.add_argument("--filter", default=".*")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.owner, args.filter, args.output)
