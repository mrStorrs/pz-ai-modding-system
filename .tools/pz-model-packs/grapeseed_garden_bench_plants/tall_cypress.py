"""Narrow nursery cypress with the needle pattern of the Grapeseed fieldstone bed."""

from math import asin, cos, pi, sin, tau
import numpy as np
from model_geometry import Mesh
from source_fit import K, source_canvas
from grapeseed_garden_shop.pale_planter import filled_field, finish
from .nursery_pots import position


def make(values,image,materials):
    canvas=source_canvas(values,image)
    red,green,blue,alpha=canvas.transpose(2,0,1)
    pigment=(green>red*.98)&(green>blue*1.25)&(alpha>165)
    field=filled_field(canvas,pigment)
    cx,cy=position(60,229,0)
    # Each profile knot records a silhouette radius in sprite pixels at its elevation.
    profile=((213,8),(205,20),(196,24),(181,24),(169,23),(156,20),
             (143,17),(133,14),(126,10),(119,7),(115,2))
    count=18
    mesh=Mesh()
    key="garden_field_cypress"
    rings=[]
    for row,(v,radius) in enumerate(profile):
        ring=[]
        for j in range(count):
            a=j*tau/count
            r=radius*(1+.036*sin(5*a+row*1.2))/90.51
            tip=.011*sin(7*a+row*.8) if 0<row<len(profile)-1 else 0
            ring.append((cx+r*cos(a),cy+r*sin(a),(229-v)/K+tip))
        rings.append(ring)
    width,height=138,108
    pixels=[]
    for y in range(height):
        v=213-(213-115)*y/(height-1)
        r=np.interp(v,[p[0] for p in profile[::-1]],[p[1] for p in profile[::-1]])
        row=[]
        for x in range(width):
            a=x*tau/(width-1)-pi/4
            # Sample full-size needle clusters at grazing angles and on the rear.
            phi=asin(sin(2*a))/2
            u=round(60-r*sin(phi))
            sy=round(v+.5*r*cos(phi))
            row.append(field[sy,u])
        pixels.append(row)
    materials[key]=finish(np.array(pixels))
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        v0=(213-profile[i][0])/98
        v1=(213-profile[i+1][0])/98
        for j in range(count):
            k=(j+1)%count
            mesh.face([lo[j],lo[k],hi[k],hi[j]],key,[(j/count,v0),((j+1)/count,v0),((j+1)/count,v1),(j/count,v1)])
    mesh.smooth({key})
    for ring,v in ((rings[0][::-1],.05),(rings[-1],.94)):
        mesh.face(ring,key,[(.45+.03*cos(j*tau/count),v+.03*sin(j*tau/count)) for j in range(count)])
    for level in range(2,10):
        v,r=profile[level]
        count=9 if level<7 else 6
        for i in range(count):
            a=(i+.37*level)*tau/count
            outward=np.array((cos(a),sin(a),0))
            tangent=np.array((-sin(a),cos(a),0))
            center=np.array((cx,cy,(229-v)/K))+outward*r/90.51
            length=.033+.008*sin(i+level)
            lo=center-outward*(.050 if level==9 else .025)
            pt=center+outward*length+np.array((0,0,length*1.25))
            edge=[lo-tangent*length,lo+np.array((0,0,-length)),
                  lo+tangent*length,lo+np.array((0,0,length))]
            for j in range(4):
                points=[edge[j],edge[(j+1)%4],pt]
                if np.dot(np.cross(points[1]-points[0],points[2]-points[0]),outward)<0:
                    points.reverse()
                u0=(a/tau)%1*.91+.03
                v0=(213-v)/98
                mesh.face(points,key,[(u0-.011,v0),(u0+.013,v0-.016),(u0,v0+.022)])
    return mesh
