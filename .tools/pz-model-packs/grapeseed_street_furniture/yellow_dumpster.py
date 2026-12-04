"""Joined yellow dumpster with two curved lid panels and flaking pressed-steel sides."""

import numpy as np
from PIL import Image

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_store_furniture.source import crop_sampled_materials
from mesh_clip import partition
from model_geometry import Mesh
from source_fit import project


def make(name,art,group,west):
    cells=((0,0),(0,1)) if west else ((0,0),(1,0))
    canvas=Image.new("RGBA",(256,320))
    for sprite,(x,y) in zip(group,cells):
        values,image=art[sprite]
        canvas.alpha_composite(image,(64+values[4]+64*(x-y),values[5]+32*(x+y)))
    c=np.array(canvas,dtype=int)
    r,g,b,a=c.transpose(2,0,1)
    solid=a>175
    enamel=solid&(r>b*1.23)&(g>b*1.20)
    neutral=solid&(abs(r-g)<13)&(abs(g-b)<12)&(r<112)
    label=group[0]
    textures={}
    for role,mask in (("steel",solid),("lid",neutral)):
        textures[label+role]=finish(filled_field(c,mask))
    mesh=Mesh()
    x0,x1,y0,y1=-.335,1.338,-.492,.478
    def frame(z,inset):
        return [(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)]
    profile=[(0,.019),(.018,.004),(.135,.004),(.148,.025),
             (1.011,.025),(1.011,0),(1.116,0),(1.124,.014)]
    rings=[frame(z,s) for z,s in profile]
    mesh.face(rings[0][::-1],"hidden")
    for lo,hi in zip(rings,rings[1:]):
        for j in range(4):
            k=(j+1)%4
            mesh.face([lo[j],lo[k],hi[k],hi[j]],"steel" if j in (1,2) else "hidden")
    mesh.face(rings[-1],"steel")
    for x in (x0+.071,x0+.393,x0+.80,x0+1.18,x1-.079):
        mesh.box(x-.016,x+.016,y1-.025,y1-.008,.145,1.011,"steel")
    for x in (x0+.04,x1-.43):
        for z in (.374,.678):
            mesh.box(x,x+.39,y1-.014,y1+.005,z,z+.022,"steel")
    for y in (y0+.075,y1-.071):
        mesh.box(x1-.025,x1-.007,y-.018,y+.018,.148,1.011,"steel")

    for ya,yb in ((y0+.018,-.011),(.003,y1-.018)):
        section=[(ya,1.124),(yb,1.124),(yb,1.155),
                 (yb-.10,1.201),((ya+yb)/2,1.221),(ya+.10,1.201),(ya,1.155)]
        ends=[]
        for x in (x0+.026,x1-.026):
            ends.append([(x,y,z) for y,z in section])
        near,far=ends
        mesh.face(near[::-1],"lid_edge")
        mesh.face(far,"lid_edge")
        for j in range(len(section)):
            k=(j+1)%len(section)
            mesh.face([near[j],near[k],far[k],far[j]],"lid")

    def orient(pts):
        return [(y-.016,x+.016,z) for x,y,z in pts] if west else pts
    py,px=np.indices((88,104))
    z=py/87*1.124
    # Sample the enamel between the pressed ribs, preserving grime along the lower rim.
    rng = np.random.default_rng(45 if west else 46)
    panel_x = .17 + .13 * rng.random(px.shape)
    sidex, sidey = (y1-.041, panel_x+.016) if west else (panel_x, y1-.025)
    u = np.rint(128+64*(sidex-sidey)).astype(int)
    base = 224+32*(sidex+sidey)
    v = np.rint(base-78.383666*z).astype(int)
    donor = filled_field(c, enamel & (r>b*1.70) & (g>b*1.34))
    center_v = np.rint(base-78.383666*(.57+.16*rng.random(px.shape))).astype(int)
    edge_weight = np.maximum(np.clip((.26-z)/.20,0,1),np.clip((z-.97)/.09,0,1))[...,None]
    panel = donor[center_v,u]*(1-edge_weight) + donor[v,u]*edge_weight
    textures[label+"hidden"] = finish(panel.astype(np.uint8))
    lid_edge = (97,138,104,143) if not west else (47,145,54,150)
    textures[label+"lid_edge"] = textures[label+"lid"].crop(lid_edge)
    for i,(pts,role,_) in enumerate(mesh.faces):
        p=np.asarray(pts);normal=np.cross(p[1]-p[0],p[2]-p[0])
        samples=pts
        if role=="hidden":
            if abs(normal[2])>max(abs(normal[0]),abs(normal[1])):
                uv=[(.04+.92*(x-x0)/(x1-x0),.05+.05*(y-y0)/(y1-y0)) for x,y,z in pts]
            else:
                uv=[(.03+.94*((x-x0)/(x1-x0) if abs(normal[1])>abs(normal[0]) else (y-y0)/(y1-y0)),.016+.968*z/1.124) for x,y,z in pts]
        elif role=="lid_edge":
            uv=[(.03+.94*(y-y0)/(y1-y0),.03+.94*(z-1.124)/.097) for x,y,z in pts]
        else:
            uv=[(np.clip((64+u)/256,.002,.998),np.clip(v/320,.002,.998)) for u,v in map(project,orient(samples))]
        points=orient(pts)
        mesh.faces[i]=(points[::-1],label+role,uv[::-1]) if west else (points,label+role,uv)
    crop_sampled_materials(mesh,textures)
    gx,gy=cells[group.index(name)]
    part=partition(mesh.transformed(dx=-gx,dy=-gy),{"SpriteGridPos":f"{gx},{gy}","_GridCells":cells})
    return part,textures
