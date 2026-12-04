"""Source-traced leaves, petioles and canes for the pale timber planters."""

import numpy as np

from model_geometry import Mesh
from source_fit import K, project
from .pale_planter import filled_field, finish

BROAD = (
    ((60.0, 115.0, 4.0, -0.05), (52.0, 81.5, 5.0, -0.14), (47.0, 61.0, 11.0, -0.19), (36.0, 41.0, 7.0, -0.23), (19.5, 27.5, 0.2, -0.31)),
    ((62.5, 110.0, 1.6, -0.06), (65.0, 82.0, 2.8, -0.12), (66.0, 64.0, 5.1, -0.22), (65.0, 43.0, 0.2, -0.29)),
    ((70.0, 100.5, 1.0, -0.05), (83.0, 76.0, 7.5, -0.15), (95.0, 63.0, 7.0, -0.23), (109.0, 55.0, 0.2, -0.34)),
    ((68.0, 108.5, 0.8, 0.02), (81.0, 92.5, 7.2, 0.05), (102.5, 84.5, 9.5, 0.08), (117.5, 78.0, 4.4, 0.12), (127.0, 78.0, 0.2, 0.16)),
    ((60.0, 124.0, 4.7, 0.04), (77.0, 106.0, 3.0, 0.13), (87.5, 98.0, 4.2, 0.21), (104.0, 97.0, 0.2, 0.28)),
    ((55.0, 118.0, 0.7, 0.0), (46.0, 97.0, 6.0, 0.08), (34.5, 86.0, 6.5, 0.14), (20.0, 78.0, 3.7, 0.21), (16.0, 78.5, 0.2, 0.25)),
    ((57.0, 119.0, 1.5, -0.03), (47.5, 109.5, 4.0, -0.11), (35.5, 104.0, 2.0, -0.21), (21.5, 99.5, 0.2, -0.29)),
    ((54.0, 141.0, 2.5, 0.04), (45.5, 123.5, 6.0, 0.12), (34.0, 124.0, 5.7, 0.2), (21.5, 129.5, 2.0, 0.29), (9.0, 129.5, 0.2, 0.35)),
    ((75.5, 140.0, 0.7, 0.07), (86.0, 121.0, 2.0, 0.13), (93.0, 118.5, 7.0, 0.18), (110.0, 125.5, 6.0, 0.24), (117.0, 134.5, 3.0, 0.29), (117.0, 144.5, 0.2, 0.32)),
    ((58.0, 139.0, 4.8, 0.07), (71.5, 145.0, 9.0, 0.13), (87.0, 152.0, 6.5, 0.2), (100.5, 166.0, 0.2, 0.29)),
)


def point(u,v,d):
    return np.array(((u-64)/128+d, (64-u)/128+d, (224+64*d-v)/K))


def leaf(rows, roll=0):
    mesh = Mesh()
    rings = []
    for i,(u,v,width,d) in enumerate(rows):
        lo, hi = rows[max(0,i-1)], rows[min(len(rows)-1,i+1)]
        tangent = np.array(hi[:2])-lo[:2]
        side = np.array((-tangent[1],tangent[0])) * width / np.linalg.norm(tangent)
        curl = (.051*np.sin(d*7+u*.017) + roll)*width/8
        ridge = .034*width/8
        # A folded finite blade keeps its veins and bowed edges visible on the reverse.
        rings.append((point(u+side[0],v+side[1],d+curl),point(u,v,d+ridge),
                      point(u-side[0],v-side[1],d-curl),point(u,v,d+ridge-.012)))
    for lo, hi in zip(rings,rings[1:]):
        for j in range(4):
            k = (j+1)%4
            # Curved blade sections twist out of plane; each triangle has its own normal.
            mesh.face((lo[j],lo[k],hi[k]),"blade")
            mesh.face((lo[j],hi[k],hi[j]),"blade")
    for ring, reverse in ((rings[0],True),(rings[-1],False)):
        for seq in ((1,2,3),(1,3,0)):
            points=tuple(ring[k] for k in seq)
            mesh.face(points[::-1] if reverse else points,"blade")
    return mesh


def broad():
    mesh = Mesh()
    for j, rows in enumerate(BROAD):
        u,v,_,d = rows[0]
        foot = point(61+(u-61)*.28,178+(j%3)*.9,(j%3-1)*.017)
        foot[2] = .566
        joint = point(u,v,d)
        direction = point(*rows[1][:2], rows[1][3])-joint
        mesh.segment(foot,joint+.008*direction/np.linalg.norm(direction),.019,"stem",5)
        mesh.add(leaf(rows, .078*np.cos(j*2.4)))
    return mesh


def paint(mesh, name, canvas, materials):
    r,g,b,a = canvas.transpose(2,0,1)
    y,x = np.indices(r.shape)
    green = (g > r*1.015) & (g > b*1.09) & (y < 171) & (a > 155)
    blades = filled_field(canvas,green)
    materials[name+"_blade"] = finish(blades[10:182])
    stalks = []
    for row in range(76,179):
        grass_cane = name.endswith("_14")
        if row < (147 if grass_cane else 150):
            u = 64 if grass_cane else 60
            stalks.append(blades[row,u-2:u+2])
        else:
            u = 52 if grass_cane else 60
            stalks.append(canvas[row,u-2:u+2,:3])
    materials[name+"_stem"] = finish(np.array(stalks))
    for i,(points,key,local_uv) in enumerate(mesh.faces):
        uv = [(min(.999,max(.001,u/128)),min(.999,max(.001,(v-10)/172)))
              for u,v in map(project,points)]
        if key=="stem":
            uv = [(u, np.clip((project(p)[1]-76)/103,0,1)) for (u,_),p in zip(local_uv,points)]
        mesh.faces[i] = points,name+"_"+key,uv


