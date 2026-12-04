"""Square masonry pier with weathered courses, a projecting cap and a stone ball."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name,values,image,textures):
    mesh=Mesh()
    cx,cy=-.010,.012
    def ring(z,radius):
        return [(cx+x*radius,cy+y*radius,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    profile=[(0,.164),(.020,.170)]
    for h in (.089,.222,.350,.476,.603):
        profile.extend([(h-.007,.170),(h,.166),(h+.008,.170)])
    profile.extend([(.737,.170),(.737,.187),(.776,.187),(.788,.178)])
    rings=[ring(*pair) for pair in profile]
    mesh.face(rings[0][::-1],"masonry")
    for a,b in zip(rings,rings[1:]):
        for j in range(4):
            k=(j+1)%4
            mesh.face([a[j],a[k],b[k],b[j]],"masonry")
    mesh.face(rings[-1],"cap")
    mesh.frustum(cx,cy,.788,.084,.071,.025,"cap",8)
    mesh.ellipsoid(cx,cy,.914,.145,.145,.145,"ball",16,6)
    c=source_canvas(values,image)
    yy,xx=np.indices(c.shape[:2])
    solid=c[:,:,3]>180
    ball=(xx-62.5)**2+(yy-152.5)**2<12.8**2
    cap=solid&~ball&(yy>=156)&(yy<174)&(c[:,:,0]>112)
    left,top,width,height=37,138,51,99
    for role,mask in (("cap",cap),("ball",solid&ball),("masonry",solid&~ball)):
        textures[name+role]=finish(filled_field(c,mask)[top:top+height,left:left+width])
    for i,(points,role,_) in enumerate(mesh.faces):
        p=np.asarray(points)
        normal=np.cross(p[1]-p[0],p[2]-p[0])
        samples=points
        if normal[0]+normal[1]<-1e-8:
            samples=[(2*cx-x,2*cy-y,z) for x,y,z in points]
        pixels = list(map(project,samples))
        if role=="ball":
            pixels=[(62+36*(x-cx)-15*(y-cy),153-68*(z-.914)) for x,y,z in points]
        elif role=="cap" and normal[2]>0:
            pixels=[(76+16*(x-cx),161+9*(y-cy)) for x,y,z in points]
        mesh.faces[i]=points,name+role,[(np.clip((u-left)/width,.005,.995),np.clip((v-top)/height,.005,.995)) for u,v in pixels]
    return mesh,"Coursed stone pillar with weathered brickwork on all sides and rounded stone finial"
