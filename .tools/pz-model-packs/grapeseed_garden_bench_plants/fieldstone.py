"""Two staggered rings of fieldstones around the Grapeseed nursery plants."""

from math import cos, sin, tau, pi
import numpy as np
from model_geometry import Mesh
from source_fit import project
from grapeseed_garden_shop.pale_planter import filled_field, finish
from .nursery_pots import position


def bed(values, image, materials):
    # Pixel coordinates are relative to the white-pot variant's packed crop.
    ox,oy=values[4:6]
    pixels=np.asarray(image,dtype=int)
    y,_=np.indices(pixels.shape[:2])
    red,green,blue,alpha=pixels.transpose(2,0,1)
    stone=(y>88)&(red>green)&(red<green*1.28)&(green>blue)&(alpha>175)
    earth=(y>91)&(red>green*1.28)&(red<109)&(green>blue*1.12)&(alpha>185)
    mesh=Mesh()
    cx,cy=position(ox+50.7,oy+104.2,0)
    for material,mask in (("stone",stone),("soil",earth)):
        materials["garden_field"+material]=finish(filled_field(pixels,mask))
    def face(points,material,angle):
        uv=[]
        for x,y,z in points:
            if cos(angle-pi/4)<0:
                x,y=cx-(y-cy),cy-(x-cx)
            u,v=project((x,y,z))
            uv.append(((u-ox)/image.width,(v-oy)/image.height))
        if material=="stone":
            coords=np.array(uv)*(image.width,image.height)
            a,b=coords[1:]-coords[0]
            altitude=abs(a[0]*b[1]-a[1]*b[0])/max(np.linalg.norm(a),np.linalg.norm(b),1e-8)
            if altitude<2:
                # Keep chips legible across facets that project almost edge-on.
                u,v=coords.mean(axis=0)
                uv=[((u+du)/image.width,(v+dv)/image.height)
                    for du,dv in ((-3,2),(3,2),(1,-2))]
        mesh.face(points,"garden_field"+material,uv)
    def vertex(angle,r,z):
        return cx+r*cos(angle),cy+r*sin(angle),z
    profile=((.36,0),(.374,.086),(.306,.200),(.278,.307),(.202,.323),(.19,.115))
    rings=[[vertex(i*tau/12,r,z) for i in range(12)] for r,z in profile]
    face(rings[0][::-1],"soil",0)
    face(rings[-1],"soil",0)
    for low,high in zip(rings,rings[1:]):
        for i in range(12):
            j=(i+1)%12
            face([low[i],low[j],high[j],high[i]],"soil",(i+.5)*tau/12)
    for row,(count,radius,z,height) in enumerate(((13,.387,.111,.109),(15,.309,.274,.071))):
        for i in range(count):
            a=(i+.41*row)*tau/count
            rim=[]
            for h in range(6):
                t=(h+.5)*tau/6+.08*sin(i*3+h)
                radial=(.067 if row else .081)*cos(t)
                tangent=.021*sin(h+i)
                rim.append((cx+(radius+radial)*cos(a)-tangent*sin(a),
                            cy+(radius+radial)*sin(a)+tangent*cos(a),z+height*sin(t)))
            for end in (-1,1):
                tangent=end*(.082 if row else .108)
                apex=(cx+radius*cos(a)-tangent*sin(a),
                      cy+radius*sin(a)+tangent*cos(a),z+.017*cos(i+end))
                for j in range(6):
                    face([rim[j],rim[(j+1)%6],apex][::-end],"stone",a)
    return mesh
