"""Source-registered roses and white filler flowers on the upper garden rack."""

from math import cos, sin, sqrt, tau
import numpy as np

from source_fit import K, project
from .nursery_pallet import position
from .pale_planter import filled_field, finish


# Source pixel center, radius, rise above the rack, and pink/crimson finish.
HEADS = ((9.8,33.2,5.5,9,True),(10.3,24.1,4.,11.4,False),
         (23.,30.5,4.95,9,False),(30.,20.7,5.6,13.6,True),
         (22.,10.,5.3,15.2,True),(35.6,11.7,3.3,15.6,False),
         (44.3,9.8,3.9,16.,True),(44.6,21.,6.65,9.7,False))
SPRAYS = ((4,((31.2,11.5,12.),(31.2,7,15.6),(33.7,4.3,19),(31.3,1.7,21.2))),
          (1,((18.6,22,9.),(16.5,18.6,11.8),(13.5,13.7,16.))),
          (3,((34.1,29.2,6.8),(37.,28.5,8.),(39.,30.,7.9))),
          (0,((16.5,35.5,5.3),(15.,31.5,8.8),(14.5,25.5,11.5))),
          (7,((46.5,16.,12.5),(46.5,14.,14.5))))


def painted_face(mesh,vertices,key):
    uv=[]
    for p in vertices:
        u,v=project(p)
        uv.append(tuple(np.clip(((u-30)/59,(v-96)/43),.001,.999)))
    mesh.face(vertices,key,uv)


def base(mesh,rack):
    # The original leaves hide the support. Its shallow base rests on the slats.
    rings=[]
    for lo,hi,w0,w1,h in ((.080,.652,.105,.224,0),(.053,.670,.075,.246,3.2)):
        ends=((lo,w0+.022),(lo+.025,w0),(hi-.025,w0),(hi,w0+.022),
              (hi,w1-.022),(hi-.025,w1),(lo+.025,w1),(lo,w1-.022))
        rings.append([rack(l,c,h) for l,c in reversed(ends)])
    lo,hi=rings
    painted_face(mesh,lo[::-1],'rose_base')
    painted_face(mesh,hi,'rose_green')
    for j in range(8):
        k=(j+1)%8
        painted_face(mesh,(lo[j],lo[k],hi[k],hi[j]),'rose_base')

    rings=[]
    for radius,h in ((.52,2.0),(1.,5.1),(.65,8.0)):
        ring=[]
        for j in range(18):
            angle=-tau*j/18
            spread=radius*(1+.055*cos(5*angle)+.06*sin(7*angle))
            length=.36+.332*spread*cos(angle)
            width=.164+.121*spread*sin(angle)
            ring.append(rack(length,width,h+sin(angle*3)+.6*cos(angle*5)))
        rings.append(ring)
    for j in range(18):
        k=(j+1)%18
        for lo,hi in zip(rings,rings[1:]):
            painted_face(mesh,(lo[j],lo[k],hi[k],hi[j]),'rose_green')
        painted_face(mesh,(rings[0][k],rings[0][j],rack(.36,.164,1.5)),'rose_green')
        painted_face(mesh,(rings[-1][j],rings[-1][k],rack(.36,.164,9.0)),'rose_green')


