"""Build a portable model-family review from the numbered worker directories."""
import argparse
import base64
import json
from html import escape
from io import BytesIO
from pathlib import Path
import re

from PIL import Image


def read_batch(directory):
    cards = json.loads((directory / "batch.json").read_text())
    ids = [card["queue_id"] for card in cards]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Expected at least one family and unique queue IDs")
    return cards


def views(path):
    with Image.open(path) as image:
        if image.size != (900, 200):
            raise ValueError(f"{path}: expected a 900 × 200 worker strip")
        buffer = BytesIO()
        image.crop((180, 0, 900, 200)).save(buffer, "WEBP", lossless=True, method=0)
        return buffer.getvalue()


def assembled_images(directory):
    stems = {"assembly", "assemblies", "assembled", "assembly-review", "assembly-comparison"}
    for path in sorted(directory.iterdir()):
        stem = path.stem.lower()
        if path.suffix.lower() not in {".png", ".jpg", ".webp"}:
            continue
        if stem in stems or (stem.startswith("assembled-") and "source" not in stem and "fit" not in stem):
            with Image.open(path) as image:
                image.thumbnail((1800, 1200))
                buffer = BytesIO()
                image.convert("RGB").save(buffer, "WEBP", quality=90)
                yield buffer.getvalue()


def build(batch, catalogue, output, title, previous):
    cards = read_batch(batch)
    previous_views = {}
    if previous:
        for index, card in enumerate(read_batch(previous), 1):
            for sprite, key in card["variants"]:
                previous_views[card["queue_id"], key] = previous / f"{index:02}/new/{sprite}.webp"

    pictures = {}
    ids = {}

    def embed(data, mime):
        if data not in ids:
            key = str(len(ids))
            ids[data] = key
            pictures[key] = f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")
        return ids[data]

    for index, card in enumerate(cards, 1):
        directory = batch / f"{index:02}"
        review = (directory / "review.md").read_text().strip()
        if not review or not card["variants"]:
            raise ValueError(f"{directory}: missing review or variants")
        card.pop("rating", None)
        card["review"] = review
        card["assemblies"] = [embed(data, "webp") for data in assembled_images(directory)]
        for variant in card["variants"]:
            sprite, key = variant
            ref = catalogue / "refs" / (key + ".png")
            current = previous_views[card["queue_id"], key] if previous else catalogue / "images" / (key + ".webp")
            variant[:] = [sprite, embed(ref.read_bytes(), "png"), embed(views(current), "webp"),
                          embed(views(directory / "new" / (sprite + ".webp")), "webp")]

    template = (Path(__file__).resolve().parents[1] / "assets/family-review.html").read_text()
    template = template.replace("Model family review", escape(title)).replace(
        'content="review-rated.html"', f'content="{escape(output.stem)}-rated.html"'
    )
    payloads = {"catalog": cards, "pictures": pictures}
    def fill(match):
        payload = json.dumps(payloads[match[2]], separators=(",", ":")).replace("<", "\\u003c")
        return match[1] + payload + "</script>"
    page, count = re.subn(r'(<script type="application/json" id="(catalog|pictures)">)[^<]*</script>', fill, template)
    if count != 2:
        raise ValueError("Missing template data slots")
    with output.open("x", encoding="utf-8") as file:
        file.write(page)
    print(f"{len(cards)} families, {sum(len(c['variants']) for c in cards)} variants: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", default="Model family review")
    parser.add_argument("--previous-batch", type=Path, help="Use this batch's new renders as the retry baseline")
    args = parser.parse_args()
    build(args.batch, args.catalogue, args.output, args.title, args.previous_batch)
