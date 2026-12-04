"""The clipped, egg-shaped topiary in Grapeseed's weathered white glazed pot."""

from math import cos, sin, tau

import numpy as np
from PIL import Image

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .nursery_pots import position, pot

# Height above soil, silhouette radius and horizontal offset in the original tile.
PROFILE = ((-.85,8,0),(1.7,12,0),(5.1,16,0),(10.2,19.6,.1),(14.45,20.2,.4),
           (19.55,18.8,.8),(23.8,17.9,1.),(28.05,15.4,1.2),(32.3,12.2,1.5),
           (36.55,8.7,1.7),(39.1,4.2,1.9),(40.205,1.1,1.8))
SIDES = 14
SAMPLES = 6


def make(name,values,image,materials):
    mesh,cu,cv,soil = pot(34,(45,167),materials)
    soil /= K
    a = source_canvas(values,image)
    red,green,blue,alpha = a.transpose(2,0,1)
    mask = (green>blue*1.5)&(green>red*1.02)&(alpha>160)
    mask[206:] = False
    field = finish(filled_field(a[154:207,43:91],mask[154:207,43:91]))
    leaf_key,body_key = name+"_sprays",name+"_foliage"
    materials[leaf_key] = field

    field_pixels = np.asarray(field)
    def sample_leaf(x,y):
        return field_pixels[min(52,max(0,round(y-154))),min(47,max(0,round(x-43)))]

    def patch(segment,t,h,r,xoff):
        index = segment%10
        u = cu+xoff+min(6.,.32*r)*sin(2.4*index)+min(10.,.60*r)*(t-.5)
        v = cv-K*soil-h+.39*r+min(3.,.15*r)*cos(index*1.7+h*.09)
        return sample_leaf(u,v)

    covered_rows = [np.flatnonzero(row) for row in mask]
    rings,cap_uv,strip = [],[],[]
    for k,(rise,radius,dx) in enumerate(PROFILE):
        ring,coords = [],[]
        for j in range(SIDES):
            theta = j*tau/SIDES+.05*sin(k*1.2)
            texture_relief = 1+.025*cos(5*theta+k)+.019*sin(3*theta-k*.8)
            z = soil+rise/K
            u = cu+dx+radius*cos(theta)*texture_relief
            depth = radius*.53*sin(theta)*texture_relief
            ring.append(np.array((*position(u,cv-K*z+depth,z),z)))
            coords.append(np.clip(((u-43)/48,(cv-K*z+abs(depth)-154)/53),.001,.999))
        rings.append(ring)
        cap_uv.append(coords)
        next_row = PROFILE[min(k+1,len(PROFILE)-1)]
        for sample in range(SAMPLES):
            h,r,xoff = np.array(PROFILE[k])+(np.array(next_row)-PROFILE[k])*sample/SAMPLES
            row = []
            for angle in np.linspace(0,tau,113):
                x = cu+xoff+r*cos(angle)
                y = cv-K*soil-h+abs(r*.53*sin(angle))
                covered = covered_rows[min(205,max(154,round(y)))]
                if len(covered):
                    x = np.clip(x,covered[0]+1,max(covered[0]+1,covered[-1]-1))
                front = sample_leaf(x,y)
                # Carry contiguous patches from the same height around the hidden circumference.
                phase = (angle/tau*10)%10
                sector = int(phase)
                fraction = phase-sector
                seam = np.clip((fraction-.80)/.20,0,1)
                hidden = (1-seam)*patch(sector,fraction,h,r,xoff)+seam*patch(sector+1,fraction-1,h,r,xoff)
                weight = np.clip((sin(angle)-.24)/.42,0,1)
                row.append(np.rint(weight*front+(1-weight)*hidden))
            strip.append(row)
    materials[body_key] = Image.fromarray(np.array(strip,dtype=np.uint8))
    for k,(low,high) in enumerate(zip(rings,rings[1:])):
        v0,v1 = (k*SAMPLES+.5)/len(strip),((k+1)*SAMPLES+.5)/len(strip)
        for j in range(SIDES):
            q = (j+1)%SIDES
            left,right = j/SIDES,(j+1)/SIDES
            mesh.face((low[j],low[q],high[q],high[j]),body_key,((left,v0),(right,v0),(right,v1),(left,v1)))
    mesh.face(rings[0][::-1],leaf_key,cap_uv[0][::-1])
    mesh.face(rings[-1],leaf_key,cap_uv[-1])

    for k in range(2,len(PROFILE)-1):
        for j in range((k+1)%2,SIDES,2):
            q = (j+1)%SIDES
            p,side,up = rings[k][j],rings[k][q],rings[k+1][q]
            base = .54*p+.22*side+.24*up
            east = side-p
            east /= np.linalg.norm(east)
            normal = np.cross(east,up-p)
            normal /= np.linalg.norm(normal)
            north = np.cross(normal,east)
            # Put the base just inside the rendered triangle to absorb export rounding.
            base -= .0002*normal
            tip = base+.012*normal+.025*north+.009*east
            left = base+.012*north+.021*east+.007*normal
            right = base+.012*north-.014*east+.007*normal
            points = (base,left,right,tip)
            volume = np.dot(left-base,np.cross(right-base,tip-base))
            u,v = project(base)
            x,y = int(np.clip(round(u),44,88)),int(np.clip(round(v),157,201))
            yy,xx = np.where(mask[y-4:y+5,x-4:x+5])
            if len(xx):
                xx,yy = xx+x-4,yy+y-4
                best = np.argmax(green[yy,xx])
                x,y = xx[best],yy[best]
            uv = [np.clip(((x+du-43)/48,(y+dv-154)/53),.001,.999)
                  for du,dv in ((-1,2),(-2,0),(2,0),(0,-1))]
            for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
                seq = order[::-1] if volume>=0 else order
                mesh.face([points[i] for i in seq],leaf_key,[uv[i] for i in seq])
    return mesh,"Egg-shaped clipped topiary with individual short leaf sprays and a worn white glazed pot"
