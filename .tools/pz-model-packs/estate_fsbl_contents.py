"""Source-finished books for the FS-BL three-bay shelving."""
from PIL import Image, ImageDraw
from model_geometry import Mesh

K = 78.383666


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {f"robin_furniture03_{i}" for i in (41,43,45,49,51,53)}:
        return None
    index = int(name.rsplit("_", 1)[1])
    west = index >= 49
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mesh = Mesh()

    def book(u, span, z, height, depth, front, label, lean=0):
        x = front + (u - 64) / 64
        start = len(mesh.faces)
        mesh.box(x, x + span/64, front-depth, front, z, z+height, label)
        for i in range(start, start+6):
            points, _, uv = mesh.faces[i]
            if lean:
                points = [(a + (lean/64 if c > z else 0), b, c) for a,b,c in points]
            corners = [(64+64*(a-b), 224+32*(a+b)-K*c) for a,b,c in points]
            if west:
                corners = [(125-a,b) for a,b in corners]
            # Each book carries its own spine color onto the hidden covers.
            spine_u = u + span/2
            spine_v = 224 + 32*(2*front + (spine_u-64)/64) - K*(z+height/2)
            px = canvas.getpixel((round(125-spine_u if west else spine_u), round(spine_v)))
            tint = px[:3] if px[3] else (76,66,59)
            key = f"{name}_{label}_{i-start}"
            tex = Image.new("RGBA", (2,2), (*tint,255))
            side = i-start
            horizontal = label.startswith("stack_")
            if side == 3:
                a,b,c,d=corners
                sample=canvas.transform((24,24),Image.Transform.QUAD,
                                        (*a,*d,*c,*b),Image.Resampling.NEAREST)
                tex=Image.new("RGBA",sample.size,(*tint,255))
                for py in range(24):
                    for px in range(24):
                        color = sample.getpixel((px,py))
                        if color[3] >= 180 and max(abs(color[k]-tint[k]) for k in range(3)) < 48:
                            tex.putpixel((px,py),(*color[:3],255))
                uv=[(0,0),(1,0),(1,1),(0,1)]
            elif side == 1 or side == 5:
                tex = Image.new("RGBA",(16,16),(*tint,255))
                draw = ImageDraw.Draw(tex)
                if (side == 1 and not horizontal) or (side == 5 and horizontal):
                    page = tuple(round(c*.28 + paper*.72) for c,paper in zip(tint,(172,165,143)))
                    draw.rectangle((2,1,13,14), fill=(*page,255))
                    faded = tuple(round(c*.94) for c in page)
                    for offset in (5,10):
                        draw.line((offset,2,offset,13), fill=(*faded,255))
                else:
                    edge = tuple(round(c*.82) for c in tint)
                    draw.line((1,0,1,15),fill=(*edge,255))
            images[key]=tex
            if west:
                points=[(b,a,c) for a,b,c in reversed(points)]
                uv=uv[::-1]
            mesh.faces[i]=(points,key,uv)

    def row(edges, z, height, front, depth, label):
        for i,(left,right) in enumerate(zip(edges,edges[1:])):
            book(left,right-left-0.10,z,height,depth,front,f"{label}_{i}")

    if index in (41, 53):
        row((18,23,28,32,36,40,45,49,54,59,62,66),.085,.205,.327,.22,"lower")
        row((22,42,46,50,54,59,63,66),.485,.18,.33,.21,"middle")
        row((48,55,62,69,75),.85,.346,.327,.245,"upright")
        for i in range(4):
            book(20,23,.859+i*.055,.055,.222,.318,f"stack_{i}")
    elif index in (43, 51):
        row((12,16,20,24,28),.085,.213,.346,.205,"lower_left")
        book(29,4,.085,.202,.195,.343,"lower_lean",4)
        row((40,45,50,54,60,64),.085,.212,.305,.205,"lower_right")
        row((12,18,22,27,34,39,45,50,54,60,64),.485,.212,.343,.21,"middle")
        book(12,6,.85,.328,.216,.344,"pink")
        book(20,5,.85,.284,.216,.307,"claret")
        row((30,34,38,42,46,50,54),.85,.355,.305,.197,"green")
        for i in range(4):
            book(54,13,.859+i*.046,.046,.196,.304,f"stack_{i}")
        book(67,3,.85,.351,.205,.306,"blue")
    else:
        book(14,4,.085,.205,.202,.337,"lower_lean",4)
        row((23,26,30,34,39,44,49,54,58,60),.085,.205,.302,.202,"lower")
        row((12,16,20,24,29,35,40,44,48,60),.485,.225,.344,.212,"middle")
        row((7,10,14,17),.85,.302,.383,.19,"red")
        book(20,6,.85,.258,.187,.346,"ochre",-5)
        row((27,31,35,39,44),.85,.355,.282,.199,"blue")
        for i in range(4):
            book(49,21,.859+i*.048,.048,.191,.287,f"stack_{i}")
        y=.194
        x=y+(64.5-64)/64
        if west:
            x,y=y,x
        z=.859+4*.048
        for label,h,lo,hi,color in (
            ("foot",.034,.084,.084,(48,70,86)),("sand",.052,.073,.052,(152,159,96)),
            ("lower_glass",.106,.072,.012,(104,174,175)),
            ("upper_glass",.111,.012,.071,(131,193,192)),
            ("blue_glass",.041,.071,.072,(79,133,156)),("cap",.030,.075,.075,(54,78,122))
        ):
            key=name+"_timer_"+label
            images[key]=Image.new("RGBA",(2,2),(*color,255))
            mesh.frustum(x,y,z,lo,hi,h,key,12)
            z+=h
    return mesh, "Source-matched FS-BL books, upright volumes and stacked editions on three supported levels."
