from PIL import Image
from estate_powered_furniture.light_msl_cabinet import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = ("robin_furniture_light01_32", "robin_furniture_light01_33")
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
        glass_key = name + '_window_print'
        values, glow = art[name.replace('01_', '01_on_')]
        # Keep uncovered glass transparent so the modeled stock remains visible.
        on[glass_key] = off[glass_key].copy()
        on[glass_key].alpha_composite(glow, tuple(values[4:6]))
        # Unwrap the lower side panel from the source so its dirt stays at the foot.
        side_field = off[name + '_medical_art']
        left_panel = ((7,159),(7,208),(34,223),(34,174))
        panel = left_panel if name.endswith('_32') else tuple((126-x,y) for x,y in left_panel)
        wear = side_field.transform((48,80), Image.Transform.QUAD,
            tuple(c for pt in panel for c in pt), Image.Resampling.BILINEAR)
        worn_key = name + '_worn_lower_shell'
        off[worn_key] = wear
        images.update(off)
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            if key == name + '_vax_unseen' and max(p[2] for p in points) - min(p[2] for p in points) > 0.1:
                key = worn_key
                lateral = 0 if max(p[0] for p in points) - min(p[0] for p in points) > 0.1 else 1
                uv = [(max(0, min(1, p[lateral] + 0.5)), max(0, min(1, 1 - p[2]/0.76))) for p in points]
            changed = key.endswith(('_window_print', '_medical_art')) and off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material = key + '_powered'
                    images[material] = on[key]
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-vax1-cabinet", Atlas(images, 1024), models
