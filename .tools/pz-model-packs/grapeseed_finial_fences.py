"""Dark green spear-top fences with turned cap posts and three through rails."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_picket_fences import runs
from model_geometry import Mesh
from source_fit import K, project, source_canvas

PREFIX = "grapeseed_fences_01_"
NAMES = tuple(PREFIX+str(i) for i in range(40,46))


def upright(mesh,materials,key,sprite,center,x,y,profile,sides):
    canvas = source_canvas(*sprite)
    ground = 224+32*(x+y)
    width = max(radius for _,radius in profile)
    left,right = int(center-width-1),int(center+width+2)
    top,bottom = int(ground-profile[-1][0]*K)-1,int(ground+width*.6)+2
    crop = canvas[top:bottom,left:right]
    materials[key] = finish(filled_field(crop,crop[:,:,3]>135))
    rings = []
    uvs = []
    for z,radius in profile:
        ring,uv = [],[]
        for j in range(sides):
            angle = tau*j/sides
            lateral,depth = radius*cos(angle),radius*sin(angle)
            p = (x+(depth+lateral)/128,y+(depth-lateral)/128,z)
            ring.append(p)
            uv.append((np.clip((center+lateral-left)/(right-left),.001,.999),
                       np.clip((ground+.5*abs(depth)-K*z-top)/(bottom-top),.001,.999)))
        rings.append(ring)
        uvs.append(uv)
    for i in range(len(rings)-1):
        for j in range(sides):
            k = (j+1)%sides
            ids = ((i,j),(i,k),(i+1,k),(i+1,j))
            mesh.face([rings[l][n] for l,n in ids],key,[uvs[l][n] for l,n in ids])
    mesh.face(rings[0][::-1],key,uvs[0][::-1])
    mesh.face(rings[-1],key,uvs[-1])


def make(owner,name,props,values,image,materials,source_art):
    mesh = Mesh()
    idx = int(name.rsplit("_",1)[1])
    if idx in (40,43,44,45):
        # The shoulder, shaft collars, neck and round finial follow the standalone post.
        c = 62 if idx==43 else 64
        x,y = -.39+(c-64)/128,-.39-(c-64)/128
        levels = ((0,6.1),(19,6.1),(21,7.0),(23,5.65),(138,5.65),
                  (141,6.9),(144,5.7),(149,5.7),(151,6.8),(154,5.7),
                  (166,5.7),(169,4.2),(170,2.6),(172,2.8),(174,4.0),
                  (178,3.7),(180,2.3),(181,.9))
        upright(mesh,materials,name+"-cap",(values,image),c,x,y,
                [(z/K,r) for z,r in levels],8)
    for west in ((False,True) if idx==44 else () if idx==45 else (idx in (42,43),)):
        src = 43 if west and idx==44 else 40 if idx==44 else idx
        sprite = source_art[PREFIX+str(src)]
        field = source_canvas(*sprite)
        alpha = field[:,:,3]>145
        spans = [(a,b) for a,b in runs(alpha.sum(0)>65) if b-a<5]
        fixed = -.39
        sign = -1 if west else 1
        for n,(a,b) in enumerate(spans):
            u = (a+b+1)/2
            along = fixed+sign*(u-64)/64
            x,y = (fixed,along) if west else (along,fixed)
            ground = 224+32*(x+y)
            ys = np.where(alpha[:,int(u)])[0]
            high = (ground-ys[0]-.2)/K
            low = max(0,(ground-ys[-1]-.2)/K)
            profile = ((low,1.0),(low+.035,2.0),(low+.085,2.05),
                       (high-.10,2.05),(high-.087,2.7),(high-.062,2.2),(high,.42))
            key = PREFIX+str(src)+f"-spear{n}"
            upright(mesh,materials,key,sprite,u,x,y,profile,4)
        gap = int(spans[-1][0])-4
        yr = runs(alpha[:,gap])
        ground = 224+32*(fixed+fixed+sign*(gap+.5-64)/64)
        for i,(a,b) in enumerate((yr[0],yr[1],(yr[2][0],yr[-1][1]))):
            key = PREFIX+str(src)+f"-bar{i}"
            low,high = (ground-b+.3)/K,(ground-a+.4)/K
            start,end = fixed-.04,fixed+.96
            along = np.linspace(start,end,65)
            u = np.rint(64+sign*64*(along-fixed)).astype(int)
            levels = np.linspace(high,low,max(3,b-a+1))
            v = np.rint(224+32*(fixed+along[None,:])-K*levels[:,None]).astype(int)
            patch = field[v,u[None,:]]
            slots = patch[:,:,3]>130
            materials[key] = finish(filled_field(patch,slots))

            def bar(near,far,z0,z1):
                bounds = (near,far,fixed-.014,fixed+.014)
                if west:
                    bounds = (*bounds[2:],*bounds[:2])
                mesh.box(*bounds,z0,z1,key)
                for f in range(len(mesh.faces)-6,len(mesh.faces)):
                    points,_,_ = mesh.faces[f]
                    uv = [(np.clip((p[int(west)]-start)/(end-start),.001,.999),
                           np.clip((high-p[2])/(high-low),.001,.999)) for p in points]
                    mesh.faces[f] = points,key,uv

            if i<2:
                bar(start,end,low,high)
            else:
                skirt = (high-low)*.22
                bar(start,end,low,low+skirt)
                bar(start,end,high-skirt,high)
                for left,right in runs(slots[len(slots)//2]):
                    near = max(start,start+(left-.5)/64)
                    far = min(end,start+(right+.5)/64)
                    bar(near,far,low+skirt,high-skirt)
    return mesh,"Dark green spear-top fence with collar bands and source-painted rails"
