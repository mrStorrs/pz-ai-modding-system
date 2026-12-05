import numpy as np
from estate_tabletop.light_jukebox_m1t1 import CAMERA, K
from PIL import Image
from estate_powered_furniture.light_jukebox_m1t2 import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_10", "robin_furniture_light01_11")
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
            normal = np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))
            pane = key.endswith(("tinted_window", "t2_enamel")) and normal @ CAMERA > 0.04*np.linalg.norm(normal)
            changed = pane or off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                face_uv = uv
                if pane and tag == "[lit]":
                    material = f"estate_m1t2_{name}_print_powered"
                    images[material] = on[f"estate_m1t2_{name}_print"]
                    face_uv = [(max(0,min(127,63.5+64*(x-y)))/127,
                                max(0,min(255,223.5+32*(x+y)-K*z))/255) for x,y,z in points]
                out.face(points, material, face_uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-m1t2-jukebox", Atlas(images, 512), models
