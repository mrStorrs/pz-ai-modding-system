"""A jointed brass service automaton, fitted to the bartender's serving pose."""

import math
from PIL import Image
from model_geometry import Mesh

SPRITE = "shisan_bar_7"
PIXELS = math.sqrt(2) * 64


def joint(x, y, z):
    """Locate an anatomical landmark from its source pixel and floor height."""
    across = (x - 64) / 64
    along = (y - 224 + 78.383666 * z) / 32
    return ((along + across) / 2, (along - across) / 2, z)


def unit(v):
    length = math.sqrt(sum(n * n for n in v))
    return tuple(n / length for n in v)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def finish(images, source, key, box, tint=1.0):
    """Wrap a small material sample around the part with a continuous patina."""
    patch = source.crop(box).convert("RGB")
    width, height = 64, 32
    tex = Image.new("RGB", (width, height))
    for y in range(height):
        for x in range(width):
            angle = math.tau * (x + .5) / width
            shade = tint * (.85 + .17 * math.cos(angle-.7) + .09 * math.cos(3*angle+.2))
            # Reflect the crop at its edges to keep narrow material samples seamless.
            u = abs((x % (2 * patch.width)) - patch.width)
            v = abs((y % (2 * patch.height)) - patch.height)
            sample = patch.getpixel((min(u, patch.width-1), min(v, patch.height-1)))
            if key in ("brass", "amber", "steel", "iron"):
                base = {"brass": (171,132,67), "amber": (135,99,53),
                        "steel": (137,141,137), "iron": (48,50,49)}[key]
                wear = .82 + sum(sample) / 1600
                color = tuple(c * wear for c in base)
            else:
                color = sample
            tex.putpixel((x,y), tuple(min(255,round(c*shade)) for c in color))
    images["bartender_" + key] = tex.convert("RGBA")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != SPRITE:
        return None
    source = Image.new("RGBA", (128,256))
    source.alpha_composite(image, (values[4],values[5]))
    for key, box, tint in (
        ("brass",(68,124,73,129),1.04), ("amber",(46,134,49,138),1.02),
        ("iron",(55,195,59,201),1.15), ("steel",(77,148,80,151),.95),
        ("apron",(63,175,76,182),1.02), ("leather",(63,149,70,152),.83),
        ("glass",(59,159,62,164),1.15), ("sensor",(62,113,65,116),1.24),
    ):
        finish(images,source,key,box,tint)
    mesh = Mesh()

    def shell(start, end, rings, metal, sides=12):
        axis = unit(tuple(b-a for a,b in zip(start,end)))
        # Keep plate width in the frontal plane, even on diagonal forearms.
        right = (.7071,-.7071,0)
        if abs(sum(a*b for a,b in zip(right,axis))) > .92:
            right = (0,0,1)
        front = unit(cross(axis,right))
        right = cross(front,axis)
        rows = []
        for t,width,depth in rings:
            center = [a+(b-a)*t for a,b in zip(start,end)]
            row = []
            for j in range(sides):
                a = math.tau*j/sides
                row.append(tuple(center[k]+(right[k]*width*math.cos(a)+front[k]*depth*math.sin(a))/PIXELS for k in range(3)))
            rows.append(row)
        mat = "bartender_"+metal
        mesh.face(rows[0][::-1],mat)
        mesh.face(rows[-1],mat)
        for i,(low,high) in enumerate(zip(rows,rows[1:])):
            for j in range(sides):
                k=(j+1)%sides
                u,v=j/sides,(j+1)/sides
                bottom,top=1-rings[i][0],1-rings[i+1][0]
                mesh.face([low[j],low[k],high[k],high[j]],mat,[(u,bottom),(v,bottom),(v,top),(u,top)])

    def link(a,b,r,metal):
        shell(a,b,[(0,r*.79,r*.79),(.14,r,r),(.85,r,r),(1,r*.78,r*.78)],metal,8)

    def bearing(center,r,metal):
        x,y,z=center
        shell((x,y,z-r/PIXELS),(x,y,z+r/PIXELS),
              [(0,r*.38,r*.38),(.22,r*.82,r*.82),(.5,r,r),(.78,r*.82,r*.82),(1,r*.38,r*.38)],metal)

    def upright(landmarks,metal,sides=14):
        # Horizontal sections keep a domed helmet and flared apron vertical.
        rows=[]
        for x,y,z,w,d in landmarks:
            center=joint(x,y,z)
            rows.append([tuple(center[k]+offset for k,offset in enumerate((
                (w*math.cos(a)+d*math.sin(a))/128,
                (-w*math.cos(a)+d*math.sin(a))/128,0))) for a in
                (math.tau*j/sides for j in range(sides))])
        mat="bartender_"+metal
        mesh.face(rows[0][::-1],mat)
        mesh.face(rows[-1],mat)
        for i,(low,high) in enumerate(zip(rows,rows[1:])):
            for j in range(sides):
                k=(j+1)%sides
                mesh.face([low[j],low[k],high[k],high[j]],mat,
                          [(j/sides,1-i/(len(rows)-1)),(k/sides if k else 1,1-i/(len(rows)-1)),
                           ((j+1)/sides,1-(i+1)/(len(rows)-1)),(j/sides,1-(i+1)/(len(rows)-1))])

    upright([(61,157,.90,10,8),(60,148,1.00,12,9),(60,141,1.09,14,10),
             (60,132,1.20,15,11),(60,125,1.27,12,9),(60,122,1.30,6,6)],"iron")
    # Offset paired plates in depth along the same viewing ray as their source landmarks.
    for x in (53,67):
        upright([(x,140,1.048,2,3),(x,136,1.093,5,4),(x,130,1.166,6,5),
                 (x,126,1.220,4,3)],"amber")
    for x in (52,68):
        upright([(x,144,1.105,3,4),(x,139,1.17,6,7),(x,132,1.251,7,8),
                 (x,127,1.31,5,7),(x,125,1.326,2,4)],"brass")
    upright([(60,160,.85,9,8),(61,156,.91,12,9),(61,151,.97,13,10),
             (61,148,1.00,10,8)],"leather")
    upright([(62,182,.61,16,11),(61,176,.69,17,12),(61,165,.82,15,10),
             (61,155,.94,12,9)],"apron",18)
    link(joint(60,125,1.28),joint(60,118,1.37),4,"steel")
    upright([(61,122,1.32,4,4),(61,118,1.37,6,5),(61,114,1.43,7,6),
             (60,109,1.49,6,6),(60,105,1.54,4,4),(60,104,1.55,2,2)],"brass")
    for x in (55,66):
        bearing(joint(x,115,1.43),2.8,"iron")
    bearing(joint(65,114,1.44),2.0,"sensor")
    link(joint(56,111,1.498),joint(63,111,1.498),1.8,"iron")
    link(joint(57,112,1.494),joint(62,112,1.494),.65,"steel")
    for shoulder,elbow,wrist in (
        ((47,125,1.29),(37,133,1.18),(17,144,1.03)),
        ((76,130,1.24),(79,151,1.045),(62,170,.92)),
    ):
        a,b,c=(joint(*q) for q in (shoulder,elbow,wrist))
        link(joint(60,130,1.25),a,3.4,"iron")
        bearing(a,5.0,"amber")
        shell(a,b,[(0,2.6,2.7),(.20,4.2,3.8),(.65,3.6,3.5),(1,2,2)],"brass")
        bearing(b,3.3,"steel")
        shell(b,c,[(0,2.1,2),(.17,3.3,3.4),(.48,3.0,3.1),(1,1.7,2)],"brass")
        bearing(c,2.4,"amber")
    palm=joint(13,145,.99)
    link(joint(17,144,1.01),palm,2.0,"amber")
    for px,py in ((8,146),(9,149),(12,148)):
        link(palm,joint(px,py,.97),.85,"brass")
    upright([(60,174,.84,1.7,1.7),(60,172,.86,2.3,2.3),(60,163,.97,2.3,2.3),
             (60,161,1.00,1,1),(60,157,1.05,1,1)],"glass",10)
    for x in (58,62):
        link(joint(63,169,.92),joint(x,171,.90),1.1,"brass")
    for hip,knee,ankle,toe in (
        ((55,179,.66),(56,198,.36),(57,216,.10),(48,221,.025)),
        ((70,181,.65),(75,202,.38),(78,224,.095),(71,232,.025)),
    ):
        h,k,a,t=(joint(*q) for q in (hip,knee,ankle,toe))
        shell(k,h,[(0,3,3),(.25,4.8,4.4),(.68,5.7,5.2),(1,3.7,4)],"iron")
        bearing(k,4.2,"amber")
        shell(a,k,[(0,2.6,2.8),(.22,2.9,3.1),(.65,4.2,4.6),(1,2.9,3.0)],"iron")
        bearing(a,3.1,"steel")
        x,y,z=t
        center=((x+a[0])/2,(y+a[1])/2,0)
        bearing((center[0],center[1],.040),3.4,"iron")
        shell(t,a,[(0,2.9,1.5),(.22,4,2.4),(.67,3.5,3.1),(1,2.3,2)],"amber")
        sole=Mesh()
        sole.ellipsoid(center[0],center[1],.026,.044,.067,.026,"bartender_iron",10,4)
        mesh.add(sole)
    # Fit visible brass highlights to the source. Other angles retain the wrapped finish.
    for key in ("brass", "amber"):
        base = "bartender_" + key
        field = Image.new("RGBA", (96,144))
        tile = images[base]
        for y in range(field.height):
            for x in range(field.width):
                c = source.getpixel((x,y+100))
                aged_brass = c[0] >= c[1] > c[2] * 1.12 and c[0] > 45
                neutral_glint = min(c[:3]) > 145 and max(c[:3])-min(c[:3]) < 38
                field.putpixel((x,y), c if c[3] > 245 and (aged_brass or neutral_glint)
                               else tile.getpixel((x % tile.width,y % tile.height)))
        images[base+"_front"] = field
        for i,(points,mat,uv) in enumerate(mesh.faces):
            if mat != base:
                continue
            a,b,c = points[:3]
            normal = unit(cross(tuple(j-k for j,k in zip(b,a)),tuple(j-k for j,k in zip(c,a))))
            if .6124*(normal[0]+normal[1]) + .5*normal[2] > .55:
                coords = [((64+64*(x-y))/95,(124+32*(x+y)-78.383666*z)/143)
                          for x,y,z in points]
                if all(0 <= u <= 1 and 0 <= v <= 1 for u,v in coords):
                    mesh.faces[i] = points,base+"_front",coords
    return mesh,"Freestanding brass service automaton with articulated limbs, apron and held bottle"