def rose(mesh,center,root,radius,i,key):
    normal=np.array([.48-.18*cos(i*2.4),.46+.65*cos(i*2.4),.82])
    normal/=np.linalg.norm(normal)
    east=np.cross((0,0,1),normal)
    east/=np.linalg.norm(east)
    north=np.cross(normal,east)
    calyx=center-normal*radius*.72
    mesh.segment(root,calyx+normal*radius*.27,.013,'rose_green',4)
    rings=[]
    coords=[]
    for scale,height,turn in ((.54,-.60,-.18),(1.,-.02,0),(.82,.48,.16)):
        ring=[]
        uvs=[]
        for j in range(6):
            angle=tau*j/6+i*.48+turn
            rim=scale*(east*cos(angle)+north*sin(angle))+normal*(height+.13*cos(3*angle+i))
            ring.append(center+radius*rim)
            uvs.append(np.array([.5+.48*cos(angle),.5+.48*sin(angle)]))
        rings.append(ring)
        coords.append(uvs)
    for j in range(6):
        k=(j+1)%6
        painted_face(mesh,(calyx,rings[0][k],rings[0][j]),'rose_green')
        for band in range(2):
            outer,inner=coords[band:band+2]
            lo,hi=rings[band:band+2]
            mesh.face((lo[j],lo[k],hi[k],hi[j]),key,
                      [outer[j],outer[k],.5+.70*(inner[k]-.5),.5+.70*(inner[j]-.5)])
        mesh.face((rings[2][j],rings[2][k],center+normal*.14*radius),key,
                  [coords[2][j],coords[2][k],(.5,.5)])

    for angle in (i*2.4+.22,i*2.4+2.43):
        start=root*.81+calyx*.19
        tip=center+np.array([.080*cos(angle),.080*sin(angle),-.037])
        axis=tip-start
        across=np.cross(axis,[0,0,1])
        across*=.035/np.linalg.norm(across)
        mid=start+axis*.57
        ridge=np.cross(axis,across)
        ridge/=np.linalg.norm(ridge)
        ring=(mid+across,mid+.019*ridge,mid-across,mid-.012*ridge)
        for k in range(4):
            q=(k+1)%4
            painted_face(mesh,(start,ring[q],ring[k]),'rose_green')
            painted_face(mesh,(tip,ring[k],ring[q]),'rose_green')


def stock(mesh,canvas,materials,point,slat_rise):
    stamp=canvas[96:139,30:89]
    red,green,blue,alpha=stamp.transpose(2,0,1)
    yy,xx=np.indices(alpha.shape)
    leaves=(green>red*.98)&(green>blue*1.09)&(alpha>150)&(red<165)&(yy>6)
    brown=(red>green*1.08)&(green>blue*1.1)&(alpha>150)&(yy>25)&(xx>6)
    white=(alpha>155)&(abs(red-green)<25)&(abs(green-blue)<24)&(red>125)&(green>130)&(yy<39)
    for key,mask in (('rose_green',leaves),('rose_base',brown),('rose_buds',white)):
        materials[key]=finish(filled_field(stamp,mask))
    deck=27+slat_rise*K

    def rack(length,width,rise):
        return np.array(point(length,width,deck+rise))

    def at(u,v,rise):
        z=rack(0,0,rise)[2]
        return np.array([*position(30+u,96+v,z),z])

    base(mesh,rack)
    roots=[]
    for i,(u,v,radius,h,pink) in enumerate(HEADS):
        center=at(u,v,h)
        offsets=[30+u-41.5,96+v-(173.5-deck-h)]
        length,width=np.linalg.solve([[64,-64],[-64*22/46,-64*11/21]],offsets)
        root=rack(np.clip(length,.095,.628),np.clip(width,.118,.211),2.8)
        roots.append(root)
        mask=(alpha>160)&(red>green*1.26)&(blue>green*1.10)&(abs(xx-u)<=radius+1)&(abs(yy-v)<=radius+1)
        if pink:
            mask&=green>50
        field=filled_field(stamp,mask)
        axis=np.linspace(-radius,radius,15)
        dx,dy=np.meshgrid(axis,axis)
        key=f'rack_rose_{i}'
        materials[key]=finish(field[np.rint(v+dy).astype(int),np.rint(u+dx).astype(int)])
        rose(mesh,center,root,1.09*radius/(64*sqrt(2)),i,key)
    for parent,buds in SPRAYS:
        previous=roots[parent]
        for u,v,h in buds:
            center=at(u,v,h)
            mesh.segment(previous,center,.0065,'rose_green',3)
            previous=center
            radius=.015
            ring=[center+[radius*cos(tau*k/4),radius*sin(tau*k/4),0] for k in range(4)]
            for k in range(4):
                q=(k+1)%4
                painted_face(mesh,(ring[k],ring[q],center+[0,0,radius*1.15]),'rose_buds')
                painted_face(mesh,(ring[q],ring[k],center-[0,0,radius]),'rose_buds')
