"""Orange armchair lying back with four sideways feet and exposed cushion seams."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from .source import crop_sampled_materials
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name, values, image, textures):
    mesh = Mesh()
    def cushion(x0,x1,y0,y1,z0,z1,role,bevel):
        rings = []
        for z,inset in ((z0,bevel),(z0+bevel,0),(z1-bevel,0),(z1,bevel)):
            d = bevel*.65
            a,b,c,e = x0+inset,x1-inset,y0+inset,y1-inset
            rings.append([(a+d,c,z),(b-d,c,z),(b,c+d,z),(b,e-d,z),
                          (b-d,e,z),(a+d,e,z),(a,e-d,z),(a,c+d,z)])
        mesh.face(rings[0][::-1],role)
        for lo,hi in zip(rings,rings[1:]):
            for j in range(8):
                k=(j+1)%8
                mesh.face([lo[j],lo[k],hi[k],hi[j]],role)
        mesh.face(rings[-1],role)
    for lo,hi in ((-.356,-.234),(.305,.432)):
        cushion(-.181,.311,lo,hi,0,.737,"cloth",.018)
    cushion(-.174,.081,-.234,.305,.021,.714,"cloth",.015)
    cushion(.068,.277,-.231,.303,.151,.684,"seat",.019)
    cushion(.047,.464,-.283,.318,.016,.166,"cloth",.023)
    for y in (-.301,.377):
        for z in (.064,.68):
            mesh.box(-.268,-.172,y-.034,y+.034,z-.035,z+.035,"foot")
    c = source_canvas(values,image)
    r,g,b,a = c.transpose(2,0,1)
    yy,xx=np.indices(a.shape)
    solid = a>178
    cloth = solid&(r>g*1.7)&(r>b*2)
    textures[name+"observed"] = finish(filled_field(c,cloth))
    textures[name+"unseen"] = finish(c[192:207,34:47,:3])
    textures[name+"wood"] = finish(c[174:177,27:30,:3])

    def fit(points):
        return [(x*.8825+.04,y*1.08-.04,z*.97) for x,y,z in points]

    for i,(pts,role,_) in enumerate(mesh.faces):
        points = np.array(fit(pts))
        normal = np.cross(points[1]-points[0],points[2]-points[0])
        if role!="foot" and np.dot(normal,(1,1,.8165))>0:
            key = "observed"
            uv = [(u/128,v/256) for u,v in map(project,points)]
        else:
            key = "wood" if role=="foot" else "unseen"
            axes = [j for j in range(3) if j!=np.argmax(np.abs(normal))]
            field = points[:,axes]
            scale = np.maximum(np.ptp(field,axis=0),.001)
            uv = (.04+.92*(field-field.min(axis=0))/scale).tolist()
        mesh.faces[i]=fit(pts),name+key,uv
    crop_sampled_materials(mesh, textures)
    return mesh,"Toppled orange armchair with raised side panels, split cushions and four sideways feet"
