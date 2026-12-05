from PIL import Image
from estate_powered_furniture.light01_28 import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_28", "robin_furniture_light01_31")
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
            changed = key.endswith('_paper')
            if changed:
                full = Image.new("RGBA",(128,256))
                values,crop = powered[name]
                full.alpha_composite(crop,tuple(values[4:6]))
                side = len({round(x,6) for x,y,z in points}) == 1
                quad = [(48,168),(48,182),(54,186),(54,172)] if side else [(58,172),(58,186),(63,182),(63,169)]
                if name.endswith("_31"):
                    quad = [(125-u,v) for u,v in quad]
                patch = full.transform((10,12),Image.Transform.QUAD,tuple(c for pt in quad for c in pt),Image.Resampling.BILINEAR).convert("RGB").convert("RGBA")
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material = name + ('_lit_side' if side else '_lit_front')
                    images[material] = patch
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-slt-lantern", Atlas(images, 512), models
