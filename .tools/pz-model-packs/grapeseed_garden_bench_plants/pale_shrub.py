"""Pale foliage and its three woody stems between the nursery trough's cream sprays."""

from math import cos, sin, tau

import numpy as np
from PIL import Image, ImageFilter

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .cream_sprays import plant, stamp
from .nursery_trough import frame, position, world

# Source pixels plus fore/aft displacement. Branch origins lie on their parent stems.
PATHS = (((14,42,-.4),(10,30,-2),(3,27,-4)),
         ((12,36,-1.2),(16,32,1),(15,24,1),(8,20,2)),
         ((26,43,.6),(26,24,-1),(25,14,-3),(23,5,-6)),
         ((26,24,-1),(18,17,-2),(15,11,-4),(10,10,-6)),
         ((26,32,-.3263),(20,23,4)),
         ((34,40,-2.4),(35,34,-2),(33,27,-1),(37,20,1),(36,15,2)),
         ((33,27,-1),(31,21,-2),(29,15,-3),(31,8,-4)),
         ((35,34,-2),(41,31,2),(47,33,3)))


def point(u,v,depth):
    z = (63-v+depth)/K
    return np.array((*position(36+u,166+v,z),z))


def paint(mesh,vertices,key):
    coords = []
    for vertex in vertices:
        u,v = project(vertex)
        coords.append(np.clip(((u-36)/52,(v-166)/47),.001,.999))
    mesh.face(vertices,key,coords)


def branches(mesh,wood,paths=PATHS):
    segments = []
    for path in paths:
        nodes = [point(*p) for p in path]
        rings = []
        for j,node in enumerate(nodes[:-1]):
            direction = nodes[j+1]-nodes[max(0,j-1)]
            direction /= np.linalg.norm(direction)
            normal = np.cross(direction,(1,0,0))
            normal /= np.linalg.norm(normal)
            across = np.cross(direction,normal)
            radius = .011-.0065*j/(len(nodes)-1)
            rings.append([node+radius*(normal*cos(q*tau/3)+across*sin(q*tau/3)) for q in range(3)])
        paint(mesh,rings[0][::-1],wood)
        for j,low in enumerate(rings):
            segments.append((nodes[j],nodes[j+1],np.array(path[j][:2]),np.array(path[j+1][:2])))
            for q in range(3):
                k = (q+1)%3
                vertices = ((low[q],low[k],nodes[-1]) if j+1==len(rings) else
                            (low[q],low[k],rings[j+1][k],rings[j+1][q]))
                paint(mesh,vertices,wood)
    return segments


def leaf_ends(green,light):
    blurred = Image.fromarray(np.where(green,light,0).astype('uint8')).filter(ImageFilter.GaussianBlur(.66))
    peaks = green & (np.asarray(blurred)==np.asarray(blurred.filter(ImageFilter.MaxFilter(3))))
    y = np.indices(light.shape)[0]
    tips = []
    for region,count in ((y>=27,14),(y<27,40)):
        for v,u in sorted(zip(*np.where(peaks&region)),key=lambda xy:-int(light[xy])):
            if all(np.hypot(u-x,v-h)>=3.5 for x,h in tips):
                tips.append((u,v))
            if len(tips)>=count:
                break
    return tips


def leaves(mesh,segments,tips,key):
    for j,(u,v) in enumerate(tips):
        candidates = []
        for start,end,pa,pb in segments:
            for t in (.08,.28,.5,.72,.92):
                dx,dy = pa+t*(pb-pa)-(u,v)
                penalty = abs(np.hypot(dx,dy)-5.4)+.25*abs(dy-3.5)
                candidates.append((penalty,start+(end-start)*t))
        _,anchor = min(candidates,key=lambda item:item[0])
        rise = anchor[2]*K+4.5+j%4
        tip = np.array((*position(36+u,166+v,rise/K),rise/K))
        delta = tip-anchor
        # Leaves face different directions, with the broad blades readable in the native view.
        toward = (.76+.28*cos(j*2.4),.76+.28*sin(j*2.4),1.08)
        across = np.cross(delta,toward)
        across *= (.039+.007*(j%4))/max(.0001,np.linalg.norm(across))
        ridge = np.cross(across,delta)
        ridge /= np.linalg.norm(ridge)
        mid = anchor+.55*delta+.014*ridge
        left,right = mid+across,mid-across
        for pts in ((anchor,left,right),(left,tip,right),(anchor,right,tip),(anchor,tip,left)):
            paint(mesh,pts,key)


def lower_growth(mesh, key):
    bounds = np.array([world(.027,.067,0)[:2],world(.973,.933,0)[:2]])
    for index in (0,2,5):
        start = point(*PATHS[index][0])
        end = point(*PATHS[index][1])
        center = start+(end-start)*.38
        ring = []
        for j in range(5):
            angle = j*tau/5+.38*index
            xy = center[:2]+.087*np.array((cos(angle),sin(angle)))
            xy = xy.clip(bounds.min(0)+.002,bounds.max(0)-.002)
            ring.append((*xy,center[2]+.015*sin(2*angle)))
        for j in range(5):
            k = (j+1)%5
            paint(mesh,(start,ring[k],ring[j]),key)
            paint(mesh,(ring[j],ring[k],center+(0,0,.036)),key)


def make(name,values,image,materials):
    source = source_canvas(values,image)
    mesh = frame(name,source,materials,olive_soil=True)
    for offset in ((22,190),(56,173)):
        plant(mesh,materials,11,offset,False,core_sides=6)
    native = stamp(9)
    red,green,blue,alpha = native.transpose(2,0,1)
    wood = (red>green*1.16)&(green>blue*1.1)&(alpha>160)
    leaf = (green>red*1.15)&(green>blue*1.15)&(alpha>160)
    wood_key,leaf_key = name+"_twigs",name+"_leaves"
    materials[wood_key] = finish(filled_field(native,wood))
    materials[leaf_key] = finish(filled_field(native,leaf))
    segments = branches(mesh,wood_key)
    leaves(mesh,segments,leaf_ends(leaf,green),leaf_key)
    lower_growth(mesh,leaf_key)
    return mesh,"Pale three-stem shrub with forked woody branches and two cream flowering sprays"
