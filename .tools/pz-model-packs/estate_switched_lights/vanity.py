from PIL import Image, ImageChops
from estate_powered_furniture.light01_24 import make
from estate_powered_lamps import LampMesh
from model_geometry import Atlas, Mesh
from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal


def build_page(art, props_of):
    names = tuple(f"robin_furniture_light01_{i}" for i in range(24,28))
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
        far = props_of(name)["SpriteGridPos"] != "0,0"
        bulb = name + "_bulb"
        _, overlay = art[name.replace("01_", "01_on_")]
        color = max(overlay.getdata(), key=lambda pixel: pixel[3])
        images[bulb] = Image.new("RGBA",(2,2),(*color[:3],255))
        unlit = name + "_ivory"
        if far:
            bank = Mesh()
            images[unlit] = off[f"estate_vanity_{name}_cream"]
            for z in (0.952,1.153,1.354,1.555):
                bank.ellipsoid(-0.316,-0.181,z,0.023,0.022,0.023,unlit,8,3)
            mesh.add(_reflect_diagonal(bank) if props_of(name)["Facing"]=="E" else bank)
        out = LampMesh()
        for i,(points,key,uv) in enumerate(mesh.faces):
            is_bulb = key == unlit or (not far and key.endswith("_cream")
                and min(z for x,y,z in points)>0.92 and max(z for x,y,z in points)<1.59
                and all(abs((y if props_of(name)["Facing"]=="E" else x)+0.330)<0.025 for x,y,z in points))
            for tag in (("[!lit]","[lit]") if is_bulb else ("shared",)):
                out.face(points, bulb if tag=="[lit]" else key, uv, mesh.face_normals.get(i))
                out.parts.append((tag,"atlas"))
        models.append((name, out))
    return "estate-dressing-vanity", Atlas(images, 512), models
