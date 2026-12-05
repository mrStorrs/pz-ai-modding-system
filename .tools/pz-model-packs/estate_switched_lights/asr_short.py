from PIL import Image
from estate_powered_furniture.light_arsenal_counter_h import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = tuple(f"robin_furniture_light01_{i}" for i in (42,43,44,45))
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
        values, source = art[name]
        field = Image.new("RGBA", tuple(values[6:8]))
        field.alpha_composite(source, tuple(values[4:6]))
        quad = ((5,157),(36,172),(54,163),(23,148))
        if props_of(name)["Facing"] == "S":
            quad = tuple((125-x,y) for x,y in quad)
        grain = field.transform((32,20), Image.Transform.QUAD,
            tuple(c for point in quad for c in point), Image.Resampling.BILINEAR)
        assert grain.getchannel("A").getextrema() == (255,255)
        wood = next(k for k in off if k.endswith("_wood"))
        off[wood] = grain
        images.update(off)
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            button = key.endswith('_red') and (max(p[2] for p in points) > 0.921 or min(p[2] for p in points) < 0.918)
            changed = button or key.endswith('_screen')
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material = key + '_powered'
                    if button:
                        _, overlay = art[name.replace('01_', '01_on_')]
                        reds = [(r,g,b) for r,g,b,a in overlay.getdata() if a>200 and r>g*2 and r>b*2]
                        color = tuple(sorted(c[k] for c in reds)[len(reds)//2] for k in range(3))
                        images[material] = Image.new('RGBA',(2,2),(*color,255))
                    else:
                        images[material] = on[key]
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        models.append((name, out))
    return "estate-asr-short-counter", Atlas(images, 1024), models
