"""Layered golden foliage and charcoal nursery pot from the placed Grapeseed tile."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, source_canvas
from .nursery_pots import pot, position


# Pixel profiles follow the low hanging skirt, three dark clefts and rounded tip.
PROFILE = ((5,198), (11,193), (22,189), (18,187), (22,181), (18,175),
           (22,166), (16,161), (16,155), (12,149), (6,146), (1,144))


def make(name, values, image, materials, count=22, compact=False):
    mesh, cu, cv, soil = pot(36, (41,138), materials, sides=7 if count<12 else (8 if compact else 14))
    canvas = source_canvas(values,image)[142:208,37:89]
    red,green,blue,alpha = canvas.astype(float).transpose(2,0,1)
    foliage = (alpha>120)&(red>green*1.08)&(green>blue*1.38)
    key = name+"_foliage"
    materials[key] = finish(filled_field(canvas,foliage))
    rings = []
    for level,(radius,v) in enumerate(PROFILE):
        ring = []
        for j in range(count):
            a = tau*j/count
            ripple = sin(5*a+.5*level)+.63*cos(8*a-.3*level)
            rad = radius*(1+.071*ripple)
            u = 62.5+rad*cos(a)
            y = v+.37*rad*sin(a)+min(1.4,rad*.15)*sin(4*a+level*.62)
            z = (cv+.49*rad*sin(a)-y)/K
            if level==0:
                z = soil/K-.008
                y = cv-K*z+.45*rad*sin(a)
            else:
                z = max(z,1.084*30.1/K+.012,rings[-1][j][0][2]+.012)
                y = cv+.49*rad*sin(a)-K*z
            p = (*position(u,y,z),z)
            source_v = y if sin(a)>=0 else y-.74*rad*sin(a)
            uv = (np.clip((u-37)/52,.005,.995),np.clip((source_v-142)/66,.005,.995))
            ring.append((p,uv))
        rings.append(ring)
    for lo,hi in zip(rings,rings[1:]):
        for j in range(count):
            k = (j+1)%count
            corners = (lo[j],lo[k],hi[k],hi[j])
            uv = [list(pair) for _,pair in corners]
            angle = tau*(j+.5)/count
            if abs(cos(angle))>.68:
                for i,(p,_) in enumerate(corners):
                    x,y,z = p
                    depth = 32*(x+y)+224-cv
                    lateral = 64*(x-y)+64-62.5
                    uv[i] = ((62.5+depth*2-37)/52,(cv-K*z+.42*abs(lateral)-142)/66)
            mesh.face([p for p,_ in corners],key,np.clip(uv,.005,.995))
    for ring in (rings[0][::-1],rings[-1]):
        center = np.mean([p for p,_ in ring],axis=0)
        middle = np.mean([uv for _,uv in ring],axis=0)
        for j,(p,uv) in enumerate(ring):
            q,quv = ring[(j+1)%count]
            mesh.face((center,p,q),key,(middle,uv,quv))
    return mesh,"Rounded golden shrub with scalloped tiers in a fluted charcoal nursery pot"
