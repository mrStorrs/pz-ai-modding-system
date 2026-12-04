"""Olive, mauve and blue potted shrubs registered to the native broadleaf spray."""

from math import cos, sin, sqrt, tau
import numpy as np
from PIL import Image, ImageFilter

from grapeseed_garden_shop.pale_planter import finish, filled_field
from source_fit import K, source_canvas
from .nursery_pots import native, position, pot


def make(name,values,image,materials,compact=False):
    index = int(name.rsplit("_",1)[1])
    kind,origin,(ox,oy) = {8:(33,(39,153),(42,150)),9:(34,(42,166),(44,148)),
                           22:(34,(44,169),(47,152))}[index]
    mesh,cu,cv,soil = pot(kind,origin,materials,sides=7 if compact else 14)
    stock = native("vegetation_foliage_01_1")[::2,::2]
    h,w = stock.shape[:2]
    crop = source_canvas(values,image)[oy:oy+h,ox:ox+w]
    red,green,blue,alpha = stock.transpose(2,0,1)
    blade = (alpha>150)&(blue>green)&(blue>red*.64)
    twig = (alpha>150)&(red>green*1.3)&(green>blue*1.6)
    field = filled_field(crop,blade)
    leaf_key,wood_key = name+"_leaves",name+"_branches"
    crown_key = name+"_crown"
    materials[crown_key] = finish(filled_field(crop,blade|twig))
    materials[leaf_key] = finish(field)
    materials[wood_key] = finish(filled_field(crop,twig)[25:45,13:26])

    # Each ring sits just under the visible leaves at that height.
    levels = ((44,3,1.5),(39,12,6),(29,17.7,8.85),(18,16.0,8.),(9,10,5),(5,4,2))
    sides=8 if compact else 12
    rings = []
    for row,(v,rx,ry) in enumerate(levels):
        ring = []
        for j in range(sides):
            a = j*tau/sides
            spread = 1+.075*sin(5*a+row)
            u = np.interp(v,[0,8,18],[13.5,17.5,20])+rx*cos(a)*spread
            depth = ry*sin(a)*spread
            rise = cv-(oy+v)
            ring.append(np.array((*position(ox+u,oy+v+depth,rise/K),rise/K)))
        rings.append(ring)

    def painted(points,coords,key):
        mesh.face(points,key,[(np.clip(u/w,.001,.999),np.clip(v/h,.001,.999)) for u,v in coords])

    for i in range(len(rings)-1):
        for j in range(sides):
            k = (j+1)%sides
            pair = (rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j])
            # Sample a face-width patch of the crown even at the two silhouette edges.
            a = tau*j/sides
            column = 20+8.2*cos(a)+1.8*sin(3*a+i)
            upper = levels[i+1][0]+2*sin(2*a)
            lower = levels[i][0]+2*sin(2*a)
            coords = ((column-3.4,lower),(column+3.4,lower),(column+3.4,upper),(column-3.4,upper))
            painted(pair,coords,crown_key)
    for idx in (0,-1):
        ring = rings[idx][::-1] if idx==0 else rings[idx]
        v,rx,ry = levels[idx]
        painted(ring,[(20+rx*cos(tau*j/sides),v+ry*sin(tau*j/sides)) for j in range(sides)],crown_key)
    x,y = position(cu,cv,0)
    root = np.array((x,y,(soil-.3)/K))
    for j in range(3):
        a = tau*j/3
        start = root+(.026*cos(a),.026*sin(a),0)
        end = sum(rings[1])/sides+(.060*cos(a),.060*sin(a),0)
        mesh.segment(start,end,.013,wood_key,4)

    strength = np.where(blade,red,0).astype('uint8')
    light = Image.fromarray(strength).filter(ImageFilter.GaussianBlur(.60))
    peaks = (np.asarray(light)==np.asarray(light.filter(ImageFilter.MaxFilter(3))))&blade
    tips = []
    for v,u in sorted(zip(*np.where(peaks)),key=lambda xy:-int(strength[xy])):
        if any((u-a)**2+(v-b)**2<15 for a,b in tips):
            continue
        tips.append((u,v))
        if len(tips)==(10 if compact else 40):
            break
    for i,(u,v) in enumerate(tips):
        for turn in ((0.,(1+i%3)*tau/4) if (i%3==0 if compact else i%4!=3) else (0.,)):
            face = 1 if turn==0 else -1
            local_center = np.interp(v,[0,8,18],[13.5,17.5,20])
            rel = u-local_center
            radius = np.interp(v,[3,9,18,29,39,46],[5,13,19.8,20,15.8,8])
            depth = .50*sqrt(max(0,radius**2-rel**2))
            height = max(soil+3,cv+depth-(oy+v))
            z = height/K
            side = rel*cos(turn)-2*depth*sin(turn)
            fore = .5*rel*sin(turn)+depth*cos(turn)
            tip = np.array((*position(ox+local_center+side,cv+fore-height,z),z))
            row = np.clip(cv-oy-height+3,levels[-1][0],levels[0][0])
            near = next(j for j in range(len(levels)-1) if levels[j][0]>=row>=levels[j+1][0])
            t = (levels[near][0]-row)/(levels[near][0]-levels[near+1][0])
            ring = (1-t)*np.array(rings[near])+t*np.array(rings[near+1])
            center = ring.mean(axis=0)
            idx = max(range(sides),key=lambda j:np.dot(ring[j]-center,tip-center))
            anchor = .75*ring[idx]+.25*center
            delta = tip-anchor
            if turn and (u,v)==(20,35):
                tip += .015*delta/np.linalg.norm(delta)
                delta = tip-anchor
            length = max(.001,np.linalg.norm(delta))
            axis = delta/length
            up = np.array((.45*face,.48*face,1.))
            across = np.cross(axis,up)
            across /= max(np.linalg.norm(across),.001)
            normal = np.cross(axis,across)
            # The pigment islands in the stamp have broad, rounded ends.
            mid = tip-.014*axis
            width = .036+.004*cos(i*2.4)
            points = (mid+across*width,mid+normal*.020,mid-across*width,mid-normal*.016)
            coords = ((u-2.5,v+1),(u,v-1.8),(u+2.5,v),(u,v+2.1))
            for j in range(4):
                k = (j+1)%4
                painted((anchor,points[k],points[j]),((u,v+3),coords[k],coords[j]),leaf_key)
                painted((tip,points[j],points[k]),((u,v),coords[j],coords[k]),leaf_key)
    return mesh,"Oval broadleaf shrub with source-colored leaves, woody stems and a recessed fluted nursery pot"
