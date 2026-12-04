"""Twin-door steel workshop cabinet, retaining the four original rotated facings."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field,finish
from model_geometry import Mesh
from source_fit import project,VIEW_Z,source_canvas

NAMES = tuple(f"location_gas_paperco_01_{i}" for i in range(28,32))
ANGLES = (0,270,180,90)


def cabinet():
    m = Mesh()
    m.box(-.463,.463,-.276,.276,0,.098,"plinth")
    m.box(-.477,.477,-.291,.278,.091,1.776,"steel")
    for x0,x1,hx in ((-.477,-.006,-.118),(.006,.477,.118)):
        m.box(x0,x1,.278,.305,.097,1.747,"door")
        m.box(x0,x1,.278,.308,1.747,1.773,"lip")
        for x in (hx-.047,hx+.047):
            m.box(x-.009,x+.009,.302,.328,.781,.805,"pull")
        m.box(hx-.057,hx+.057,.323,.344,.782,.808,"pull")
    return m.transformed(dx=-.004,dy=-.139)


def make(art,materials):
    mesh = cabinet()
    sampled = {}
    turns = [mesh.transformed(degrees=a) for a in ANGLES]
    for n,du,dv in zip(NAMES,(-1.0,2.7,-.3,1.6),(0.,1.,0.,1.)):
        c = source_canvas(*art[n])
        ys,xs = np.indices(c.shape[:2])
        red,g,blue,alpha = c.transpose(2,0,1)
        solid = alpha>185
        near_floor = ys>210
        steel = solid&(blue>g)&(g>red)&(blue>49)
        for role,mask in (("steel",steel),("door",steel),("lip",steel),
                          ("plinth",solid&near_floor&(blue<62)&(red<42))):
            sampled[(n,role)] = mask,c,du,dv
    for i,(points,role,_) in enumerate(mesh.faces):
        def facing(k):
            p=np.asarray(turns[k].faces[i][0])
            return np.dot(np.cross(p[1]-p[0],p[2]-p[0]),(1,1,VIEW_Z))
        k = max(range(2 if role in ("pull","door","lip") else 4),key=facing)
        n = NAMES[k]
        points2d = np.array([project(p) for p in turns[k].faces[i][0]])
        if role=="pull":
            if role not in materials:
                c = source_canvas(*art[NAMES[0]])
                materials[role] = finish(c[159:164,41:49,:3])
            uv = ((.04,.04),(.96,.04),(.96,.96),(.04,.96))
            mesh.faces[i] = points,role,uv
            continue
        mask,c,du,dv = sampled[(n,role)]
        key = n+("shell" if role!="plinth" else "foot")
        ys,xs = np.where(mask)
        l,t,r,b = xs.min(),ys.min(),xs.max()+1,ys.max()+1
        if key not in materials:
            materials[key] = finish(filled_field(c[t:b,l:r],mask[t:b,l:r]))
        uv = [tuple(np.clip(((u+du-l)/(r-l),(v+dv-t)/(b-t)),.003,.997)) for u,v in points2d]
        mesh.faces[i] = points,key,uv
    return mesh
