"""Export and audit one parent-finished family without waiting for a pack rebuild."""

import argparse
import math
import hashlib
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
from model_geometry import Atlas
from native_texture_policy import size_source_textures
from match_semantics import load_art
from compare_furniture import main as compare
from inspected_labels import apply as inspected_properties
from raccoon_security_gate import catalogue_entries as security_gate_entries
from source_fit import MIN_FIT, evaluate as source_fit

ROOT = Path(__file__).resolve().parents[2]


def validate_local_uv(mesh, name):
    for points, material, uv in mesh.faces:
        if len(uv) != len(points) or any(
            not math.isfinite(value) or value < -1e-9 or value > 1 + 1e-9
            for pair in uv
            for value in pair
        ):
            raise ValueError(f"Local material UV outside [0,1]: {name} / {material}")


def review(module_path, names, output, approved, before, fit_exception=None):
    output = output.resolve()
    if not output.is_relative_to(ROOT / ".runtime"):
        raise ValueError("Family review exports must stay under workspace .runtime")
    if len(names) != len(set(names)) or not names:
        raise ValueError("Specify a nonempty unique sprite list")
    template = json.loads((approved / "coverage.json").read_text())
    for group in ("source_packs", "source_tiledefs", "source_geometry"):
        for entry in template[group]:
            if (
                hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
                != entry["sha256"]
            ):
                raise ValueError("Source drift: " + entry["path"])
    report = json.loads((ROOT / ".runtime/model-map-audit/audit.json").read_text())
    owner = template["source_owner"]
    report["custom_moveables"].update(security_gate_entries(report, owner))
    artwork = load_art(report, owner, set(template["sprites"]) | set(names))
    source_bytes = module_path.read_bytes()
    spec = importlib.util.spec_from_file_location("parent_family_review", module_path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(source_bytes, str(module_path), "exec"), module.__dict__)
    images, meshes, coverage = {}, {}, {"source_owner": owner, "sprites": {}}
    for name in names:
        if report["custom_moveables"][name]["owner"] != owner:
            raise ValueError("Incorrect source owner: " + name)
        props = report["custom_moveables"][name]["properties"]
        values, image = artwork[name]
        result = module.make(owner, name, props, values, image, images, artwork)
        if result is None:
            raise ValueError("Generator rejected assigned sprite: " + name)
        mesh, description = result
        if not isinstance(description, str):
            raise ValueError("Generator description must be a string: " + name)
        validate_local_uv(mesh, name)
        render_props = inspected_properties(owner, name, props)
        meshes[name] = mesh
        coverage["sprites"][name] = {
            "properties": props,
            "render_properties": render_props,
            "authored_shape": description,
            "triangles": mesh.triangles(),
        }
    # Fixed-projection gate: the model must cover the sprite it replaces.
    fit_scores, fit_failures = source_fit(meshes, artwork, output / "source_fit")
    for name, scores in fit_scores.items():
        coverage["sprites"][name]["source_fit"] = scores
    if fit_exception:
        coverage["source_fit_exception"] = fit_exception
    models = output / "42.22/media/models"
    models.mkdir(parents=True, exist_ok=True)
    for source in getattr(module, "ATTRIBUTION_FILES", ()):
        (models / source.name).write_bytes(source.read_bytes())
    for name, mesh in meshes.items():
        record = coverage["sprites"][name]
        size_source_textures(
            images,
            name,
            artwork[name][0],
            record["render_properties"],
            record["authored_shape"],
            mesh.triangles(),
        )
    atlas = Atlas(images)
    atlas.image.save(models / "placeables.png")
    (models / "placeables.mtl").write_text(
        "newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd placeables.png\n"
    )
    manifest = ["id=parent-family-review", "name=Parent Family Review", "format=1"]
    for name, mesh in meshes.items():
        mesh.write(models / (name + ".obj"), atlas)
        manifest += [f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"]
    (models / "package.properties").write_text("\n".join(manifest) + "\n")
    (output / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    game = Path(
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid"
    )
    mods = Path(
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods"
    )
    with tempfile.TemporaryDirectory(prefix="family-audit-") as classes:
        subprocess.run(
            [
                "javac",
                "--release",
                "17",
                "-d",
                classes,
                str(approved / "tests/ModelPackAudit.java"),
            ],
            check=True,
        )
        cp = f"{classes}:{mods}/Viewpoint/42/media/java/client/Viewpoint.jar:{game}/projectzomboid.jar"
        result = subprocess.run(
            [
                str(game / "jre64/bin/java"),
                "-Xmx1024m",
                "-Djava.awt.headless=true",
                "-cp",
                cp,
                "ModelPackAudit",
                str(models),
                str(len(names)),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        (output / "native.log").write_text(result.stdout + result.stderr)
        if result.returncode:
            print(result.stdout + result.stderr)
        result.check_returncode()
        print(result.stdout.strip())
    compare(
        before,
        output,
        output / "comparisons",
        all_models=True,
        every_facing=True,
        sprites=names,
    )
    if module_path.read_bytes() != source_bytes:
        raise ValueError("Generator changed during its review export")
    (output / "generator.py").write_bytes(source_bytes)
    for name, scores in fit_scores.items():
        print(f"{name} fit {scores['fit']} (IoU {scores['silhouette_iou']})")
    if fit_failures and not fit_exception:
        raise SystemExit(
            f"Source fit below {MIN_FIT}: {', '.join(fit_failures)}. "
            f"Inspect {output / 'source_fit'}; fix the model, or pass "
            "--fit-exception REASON when the sprite cannot be matched (e.g. "
            "art drawn outside its own tile)."
        )
    print(
        "Generator scores only: after the integration build, rerun "
        "`source_fit.py built SPRITES --pack WORKTREE` and require the same "
        "scores (pack wrappers can still transform or repaint the mesh)."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("module", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("sprites", nargs="+")
    parser.add_argument(
        "--approved",
        type=Path,
        default=ROOT
        / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
    )
    parser.add_argument(
        "--fit-exception",
        help="Recorded reason to accept a silhouette IoU below the gate",
    )
    parser.add_argument(
        "--before",
        type=Path,
        help="Baseline pack; defaults to the primary copy of --approved when available",
    )
    args = parser.parse_args()
    baseline = args.before
    if baseline is None:
        primary = ROOT / "mods" / args.approved.name
        baseline = primary if (primary / "coverage.json").is_file() else args.approved
    review(
        args.module.resolve(),
        args.sprites,
        args.output,
        args.approved,
        baseline,
        args.fit_exception,
    )
