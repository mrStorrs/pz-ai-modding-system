"""Singer locker portrait stand, books, drinkware and displayed bottles."""
import math

from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name not in ("robin_furniture03_57","robin_furniture03_59"):
        return None
    south=name.endswith("_59")
    canvas=Image.new("RGBA",(128,256))
    canvas.alpha_composite(image,tuple(values[4:6]))
    mesh=Mesh()

    def paint(label,color):
        key=name+"_"+label
        images[key]=Image.new("RGBA",(2,2),color+(255,))
        return key

    dark=paint("frame",(44,45,49))
    steel=paint("rim",(104,109,116))
    wood=paint("tray",(153,117,74))
    paper=paint("pages",(202,189,165))
    teal=paint("cover",(41,101,97))
    red=paint("cloth",(135,60,65))
    ivory=paint("ceramic",(199,201,190))

    def rectify(points,label,background):
        key=name+"_"+label
        uv=[(64+64*(x-y),224+32*(x+y)-K*z) for x,y,z in points]
        if south: uv=[(126-u,v) for u,v in uv]
        a,b,c,d=uv
        size=(max(2,round(math.dist(a,b))),max(2,round(math.dist(a,d))))
        patch=canvas.transform(size,Image.Transform.QUAD,(*a,*d,*c,*b),Image.Resampling.NEAREST)
        backing=Image.new("RGBA",size,background+(255,))
        backing.alpha_composite(patch);images[key]=backing
        return key

    def location(u,v,z):
        x=((u-64)/2+v-224+K*z)/64
        return x,x-(u-64)/64

    z=.916
    x0,y0=location(17,157,z)
    y1=y0-55/64
    right=(x0,y1,z)
    left=(x0,y0,z)
    top_right=(x0-.083,y1,z+1.32)
    top_left=(x0-.083,y0,z+1.32)
    front=[left,right,top_right,top_left]
    # Reconstruct the rear as the dark backing board visible along the source edge.
    back=[(x-.030,y,zz) for x,y,zz in front]
    mesh.face(front[::-1],rectify(front,"portrait",(33,29,31)),[(0,1),(1,1),(1,0),(0,0)])
    mesh.face(back,dark)
    for i in range(4):
        j=(i+1)%4
        mesh.face((front[j],back[j],back[i],front[i]),steel if i==2 else dark)
    for y in (-.22,.20):
        mesh.box(x0-.065,x0+.048,y-.026,y+.026,.899,.932,dark)

    def carton(u,v,base,w,d,h,material):
        x,y=location(u,v,base)
        mesh.box(x-d,x,y-w,y,base,base+h,material)
        return x,y

    for j,(u,v,finish) in enumerate(((43,164,teal),(43,161,teal),(43,158,red))):
        zz=.916+j*.043
        x,y=carton(u,v,zz,.23,.236,.043,finish)
        if j == 2:
            pts,_,_=mesh.faces[-5]
            mesh.faces[-5]=(pts,rectify(pts,"top_book",(202,189,165)),[(0,0),(1,0),(1,1),(0,1)])
        mesh.box(x-.219,x-.009,y-.232,y-.227,zz+.009,zz+.034,paper)
    tray_z=.916
    x,y=carton(68,154,tray_z,.428,.25,.045,wood)
    for i,(cx,cy) in enumerate(((x-.055,y-.076),(x-.178,y-.102),(x-.067,y-.269),(x-.18,y-.327))):
        bottom=tray_z+.045
        mesh.frustum(cx,cy,bottom,.047,.051,.139,ivory,12)
        rim=paint("drink_"+str(i),((85,87,125),(136,146,145),(91,116,155),(121,140,146))[i])
        mesh.frustum(cx,cy,bottom+.139,.038,.038,.002,rim,12)

    mesh.box(.110,.233,-.334,.286,.809,.820,wood)
    for i in range(5):
        cy = -.274 + i*.124
        cx = .181
        mesh.frustum(cx,cy,.820,.047,.050,.035,ivory,10)
        mesh.frustum(cx,cy,.855,.036,.036,.002,steel,10)

    for i,(u,v) in enumerate(((50,230),(60,225),(70,220),(80,215),(90,210))):
        x,y=location(u,v,.104)
        y=.010 + (y-.010)*.84
        tint=paint("bottle_"+str(i),((109,164,165),(139,172,153),(111,167,163),(138,173,153),(119,171,162))[i])
        body_start=len(mesh.faces)
        mesh.frustum(x,y,.104,.046,.050,.278,tint,10)
        for facet in (9,0,1):
            j=body_start+2+facet
            pts,_,_=mesh.faces[j]
            mesh.faces[j]=(pts,rectify(pts,f"bottle_{i}_print_{facet}",(129,161,150)),
                           [(0,0),(1,0),(1,1),(0,1)])
        mesh.frustum(x,y,.382,.050,.024,.080,tint,10)
        mesh.frustum(x,y,.462,.024,.024,.074,tint,10)
        mesh.frustum(x,y,.536,.026,.026,.017,steel,10)
    if south:
        mirrored=Mesh()
        for pts,mat,uv in mesh.faces:
            mirrored.face([(y-.015625,x+.015625,z) for x,y,z in pts[::-1]],mat,uv[::-1])
        mesh=mirrored
    return mesh,"Singer portrait in a backed stand, books, four drinks on a wooden tray and five labeled bottles."
