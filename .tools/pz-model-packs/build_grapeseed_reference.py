#!/usr/bin/env python3
"""Write authored Grapeseed revisions into its existing legacy Viewpoint package."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import grapeseed_floor_placeables
import grapeseed_garden_bench_plants
import grapeseed_garden_floor_props
import grapeseed_garden_shop
import grapeseed_letter_signs
import grapeseed_prints_and_fabric
import grapeseed_road_signs
import grapeseed_facade_letters
import grapeseed_shop_boards
import grapeseed_mascot
import grapeseed_painted_planks
import grapeseed_low_fences
import grapeseed_privacy_fences
import grapeseed_eaves_gutters
import grapeseed_tool_chest
import grapeseed_tool_cabinet
import grapeseed_safe
import grapeseed_downspouts
import grapeseed_finial_fences
import grapeseed_slatted_fences
import grapeseed_picket_fences
import grapeseed_hanging_shoes
import grapeseed_paperco_machines
import grapeseed_station_fixtures
import grapeseed_utility_fixtures
from source_assets import tiledefs
import grapeseed_store_furniture
import grapeseed_curb_inlet
import grapeseed_street_furniture
from match_semantics import load_art
from model_geometry import Atlas
from review_family import validate_local_uv


ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / ".runtime/model-map-audit/audit.json"
OWNER = "42Grapeseed"
PACK_ID = "cjsGrapeseed3DModels"
LIVE = (
    Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0")
    / "user-data/Zomboid/mods"
    / PACK_ID
)
FIXED = (
    *grapeseed_curb_inlet.NAMES,
    *grapeseed_painted_planks.NAMES,
    *grapeseed_low_fences.NAMES,
    *grapeseed_privacy_fences.NAMES,
    *grapeseed_eaves_gutters.NAMES,
    *grapeseed_downspouts.NAMES,
    *grapeseed_finial_fences.NAMES,
    *grapeseed_slatted_fences.NAMES,
    *grapeseed_picket_fences.NAMES,
    *grapeseed_hanging_shoes.NAMES,
    *grapeseed_paperco_machines.NAMES,
    *grapeseed_facade_letters.NAMES,
    *grapeseed_shop_boards.NAMES,
    *grapeseed_letter_signs.FIXED,
    *grapeseed_mascot.NAMES,
    *grapeseed_station_fixtures.NAMES,
    *grapeseed_utility_fixtures.NAMES,
)
STAGES = (
    ("curb-inlet", grapeseed_curb_inlet),
    ("painted-planks", grapeseed_painted_planks),
    ("low-fences", grapeseed_low_fences),
    ("privacy-fences", grapeseed_privacy_fences),
    ("eaves-gutters", grapeseed_eaves_gutters),
    ("downspouts", grapeseed_downspouts),
    ("finial-fences", grapeseed_finial_fences),
    ("slatted-fences", grapeseed_slatted_fences),
    ("picket-fences", grapeseed_picket_fences),
    ("hanging-shoes", grapeseed_hanging_shoes),
    ("paperco-machines", grapeseed_paperco_machines),
    ("facade-letters", grapeseed_facade_letters),
    ("shop-boards", grapeseed_shop_boards),
    ("mascot", grapeseed_mascot),
    ("utility-fixtures", grapeseed_utility_fixtures),
    ("station-fixtures", grapeseed_station_fixtures),
    ("floor-placeables", grapeseed_floor_placeables),
    ("store-furniture", grapeseed_store_furniture),
    ("prints-and-fabric", grapeseed_prints_and_fabric),
    ("road-signs", grapeseed_road_signs),
    ("street-furniture", grapeseed_street_furniture),
    ("garden-floor-props", grapeseed_garden_floor_props),
    ("letter-signs", grapeseed_letter_signs),
    ("garden-benches", grapeseed_garden_bench_plants),
    ("garden-shop", grapeseed_garden_shop),
)


def legacy_catalog(report, output):
    descriptor = (output / "42.22/mod.info").read_text().splitlines()
    if f"id={PACK_ID}" not in descriptor:
        raise ValueError(f"Incorrect Grapeseed output project: {output}")
    coverage = json.loads((output / "coverage.json").read_text())
    sprites = coverage["sprites"]
    audited = {
        name: row["properties"]
        for name, row in report["custom_moveables"].items()
        if row["owner"] == OWNER
    }
    if {
        name: row["properties"] for name, row in sprites.items() if name not in FIXED
    } != audited:
        raise ValueError("Grapeseed moveable catalogue or source properties changed")
    roots = [Path(root) / "media" for root in report["active_mods"][OWNER]["roots"]]
    for rel, digest in (
        ("grapeseedtiles.tiles", coverage["tiledef_sha256"]),
        ("texturepacks/grapeseed.pack", coverage["texturepack_sha256"]),
    ):
        files = sorted(
            {(root / rel).resolve() for root in roots if (root / rel).is_file()}
        )
        if len(files) != 1 or sha256(files[0].read_bytes()).hexdigest() != digest:
            raise ValueError(f"Grapeseed source asset changed: {rel}")
    definitions = tiledefs(
        next(
            root / "grapeseedtiles.tiles"
            for root in roots
            if (root / "grapeseedtiles.tiles").exists()
        )
    )
    for name in FIXED:
        sprites[name] = {
            "properties": definitions[name],
            "model": name,
            "kind": "fixed-street-fixture",
        }
    return coverage


def write_models(staged, tag, meshes, atlas):
    stem = f"reference-{tag}"
    atlas.image.save(staged / f"{stem}.png")
    (staged / f"{stem}.mtl").write_text(
        f"newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd {stem}.png\n"
    )
    for name, mesh in meshes.items():
        asset = staged / f"{name}.obj"
        mesh.write(asset, atlas)
        asset.write_text(
            asset.read_text().replace(
                "mtllib placeables.mtl", f"mtllib {stem}.mtl"
            )
        )


def build(output):
    output = output.resolve(strict=True)
    if output in (LIVE.resolve(), (ROOT / "mods" / PACK_ID).resolve()):
        raise ValueError("Update Grapeseed in an unlinked Git worktree")
    report = json.loads(AUDIT_PATH.read_text())
    coverage = legacy_catalog(report, output)
    selected = {name for _, module in STAGES for name in module.NAMES}
    source_art = load_art(report, OWNER, selected | set(grapeseed_tool_chest.NAMES) | set(grapeseed_tool_cabinet.NAMES) | set(grapeseed_safe.NAMES))
    assets = output / "42.22/media/grapeseed-viewpoint"
    manifest_path = assets / "package.properties"
    lines = manifest_path.read_text().splitlines()
    manifest = set(lines)
    for name in FIXED:
        for line in (f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"):
            if line not in manifest:
                lines.append(line)
                manifest.add(line)
    for name in selected:
        if (
            coverage["sprites"][name]["kind"] == "confirmed-storage"
            or f"model.{name}={name}.obj" not in manifest
            or f"bind.{name}={name},0,0,0,0,1" not in manifest
        ):
            raise ValueError(
                f"Authoring would change an existing Grapeseed binding: {name}"
            )

    with TemporaryDirectory(prefix="grapeseed-reference-", dir=output) as temp:
        staged = Path(temp)
        for tag, module in STAGES:
            textures, meshes = {}, {}
            for name in sorted(module.NAMES):
                entry = coverage["sprites"][name]
                values, image = source_art[name]
                mesh, description = module.make(
                    OWNER,
                    name,
                    entry["properties"],
                    values,
                    image,
                    textures,
                    source_art,
                )
                validate_local_uv(mesh, name)
                if mesh.triangles() > 1500:
                    raise ValueError(
                        f"Grapeseed per-object triangle budget exceeded: {name}"
                    )
                meshes[name] = mesh
                entry.update(triangles=mesh.triangles(), authored_shape=description)
            atlas_width = 1024
            if module in (grapeseed_curb_inlet, grapeseed_mascot, grapeseed_station_fixtures, grapeseed_hanging_shoes, grapeseed_utility_fixtures, grapeseed_painted_planks):
                atlas_width = 256
            elif module in (grapeseed_eaves_gutters, grapeseed_downspouts, grapeseed_finial_fences, grapeseed_slatted_fences, grapeseed_picket_fences, grapeseed_privacy_fences, grapeseed_low_fences):
                atlas_width = 512
            gutter = {grapeseed_store_furniture:9,grapeseed_garden_shop:12,grapeseed_garden_bench_plants:12}.get(module,16)
            atlas = Atlas(
                textures,
                width=atlas_width,
                gutter=6
                if module
                in (
                    grapeseed_mascot,
                    grapeseed_utility_fixtures,
                    grapeseed_floor_placeables,
                    grapeseed_eaves_gutters,
                    grapeseed_downspouts,
                    grapeseed_finial_fences,
                    grapeseed_slatted_fences,
                    grapeseed_picket_fences,
                    grapeseed_privacy_fences,
                    grapeseed_low_fences,
                    grapeseed_painted_planks,
                    grapeseed_paperco_machines,
                    grapeseed_hanging_shoes,
                )
                else gutter,
            )
            if module is grapeseed_garden_bench_plants and atlas.image.height>1024:
                raise ValueError("Garden bench textures exceed their 1024-square atlas")
            write_models(staged, tag, meshes, atlas)
        workshop_models = (
            (grapeseed_tool_chest, "toolbox", "tool-chest", 256,
             "Blue rolling chest with three silver pulls, framed panels and four casters"),
            (grapeseed_tool_cabinet, "cabinet", "tool-cabinet", 512,
             "Twin-door steel cabinet with a dark plinth, worn blue enamel and metal pulls"),
        )
        for module, asset_name, tag, width, description in workshop_models:
            textures = {}
            mesh = module.make(source_art, textures)
            validate_local_uv(mesh, asset_name)
            for name, angle in zip(module.NAMES, module.ANGLES):
                if f"bind.{name}={asset_name},{angle},0,0,0,1" not in manifest:
                    raise ValueError(f"{asset_name} facing changed: {name}")
                coverage["sprites"][name].update(triangles=mesh.triangles(), authored_shape=description)
            write_models(staged, tag, {asset_name: mesh}, Atlas(textures, width=width, gutter=4))
        safe_textures = {}
        safes = {}
        for name, angle, asset_name in zip(grapeseed_safe.NAMES, grapeseed_safe.ANGLES, ("safe", "safe_east")):
            mesh = grapeseed_safe.make(source_art, safe_textures, name)
            validate_local_uv(mesh, asset_name)
            safes[asset_name] = mesh
            old = f"bind.{name}=safe,{angle},0,0,0,1"
            binding = f"bind.{name}={asset_name},{angle},0,0,0,1"
            if old in lines:
                lines[lines.index(old)] = binding
            elif binding not in lines:
                raise ValueError(f"Unexpected safe binding for {name}")
            declaration = f"model.{asset_name}={asset_name}.obj"
            if declaration not in lines:
                lines.append(declaration)
            coverage["sprites"][name].update(model=asset_name, triangles=mesh.triangles(),
                authored_shape="Worn steel safe with handed cross handle, paired locks and rimmed casing")
        write_models(staged, "safe", safes, Atlas(safe_textures, width=256, gutter=4))
        for asset in sorted(staged.iterdir()):
            asset.replace(assets / asset.name)
        manifest_path.write_text("\n".join(lines) + "\n")
        (output / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    print(f"Rebuilt {len(selected)+len(workshop_models)+len(safes)} authored models in the original Grapeseed package")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", required=True, type=Path, help="Unlinked Grapeseed worktree"
    )
    build(parser.parse_args().output)
