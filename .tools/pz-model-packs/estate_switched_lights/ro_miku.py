from PIL import Image
from estate_garden_vessels import robin_light_46
from estate_signage import robin_light_44, robin_light_45, robin_light_47
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def pages(art, props_of):
    result = []
    for index, recipe, material in (
        (44, robin_light_44, "glass"),
        (45, robin_light_45, "front_source"),
        (46, robin_light_46, "original_opaque_face"),
        (47, robin_light_47, "sign_source"),
    ):
        name = f"robin_light_{index}"
        values, base = art[name]
        overlay_values, overlay = art[f"robin_light_on_{index}"]
        frame = Image.new("RGBA", tuple(values[6:8]))
        x, y = values[4:6]
        frame.alpha_composite(base, (x, y))
        frame.alpha_composite(overlay, tuple(overlay_values[4:6]))
        crop = frame.crop((x, y, x + base.width, y + base.height))
        if index in (45, 46):
            crop.putalpha(base.getchannel("A"))
        images, powered_images = {}, {}
        props = props_of(name)
        mesh, _ = recipe.make("Estate 39", name, props, values, base, images, art)
        other, _ = recipe.make("Estate 39", name, props, values, crop, powered_images, {name: (values, crop)})
        key = recipe.PREFIX + material
        if mesh.faces != other.faces or images[key].tobytes() == powered_images[key].tobytes():
            raise ValueError(f"Unexpected powered artwork or mesh for {name}")
        images[key + "_powered"] = powered_images[key]
        out = LampMesh()
        for tag in ("[!lit]", "[lit]", "shared"):
            for i, (points, face_key, uv) in enumerate(mesh.faces):
                if (face_key != key) != (tag == "shared"):
                    continue
                lit = tag == "[lit]"
                out.face(points, face_key + "_powered" if lit else face_key, uv, mesh.face_normals.get(i))
                out.parts.append((tag, "powered_glass" if lit else "atlas"))
        result.append((f"estate-ro-miku-{index}", Atlas(images, 512), [(name, out)]))
    return result