# The tall narrow plant branches at multiple heights on four pale canes.
# Each trace runs from its bearing cane to the tip, in source canvas pixels.
GRASS = (
    (0, 126, ((46.75, 102.0, 2.8), (34.0, 85.4, 2.1), (23.35, 75.0, 0.3)), -0.19),
    (0, 114, ((43.65, 91.0, 3.6), (35.65, 72.0, 1.4), (26.0, 54.5, 0.3)), -0.29),
    (0, 96, ((46.75, 77.0, 2.1), (45.0, 59.0, 2.0), (46.5, 45.0, 0.3)), -0.24),
    (0, 133, ((54.0, 115.5, 4.1), (47.75, 95.0, 2.55), (41.0, 80.35, 0.3)), 0.11),
    (0, 114, ((40.7, 109.7, 2.4), (30.2, 111.35, 1.4), (15.0, 120.0, 0.35)), 0.29),
    (0, 139, ((46.25, 130.75, 3.5), (39.0, 122.35, 1.8), (28.0, 108.85, 0.3)), 0.19),
    (0, 145, ((43.0, 129.6, 4.0), (35.35, 138.0, 2.4), (30.0, 151.5, 0.4)), 0.32),
    (0, 114, ((39.2, 99.0, 1.4), (28.25, 91.5, 0.95), (23.35, 87.0, 0.3)), -0.13),
    (1, 108, ((50.0, 83.9, 2.45), (48.75, 72.2, 1.15), (40.35, 68.0, 0.3)), -0.14),
    (1, 85, ((61.25, 65.0, 2.2), (52.0, 48.0, 1.8), (45.0, 36.65, 0.35)), -0.28),
    (1, 88, ((62.5, 68.75, 3.9), (63.5, 51.1, 1.3), (60.65, 31.35, 0.25)), -0.24),
    (1, 79, ((70.9, 58.05, 2.55), (70.0, 34.0, 1.6), (68.75, 13.0, 0.5)), -0.035),
    (1, 84, ((75.9, 66.75, 1.0), (82.0, 48.0, 1.9), (90.0, 29.35, 0.3)), -0.25),
    (1, 103, ((60.4, 87.0, 3.9), (55.35, 76.35, 1.7), (46.7, 68.3, 0.3)), 0.08),
    (1, 107, ((64.75, 88.35, 3.4), (73.5, 75.35, 3.1), (82.0, 64.5, 0.4)), 0.13),
    (1, 139, ((56.5, 128.0, 3.4), (47.0, 120.75, 3.3), (44.15, 115.0, 0.4)), 0.17),
    (1, 150, ((54.0, 143.0, 3.7), (47.15, 139.75, 2.6), (41.1, 136.0, 0.4)), 0.22),
    (2, 139, ((67.7, 128.8, 2.3), (78.75, 120.0, 1.0), (87.0, 116.0, 0.4)), 0.28),
    (2, 149, ((70.6, 143.1, 1.1), (78.75, 138.0, 1.05), (83.0, 135.0, 0.35)), 0.24),
    (2, 106, ((76.75, 91.4, 4.5), (86.8, 84.7, 1.75), (95.0, 82.5, 0.35)), 0.2),
    (2, 97, ((79.0, 80.5, 2.05), (94.75, 73.4, 1.0), (106.5, 59.0, 0.4)), -0.08),
    (2, 95, ((79.25, 79.35, 3.9), (85.65, 65.0, 1.45), (90.4, 54.35, 0.35)), -0.25),
    (3, 104, ((85.5, 92.75, 2.75), (96.9, 83.5, 1.8), (104.9, 79.0, 0.3)), 0.17),
    (3, 91, ((87.35, 77.5, 1.75), (104.75, 70.8, 2.2), (123.0, 67.0, 0.35)), -0.14),
    (3, 95, ((91.0, 86.0, 2.0), (99.3, 82.2, 0.6), (105.65, 79.4, 0.4)), 0.24),
    (3, 116, ((83.75, 102.5, 2.85), (93.0, 91.3, 1.5), (109.0, 118.65, 0.35)), 0.3),
)
CANES = ((53,48.5,94,-.071),(60,68,78,-.022),(59,70,94,.038),(66,78,91,.066))


def grass():
    mesh = Mesh()
    for i,(base,top,top_v,d) in enumerate(CANES):
        foot=point(base,177,d*.4)
        foot[2]=.565
        end=point(top,top_v,d)
        mesh.segment(foot,end,.029 if i<3 else .022,"stem",6)
    for j,(cane,v,trace,depth) in enumerate(GRASS):
        base,top,top_v,d=CANES[cane]
        foot=point(base,177,d*.4)
        foot[2]=.565
        end=point(top,top_v,d)
        lo_u,lo_v=project(foot)
        t=(lo_v-v)/(lo_v-top_v)
        join=foot*(1-t)+end*t
        u,v=project(join)
        start_d=(join[0]+join[1])/2
        rows=[(u,v,1.4,start_d)]
        for k,(u,v,w) in enumerate(trace):
            f=(k+1)/len(trace)
            rows.append((u,v,w,start_d*(1-f)+depth*f))
        mesh.add(leaf(rows, .073*np.sin(j*2.4)))
    return mesh
