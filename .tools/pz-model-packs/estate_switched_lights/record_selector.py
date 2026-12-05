import numpy as np
from estate_tabletop.light_jukebox_m1t1 import CAMERA, K
from PIL import Image
from estate_tabletop.light_jukebox_m1t1 import make, source_texture
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_8", "robin_furniture_light01_9")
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
        on.update(off)
        patch = {}
        print_key = source_texture(name, *powered[name], patch)
        on.update(patch)
        images.update(off)
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            normal = np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))
            pane = key.endswith(("glass", "hood_rail")) and normal @ CAMERA > 0.04*np.linalg.norm(normal)
            changed = pane or off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                face_uv = uv
                if pane:
                    material = print_key + "_powered" if tag == "[lit]" else print_key
                    images[material] = on[print_key] if tag == "[lit]" else off[print_key]
                    face_uv = [(max(0,min(127,63.5+64*(x-y)))/127,
                                max(0,min(255,223.5+32*(x+y)-K*z))/255) for x,y,z in points]
                out.face(points, material, face_uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-m1t1-jukebox", Atlas(images, 512), models
