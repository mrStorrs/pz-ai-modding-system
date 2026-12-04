"""Eight nursery shoots and their individually registered violet bud clusters."""

from math import cos, sin, tau

import numpy as np

from source_fit import K, source_canvas
from .nursery_trough import frame, pigment, position, uv, world

# Each four-plant stamp occurs twice, offset by (27,-13) pixels.
SHOOTS = ((34,187,((0,1),(4,5),(2,8))), (50,182,((1,0),(-4,3),(-1,6))),
          (47,196,((1,1),(-2,5))), (62,190,((1,1),(-2,3))))


def paint(mesh, points, material):
    mesh.face(points,material,[uv(p) for p in points])


def blade(mesh, root, angle, length, spread, material):
    along = np.array((cos(angle),sin(angle),0))
    across = np.array((-along[1],along[0],0))
    shoulder = root+along*length*.58+(0,0,.062*.58+.013)
    tip = root+along*length+(0,0,.062)
    points = (root,shoulder-across*spread,tip,shoulder+across*spread)
    for indices in ((0,1,3),(1,2,3),(0,3,2),(0,2,1)):
        paint(mesh,[points[i] for i in indices],material)


def bud(mesh, branch, tip, leaf, petals):
    axis = tip-branch
    axis /= np.linalg.norm(axis)
    normal = np.cross(axis,(1,0,0))
    normal /= np.linalg.norm(normal)
    across = np.cross(axis,normal)
    collar = tip-.034*axis
    rim = [collar+.020*(cos(j*tau/3)*normal+sin(j*tau/3)*across) for j in range(3)]
    for j in range(3):
        k = (j+1)%3
        paint(mesh,(branch,rim[k],rim[j]),leaf)
        paint(mesh,(rim[j],rim[k],tip+.021*axis),petals)


def shoot(mesh, u, v, kind, pattern, leaf, petals):
    x,y = position(u,v,42.5/K)
    root = np.array((x,y,20.5/K))
    top = np.array((x,y,42.5/K))
    offsets = [np.array((-sin(j*tau/3),cos(j*tau/3),0))*.007 for j in range(3)]
    low,high = [root+p for p in offsets], [top+p*.65 for p in offsets]
    paint(mesh,low[::-1],leaf)
    paint(mesh,high,leaf)
    for j in range(3):
        k = (j+1)%3
        paint(mesh,(low[j],low[k],high[k],high[j]),leaf)

    # Lower leaves spread inside the bed before emerging above the rim.
    bed_min = np.array(world(.027,.067,0)[:2])
    bed_max = np.array(world(.973,.933,0)[:2])
    crown = []
    for j in range(5):
        angle = j*tau/5+kind*.54
        xy = np.clip(root[:2]+.098*np.array((cos(angle),sin(angle))),bed_min,bed_max)
        crown.append((*xy,root[2]+.052+.012*sin(3*angle+.5)))
    for j in range(5):
        k = (j+1)%5
        paint(mesh,(root,crown[k],crown[j]),leaf)
        paint(mesh,(crown[j],crown[k],root+(0,0,.065)),leaf)
    for j in range(9):
        origin = root+(0,0,(.9+j*1.9)/K)
        blade(mesh,origin,kind*1.13+j*2.42,.128*(1-j*.052),.046*(1-.05*j),leaf)
    for du,dv in pattern:
        rise = 42.5-dv
        x,y = position(u+du,v+dv,rise/K)
        bud(mesh,top-(0,0,(dv+3.1)/K),np.array((x,y,rise/K)),leaf,petals)


def make(name, values, image, materials):
    source = source_canvas(values,image)
    mesh = frame(name,source,materials)
    red,green,blue,alpha = source.transpose(2,0,1)
    leaf, petals = name+"_leaf", name+"_violet"
    materials[leaf] = pigment(source,(green>red*1.2)&(green>blue*1.04)&(alpha>140))
    materials[petals] = pigment(source,(blue>green*1.13)&(blue>red*1.10)&(alpha>90))
    for dx,dy in ((0,0),(27,-13)):
        for kind,(u,v,pattern) in enumerate(SHOOTS):
            shoot(mesh,u+dx,v+dy,kind,pattern,leaf,petals)
    return mesh,"Eight violet-tipped nursery shoots rooted in a splayed timber trough"
