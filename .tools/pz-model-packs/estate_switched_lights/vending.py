from PIL import Image
from estate_furnishings import light_vending_vm01 as vm01
from estate_garden_vessels import light01_12 as vm02
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    names = tuple(f"robin_furniture_light01_{i}" for i in (0, 2, 12, 14))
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
        values, original = art[name]
        crop = powered[name][1]
        recipe = vm01 if name in vm01.NAMES else vm02
        mesh, _ = recipe.make("Estate 39", name, props_of(name), values, original, off, art)
        if recipe is vm01:
            on.update(off)
            patch = {}
            key = vm01.source_texture(name, values, crop, patch)
            on.update(patch)
        else:
            other = vm02._build(name, values, crop, on)
            assert mesh.faces == other.faces
        images.update(off)
        out = LampMesh()
        for i, (points, key, uv) in enumerate(mesh.faces):
            changed = 'outer_enamel' not in key and off[key].tobytes() != on[key].tobytes()
            for tag in (('[!lit]', '[lit]') if changed else ('shared',)):
                material = key
                if tag == '[lit]':
                    material += '_powered'
                    images[material] = on[key]
                out.face(points, material, uv, mesh.face_normals.get(i))
                out.parts.append((tag, 'atlas'))
        if recipe is vm02:
            from itertools import groupby
            facing_e = props_of(name)["Facing"] == "E"
            led_key = name + "_shelf_leds"
            images[led_key] = crop
            runs = 0
            for y in range(crop.height):
                active = []
                for x in range(crop.width):
                    top = 50 - (x-42)/2 if facing_e else 40 + (x-4)*30/56
                    within = 42 <= x <= 96 if facing_e else 4 <= x <= 60
                    if not within or not top <= y <= top+99:
                        continue
                    r,g,b,a = crop.getpixel((x,y))
                    if min(r,g)>195 and r-b>20 and a>200 and r-original.getpixel((x,y))[0]>35:
                        active.append(x)
                for _, group in groupby(enumerate(active), lambda pair: pair[1]-pair[0]):
                    pixels = [x for _,x in group]
                    left, right = pixels[0], pixels[-1]+1
                    corners = [(left,y),(right,y),(right,y+1),(left,y+1)]
                    points = [vm02._source_front_point(name, values, u,v, offset=-0.002) for u,v in corners]
                    out.face(points, led_key, [(u/crop.width,v/crop.height) for u,v in corners])
                    out.parts.append(("[lit]", "atlas"))
                    runs += 1
            assert runs > 10, (name, runs)
        models.append((name, out))
    return "estate-beverage-vending", Atlas(images, 512), models
