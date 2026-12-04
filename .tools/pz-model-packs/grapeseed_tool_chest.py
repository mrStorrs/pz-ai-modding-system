"""Rolling blue tool chest with source-painted drawers, recessed sides and casters."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field,finish
from model_geometry import Mesh
from source_fit import project, source_canvas, VIEW_Z

NAMES = tuple(f"location_gas_paperco_01_{i}" for i in range(24,28))
ANGLES = (0,270,180,90)


def chest():
    m = Mesh()
    m.box(-.429,.429,-.281,.281,.112,.824,"enamel")
    m.box(-.447,.447,-.299,.299,.808,.835,"enamel")
    m.box(-.442,.442,-.296,.296,.106,.138,"enamel")
    for x in (-.423,.423):
        for y in (-.280,.280):
            m.box(x-.019,x+.019,y-.017,y+.017,.138,.811,"enamel")
            m.box(x-.016,x+.016,y-.018,y+.018,.052,.120,"hardware")
            m.segment((x,y-.022,.054),(x,y+.022,.054),.053,"wheel",sides=6)
            m.segment((x,y-.024,.054),(x,y+.024,.054),.019,"hardware",sides=6)
    for low,high,pull in ((.148,.492,.468),(.497,.636,.612),(.641,.789,.751)):
        m.box(-.402,.402,.281,.292,low,high,"enamel")
        m.box(-.387,.387,.292,.310,pull-.026,pull+.025,"handle")
    return m


def make(source_art,materials):
    mesh = chest()
    turns = [mesh.transformed(degrees=a) for a in ANGLES]
    crops = {}
    for name in NAMES:
        c = source_canvas(*source_art[name])
        r,g,b,alpha = c.transpose(2,0,1)
        solid = alpha>185
        masks = {
            "enamel":solid&(b>r*1.14)&(b>g),
            "handle":solid&(r>98)&(g>95)&(r>b*.85),
            "hardware":solid&(r>66)&(g>68)&(b<g*1.12)&(np.indices(alpha.shape)[0]>214),
            "wheel":solid&(r<52)&(g<55)&(np.indices(alpha.shape)[0]>214),
        }
        for role,mask in masks.items():
            if role=="handle" and name not in NAMES[:2]:
                continue
            ys,xs = np.where(mask)
            left,top = xs.min(),ys.min()
            width,height = xs.max()-left+1,ys.max()-top+1
            area = np.s_[top:top+height,left:left+width]
            crops[name+role] = (left,top,width,height,c[area],mask[area])
    for i,(pts,role,_) in enumerate(mesh.faces):
        possible = range(2) if role=="handle" else range(4)
        def visibility(k):
            p = np.array(turns[k].faces[i][0])
            return np.dot(np.cross(p[1]-p[0],p[2]-p[0]),(1,1,VIEW_Z))
        best = max(possible,key=visibility)
        key = NAMES[best]+role
        left,top,w,h,field,mask = crops[key]
        if key not in materials:
            materials[key] = finish(filled_field(field,mask))
        uv = [tuple(np.clip(((u-2-left)/w,(v-top)/h),.003,.997)) for u,v in map(project,turns[best].faces[i][0])]
        mesh.faces[i] = pts,key,uv
    return mesh
