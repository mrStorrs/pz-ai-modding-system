"""Tapered green wheelie bins with separately shaped refuse and worn side panels."""

import math
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_store_furniture.source import crop_sampled_materials
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name,values,image,textures):
    boxed=name.endswith("_53")
    mesh=Mesh()
    cx,cy=.108,.064
    def rim(z,rx,ry):
        return [(cx+x,cy+y,z) for x,y in (
            (-rx+.021,-ry),(rx-.021,-ry),(rx,-ry+.021),(rx,ry-.021),
            (rx-.021,ry),(-rx+.021,ry),(-rx,ry-.021),(-rx,-ry+.021))]
    shapes=[(0,.168,.242),(.045,.177,.250),(.765,.215,.286),
            (.772,.233,.301),(.814,.233,.301),(.814,.214,.282),
            (.770,.205,.274),(.732,.201,.269)]
    rings=[rim(*p) for p in shapes]
    mesh.face(rings[0][::-1],"case")
    for i,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for j in range(8):
            k=(j+1)%8
            mesh.face([lower[j],lower[k],upper[k],upper[j]],"case" if i<5 else "well")
    mesh.face(rings[-1],"well")
    wheel_faces={}
    for side in (-1,1):
        x=cx+side*.22
        start=len(mesh.faces)
        mesh.segment((x-.035,-.126,.086),(x+.035,-.126,.086),.086,"wheel",sides=12)
        wheel_faces.update({start+2+j:(j,12) for j in range(12)})
    start=len(mesh.faces)
    mesh.segment((cx-.22,-.126,.086),(cx+.22,-.126,.086),.026,"wheel",sides=6)

    wheel_faces.update({start+2+j:(j,6) for j in range(6)})

    load_start=len(mesh.faces)
    def sack(x,y,rx,ry,height,role,phase):
        levels=[(.732,.73,0),(.789,1,0),(.845,1.05,0),(.90,.78,.02),
                (height-.065,.40,.032),(height-.032,.18,.043),(height,.22,.048)]
        last=None
        for z,scale,lean in levels:
            row=[]
            for j in range(10):
                angle=j*math.tau/10+phase
                crease=1+.06*math.sin(j*4.2+z*8)
                row.append((x+lean+rx*scale*crease*math.cos(angle),
                            y+ry*scale*crease*math.sin(angle),
                            z+.013*math.sin(j*2.3+phase) if z>.732 else z))
            if last is None:
                mesh.face(row[::-1],role)
            else:
                for j in range(10):
                    k=(j+1)%10
                    mesh.face([last[j],last[k],row[k]],role)
                    mesh.face([last[j],row[k],row[j]],role)
            last=row
        center=np.mean(last,axis=0)
        for j,point in enumerate(last):
            mesh.face([center,point,last[(j+1)%len(last)]],role)
    sack(.160,-.086,.169,.170,1.118,"right",.23)
    if boxed:
        loops=[]
        for z,rx,ry in ((.732,.098,.138),(.861,.146,.201),(.971,.128,.175),
                        (.968,.079,.117),(.891,.067,.097)):
            row=[]
            for j in range(10):
                angle=j*math.tau/10
                y=.10+ry*math.sin(angle)
                row.append((-.052+rx*math.cos(angle),y,
                            z if z==.732 else z-.19*(y-.10)+(.012*math.sin(3*angle) if z>.94 else 0)))
            loops.append(row)
        mesh.face(loops[0][::-1],"tray")
        for last,row in zip(loops,loops[1:]):
            for j in range(10):
                k=(j+1)%10
                mesh.face([last[j],last[k],row[k]],"tray")
                mesh.face([last[j],row[k],row[j]],"tray")
        mesh.face(loops[-1],"packet")
    else:
        sack(-.082,.193,.131,.149,1.156,"left",.48)
        mesh.ellipsoid(-.005,-.01,.840,.135,.133,.112,"well",10,4)
        mesh.segment((-.082,-.004,.966),(.052,-.008,.983),.057,"packet",sides=8)
    mesh.segment((.173,-.124,1.044),(.182,-.161,1.091),.031,"tie",sides=6)
    mesh.segment((.207,-.149,1.031),(.257,-.221,1.034),.024,"tie",sides=6)
    for i,(pts,role,uv) in enumerate(mesh.faces):
        if i>=load_start:
            fitted=[]
            for x,y,z in pts:
                t=np.clip((z-.85)/.08,0,1)
                fitted.append((cx+(x-cx)*(.54+.46*t),cy+(y-cy)*(.68+.32*t),max(.732,z)))
            mesh.faces[i]=fitted,role,uv
    if boxed:
        mesh=mesh.transformed(dx=-.1015625,dy=.0078125)
    c=source_canvas(values,image)
    r,g,b,a=c.transpose(2,0,1)
    yy,xx=np.indices(a.shape)
    solid=a>178
    edge_x=(xx+7 if boxed else xx)
    edge_y=(yy+3 if boxed else yy)
    green=solid&(g>r*1.16)&(g>b*1.16)
    black=solid&(abs(r-g)<13)&(abs(g-b)<13)
    masks={"case":green&(edge_y>156),"well":black&(edge_y<180),
           "wheel":solid&(edge_x>82)&(edge_y>210)&(g<66),
           "right":black&(edge_x>59)&(edge_y<173),
           "tray":black&(edge_x<69)&(edge_y<176),
           "left":black&(edge_x<62)&(edge_y<176),
           "packet":solid&(r>g*1.17)&(g>b*1.24)&(edge_y<175),
           "tie":green&(edge_y<157)}
    dx,dy=(-.1015625,.0078125) if boxed else (0,0)
    for role in set(key for _,key,_ in mesh.faces):
        textures[name+role]=finish(filled_field(c,masks[role]))
    textures[name+"tread"]=finish(c[(219 if boxed else 222):(222 if boxed else 225),(88 if boxed else 95):(91 if boxed else 98),:3])
    for i,(pts,role,_) in enumerate(mesh.faces):
        p=np.array(pts)
        normal=np.cross(p[1]-p[0],p[2]-p[0])
        samples=pts
        if role=="case" and abs(normal[0]+normal[1])<1e-8 and abs(normal[2])<1e-8:
            start=pts[0]
            samples=[(cx+dx+.22,cy+dy+.09+(x-start[0])*2,z) for x,y,z in pts]
        elif role=="case" and normal[0]+normal[1]<0:
            samples=[(2*(cx+dx)-x,2*(cy+dy)-y,z) for x,y,z in pts]
        elif role in ("right","left") and np.dot(normal,(1,1,.8165))<0:
            sx,sy=(.160,-.086) if role=="right" else (-.082,.193)
            samples=[(2*(sx+dx)-x,2*(sy+dy)-y,z) for x,y,z in pts]
        uv=[(np.clip(u/128,.002,.998),np.clip(v/256,.002,.998)) for u,v in map(project,samples)]
        if role=="wheel":
            u0,v0=(86,222) if boxed else (93,225)
            uv=[(np.clip((u0-64*(y-dy+.126))/128,.002,.998),
                 np.clip((v0+32*(y-dy+.126)-78.383666*(z-.086))/256,.002,.998)) for x,y,z in pts]
        if i in wheel_faces:
            j,sides=wheel_faces[i]
            role="tread"
            uv=[(j/sides,.04),((j+1)/sides,.04),((j+1)/sides,.96),(j/sides,.96)]
        mesh.faces[i]=pts,name+role,uv
    crop_sampled_materials(mesh,textures)
    return mesh,"Tapered worn green bin with paired wheels, folded bags and source-colored refuse"
