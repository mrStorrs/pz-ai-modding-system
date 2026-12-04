"""Two-cell light and beech sheet stacks with a continuous steel back rail."""

import numpy as np
from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh
from source_fit import K
from .nursery_pallet import position
from .pale_planter import filled_field, finish

GROUPS = {}
for ids in ((49,48),(50,51),(53,52),(54,55)):
    names = tuple(f"location_garden_goods_01_{i}" for i in ids)
    GROUPS.update(dict.fromkeys(names, names))


def composite(names, cells, art):
    canvas = Image.new("RGBA", (320,320))
    for sprite, (x,y) in zip(names,cells):
        values, image = art[sprite]
        canvas.alpha_composite(image, (values[4]+80+64*(x-y), values[5]+32*(x+y)))
    return np.asarray(canvas).astype(int)


def textures(canvas, screen, prefix, materials):
    red, green, blue, alpha = canvas.transpose(2,0,1)
    wood = filled_field(canvas, (red > green*1.09) & (green > blue*1.11) & (alpha > 180))
    steel = filled_field(canvas, (np.ptp(canvas[:,:,:3],axis=2)<17) & (alpha>160) & (red>65))

    def sample(key, field, w, h, mapping):
        y,x = np.indices((h,w))
        u,v = mapping((x+.5)/w,(y+.5)/h)
        materials[prefix+key] = finish(field[np.rint(v).astype(int),np.rint(u).astype(int)])

    sample("top", wood, 144,76, lambda s,t:screen(s,t,54))
    sample("long", wood,124,108, lambda s,h:screen(s,1,54*(1-h)))
    sample("end", wood,64,108, lambda t,h:screen(1,t,54*(1-h)))
    sample("rail", steel,124,4, lambda s,h:screen(s,0,70.4-h*2.24))


def ring(left, right, back, front, height):
    return [(left,back,height),(right,back,height),(right,front,height),(left,front,height)]


def sheets(face):
    previous = None
    for layer in range(18):
        # Specific sheets project past their neighbors in both source facings.
        shift = {0:.003,4:-.009,10:-.009,14:.007}.get(17-layer,0)
        low = ring(.003+shift,.997+shift,.008,.992,layer*3)
        high = ring(shift,1+shift,0,1,(layer+1)*3-.35 if layer<17 else 54)
        if previous is None:
            cap = low[::-1]
            face(cap,"top",[(s,t) for s,t,h in cap])
        for lower, upper in ([(previous,low),(low,high)] if previous else [(low,high)]):
            for j in range(4):
                k = (j+1)%4
                pts = [lower[j],lower[k],upper[k],upper[j]]
                axis = j%2
                face(pts, "long" if axis==0 else "end", [(p[axis],1-p[2]/54) for p in pts])
        previous = high
    face(previous,"top",[(s,t) for s,t,h in previous])


def railing(face):
    # Adjacent rectangles share open edges, forming one closed metal frame.
    stops = tuple(s+d for s in (0,.44,.555,1) for d in (-.006,.006))
    heights = (0,54.3,55.6,68.7,70.2)
    occupied = {(i,j) for i in range(7) for j in range(4) if i%2==0 or j%2==1}
    def paint(vertices):
        face(vertices,"rail",[(s,.12 if t<-.01 else .88) for s,t,h in vertices])
    for i,j in sorted(occupied):
        lo = ring(stops[i],stops[i+1],-.022,-.004,heights[j])
        hi = ring(stops[i],stops[i+1],-.022,-.004,heights[j+1])
        if (i,j-1) not in occupied:
            paint(lo[::-1])
        if (i,j+1) not in occupied:
            paint(hi)
        for side, neighbor in enumerate((None,(i+1,j),None,(i-1,j))):
            if neighbor in occupied:
                continue
            k = (side+1)%4
            pts = [lo[side],lo[k],hi[k],hi[side]]
            face(pts,"rail",[(s if side%2==0 else .48+t,.90 if h==heights[j] else .10) for s,t,h in pts])


def close_cut(mesh, axis, direction, prefix):
    # Match each clipped board bevel and steel crossbar to its own boundary.
    cuts = {}
    across = 1-axis
    for points, material, _ in mesh.faces:
        for a,b in zip(points, points[1:]+points[:1]):
            if a[axis] == b[axis] == direction*.5 and a[2] != b[2]:
                lo,hi = sorted((a,b),key=lambda p:p[2])
                cuts.setdefault((material,lo[2],hi[2]),[]).append((lo,hi))
    for (material,_,_),edges in cuts.items():
        (a,d),(b,c) = sorted(edges,key=lambda edge:edge[0][across])
        points = [a,b,c,d]
        rail = material == prefix+"rail"
        if rail:
            uv = [(.45,.9),(.50,.9),(.50,.1),(.45,.1)]
        else:
            uv = [(min(.999,max(.001,(p[across]-a[across])/(61/64))),
                   min(.999,max(.001,1-p[2]*K/54))) for p in points]
        if (axis == 1) == (direction > 0):
            points.reverse()
            uv.reverse()
        mesh.face(points,prefix+("rail" if rail else "end"),uv)


def make(name, props, art, materials):
    names = GROUPS[name]
    east = props["Facing"] == "E"
    cells = ((0,0),(0,1)) if east else ((0,0),(1,0))
    gx,gy = cells[names.index(name)]
    prefix = names[0]+"_panels_"
    def screen(s,t,rise):
        return ((141.7 if east else 146.1)+(-1 if east else 1)*(122*s-61*t),
                (195.1 if east else 194.4)+61*s+30.5*t-rise)
    textures(composite(names,cells,art), screen, prefix, materials)
    mesh = Mesh()
    def face(points, material, uv):
        if east:
            points,uv = points[::-1],uv[::-1]
        vertices = []
        for s,t,h in points:
            u,v = screen(s,t,h)
            x,y = position(u-80,v,h/K)
            vertices.append((x-gx,y-gy,h/K))
        mesh.face(vertices,prefix+material,np.clip(uv,.001,.999))
    sheets(face)
    railing(face)
    part = partition(mesh,{**props,"_GridCells":cells})
    close_cut(part,int(east),1 if name==names[0] else -1,prefix)
    return part, "Eighteen timber sheets with projecting edges and a four-post steel back rail"
