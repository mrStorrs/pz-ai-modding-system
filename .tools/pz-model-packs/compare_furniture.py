"""Compare source art and installed/rebuilt whole furniture assemblies."""

import argparse, json
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw
from match_semantics import load_art
from preview_assembly import assemble
from render_preview import render


def source_painter_order(names, sprites):
    def depth(name):
        gx, gy = map(
            int, sprites[name]["properties"].get("SpriteGridPos", "0,0").split(",")
        )
        return gx + gy, gx, gy, name

    return sorted(names, key=depth)


def source_grid_variants(names, sprites):
    slots = defaultdict(list)
    for name in sorted(names, key=lambda name: int(name.rsplit("_", 1)[1])):
        slots[sprites[name]["properties"].get("SpriteGridPos", "0,0")].append(name)
    count = max((len(options) for options in slots.values()), default=0)
    return [
        [options[min(index, len(options) - 1)] for options in slots.values()]
        for index in range(count)
    ]


def main(
    before,
    after,
    output,
    all_models=False,
    prefix="Begonia detailed ",
    sheet_prefixes=(),
    every_facing=False,
    sprites=(),
):
    coverage = json.loads((after / "coverage.json").read_text())
    groups = {}
    wanted = set(sprites)
    for name, entry in coverage["sprites"].items():
        if wanted and name not in wanted:
            continue
        if sheet_prefixes and not name.startswith(tuple(sheet_prefixes)):
            continue
        if not all_models and not entry.get("authored_shape", "").startswith(prefix):
            continue
        p = entry["properties"]
        key = (
            name.rsplit("_", 1)[0],
            p.get("GroupName", ""),
            p.get("CustomName", ""),
            p.get("Facing", "S"),
        )
        groups.setdefault(key, []).append(name)
    variants = {}
    for key, names in groups.items():
        if any("SpriteGridPos" in coverage["sprites"][n]["properties"] for n in names):
            assemblies = source_grid_variants(names, coverage["sprites"])
            for index, assembly in enumerate(assemblies, 1):
                variant = f"variant {index}" if len(assemblies) > 1 else ""
                variants[key[:-1] + (variant, key[-1])] = assembly
        else:
            for i, name in enumerate(
                sorted(names, key=lambda n: int(n.rsplit("_", 1)[1]))
            ):
                variants[key[:-1] + (f"variant {i + 1}", key[-1])] = [name]
    chosen = {}
    for key, names in sorted(
        variants.items(),
        key=lambda item: (
            {"S": 0, "E": 1, "W": 2, "N": 3}.get(item[0][-1], 4),
            item[0],
        ),
    ):
        chosen.setdefault(key if every_facing else key[:-1], names)
    report = json.loads(
        (
            Path(__file__).resolve().parents[2] / ".runtime/model-map-audit/audit.json"
        ).read_text()
    )
    art = load_art(
        report,
        coverage["source_owner"],
        {n for names in chosen.values() for n in names},
    )
    output.mkdir(parents=True, exist_ok=True)
    entries = list(chosen.items())
    for start in range(0, len(entries), 5):
        sheet = Image.new("RGB", (1100, 1250), (33, 38, 45))
        draw = ImageDraw.Draw(sheet)
        for i, (key, names) in enumerate(entries[start : start + 5]):
            y = i * 250
            source = Image.new("RGBA", (1600, 1600))
            for name in source_painter_order(names, coverage["sprites"]):
                values, im = art[name]
                p = coverage["sprites"][name]["properties"]
                gx, gy = map(int, p.get("SpriteGridPos", "0,0").split(","))
                scale = 1 if tuple(values[-2:]) == (64, 128) else 2
                source.alpha_composite(
                    im,
                    (
                        600 + values[4] + (gx - gy) * 32 * scale,
                        500 + values[5] + (gx + gy) * 16 * scale,
                    ),
                )
            source = source.crop(source.getbbox())
            source.thumbnail((210, 205))
            sheet.paste(
                source,
                ((220 - source.width) // 2, y + (220 - source.height) // 2),
                source,
            )
            for col, root, deg, rear in (
                (1, before, 0, False),
                (2, after, 0, False),
                (3, after, 0, True),
                (4, after, 90, False),
            ):
                if col == 1 and not all(
                    (before / "42.22/media/models" / (name + ".obj")).is_file()
                    for name in names
                ):
                    draw.text(
                        (col * 220 + 56, y + 104), "No baseline model", fill="white"
                    )
                    continue
                mesh, atlas = assemble(root, names)
                sheet.paste(render(mesh.transformed(deg), atlas, rear), (col * 220, y))
            for col, label in enumerate(
                (
                    "Source art",
                    "Installed before",
                    "Rebuilt front",
                    "Rebuilt rear",
                    "Rebuilt side",
                )
            ):
                draw.text((col * 220 + 5, y + 221), label, fill="white")
            draw.text(
                (5, y + 237),
                " / ".join(key) + " / " + ", ".join(n.rsplit("_", 1)[1] for n in names),
                fill="white",
            )
        sheet.save(output / f"{start // 5:02d}.png")
    (output / "comparisons.json").write_text(
        json.dumps(
            [{"label": list(key), "sprites": names} for key, names in entries], indent=2
        )
        + "\n"
    )
    print(len(entries), "family comparisons:", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--all",
        action="store_true",
        help="Compare every family, including models awaiting quality review",
    )
    parser.add_argument("--prefix", default="Begonia detailed ")
    parser.add_argument("--sheet-prefix", action="append", default=[])
    parser.add_argument("--every-facing", action="store_true")
    parser.add_argument("--sprite", action="append", default=[])
    parser.add_argument(
        "--batch",
        type=Path,
        help="JSON with title and designs mapping labels to ordered sprite IDs; first sprite represents the design",
    )
    parser.add_argument(
        "--revision", help="Pre-edit Git revision in the before repository"
    )
    parser.add_argument("--art", type=Path, help="Source texture pack for the batch")
    parser.add_argument("--native-geometry", type=Path,
                        help="MeshBuilder JSON for sprites listed in the batch native_fallbacks mapping")
    args = parser.parse_args()
    if args.batch:
        if not args.revision or not args.art:
            parser.error("--batch requires --revision and --art")
        from batch_views import batch

        batch(args)
        raise SystemExit(0)
    main(
        args.before,
        args.after,
        args.output,
        args.all,
        args.prefix,
        args.sheet_prefix,
        args.every_facing,
        args.sprite,
    )
