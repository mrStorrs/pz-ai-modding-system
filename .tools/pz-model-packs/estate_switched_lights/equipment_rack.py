import numpy as np
from PIL import Image, ImageChops
from estate_tabletop.light_jukebox_m1t1 import CAMERA, K
from estate_powered_furniture.light_arsenal_shelves import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_22", "robin_furniture_light01_23")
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
        other, _ = make("Estate 39", name, props_of(name), *powered[name], on, art)
        assert mesh.faces == other.faces
        images.update(off)
        source_key = f"estate_rack_{name}_source"
        difference = ImageChops.difference(off[source_key].convert("RGB"), on[source_key].convert("RGB"))
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            projected = [(64+64*((x*1.1315 if name.endswith("_22") else x)-y),
                          224+32*((x*1.1315 if name.endswith("_22") else x)+y)-K*z) for x,y,z in points]
            cx = round(sum(x for x,y in projected)/len(points))
            cy = round(sum(y for x,y in projected)/len(points))
            normal = np.cross(np.subtract(points[1],points[0]), np.subtract(points[2],points[0]))
            indicator = (key != source_key and normal @ CAMERA > 0.04*np.linalg.norm(normal)
                         and 0 <= cx < 128 and 0 <= cy < 256 and max(difference.getpixel((cx,cy))) >= 24)
            changed = indicator or off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                face_uv = uv
                if indicator:
                    material = source_key + "_powered" if tag == "[lit]" else source_key
                    images[material] = on[source_key] if tag == "[lit]" else off[source_key]
                    face_uv = [(max(0,min(127,x-0.5))/127,max(0,min(255,y-0.5))/255) for x,y in projected]
                out.face(points, material, face_uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-steel-equipment-rack", Atlas(images, 512), models
