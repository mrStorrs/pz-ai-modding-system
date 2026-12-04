"""Paper Co tabletop speaker, lattice crate and handled candle dish."""

import math
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from .source import crop_sampled_materials


def make(name, values, image, images, tabletop):
    mesh = Mesh()
    ox,oy = values[4:6]
    pixels = np.asarray(image,dtype=int)
    red,green,blue,alpha = pixels.transpose(2,0,1)
    yy,xx = np.indices(alpha.shape)
    masks = {"crate": (green>red+3)&(green>blue+3),
             "speaker": (xx>57)&(abs(red-blue)<28),
             "wax": (xx<16)&(yy>31)&(red>100)&(green>95),
             "dish": (xx<30)&(yy>48)&(red>green+9)}
    for role,mask in masks.items():
        images[name+role] = finish(filled_field(pixels, mask & (alpha>150)))

    def position(u,v,z=tabletop):
        lateral = (ox+u-64)/64
        deep = (oy+v-224+K*z)/32
        return (deep+lateral)/2,(deep-lateral)/2,z

    def paint(points, role, samples=None):
        uv = []
        for point in points if samples is None else samples:
            u,v = project(point)
            uv.append((np.clip((u-ox-.5)/(image.width-1),0,1),
                       np.clip((v-oy-.5)/(image.height-1),0,1)))
        mesh.face(points,name+role,uv)

    x1,y1,base = position(41.5,59.3)
    x0,y0 = x1-22.5/64,y1-29/64
    height = 25/K

    def ring(inset,z):
        return [(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)]

    rings=[ring(.008,base),ring(.008,base+height-.063),ring(0,base+height-.063),
           ring(0,base+height),ring(.029,base+height),ring(.029,base+.027)]
    paint(rings[0][::-1],"crate",rings[-1][::-1])
    for band,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for i in range(4):
            j=(i+1)%4
            face=[lower[i],lower[j],upper[j],upper[i]]
            samples=[]
            for x,y,z in face:
                if band in (0,2,4):
                    # Use the exposed green wall on the source where the speaker hides the far end.
                    if i in (0,2):
                        y=y1-.008
                    elif i in (1,3):
                        x=x1-.008
                        y=y1-(y1-y)*.52
                samples.append((x,y,z))
            paint(face,"crate",samples)
    paint(rings[-1],"crate",ring(.065,base+height-.055))

    x1,y1,_=position(78.5,62)
    x0,y0=x1-20/64,y1-18.5/64
    top=base+42.5/K
    body=Mesh()
    body.box(x0,x1,y0,y1,base,top,"speaker")
    for pts,_,_ in body.faces:
        a=np.asarray(pts)
        normal=np.cross(a[1]-a[0],a[2]-a[0])
        samples=[]
        for x,y,z in pts:
            if normal[0]<0:
                x=x1
            if normal[1]<0:
                y=y0+(x-x0)/(x1-x0)*(y1-y0)
                x=x1
            if normal[2]<0:
                z=top
            samples.append((x,y,z))
        paint(pts,"speaker",samples)
    for u,v,radius,sides in ((68.2,40.3,.102,12),(68.8,22.5,.050,8),(73.2,54.7,.023,6)):
        cx=y1+(ox+u-64)/64
        cz=(224+32*(cx+y1)-oy-v)/K
        rows=[]
        for radius_scale,offset in ((1,0),(.88,.012),(.65,.005),(.38,.010)):
            rows.append([(cx+radius*radius_scale*math.cos(-i*math.tau/sides),
                          y1+offset,cz+radius*radius_scale*math.sin(-i*math.tau/sides)) for i in range(sides)])
        for inner,outer in zip(rows[1:],rows):
            for i in range(sides):
                j=(i+1)%sides
                paint([outer[i],outer[j],inner[j],inner[i]],"speaker")
        paint(rows[-1],"speaker")

    cx,cy,_=position(10,59.6)
    candle=Mesh()
    candle.frustum(cx,cy,base,.080,.096,.022,"dish",12)
    candle.torus(cx,cy,base+.025,.080,.015,"dish",12,4)
    handle_x,handle_y,_=position(22.4,57.6)
    candle.torus(handle_x,handle_y,base+.023,.042,.012,"dish",10,4)
    candle.frustum(cx,cy,base+.021,.030,.029,.245,"wax",10)
    candle.frustum(cx,cy,base+.266,.006,.004,.022,"dish",6)
    for pts,role,_ in candle.faces:
        paint(pts,role)
    crop_sampled_materials(mesh,images)
    return mesh, "Tabletop speaker with three drivers, a recessed lattice crate and a candle in a handled dish"
