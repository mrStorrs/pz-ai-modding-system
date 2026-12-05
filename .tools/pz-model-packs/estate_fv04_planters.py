"""FV-04 paired potted shrubs with source-sampled ceramic and leaf finishes."""

from math import cos, sin
from PIL import Image, ImageOps
from model_geometry import Mesh
from estate_planted_pairs.planted import point_at, vessel, shoot, leaf, lerp


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ("robin_garden01_54", "robin_garden01_55"):
        return None
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mesh = Mesh()
    centers = (62, 33) if name.endswith("_54") else (63, 92)
    for index, (u, v) in enumerate(zip(centers, (212, 226))):
        key = f"{name}_{index}_"
        x, y, _ = point_at(u, v, 0)
        finish = key+"pot"
        strip = canvas.crop((u-13, v-15, u+14, v-7)).convert("RGB").convert("RGBA")
        wrap = Image.new("RGBA", (strip.width*2,strip.height))
        wrap.paste(strip,(0,0))
        wrap.paste(ImageOps.mirror(strip),(strip.width,0))
        images[finish] = wrap
        soil = key+"soil"
        images[soil] = canvas.crop((u+2, v-30, u+8, v-26)).convert("RGB").convert("RGBA")
        z = vessel(mesh, x, y, .204, .356, "taper", finish, finish, soil, finish)
        stem = key+"stem"
        images[stem] = Image.new("RGBA", (1,1), (65,73,46,255))
        height = 1.25
        root = (x, y, z-.015)
        top = (x+.011, y-.014, z+height)
        shoot(mesh, root, top, .016, stem, 6)
        colors = []
        for py in range(112, 167):
            for px in range(u-11, u+11):
                red, green, blue, alpha = canvas.getpixel((px,py))
                if alpha==255 and green>red and green>blue+10:
                    colors.append((red,green,blue,255))
        colors.sort(key=lambda c:c[1])
        leaves = []
        for k in range(6):
            mat = key+f"leaves_{k}"
            swatch = Image.new("RGBA",(4,8))
            swatch.putdata([colors[int((.10+.11*k+.12*((i*13)%17)/16)*(len(colors)-1))] for i in range(32)])
            images[mat] = swatch
            leaves.append(mat)
        for branch in range(23):
            angle = branch*2.39996+index
            level = branch/22
            radius = .235*(1-.59*level)
            anchor = lerp(root, top, .08+.79*level)
            twig = (anchor[0]+radius*cos(angle), anchor[1]+radius*sin(angle), anchor[2]+.13)
            shoot(mesh, anchor, twig, .005, stem, 3)
            for j in range(7):
                theta = angle+j*2.39996
                base = lerp(anchor,twig,.3+.10*j)
                reach = .15 if j<6 else .12
                end = (base[0]+reach*cos(theta),base[1]+reach*sin(theta),base[2]+.085-.040*(j%4))
                leaf(mesh,base,end,.049,leaves[(branch+3*j)%6])
    return mesh, "Two rooted green shrubs in charcoal ceramic pots with exposed soil and tapered leaf clusters"
