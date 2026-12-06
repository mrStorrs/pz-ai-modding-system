from pathlib import Path
import sys, json, hashlib, shutil
from model_geometry import Atlas, Mesh
from source_assets import tiledefs, texturepack

workspace = Path(__file__).resolve().parents[2]
root = workspace / "mods" / "cjsRavenCreek3DModels"
if (root / "42.22/mod.info").exists():
    assert (
        "id=cjsRavenCreek3DModels" in (root / "42.22/mod.info").read_text()
    ), "Wrong target project"
media = Path(
    "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods/Raven Creek B42/common/media"
)
tiles = tiledefs(media / "RCBucho.tiles")
art = texturepack(media / "texturepacks/RCBucho_01.pack")
names = ["aaaa_RC_0", "aaaa_RC_1", "aaaa_RC_4", "aaaa_RC_5"]
images = {n: art[n][1] for n in names}
atlas = Atlas(images)
meshes = {}
for name in names:
    p = tiles[name]
    values, image = art[name]
    _, _, w, h, ox, oy, _, _ = values
    west = p["Facing"] == "E"

    def project(px, py):
        if west:
            y = -(ox + px - 64) / 64
            return 0, y, (224 + 32 * y - (oy + py)) / 78.383666
        x = (ox + px - 64) / 64
        return x, 0, (224 + 32 * x - (oy + py)) / 78.383666

    opaque = [
        project(x, y)
        for x in range(w)
        for y in range(h)
        if image.getpixel((x, y))[3] > 128
    ]
    points = [project(0, h), project(w, h), project(w, 0), project(0, 0)]
    m = Mesh()
    if name in names[:2]:
        base = min(z for x, y, z in opaque)
        points = [(x, y, z - base) for x, y, z in points]
        opaque = [(x, y, z - base) for x, y, z in opaque]
        lo = min(point[1 if west else 0] for point in opaque)
        hi = max(point[1 if west else 0] for point in opaque)
        top = max(z for x, y, z in opaque)
        if west:
            m.box(-0.025, 0.025, lo, hi, 0, top, "darkmetal")
        else:
            m.box(lo, hi, -0.025, 0.025, 0, top, "darkmetal")
        points = [
            (x + 0.026 if west else x, y if west else y + 0.026, z)
            for x, y, z in points
        ]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    m.face(points, name, uv)
    m.face(list(reversed(points)), name, list(reversed(uv)))
    meshes[name] = m
assets = root / "42.22/media/models"
assets.mkdir(parents=True, exist_ok=True)
(root / "common").mkdir(exist_ok=True)
(root / "common/.gitkeep").touch()
atlas.image.save(assets / "placeables.png")
(assets / "placeables.mtl").write_text(
    "newmtl atlas\nKd 1 1 1\nmap_Kd placeables.png\n"
)
lines = ["id=cjs-raven-creek-3d-models", "name=CJS Raven Creek 3D Models", "format=1"]
for name, m in meshes.items():
    m.write(assets / (name + ".obj"), atlas)
    lines.extend([f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"])
(assets / "package.properties").write_text("\n".join(lines) + "\n")
(root / "42.22/mod.info").write_text(
    "name=CJS Raven Creek 3D Models\nid=cjsRavenCreek3DModels\ndescription=Viewpoint models for Raven Creek custom Ominous signs.\nposter=poster.png\nauthor=CJ Storrs\nmodversion=1.0.0\nversionMin=42.22.0\nrequire=\\RavenCreekB42,\\Viewpoint\n"
)
images[names[0]].save(root / "42.22/poster.png")
lua = root / "42.22/media/lua/client"
lua.mkdir(parents=True, exist_ok=True)
(lua / "CjsRavenCreek3DModels.lua").write_text(
    'Events.OnGameStart.Add(function()\n    if not Viewpoint.ModelPacks.register("cjsRavenCreek3DModels", "media/models/package.properties") then\n        error("[cjsRavenCreek3DModels] Model registration failed")\n    end\nend)\n'
)
(root / "coverage.json").write_text(
    json.dumps(
        {
            "source": "RavenCreekB42",
            "tiledef_sha256": hashlib.sha256(
                (media / "RCBucho.tiles").read_bytes()
            ).hexdigest(),
            "pack_sha256": hashlib.sha256(
                (media / "texturepacks/RCBucho_01.pack").read_bytes()
            ).hexdigest(),
            "sprites": {n: tiles[n] for n in names},
        },
        indent=2,
    )
    + "\n"
)
(root / "README.md").write_text(
    '# CJS Raven Creek 3D Models\n\nSeparate Viewpoint pack for the four custom Ominous sign sprites: aaaa_RC_0,\naaaa_RC_1, aaaa_RC_4 and aaaa_RC_5. The two freestanding signs have solid\nbodies; the two-part Arsenal artwork retains its original cutout appearance.\nOriginal artwork comes from Raven Creek. Vanilla road-sign overrides are not\nreplaced. No map, collision, light behavior or save data changes.\n\nRequires RavenCreekB42 and Viewpoint; select CJS Raven Creek 3D Models in the\nViewpoint addon manager. Registration runs once at game start.\n\nInventory example:\n\n```lua\nlocal i = instanceItem("Moveables.Moveable"); assert(i:ReadFromWorldSprite("aaaa_RC_0")); getPlayer():getInventory():AddItem(i)\n```\n\nAll native loader checks and front/rear previews must pass before installation.\nWorld alignment, pickup and original lighting still require an in-game check.\n'
)
(root / ".gitignore").write_text("__pycache__/\n*.pyc\n")
print(root, ":", len(meshes), "models; atlas", atlas.image.size)
# Preview data is kept outside the project repository.
from render_preview import render
from PIL import Image, ImageDraw

sheet = Image.new("RGB", (880, 480), (33, 38, 45))
draw = ImageDraw.Draw(sheet)
for i, (name, m) in enumerate(meshes.items()):
    for j, rear in enumerate((False, True)):
        sheet.paste(render(m, atlas, rear), (i * 220, j * 240))
        draw.text(
            (i * 220 + 5, j * 240 + 222),
            name + (" rear" if rear else " front"),
            fill="white",
        )
preview = workspace / ".runtime/model-map-audit/raven/model-preview.png"
preview.parent.mkdir(parents=True, exist_ok=True)
sheet.save(preview)
