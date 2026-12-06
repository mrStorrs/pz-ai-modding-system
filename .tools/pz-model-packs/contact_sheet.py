"""Inspect one original sprite per unresolved furniture family."""

from pathlib import Path
import argparse, json, re
from PIL import Image, ImageDraw
from source_assets import texturepack

WORKSPACE = Path(__file__).resolve().parents[2]


def main(owner, variants=False, pattern=None):
    audit = json.loads((WORKSPACE / ".runtime/model-map-audit/audit.json").read_text())
    _, modid = json.loads((Path(__file__).parent / "owners.json").read_text())[owner]
    coverage = json.loads((WORKSPACE / "mods" / modid / "coverage.json").read_text())
    groups = {}
    for n in sorted(coverage["unresolved"]):
        p = audit["custom_moveables"][n]["properties"]
        key = (n.rsplit("_", 1)[0], p.get("GroupName", ""), p.get("CustomName", ""))
        if pattern and not re.search(pattern, n + " " + " ".join(key[1:]), re.I):
            continue
        if variants:
            key = (n, *key[1:])
        groups.setdefault(key, []).append(n)
    wanted = {names[0] for names in groups.values()}
    art = {}
    for root in audit["active_mods"][owner]["roots"]:
        for stem in dict.fromkeys(audit["active_mods"][owner]["meta"].get("pack", [])):
            path = Path(root) / "media/texturepacks" / (stem + ".pack")
            if path.exists():
                art.update(texturepack(path, wanted))
    output = (
        WORKSPACE
        / ".runtime/model-map-audit/contacts"
        / (modid + ("-variants" if variants else ""))
    )
    output.mkdir(parents=True, exist_ok=True)
    for old in output.glob("*.png"):
        if re.fullmatch(r"\d{2}\.png", old.name):
            old.unlink()
    entries = list(groups.items())
    for start in range(0, len(entries), 36):
        sheet = Image.new("RGB", (1080, 6 * 215), (49, 55, 61))
        draw = ImageDraw.Draw(sheet)
        for i, (key, names) in enumerate(entries[start : start + 36]):
            x = i % 6 * 180
            y = i // 6 * 215
            n = names[0]
            if n in art:
                im = art[n][1].copy()
                im.thumbnail((174, 155))
                sheet.paste(im, (x + (174 - im.width) // 2, y), im)
            draw.text((x + 2, y + 157), n, fill="white")
            label = " ".join(key[1:])
            for j in range(0, min(len(label), 60), 27):
                draw.text(
                    (x + 2, y + 172 + j // 27 * 13), label[j : j + 27], fill="white"
                )
        sheet.save(output / f"{start//36:02d}.png")
    (output / "families.json").write_text(
        json.dumps(
            [{"sprite": ns[0], "family": key, "variants": ns} for key, ns in entries],
            indent=2,
        )
    )
    print(owner, len(groups), "families", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("owner")
    parser.add_argument("--variants", action="store_true")
    parser.add_argument("--filter")
    args = parser.parse_args()
    main(args.owner, args.variants, args.filter)
