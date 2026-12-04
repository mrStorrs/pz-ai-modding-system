"""Open eavestroughs, half runs and curved corner fittings in four original finishes."""

from math import cos, pi, sin

import numpy as np

from grapeseed_garden_shop.nursery_pallet import position
from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project, source_canvas

NAMES = tuple(f"grapeseed_misc_details_{i}" for i in range(32) if i%8<6)
# Isometric centre of each open rim, ordered along its flow path.
PATHS = (
    ((45,36),(109,68)), ((17,68),(81,36)),
    ((17,68),(45,54),(53,49.5),(58,47.5),(63,47),(68,47.5),(73,49.5),(81,54),(109,68)),
    ((45,36),(50,38.5),(54,40),(58,41),(63,41.5),(68,41),(72,40),(76,38.5),(81,36)),
    ((81,54),(109,68)), ((17,68),(45,54)),
)


def make(owner,name,props,values,image,materials,source_art):
    index = int(name.rsplit("_",1)[1])
    part = index%8
    canvas = source_canvas(values,image)
    mask = canvas[:,:,3]>140
    ys,xs = np.where(mask)
    x0,y0 = xs.min(),ys.min()
    reference = source_canvas(*source_art[f"grapeseed_misc_details_{part}"])
    ry,rx = np.where(reference[:,:,3]>140)
    offset = np.array((x0-rx.min(),y0-ry.min()))
    field = canvas[y0:ys.max()+1,x0:xs.max()+1]
    materials[name] = finish(filled_field(field,field[:,:,3]>135))
    centers = []
    for u,v in PATHS[part]:
        u,v = np.array((u,v))+offset
        centers.append(np.array((*position(u,v,2.50),2.50)))
    if part>=2:
        targets = {2:((0,1,0),(-1,0,-1)),3:((0,0,0),(-1,1,-1)),4:((-1,0,-1),),5:((0,1,0),)}
        for end_index,run,point in targets[part]:
            def origin(i):
                rgba = source_canvas(*source_art[f"grapeseed_misc_details_{i}"])
                y,x = np.where(rgba[:,:,3]>140)
                return np.array((x.min(),y.min()))
            uv = np.array(PATHS[run][point])+origin(index-part+run)-origin(run)
            centers[end_index] = np.array((*position(*uv,2.50),2.50))
        if part in (2,3):
            # Seat the first and last sleeve square to the corresponding straight section.
            start_axis,end_axis = ((0,-1),(1,0)) if part==2 else ((1,0),(0,-1))
            centers[1][:2] = centers[0][:2]+.11*np.array(start_axis)
            centers[-2][:2] = centers[-1][:2]-.11*np.array(end_axis)
    # Each enlarged sleeve wraps the outside of the trough without closing the inlet.
    first,last = centers[0],centers[-1]
    begin = (centers[1]-first)/np.linalg.norm(centers[1]-first)
    end = (centers[-2]-last)/np.linalg.norm(centers[-2]-last)
    sleeve = .035
    path = [(first,.107),(first+begin*sleeve,.107),(first+begin*(sleeve+.005),.081)]
    path.extend((p,.081) for p in centers[1:-1])
    path.extend(((last+end*(sleeve+.005),.081),(last+end*sleeve,.107),(last,.107)))
    mesh = Mesh()
    outer,inner = [],[]
    sides = 8
    for i,(p,radius) in enumerate(path):
        tangent = path[min(i+1,len(path)-1)][0]-path[max(0,i-1)][0]
        tangent /= np.linalg.norm(tangent)
        lateral = np.cross([0,0,1],tangent)
        directions = [lateral*cos(j*pi/sides)-np.array([0,0,sin(j*pi/sides)]) for j in range(sides+1)]
        outer.append([p+radius*d for d in directions])
        inner_radius = .066
        inner.append([p+inner_radius*d for d in directions])
        if part==3 and 1<i<len(path)-2:
            # The rolled front apron rises between the two sleeved connections.
            u,v = project(outer[-1][0])
            x = int(np.clip(round(u),xs.min(),xs.max()))
            lip_height = (v-np.flatnonzero(mask[:,x])[0])/K
            for ring in (outer[-1],inner[-1]):
                ring[0][2] += lip_height


    def face(pts):
        uv = [tuple(np.clip(((u-x0)/field.shape[1],(v-y0)/field.shape[0]),.002,.998)) for u,v in map(project,pts)]
        mesh.face(pts,name,uv)

    def inside_face(points,indices):
        uv = []
        for p,(i,j) in zip(points,indices):
            u,v = project(p)
            cu,_ = project(path[i][0])
            x = int(np.clip(round(cu),x0,xs.max()))
            ys_at_x = np.flatnonzero(mask[:,x])
            if len(ys_at_x):
                v = ys_at_x[0]+(.20+.44*sin(pi*j/sides))*max(1,ys_at_x[-1]-ys_at_x[0])
                u = cu
            uv.append(tuple(np.clip(((u-x0)/field.shape[1],(v-y0)/field.shape[0]),.002,.998)))
        mesh.face(points,name,uv)

    cap_band = {4:0,5:len(path)-2}.get(part)
    for i in range(len(path)-1):
        for j in range(sides):
            face((outer[i][j],outer[i+1][j],outer[i+1][j+1],outer[i][j+1]))
            indices = ((i,j+1),(i+1,j+1),(i+1,j),(i,j))
            if part==3 and j==0:
                pts = [inner[k][l] for k,l in indices]
                paint = [project(outer[k][l]) for k,l in indices]
                uv = [tuple(np.clip(((u-x0)/field.shape[1],(v-y0)/field.shape[0]),.002,.998)) for u,v in paint]
                mesh.face(pts,name,uv)
            elif i!=cap_band:
                inside_face([inner[k][l] for k,l in indices],indices)
        for j in (0,-1):
            pts = (outer[i][j],inner[i][j],inner[i+1][j],outer[i+1][j])
            face(pts if j==0 else pts[::-1])
    for i in (0,-1):
        for j in range(sides):
            pts = (outer[i][j+1],inner[i][j+1],inner[i][j],outer[i][j])
            face(pts if i==0 else pts[::-1])
    if cap_band is not None:
        first,last = inner[cap_band:cap_band+2]
        face(first)
        face(last[::-1])
        arches = []
        for ring in (first,last):
            arch = []
            for j in range(sides+1):
                t = j/sides
                arch.append((1-t)*ring[0]+t*ring[-1]+[0,0,.073*sin(t*pi)])
            arches.append(arch)
        front,back = arches
        face(front[::-1])
        face(back)
        for j in range(sides):
            face((front[j],front[j+1],back[j+1],back[j]))
    return mesh,"Open half-round eavestrough with raised end sleeves and source-weathered surfaces"
