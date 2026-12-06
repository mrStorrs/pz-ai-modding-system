"""Find exact source-art silhouettes with an unambiguous authored native mesh."""

from pathlib import Path
import collections, hashlib, json, re
from PIL import Image
from source_assets import texturepack

WORKSPACE = Path(__file__).resolve().parents[2]
AUDIT = WORKSPACE / ".runtime/model-map-audit"


def stencil(values, image):
    _, _, w, h, ox, oy, ow, oh = values
    if ow > 512 or oh > 1024:
        return None
    canvas = Image.new("L", (ow, oh))
    canvas.paste(image.getchannel("A").point(lambda a: 255 if a > 127 else 0), (ox, oy))
    if canvas.getbbox() is None:
        return None
    return canvas


def silhouette(values, image):
    canvas = stencil(values, image)
    if canvas is None:
        return None
    return (*canvas.size, hashlib.sha256(canvas.tobytes()).hexdigest())


def artwork(values, image):
    _, _, w, h, ox, oy, ow, oh = values
    if ow > 512 or oh > 1024:
        return None
    canvas = Image.new("RGBA", (ow, oh))
    canvas.paste(image, (ox, oy))
    return (*canvas.size, hashlib.sha256(canvas.convert("RGBa").tobytes()).hexdigest())


def main():
    report = json.loads((AUDIT / "audit.json").read_text())
    geometries = {}
    roots = {k: v["roots"] for k, v in report["active_mods"].items()}
    roots["game"] = [
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid"
    ]
    for e in json.loads((AUDIT / "geometry/index.json").read_text()):
        if e["ok"]:
            geometries.setdefault(e["owner"], {}).update(
                json.loads((WORKSPACE / e["output"]).read_text())["meshes"]
            )
    aliases = {}
    for owner, paths in roots.items():
        for root in paths:
            path = Path(root) / "media/tileDepthTextureAssignments.txt"
            if path.exists():
                aliases.setdefault(owner, {}).update(
                    re.findall(
                        r"^\s*([\w.-]+)\s*=\s*([\w.-]+)\s*,",
                        path.read_text(errors="replace"),
                        re.M,
                    )
                )

    def resolve(owner, name, seen=None):
        seen = set() if seen is None else set(seen)
        if (owner, name) in seen:
            return None
        seen.add((owner, name))
        if name in geometries.get(owner, {}):
            return owner, name
        target = aliases.get(owner, {}).get(name)
        if target:
            return resolve(owner, target, seen) or resolve("game", target, seen)
        if owner != "game":
            return resolve("game", name, seen)
        return None

    shapes = collections.defaultdict(dict)
    colored_shapes = collections.defaultdict(dict)
    masks = {}
    buckets = collections.defaultdict(list)
    for owner in roots:
        models = {
            n: resolve(owner, n)
            for n in set(geometries.get(owner, {})) | set(aliases.get(owner, {}))
        }
        models = {n: ref for n, ref in models.items() if ref}
        if not models:
            continue
        for root in roots[owner]:
            media = Path(root) / "media"
            stems = (
                ["Tiles2x"]
                if owner == "game"
                else dict.fromkeys(report["active_mods"][owner]["meta"].get("pack", []))
            )
            for stem in stems:
                p = media / "texturepacks" / (stem + ".pack")
                if not p.exists():
                    continue
                for n, (values, image) in texturepack(p, set(models)).items():
                    key = silhouette(values, image)
                    if key is None:
                        continue
                    if key not in masks:
                        canvas = stencil(values, image)
                        bbox = canvas.getbbox()
                        bits = int.from_bytes(canvas.convert("1").tobytes(), "little")
                        masks[key] = (bbox, bits)
                        buckets[key[:2]].append(key)
                    # UVs differ for mirrored sides; only positions and normals determine shape ambiguity.
                    ref = models[n]
                    data = geometries[ref[0]][ref[1]]
                    signature = hashlib.sha256(
                        json.dumps(
                            [
                                [
                                    round(x, 4)
                                    for x in data[i : i + 3] + data[i + 5 : i + 8]
                                ]
                                for i in range(0, len(data), 8)
                            ]
                        ).encode()
                    ).hexdigest()
                    shapes[key].setdefault(signature, ref)
                    colored_shapes[artwork(values, image)].setdefault(signature, ref)
        print(owner, len(models), "indexed", flush=True)
    matches = {}
    configs = json.loads((Path(__file__).parent / "owners.json").read_text())
    for owner, (_, modid) in configs.items():
        coverage = json.loads((WORKSPACE / "mods" / modid / "coverage.json").read_text())
        wanted = set(coverage["requested_candidates"])
        for root in roots[owner]:
            for stem in dict.fromkeys(
                report["active_mods"][owner]["meta"].get("pack", [])
            ):
                p = Path(root) / "media/texturepacks" / (stem + ".pack")
                if not p.exists():
                    continue
                for n, (values, image) in texturepack(p, wanted).items():
                    key = silhouette(values, image)
                    group = shapes.get(key, {})
                    exact = colored_shapes.get(artwork(values, image), {})
                    if len(exact) == 1:
                        matches[n] = {
                            "owner": owner,
                            "source": next(iter(exact.values())),
                            "evidence": "exact full-canvas premultiplied RGBA; unique authored shape",
                        }
                    elif len(group) == 1:
                        matches[n] = {
                            "owner": owner,
                            "source": next(iter(group.values())),
                            "evidence": "exact full-canvas alpha silhouette; unique authored shape",
                        }
                    elif not group and key:
                        canvas = stencil(values, image)
                        bbox = canvas.getbbox()
                        bits = int.from_bytes(canvas.convert("1").tobytes(), "little")
                        scores = []
                        for candidate in buckets[key[:2]]:
                            other, mask = masks[candidate]
                            if max(abs(a - b) for a, b in zip(bbox, other)) > 2:
                                continue
                            score = (bits & mask).bit_count() / (
                                bits | mask
                            ).bit_count()
                            if score >= 0.985:
                                scores.append((score, candidate))
                        if scores:
                            best = max(v[0] for v in scores)
                            choices = {
                                signature: ref
                                for score, k in scores
                                if score >= best - 0.002
                                for signature, ref in shapes[k].items()
                            }
                            if len(choices) == 1:
                                matches[n] = {
                                    "owner": owner,
                                    "source": next(iter(choices.values())),
                                    "evidence": f"full-canvas alpha IoU {best:.5f}; bounds within 2px; unique authored shape",
                                }
        print(
            owner,
            "unambiguous matches",
            sum(v["owner"] == owner for v in matches.values()),
            flush=True,
        )
    (AUDIT / "geometry/silhouette-matches.json").write_text(
        json.dumps(matches, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
