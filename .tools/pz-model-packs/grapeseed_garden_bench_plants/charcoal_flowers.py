"""Low cream flowering spray in the banded charcoal nursery pot."""

from math import cos, sin, tau

import numpy as np
from PIL import Image, ImageFilter

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .cream_sprays import FLOWERS, SPRAY_LEAVES, stamp
from .nursery_pots import position, pot


def make(name,values,image,materials,compact=False):
    mesh,cu,cv,soil = pot(36,(41,134),materials,sides=8 if compact else 14)
    source = stamp(11)
    h,w = source.shape[:2]
    ox,oy = 41,169
    crop = source_canvas(values,image)[oy:oy+h,ox:ox+w]
    red,green,blue,alpha = source.transpose(2,0,1)
    mask = (alpha>160)&(green>red*.90)&(green>blue*1.1)&(red<180)
    leaf,bud = name+"_leaves",name+"_buds"
    materials[leaf] = finish(filled_field(crop,mask))
    materials[bud] = finish(filled_field(crop,(alpha>160)&(red>180)))
    cx,cy = position(cu,cv,0)
    base = np.array((cx,cy,(soil-.25)/K))

    def point(u,v,rise):
        z = rise/K
        return np.array((*position(ox+u,oy+v,z),z))

    def face(points,key):
        coords = [np.clip(((x-ox)/w,(y-oy)/h),.001,.999) for x,y in map(project,points)]
        mesh.face(points,key,coords)

    def wrapped(points):
        coords = []
        for x,y,z in points:
            angle = np.arctan2(y-cy,x-cx)
            coords.append(np.clip(((22+10*cos(2*angle+.38))/w,(24-(z*K-soil)+3*sin(angle))/h),.001,.999))
        mesh.face(points,leaf,coords)

    rings = []
    for height,radius in ((-.15,.09),(3.3,.132),(6,.155),(9,.118),(12,.05)):
        ring = []
        for j in range(10):
            angle = tau*j/10+.27
            radial = radius*(1+.10*cos(3*angle))
            ring.append(base+(radial*cos(angle),radial*sin(angle),(height+.45*sin(3*angle))/K))
        rings.append(ring)
    for j in range(10):
        k = (j+1)%10
        for low,high in zip(rings,rings[1:]):
            wrapped((low[j],low[k],high[k],high[j]))
        wrapped((rings[-1][j],rings[-1][k],base+(0,0,13/K)))
        wrapped((rings[0][k],rings[0][j],base-(0,0,.009)))

    def expose(tip,clearance):
        # A move along the camera ray preserves the source mark while lifting it clear of the foliage.
        ray = np.array((1/64,1/64,1/K))
        for step in range(17):
            candidate = tip+step*.5*ray
            height = (candidate[2]-base[2])*K
            radius = np.interp(height,[-.2,3.3,6,9,12,13],[.09,.132,.155,.118,.05,0])
            if height>13+clearance*K or np.linalg.norm(candidate[:2]-base[:2])>radius*1.10+clearance:
                return candidate
        return candidate

    def anchor_at(tip,height):
        delta = .32*(tip[:2]-base[:2])
        delta *= min(1.,.093/max(.001,np.linalg.norm(delta)))
        return np.array((cx+delta[0],cy+delta[1],base[2]+height))

    light = Image.fromarray(np.where(mask,green,0).astype('uint8')).filter(ImageFilter.GaussianBlur(.55))
    peaks = (np.asarray(light)==np.asarray(light.filter(ImageFilter.MaxFilter(3))))&mask
    tips = [(u,v) for u,v,_ in SPRAY_LEAVES]
    for v,u in sorted(zip(*np.where(peaks)),key=lambda p:-int(green[p])):
        if all((u-x)**2+(v-y)**2>8 for x,y in tips):
            tips.append((u,v))
        if len(tips)==48:
            break
    for i,(u,v) in enumerate(tips):
        if compact and i%3:
            continue
        for rear in ((False,True) if i%2==0 else (False,)):
            rise = max(soil+7.1,cv-oy-v+3.8*cos(i*2.4))
            tip = point(u,v,rise)
            if rear:
                # The hidden blades stay inside the short, rounded crown visible in the original.
                dx,dy = tip[:2]-base[:2]
                angle = (i%3+1)*tau/4
                radial = .88*np.array([dx*cos(angle)-dy*sin(angle),dx*sin(angle)+dy*cos(angle)])
                tip[:2] = base[:2]+radial*min(1.,.218/max(.001,np.linalg.norm(radial)))
                x,y = project(tip)
                column = int(np.clip(round(x-ox),0,w-1))
                rows = np.flatnonzero(mask[:,max(0,column-1):min(w,column+2)].any(axis=1))
                if len(rows):
                    tip[2] -= max(0,oy+rows[0]+1-y)/K
            tip = expose(tip,.012)
            tip[2] = max(tip[2],base[2]+6.4/K)
            anchor = anchor_at(tip,.055)
            axis = tip-anchor
            across = np.cross(axis,(.68,.61,1))
            across *= .032/max(.001,np.linalg.norm(across))
            ridge = np.cross(across,axis)
            ridge *= .012/max(.001,np.linalg.norm(ridge))
            mid = anchor+.6*axis+ridge
            left,right = mid+across,mid-across
            for edge in (left,right):
                edge[2] = max(edge[2],base[2]+6.3/K)
            for vertices in ((anchor,left,right),(left,tip,right),(anchor,right,tip),(anchor,tip,left)):
                face(vertices,leaf)
    for i,(u,v) in enumerate(FLOWERS):
        rise = max(soil+7.5,cv-oy-v+2.5*sin(i*2.4)+2.5)
        tip = expose(point(u,v,rise),.04)
        root = anchor_at(tip,.03)
        axis = tip-root
        axis /= np.linalg.norm(axis)
        side = np.cross(axis,(1,0,0))
        side /= np.linalg.norm(side)
        across = np.cross(axis,side)
        radius = .017 if i in (5,6,9,11) else .024
        collar = tip-axis*.018
        ring = [collar+radius*(side*cos(tau*j/4)+across*sin(tau*j/4)) for j in range(4)]
        for j in range(4):
            k = (j+1)%4
            face((root,ring[k],ring[j]),leaf)
            face((ring[j],ring[k],tip+.012*axis),bud)
    return mesh,"Low yellow-green foliage with twelve cream-tipped sprays in a charcoal banded pot"
