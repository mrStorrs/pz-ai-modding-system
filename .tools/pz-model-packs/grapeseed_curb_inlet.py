"""Grapeseed curb slab with two concrete jambs and a recessed drainage slot."""

from itertools import product
import numpy as np
from model_geometry import Mesh
from source_fit import K, project
from grapeseed_garden_shop.nursery_pallet import position
from grapeseed_garden_shop.pale_planter import filled_field,finish


NAMES=("misc_street_details_01_54",)


def make(owner,name,props,values,image,materials,art):
    ox,oy=values[4:6]
    canvas=np.asarray(image,dtype=int)
    r,g,b,a=canvas.transpose(2,0,1)
    materials["inlet_cap"]=finish(filled_field(canvas,(r>130)&(a>160)))
    materials["inlet_concrete"]=finish(filled_field(canvas,(r>55)&(r<130)&(a>165)))
    materials["inlet_recess"]=finish(filled_field(canvas,(r<50)&(a>170)))
    height=3.25/K
    x0,y0=position(ox+63,oy+.5,height)
    xs=(x0,x0+.30,x0+.415)
    ys=(y0,y0+.15,y0+.85,y0+1.)
    zs=(0,.35/K,2.45/K,height)
    opening=(1,1,1)
    cells=set(product(range(2),range(3),range(3)))-{opening}
    mesh=Mesh()
    for i,j,k in sorted(cells):
        for axis in range(3):
            across,up=(axis+1)%3,(axis+2)%3
            for sign in (-1,1):
                neighbour=[i,j,k]
                neighbour[axis]+=sign
                if tuple(neighbour) in cells:
                    continue
                pts=[]
                for du,dv in ((0,0),(1,0),(1,1),(0,1)):
                    indices=[i,j,k]
                    indices[axis]+=int(sign>0)
                    indices[across]+=du
                    indices[up]+=dv
                    x,y,z=(dim[idx] for dim,idx in zip((xs,ys,zs),indices))
                    if indices[0]==2:
                        x+=.065*(1-z/height)
                    pts.append((x,y,z))
                if sign<0:
                    pts.reverse()
                key="inlet_recess" if tuple(neighbour)==opening else (
                    "inlet_cap" if axis==2 and sign>0 else "inlet_concrete")
                uv=[]
                if key=="inlet_cap":
                    for x,y,z in pts:
                        u,v=project((x,y,z))
                        uv.append((np.clip((u-ox)/image.width,.005,.995),
                                   np.clip((v-oy)/image.height,.005,.995)))
                else:
                    uv=[(.39,.68),(.72,.34),(.74,.40),(.41,.76)] if key=="inlet_recess" else [
                        (.28,.88),(.35,.815),(.35,.90),(.28,.96)]
                mesh.face(pts,key,uv)
    return mesh,"Worn concrete curb slab on two jambs with a recessed storm inlet"
