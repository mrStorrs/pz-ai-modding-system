"""Woody nursery shrubs reconstructed from the half-size pale foliage stamp."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project, source_canvas
from . import pale_shrub
from .cream_sprays import stamp
from .nursery_pots import position, pot


def landmarks(mask,light):
    tips = pale_shrub.leaf_ends(mask,light)
    for start in range(0,len(mask),3):
        y,x = np.where(mask[start:start+3])
        if len(x):
            for j in (x.argmin(),x.argmax()):
                u,v = x[j],y[j]+start
                if all((u-a)**2+(v-b)**2>=7.2 for a,b in tips):
                    tips.append((u,v))
    for v,u in sorted(zip(*np.where(mask)),key=lambda p:-int(light[p])):
        if all((u-a)**2+(v-b)**2>=8.3 for a,b in tips):
            tips.append((u,v))
        if len(tips)>=72:
            break
    return tips


def blades(mesh,segments,tips,mask,key,place):
    anchors = [(pa+t*(pb-pa),start+t*(end-start),(1-t)*place(start)+t*place(end))
               for start,end,pa,pb in segments for t in (.08,.28,.50,.72,.92)]
    xy = np.array([a[0] for a in anchors])
    h,w = mask.shape
    for j,(u,v) in enumerate(tips):
        dx,dy = (xy-(u,v)).T
        k = np.argmin(abs(np.hypot(dx,dy)-4.5)+.35*abs(dy-2.4))
        _,anchor,root = anchors[k]
        start = np.array(project(anchor))-(36,166)
        delta = np.array([u,v])-start
        cross = np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
        mid = start+.65*delta
        z = anchor[2]+(3.8+j%4)/K
        zm = anchor[2]+.65*(z-anchor[2])+.015
        tip = np.array((*position(36+u,166+v,z),z))
        sides = []
        for sign in (1,-1):
            width = .8
            for reach in (1.2,1.7,2.25,2.8,3.35):
                x,y = np.rint(mid+cross*reach*sign).astype(int)
                if not (0<=x<w and 0<=y<h and mask[y,x]):
                    break
                width = reach
            x,y = mid+cross*width*sign
            sides.append(np.array((*position(36+x,166+y,zm),zm)))
        left,right = sides
        placed = (root,place(left),place(right),place(tip))
        native = (anchor,left,right,tip)
        volume = np.dot(placed[1]-root,np.cross(placed[2]-root,placed[3]-root))
        for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
            if volume>=0:
                order = order[::-1]
            pixels = [project(native[i]) for i in order]
            coords = [np.clip(((x-36)/52,(y-166)/47),.001,.999) for x,y in pixels]
            mesh.face([placed[i] for i in order],key,coords)


def crown(mesh,idx,u,upper,radius,key):
    path = pale_shrub.PATHS[idx]
    base = .65*pale_shrub.point(*path[0])+.35*pale_shrub.point(*path[1])
    bands = []
    for v,scale in ((36,.63),((upper+34)*.5,1.),(upper,.54)):
        ring = []
        for j in range(6):
            angle = j*tau/6+idx*.42
            depth = radius*.54*scale*sin(angle)
            ring.append(pale_shrub.point(u+scale*radius*cos(angle),v+depth,depth))
        bands.append(ring)
    for j in range(6):
        k = (j+1)%6
        pale_shrub.paint(mesh,(base,bands[0][k],bands[0][j]),key)
        for i in range(2):
            low,high = bands[i:i+2]
            column = u+2.2*cos(j*tau/6+idx*.42)
            row = 36-i*(36-upper)*.5
            coords = [((column+x)/52,(row+y)/47) for x,y in
                      ((-2,0),(2,0),(2,-(36-upper)*.5),(-2,-(36-upper)*.5))]
            mesh.face((low[j],low[k],high[k],high[j]),key,coords)
        pale_shrub.paint(mesh,(bands[-1][j],bands[-1][k],pale_shrub.point(u,upper-2.7,0)),key)


def make(name,values,image,materials,compact=False):
    if name.endswith("_10"):
        kind,origin,(ox,oy) = 35,(38,97),(34,156)
    else:
        kind,origin,(ox,oy) = 33,(41,156),(36,159)
    mesh,cu,cv,soil = pot(kind,origin,materials,sides=7 if compact else 14)
    native = stamp(9)
    h,w = native.shape[:2]
    crop = source_canvas(values,image)[oy:oy+h,ox:ox+w]
    red,green,blue,alpha = native.transpose(2,0,1)
    wood = (red>green*1.16)&(green>blue*1.1)&(alpha>160)
    leaf = (green>red*1.15)&(green>blue*1.15)&(alpha>160)
    wood_key,leaf_key,crown_key = (name+suffix for suffix in ("_twigs","_leaf","_crown"))
    for key,mask in ((wood_key,wood),(leaf_key,leaf),(crown_key,wood|leaf)):
        materials[key] = finish(filled_field(crop,mask))
    tips = landmarks(leaf,green)
    cx,cy = position(cu,cv,0)
    soil_z = soil/K
    dz = (soil-.3-20.6)/K
    dx,dy = position(64+ox-36,224+oy-166,dz)
    for rear in ((False,) if compact else (False,True)):
        def place(point):
            px,py,pz = point
            x,y,z = px+dx-.067,py+dy-.067,pz+dz
            # The lower trunks converge inside the pot while the upper shoots preserve the native projection.
            z -= min(max(0,z-soil_z)*.65,.067*64/K)
            if rear:
                tx,ty = x-cx,y-cy
                angle = 1.46
                x = cx+.90*(cos(angle)*tx-sin(angle)*ty)-.023
                y = cy+.90*(sin(angle)*tx+cos(angle)*ty)-.023
                z = soil_z+.69*(z-soil_z)
            inset = .48+.52*np.clip((z-soil_z-.06)/.11,0,1)
            return np.array((cx+inset*(x-cx),cy+inset*(y-cy),z))

        plant = Mesh()
        paths = [pale_shrub.PATHS[i] for i in (0,2,5)] if rear else pale_shrub.PATHS
        segments = pale_shrub.branches(plant,wood_key,paths)
        blades(mesh,segments,tips[::4] if rear or compact else tips,leaf,leaf_key,place)
        for specs in ((0,12,18,7.4),(2,25,9,8.6),(5,36,17,7.4)):
            if not rear or specs[0]!=0:
                crown(plant,*specs,crown_key)
        for points,key,coords in plant.faces:
            mesh.face([place(p) for p in points],key,coords)
    return mesh,"Branching shrub with fitted leaf blades, forked stems and a fluted nursery pot"
