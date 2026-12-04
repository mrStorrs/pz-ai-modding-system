"""The clipped Grapeseed hedge, with leaf-sized patches from its original foliage."""

import numpy as np

from model_geometry import Mesh
from source_fit import K, project, source_canvas
from .nursery_pallet import position
from .pale_planter import filled_field, finish

CENTER = np.array(position(62.4, 221.3, 0))
RADII = np.array((.345, .311))
CORNERS = ((-1,-1), (1,-1), (1,1), (-1,1))
STEPS = (.028, .18, .36, .55, .76, .972)


def patch_texture(field, width, height, source_at, retain):
    # Keep each leaf at its observed location while correcting shear inside its patch.
    yy, xx = np.indices((height, width), dtype=float)
    u, v = source_at(xx, yy)
    rgb = np.zeros((height, width, 3))
    total = np.zeros((height, width))
    for cy in range(0, height+7, 7):
        for cx in range(0, width+7, 7):
            dx, dy = xx-cx, yy-cy
            weight = np.maximum(0, 1-abs(dx)/5)*np.maximum(0, 1-abs(dy)/5)
            pu, pv = source_at(cx, cy)
            sample_u = np.rint(retain*u+(1-retain)*(pu+dx)).astype(int).clip(0,127)
            sample_v = np.rint(retain*v+(1-retain)*(pv+dy)).astype(int).clip(0,255)
            rgb += weight[:,:,None]*field[sample_v, sample_u]
            total += weight
    return finish(rgb/total[:,:,None])


def world(x, y, rise):
    return CENTER[0]+RADII[0]*x, CENTER[1]+RADII[1]*y, rise/K


def materials_for(field, materials):
    def crown(u,v):
        return project(world(2*u/62-1, 2*v/58-1, 73))

    def right(u,v):
        return project(world(1, 1-2*u/42, 76-v))

    def left(u,v):
        return project(world(2*u/42-1, 1, 76-v))

    materials["hedge_crown"] = patch_texture(field, 63, 59, crown, .25)
    materials["hedge_right"] = patch_texture(field, 43, 80, right, .35)
    materials["hedge_left"] = patch_texture(field, 43, 80, left, .35)
    materials["hedge_base"] = finish(field[234:239,60:66])


def make(values, image, materials):
    source = source_canvas(values, image)
    red, green, blue, alpha = source.transpose(2,0,1)
    leaves = (green > red*1.03) & (green > blue*1.35) & (alpha > 160)
    field = filled_field(source, leaves)
    materials_for(field, materials)
    silhouette = np.argmax(leaves, axis=0)
    mesh = Mesh()
    ring_size = 4*len(STEPS)

    def crown_face(vertices):
        uv = [np.clip(((np.array(p[:2])-CENTER)/RADII+1)/2,.001,.999) for p in vertices]
        mesh.face(vertices, "hedge_crown", uv)

    def side_face(vertices, side):
        right = side in (1,3)
        uv = []
        for x,y,z in vertices:
            if side in (0,3):
                x,y = 2*CENTER-(x,y)
            u,_ = project((x,y,z))
            uv.append(np.clip(((u-(62 if right else 20))/42,(76-K*z)/79),.001,.999))
        mesh.face(vertices, "hedge_right" if right else "hedge_left", uv)

    rings = []
    for rise, scale in ((0,.89), (20,1.), (62,.985), (72,.925)):
        ring = []
        for side, corner in enumerate(CORNERS):
            start = np.array(corner)
            end = np.array(CORNERS[(side+1)%4])
            for t in STEPS:
                xy = (start+(end-start)*t)*scale
                u, base = project(world(*xy,0))
                y = int(np.clip(round(base-rise),0,255))
                x = int(round(u))
                relief = np.clip((field[y,x,1]-65)/700,-.028,.026)*min(1,rise/20)
                xy *= 1+relief
                u, base = project(world(*xy,0))
                crown = base-silhouette[int(round(u))] if side in (0,3) else 72+1.6*np.sin(t*34+side)
                ring.append(world(*xy,rise+(crown-72)*(rise/72)**7))
        rings.append(ring)
    for j in range(ring_size):
        k = (j+1)%ring_size
        for low, high in zip(rings, rings[1:]):
            side_face((low[j],low[k],high[k],high[j]),j//len(STEPS))
        mesh.face((rings[0][k],rings[0][j],world(0,0,0)),"hedge_base")

    previous = rings[-1]
    for factor in (.62,.28):
        ring = []
        for x,y,_ in rings[-1]:
            x,y = CENTER+(np.array((x,y))-CENTER)*factor
            u,v = project((x,y,73/K))
            rise = 73+np.clip((field[round(v),round(u),1]-64)/12,-2.8,3.1)
            ring.append((x,y,rise/K))
        for j in range(ring_size):
            k = (j+1)%ring_size
            crown_face((previous[j],previous[k],ring[k],ring[j]))
        previous = ring
    for j in range(ring_size):
        crown_face((previous[j],previous[(j+1)%ring_size],world(0,0,74)))
    # These eight light leaf tips are visible individually along the clipped crown.
    tips = ((52,135), (69,136), (83,144), (75,153), (59,153), (37,153), (49,151), (63,145))
    for j, (u,v) in enumerate(tips):
        rise = 74.8 if (u,v) == (37,153) else 77 + (j%3)*.6
        x,y = position(u,v,rise/K)
        angle = np.pi/2 if (u,v) == (37,153) else j*2.4
        along = np.array((np.cos(angle),np.sin(angle)))
        across = np.array((-along[1],along[0]))
        tip = np.array((x,y))
        shoulder = tip-.039*along
        root = tip-.085*along
        edge = [(*root,70/K), (*(shoulder-.027*across),73.6/K),
                (*tip,rise/K), (*(shoulder+.027*across),73.6/K)]
        ridge = (*shoulder,(rise-.3)/K)
        for i in range(4):
            crown_face((edge[i],edge[(i+1)%4],ridge))
        crown_face((edge[3],edge[2],edge[1],edge[0]))
    return mesh, "Clipped rectangular hedge with individual crown tips, mottled leafy walls and dark lower growth"
