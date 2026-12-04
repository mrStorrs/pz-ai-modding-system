"""Blue-banded flower vases on the garden shop's tabletop rack."""

from math import cos, pi, sin, sqrt, tau

import numpy as np

from model_geometry import Mesh
from source_fit import K
from .pale_planter import filled_field, finish


AXIS, BASE = 12.8, 46.1
SIDE = 64*sqrt(2)
PROFILE = ((8,0),(10.7,3.4),(11.2,10.4),(6.5,16.7),(8.7,21.6),(7.6,22.4),(6.3,20.1))
# Flower centers in the registered crop, projected radius and depth.
HEADS = ((9,4.7,4.5,-6),(16.1,6.4,5.7,-4),(5.2,12.1,4.4,-1),
         (24.5,13.6,4.0,-1),(3.4,19.7,3.5,3),(13.1,17.7,4.9,6),(22.1,20.2,3.7,4))


def point(u,v,d):
    return np.array(((u-AXIS+d)/128,(d-u+AXIS)/128,(BASE+d/2-v)/K))


def vase(mesh,stamp,materials):
    r,g,b,a=stamp.transpose(2,0,1)
    y,x=np.indices(r.shape)
    clean=(a>160)&(y>=23)&(y<48)&(x>=2)&(x<=23)&(b>=g*.92)&(b>=r*.92)&(g>69)
    field=filled_field(stamp,clean)
    white=filled_field(stamp,clean&(y>=34)&(y<=45)&(x>=4)&(x<=17)&(r>=175)&(r>=b-2))
    sides=10
    rings=[]
    strips=[]
    for radius,height in PROFILE:
        ring=[]
        for j in range(sides):
            angle=tau*j/sides
            ring.append((radius*cos(angle)/SIDE,radius*sin(angle)/SIDE,height/K))
        rings.append(ring)
    for (r0,h0),(r1,h1) in zip(PROFILE,PROFILE[1:]):
        for f in np.linspace(0,1,9):
            radius=r0+(r1-r0)*f
            height=h0+(h1-h0)*f
            angle=np.linspace(0,tau,128)
            # The clear face has both the blue neck pattern and dirty foot.
            # Reflect its glaze around the back where the sprite hides the body.
            side=.78*np.cos(angle+pi/4)
            row=43.5-height+radius*.5*np.sqrt(1-side**2)
            if h0>=19:
                row=np.clip(row,24.5,27.0)
            iy=np.rint(row).astype(int).clip(0,48)
            ix=np.rint(AXIS+radius*side).astype(int)
            # Shade falls off sharply at the painted silhouette. The exposed
            # ivory center retains the scuffs without casting that shadow twice.
            blend=np.clip(min((height-.7)/1.55,(13.6-height)/1.7),0,1)
            belly=white[iy,np.rint(10.5+7*side).astype(int)]
            strips.append((1-blend)*field[iy,ix]+blend*belly)
    materials['rack_vase_glaze']=finish(np.array(strips))
    total=len(strips)
    mesh.face(rings[0][::-1],'rack_vase_glaze',[(.15,.015)]*sides)
    for band,(low,high) in enumerate(zip(rings,rings[1:])):
        v0,v1=(9*band+.5)/total,(9*band+8.5)/total
        for j in range(sides):
            k=(j+1)%sides
            mesh.face((low[j],low[k],high[k],high[j]),'rack_vase_glaze',
                      [(j/sides,v0),((j+1)/sides,v0),((j+1)/sides,v1),(j/sides,v1)])
    mesh.face(rings[-1],'rack_vase_green')
    mesh.smooth({'rack_vase_glaze'})


def bloom(mesh,h,number):
    u,v,rad,d=h
    d*=1.72
    center=point(u,v,d)
    radius=rad*1.09/SIDE
    side=(u-AXIS)/13
    normal=np.array([.53+.61*side+.06*d,.53-.61*side+.06*d,.66])
    normal/=np.linalg.norm(normal)
    east=np.cross((0,0,1),normal)
    east/=np.linalg.norm(east)
    north=np.cross(normal,east)
    # Both rings follow the outer petals. The inner fan dips at the dark eye.
    rings=[]
    coords=[]
    sides=6
    for width,rise in ((1.,-.21),(.84,.43)):
        ring=[];uv=[]
        for j in range(sides):
            angle=tau*j/sides+number*.51
            spread=width*(1+.065*cos(3*angle+.3*number))
            ring.append(center+radius*(spread*(east*cos(angle)+north*sin(angle))+normal*(rise+.12*sin(3*angle))))
            uv.append((.5+.49*cos(angle),.5+.49*sin(angle)))
        rings.append(ring)
        coords.append(uv)
    key=f'rack_corolla_{number}'
    bottom=center-normal*radius*.92
    root=point(AXIS+(u-AXIS)*.22,BASE-19.6+d*.06,d*.16)
    tip=bottom+normal*radius*.22
    mid=root*.44+tip*.56
    axis=tip-root
    across=np.cross(axis,(0,0,1))
    across/=np.linalg.norm(across)
    ridge=np.cross(across,axis)
    ridge/=np.linalg.norm(ridge)
    ring=[mid+across*.040,mid-ridge*.017,mid-across*.040,mid+ridge*.017]
    for j in range(4):
        k=(j+1)%4
        mesh.face((root,ring[k],ring[j]),'rack_vase_green')
        mesh.face((tip,ring[j],ring[k]),'rack_vase_green')
    for j in range(sides):
        k=(j+1)%sides
        mesh.face((bottom,rings[0][k],rings[0][j]),key+"_back",
                  [(.5,.5),coords[0][k],coords[0][j]])
        mesh.face((rings[0][j],rings[0][k],rings[1][k],rings[1][j]),key,
                  [coords[0][j],coords[0][k],tuple(.5+(np.array(coords[1][k])-.5)*.71),
                   tuple(.5+(np.array(coords[1][j])-.5)*.71)])
        mesh.face((rings[1][j],rings[1][k],center+normal*.16*radius),key,
                  [coords[1][j],coords[1][k],(.5,.5)])


def make(canvas,materials):
    stamp=canvas[87:136,25:53]
    r,g,b,a=stamp.transpose(2,0,1)
    y,x=np.indices(r.shape)
    green=(a>180)&(g>r*.98)&(g>b*1.10)&(y>=13)&(y<26)&(x>=3)&(x<20)
    materials['rack_vase_green']=finish(filled_field(stamp,green)[16:26,5:20])
    field=filled_field(stamp,(a>160)&(r>g*1.18)&(g>b*1.32)&(y<23))
    mesh=Mesh()
    vase(mesh,stamp,materials)
    for j,h in enumerate(HEADS):
        u,v,radius,_=h
        axis=np.linspace(-radius,radius,15)
        xx,yy=np.meshgrid(axis,axis)
        patch=field[np.rint(v+yy).astype(int).clip(0,48),np.rint(u+xx).astype(int).clip(0,27)]
        materials[f'rack_corolla_{j}']=finish(patch)
        sepal=stamp[19:24,6:11,:3]
        back=patch.copy()
        core=(xx**2+yy**2)<(.52*radius)**2
        back[core]=sepal[np.indices(core.shape)[0][core]%5,np.indices(core.shape)[1][core]%5]
        materials[f'rack_corolla_{j}_back']=finish(back)
        bloom(mesh,h,j)
    return mesh
