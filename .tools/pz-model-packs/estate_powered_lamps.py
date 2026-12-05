"""Viewpoint switch-state finishes for Estate globe strings and SPA lanterns."""
from PIL import Image
from model_geometry import Atlas, Mesh
from estate_signage.robin_light_8 import make as globe_string
from estate_garden_vessels.robin_light_24 import make as spa_lantern


class LampMesh(Mesh):
    def __init__(self):
        super().__init__()
        self.parts = []

    def write(self, path, atlas):
        super().write(path, atlas)
        lines = []
        parts = iter(self.parts)
        previous = None
        for line in path.read_text().splitlines():
            if line.startswith("f "):
                part = next(parts)
                if part != previous:
                    group, material = part
                    lines.extend(["g " + group, "usemtl " + material])
                    previous = part
            lines.append(line)
        path.write_text("\n".join(lines) + "\n")


def lamp_pages(art, props_of):
    pages = []
    for stem, indices, make in (
        ("estate-colored-globes", range(4), globe_string),
        ("estate-white-globes", range(8, 12), globe_string),
        ("estate-spa-lanterns", range(24, 28), spa_lantern),
    ):
        images = {}
        group = []
        for index in indices:
            name = f"robin_light_{index}"
            values, original = art[name]
            overlay_values, overlay = art[f"robin_light_on_{index}"]
            frame = Image.new("RGBA", tuple(values[-2:]))
            x, y = values[4:6]
            frame.alpha_composite(original, (x, y))
            frame.alpha_composite(overlay, tuple(overlay_values[4:6]))
            powered = frame.crop((x, y, x + original.width, y + original.height))
            off, on = {}, {}
            props = props_of(name)
            mesh, _ = make("Estate 39", name, props, values, original, off, art)
            other, _ = make("Estate 39", name, props, values, powered, on, art)
            if mesh.faces != other.faces:
                raise ValueError(f"Switching {name} changed its geometry")
            images.update(off)
            output = LampMesh()
            parts = []
            for i, (_, key, _) in enumerate(mesh.faces):
                glass = "_glass_" in key or "_pane" in key
                if (glass or "_stone_" in key) and off[key].tobytes() != on[key].tobytes():
                    images[key + "_powered"] = on[key]
                    parts.append(("[!lit]", "atlas", i, key))
                    parts.append(("[lit]", "powered_glass" if glass else "atlas", i, key + "_powered"))
                else:
                    parts.append(("shared", "atlas", i, key))
            for state, material, i, key in sorted(parts):
                points, _, uv = mesh.faces[i]
                output.face(points, key, uv, mesh.face_normals.get(i))
                output.parts.append((state, material))
            group.append((name, output))
        pages.append((stem, Atlas(images, 512), group))
    return pages
