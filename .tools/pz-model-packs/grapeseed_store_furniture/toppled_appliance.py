"""Worn ivory appliance cover, blue side casing and front grab handle."""

import numpy as np
from PIL import Image, ImageFilter

from grapeseed_garden_shop.pale_planter import filled_field, finish
from .source import crop_sampled_materials
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name, values, image, textures):
    c = source_canvas(values,image)
    r,g,b,a = c.transpose(2,0,1)
    yy,xx = np.indices(a.shape)
    solid = a>180
    handle = solid&(r<110)&(yy>207)&(yy>209+.48*(xx-11))&(xx<57)
    halo = np.asarray(Image.fromarray(handle.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(7)))>0
    ivory = solid&(r>b*1.04)&(r>145)&~halo
    indicator = (xx>=22)&(xx<=33)&(yy>=180)&(yy<=195)
    worn = ivory&(r>=151)&(r<230)&~indicator
    repaired = c.copy()
    donor = filled_field(c,worn)
    repaired[halo,:3] = donor[halo]
    blue = solid&(b>r*1.23)&(g>r)
    textures[name+"cover"] = finish(filled_field(repaired,solid|halo))
    textures[name+"blue"] = finish(filled_field(c,blue))
    # Reuse a hardware-free vertical band at native scale across the unseen side.
    py,px = np.indices((64,54))
    phase = px%26
    panel_x = -.177+.015625*np.minimum(phase,26-phase)
    panel_z = .015+py*.0115
    u = np.rint(64+64*(panel_x-.445)).astype(int)
    v = np.rint(224+32*(panel_x+.445)-78.383666*panel_z).astype(int)
    textures[name+"ivory"] = finish(donor[v,u])
    textures[name+"handle"] = finish(filled_field(c,handle))
    mesh = Mesh()
    x0,x1,y0,y1 = -.457,.46,-.392,.445
    def face(points,role,samples=None):
        uv = [(u/128,v/256) for u,v in map(project,points if samples is None else samples)]
        mesh.face(points,name+role,uv)

    def ring(z,inset):
        return [(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)]
    rings = [ring(0,.009),ring(.014,0),ring(.751,0),ring(.766,.012)]
    bottom = rings[0][::-1]
    foot = [(x1,-.32,.08),(x1,-.16,.08),(x1,-.16,.16),(x1,-.32,.16)]
    face(bottom,"blue",foot)
    for lo,hi in zip(rings,rings[1:]):
        for j in range(4):
            k=(j+1)%4
            pts=[lo[j],lo[k],hi[k],hi[j]]
            if j==0:
                face(pts,"blue",[(x1,-.35+.63*(x-x0)/(x1-x0),z) for x,y,z in pts])
            elif j==3:
                mesh.face(pts,name+"ivory",[(.02+.96*(y-y0)/(y1-y0),.02+.96*z/.766) for x,y,z in pts])
            else:
                face(pts,"cover")
    def rect(xa,xb,ya,yb,z):
        return [(xa,ya,z),(xb,ya,z),(xb,yb,z),(xa,yb,z)]

    z = .766
    edges = (-.164,-.070,.024,.118,.212)
    bands = [rect(-.355,-.025,low,high,z) for low,high in zip(edges,edges[1:])]
    top = rings[-1]
    face([top[0],top[1],bands[0][1],bands[0][0]],"cover")
    face([top[2],top[3],bands[-1][3],bands[-1][2]],"cover")
    for outer0,outer1,inner in (
        (top[1],top[2],[bands[-1][2]]+[band[1] for band in reversed(bands)]),
        (top[3],top[0],[bands[0][0]]+[band[3] for band in bands]),
    ):
        face([outer0,outer1,inner[0]],"cover")
        for a,b in zip(inner,inner[1:]):
            face([outer0,a,b],"cover")
    for band in bands:
        center = (band[0][1]+band[2][1])/2
        mouth = rect(-.321,-.062,center-.013,center+.013,z)
        bed = rect(-.318,-.065,center-.010,center+.010,z-.012)
        for j in range(4):
            k=(j+1)%4
            face([band[j],band[k],mouth[k],mouth[j]],"cover")
            face([mouth[j],mouth[k],bed[k],bed[j]],"cover")
        face(bed,"cover",mouth)
    for x in (-.354,.307):
        mesh.segment((x,y1,.108),(x,y1+.027,.084),.019,name+"handle",sides=6)
    mesh.segment((-.354,y1+.027,.084),(.307,y1+.027,.084),.023,name+"handle",sides=8)
    for i,(pts,material,uv) in enumerate(mesh.faces):
        if material==name+"handle":
            mesh.faces[i] = pts,material,[(np.clip(u/128,.002,.998),v/256) for u,v in map(project,pts)]
    crop_sampled_materials(mesh, textures)
    return mesh,"Toppled appliance with scuffed ivory vents, worn blue casing and raised grab handle"
