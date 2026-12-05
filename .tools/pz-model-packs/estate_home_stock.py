"""Clock, toiletries and hanging fobs for the stocked HOME corner shelf."""

from PIL import Image
from model_geometry import Mesh
from estate_signage.robin_light_22 import K, add_letter_solids, material, sign_canvas


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name!="robin_light_23":
        return None
    source=sign_canvas(values,image)
    key=name+"_print"
    images[key]=source
    metal=material(images,name+"_trim",(45,104,96))
    graphite=material(images,name+"_enamel",(51,52,49))
    brass=material(images,name+"_brass",(138,101,58))
    mesh=Mesh()
    z=1.42
    def stocked_box(u,w,h,depth,finish):
        front=-0.335
        cy=front-(u-64)/64
        mesh.box(front-depth,front,cy-w/2,cy+w/2,z,z+h,finish)
        pts,_,_=mesh.faces[-1]
        uv=[((64+64*(x-y))/127,(224+32*(x+y)-K*zz)/255) for x,y,zz in pts]
        face_key=name+"_front_"+str(u)
        sx=min(int(a*127) for a,b in uv)-1
        sy=min(int(b*255) for a,b in uv)-1
        ex=max(int(a*127) for a,b in uv)+3
        ey=max(int(b*255) for a,b in uv)+3
        patch=source.crop((sx,sy,ex,ey))
        paint=Image.new("RGBA",patch.size,images[finish].getpixel((0,0)))
        paint.alpha_composite(patch)
        images[face_key]=paint
        mesh.faces[-1]=(pts,face_key,[((a*127-sx)/(ex-sx-1),(b*255-sy)/(ey-sy-1)) for a,b in uv])
    stocked_box(23,0.286,0.327,0.131,metal)
    for u,color,h,depth,w in ((39,(101,72,55),0.170,0.107,0.085),
                              (45,(127,91,66),0.215,0.102,0.083),
                              (51,(171,191,148),0.185,0.09,0.074),
                              (55.8,(128,161,173),0.210,0.09,0.065),
                              (60,(142,170,151),0.237,0.09,0.058)):
        finish=material(images,name+"_vessel_"+str(u),color)
        stocked_box(u,w,h,depth,finish)
        cx=-0.335-depth/2
        cy=-0.335-(u-64)/64
        mesh.frustum(cx,cy,z+h,w*0.27,w*0.27,0.021,brass if u<50 else finish,8)
    for u in (64,67):
        cy=-0.37-(u-64)/64
        mesh.frustum(-0.37,cy,z,0.020,0.020,0.092,graphite,8)
        tip=material(images,name+"_rose",(151,51,72))
        mesh.frustum(-0.37,cy,z+0.092,0.016,0.011,0.064,tip,8)
    mask={(x,y) for y in range(91,128) for x in range(74,117) if source.getpixel((x,y))[3]>=100}
    fobs=Mesh()
    add_letter_solids(fobs,key,source.size,mask,brass,graphite)
    mesh.add(fobs.transformed(dy=0.03))
    return mesh,"Shelf clock and bottles with four colored key fobs on the perpendicular HOME peg rail."
