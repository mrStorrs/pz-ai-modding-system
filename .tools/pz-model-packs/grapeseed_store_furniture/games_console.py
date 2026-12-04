"""Two-tone tabletop console with a vent strip and cartridge flap."""

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name, values, image, textures):
    canvas = source_canvas(values,image)
    mesh = Mesh()
    textures[name+"source"] = finish(filled_field(canvas,canvas[:,:,3]>180))
    for key, swatch in (("shell",canvas[131:136,55:61]), ("base",canvas[172:175,69:74])):
        if swatch[:,:,3].min()!=255:
            raise ValueError(f"Transparent console {key} sample")
        textures[name+key] = finish(swatch[:,:,:3])

    def face(points,key):
        uv = [(u/128,v/256) for u,v in map(project,points)] if key=="source" else None
        mesh.face(points,name+key,uv)

    x0,x1,y0,y1 = -.305,.384,-.252,.291
    def ring(z,inset):
        return [(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)]
    rings = [ring(.87,.014),ring(.96,.006),ring(.965,0),ring(1.055,0)]
    face(rings[0][::-1],"base")
    for i,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for j in range(4):
            k=(j+1)%4
            key = "source" if j in (1,2) else ("base" if i==0 else "shell")
            if i==2 and j in (0,2):
                cuts = (.291,.166) if j==0 else (.166,.291)
                edge = [upper[k], *((x,upper[k][1],upper[k][2]) for x in cuts), upper[j]]
                face([lower[j],lower[k],edge[0]],key)
                for a,b in zip(edge,edge[1:]):
                    face([lower[j],a,b],key)
            else:
                face([lower[j],lower[k],upper[k],upper[j]],key)
    def plate(xa,xb,ya,yb,z):
        return [(xa,ya,z),(xb,ya,z),(xb,yb,z),(xa,yb,z)]
    top = plate(x0,.166,y0,y1,1.055)
    flap = plate(-.224,.126,.15,.278,1.055)
    wall = plate(.166,.291,y0,y1,1.055)
    vent = plate(.168,.289,y0+.006,y1-.006,1.051)
    face(plate(.291,x1,y0,y1,1.055),"source")
    face(vent,"source")
    for j in range(4):
        k=(j+1)%4
        face([wall[j],wall[k],vent[k],vent[j]],"shell")
    for j in range(4):
        k=(j+1)%4
        face([top[j],top[k],flap[k],flap[j]],"source")
    inner = [(x,y,z+.009) for x,y,z in flap]
    for j in range(4):
        k=(j+1)%4
        face([flap[j],flap[k],inner[k],inner[j]],"shell")
    face(inner,"source")
    return mesh,"Two-tone console with raised cartridge flap, original vents, front indicator and dark base"
