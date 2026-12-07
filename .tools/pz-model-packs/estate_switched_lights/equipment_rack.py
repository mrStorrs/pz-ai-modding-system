"""State-specific finishes for the Estate arsenal equipment rack."""

from PIL import Image
from estate_powered_furniture.light_arsenal_shelves import NAMES, make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    images, models = {}, []
    for name in NAMES:
        values, base = art[name]
        overlay_values, overlay = art[name.replace("01_", "01_on_")]
        frame = Image.new("RGBA", tuple(values[6:8]))
        frame.alpha_composite(base, tuple(values[4:6]))
        frame.alpha_composite(overlay, tuple(overlay_values[4:6]))
        x, y = values[4:6]
        powered = frame.crop((x, y, x + base.width, y + base.height))
        off, on = {}, {}
        mesh, _ = make("Estate 39", name, props_of(name), values, base, off, art)
        other, _ = make("Estate 39", name, props_of(name), values, powered, on, art)
        if mesh.faces != other.faces:
            raise ValueError("Arsenal shelf lighting changed its geometry")
        images.update(off)
        switched = {key for key in off if off[key].tobytes() != on[key].tobytes()}
        images.update({key + "_powered": on[key] for key in switched})
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            states = ("[!lit]", "[lit]") if key in switched else ("shared",)
            for state in states:
                material = key + "_powered" if state == "[lit]" else key
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((state, "atlas"))
        models.append((name, out))
    return "estate-steel-equipment-rack", Atlas(images, 512), models
