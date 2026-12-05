from PIL import Image, ImageChops
from estate_powered_furniture.light01_16 import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = tuple(f"robin_furniture_light01_{i}" for i in range(16,22))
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
        values, original = art[name]
        panel_art = Image.new("RGBA", (128,256))
        panel_art.alpha_composite(powered[name][1], tuple(values[4:6]))
        before = Image.new("RGBA", panel_art.size)
        before.alpha_composite(original, tuple(values[4:6]))
        delta = ImageChops.difference(before.convert("RGB"), panel_art.convert("RGB"))
        control_key = name + "_lit_controls"
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            coords = [(64 + 64*(x-y), 224 + 32*(x+y) - 78.383666*z) for x,y,z in points]
            cx = round(sum(u for u,v in coords)/len(coords))
            cy = round(sum(v for u,v in coords)/len(coords))
            control = (key in {"estate_asd_"+k for k in ("cyan","amber","blue","red","green","key")}
                       and 0 <= cx < 128 and 0 <= cy < 256 and max(delta.getpixel((cx,cy))) >= 24)
            changed = control or off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                face_uv = uv
                if control and tag == "[lit]":
                    material = control_key
                    images[material] = panel_art
                    face_uv = [(max(0,min(127,u-0.5))/127,max(0,min(255,v-0.5))/255) for u,v in coords]
                out.face(points, material, face_uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-asd-desk", Atlas(images, 512), models
