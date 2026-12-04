"""Black warning plaque with original red lettering and a dark, unprinted return."""

import numpy as np
from PIL import Image
from grapeseed_garden_shop.pale_planter import filled_field
from model_geometry import Mesh


def make(name,values,image,textures,wall_point):
    west=name.endswith("_62")
    slope=-.5 if west else .5
    pixels=np.array(image)
    opaque=pixels[:,:,3]>150
    width = 31.2 if west else 33.0
    left = 1.35 if west else .60
    top = 16.69 if west else 1.20
    height = 20.2 if west else 19.70
    field=filled_field(pixels,opaque)
    x,y=(7,20) if west else (26,23)
    backing=pixels[y:y+4,x:x+5,:3]
    x,y=(4,29) if west else (28,31)
    edge=pixels[y:y+4,x:x+5,:3]
    textures[name+"face"]=Image.fromarray(np.uint8(field)).convert("RGBA")
    textures[name+"back"]=Image.fromarray(np.uint8(backing)).convert("RGBA")
    textures[name+"edge"]=Image.fromarray(edge).convert("RGBA")
    loop=[(.4,0),(width-.4,0),(width,.4),(width,height-.4),
          (width-.4,height),(.4,height),(0,height-.4),(0,.4)]
    flat=[(left+x,top+slope*(left+x)+y) for x,y in loop]
    front=[wall_point(u+values[4],v+values[5],west,-.495) for u,v in flat]
    rear=[(x-.005,y,z) if west else (x,y-.005,z) for x,y,z in front]
    mesh=Mesh()
    uv=[(np.clip((u-.5)/(image.width-1),0,1),np.clip((v-.5)/(image.height-1),0,1)) for u,v in flat]
    for i in range(len(loop)):
        j=(i+1)%len(loop)
        mesh.face([front[j],front[i],rear[i],rear[j]],name+"edge",
                  [(.03,.03),(.97,.03),(.97,.97),(.03,.97)])
    reverse_uv=[(x/width,y/height) for x,y in loop]
    for points,coords,tag in ((front,uv,"face"),(rear[::-1],reverse_uv[::-1],"back")):
        center=np.mean(points,axis=0)
        middle=np.mean(coords,axis=0)
        for i in range(len(points)):
            j=(i+1)%len(points)
            mesh.face([center,points[i],points[j]],name+tag,[middle,coords[i],coords[j]])
    return mesh,"Wall-mounted black Beware of Dog plaque with native red print and unprinted dark reverse"
