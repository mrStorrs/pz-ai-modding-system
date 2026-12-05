from PIL import Image
from estate_furnishings.light_speaker_cabinet import make, PREFIX
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_38", "robin_furniture_light01_39")
    powered = dict(art)
    for name in names:
        values, base = art[name]
        ov, glow = art[name.replace("01_", "01_on_")]
        x, y = values[4:6]
        frame = Image.new("RGBA",tuple(values[6:8]))
        frame.alpha_composite(base,(x,y))
        frame.alpha_composite(glow,tuple(ov[4:6]))
        crop = frame.crop((x,y,x+base.width,y+base.height))
        crop.putalpha(base.getchannel("A"))
        powered[name] = values, crop
    images = {}
    models = []
    for name in names:
        off, on = {}, {}
        mesh, _ = make("Estate 39", name, props_of(name), *art[name], off, art)
        other, _ = make("Estate 39", name, props_of(name), *powered[name], on, powered)
        assert mesh.faces == other.faces
        images.update(off)
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            changed = key != PREFIX + 'rear_casing' and off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-amx-speaker", Atlas(images, 512), models
