"""Paper Co. steel safe with a cross handle, paired locks and inset door."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import project, source_canvas

NAMES = ("location_gas_paperco_01_43", "location_gas_paperco_01_42")
ANGLES = (0, 270)


def make(art, materials, name=NAMES[0]):
    mesh = Mesh()
    # Share the seams between the casing, plinth and projecting lid.
    levels = ((0, True), (.044, True), (.044, False), (1.017, False),
              (1.017, True), (1.09, True))
    rings = []
    for z, wide in levels:
        x0,x1,y0,y1 = (-.55,.275,-.446,.087) if wide else (-.53,.261,-.43,.074)
        rings.append([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
    mesh.face(rings[0][::-1],"base")
    for i,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for j in range(4):
            k = (j+1)%4
            mesh.face([lower[j],lower[k],upper[k],upper[j]],"base" if i<2 else "paint")
    mesh.face(rings[-1],"paint")
    for x,z,radius,depth in ((.082,.58,.052,.018),(.082,.77,.052,.018),
                              (-.353,.58,.051,.066)):
        rim = [(x+radius*np.cos(a),.074,z+radius*np.sin(a))
               for a in np.linspace(0,2*np.pi,7)[:-1]]
        for j,point in enumerate(rim):
            mesh.face([point,(x,.074+depth,z),rim[(j+1)%6]],"lock")
    x,z = -.353,.58
    mesh.segment((x-.19,.14,z),(x+.19,.14,z),.019,"handle",sides=4)
    mesh.segment((x,.14,z-.18),(x,.14,z+.18),.02,"handle",sides=4)
    def source_points(points):
        if name == NAMES[0]:
            return points
        return [(y-.0625,x+.0625,z) for x,y,z in points]

    crops = {}
    c = source_canvas(*art[name])
    r,g,b,alpha = c.transpose(2,0,1)
    solid = alpha>185
    yy,xx = np.indices(alpha.shape)
    sx = xx if name == NAMES[0] else 119-xx
    handle = (sx>=17)&(sx<=48)&(yy>=155)&(yy<=192)
    locks = (sx>=59)&(sx<=68)&(((yy>=164)&(yy<=174))|((yy>=179)&(yy<=189)))
    hinges = (sx>=69)&(sx<=72)&(((yy>=168)&(yy<=179))|((yy>=208)&(yy<=220)))
    enamel = (b>r*1.17)&(b>g*1.07)
    for role, mask in {
        "paint":solid&~handle&~locks&(enamel|hinges),
        "base":solid&(yy>195)&(r>=b*.94)&(r<56),
        "lock":solid&locks&(r>55)&(r>=b*.98),
        "handle":solid&handle&(r>60)&(r>=b*.97),
    }.items():
        ys,xs = np.where(mask)
        l,t = xs.min(),ys.min()
        w,h = xs.max()-l+1,ys.max()-t+1
        rect = np.s_[t:t+h,l:l+w]
        key = name+role
        materials[key] = finish(filled_field(c[rect],mask[rect]))
        crops[key] = l,t,w,h
    for i,(points,role,_) in enumerate(mesh.faces):
        p = np.asarray(points)
        normal = np.cross(p[1]-p[0],p[2]-p[0])
        sample = points
        if role in ("paint","base") and normal[0] < -1e-7:
            sample = [(.261,y,z) for x,y,z in points]
        elif role in ("paint","base") and normal[1] < -1e-7:
            sample = [(.261,.074-(x+.53)*.504/.791,z) for x,y,z in points]
        key = name+role
        l,t,w,h = crops[key]
        uv = [tuple(np.clip(((u-l)/w,(v-t)/h),.003,.997))
              for u,v in map(project,source_points(sample))]
        mesh.faces[i] = (points,key,uv) if name==NAMES[0] else (
            list(reversed(source_points(points))),key,list(reversed(uv)))
    return mesh if name==NAMES[0] else mesh.transformed(degrees=90)
