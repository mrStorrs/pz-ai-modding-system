"""Singer locker portrait stand, books, drinkware and displayed bottles."""
import math

from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name not in ("robin_furniture03_57","robin_furniture03_59","robin_furniture03_61","robin_furniture03_63","robin_furniture03_37","robin_furniture03_39"):
        return None
    south=name.endswith(("_39","_59","_63"))
    plain=name.endswith(("_37","_39"))
    racer=name.endswith(("_61","_63"))
    canvas=Image.new("RGBA",(128,256))
    canvas.alpha_composite(image,tuple(values[4:6]))
    mesh=Mesh()

    def paint(label,color):
        key=name+"_"+label
        images[key]=Image.new("RGBA",(2,2),color+(255,))
        return key

    def sample(u,v):
        return canvas.getpixel((126-u if south else u,v))[:3]

    dark=paint("frame",(44,45,49))
    steel=paint("rim",(104,109,116))
    wood=paint("tray",(153,117,74))
    paper=paint("pages",(202,189,165))
    teal=paint("cover",sample(39,158) if racer else (41,101,97))
    red=paint("cloth",sample(45,160) if racer else (135,60,65))
    ivory=paint("ceramic",(199,201,190))

    def rectify(points,label,background,sample_dx=0):
        key=name+"_"+label
        uv=[(64+64*(x+sample_dx-y),224+32*(x+sample_dx+y)-K*z) for x,y,z in points]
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

    if not plain:
        z=.940 if racer else .916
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
            mesh.box(x0-.065,x0+.048,y-.026,y+.026,z-.017,z+.016,dark)

        def carton(u,v,base,w,d,h,material):
            x,y=location(u,v,base)
            mesh.box(x-d,x,y-w,y,base,base+h,material)
            return x,y

        for j,(u,v,finish) in enumerate(((43,164,teal),(43,161,teal),(43,158,red))):
            zz=z+j*.043
            x,y=carton(u,v,zz,.23,.236,.043,finish)
            if j == 2:
                pts,_,_=mesh.faces[-5]
                mesh.faces[-5]=(pts,rectify(pts,"top_book",(202,189,165)),[(0,0),(1,0),(1,1),(0,1)])
            mesh.box(x-.219,x-.009,y-.232,y-.227,zz+.009,zz+.034,paper)
        tray_z=z
        x,y=carton(68,154,tray_z,.428,.25,.045,wood)
        for i,(cx,cy) in enumerate(((x-.055,y-.076),(x-.178,y-.102),(x-.067,y-.269),(x-.18,y-.327))):
            bottom=tray_z+.045
            mesh.frustum(cx,cy,bottom,.047,.051,.139,ivory,12)
            rim=paint("drink_"+str(i),((85,87,125),(136,146,145),(91,116,155),(121,140,146))[i])
            mesh.frustum(cx,cy,bottom+.139,.038,.038,.002,rim,12)

    shelf_x=.168 if plain else (.094 if racer else .181)
    shelf_top=.687 if plain else .820
    cup_height=.119 if plain else (.044 if racer else .035)
    shelf_width=(-.409,.374) if plain else (-.334,.286)
    mesh.box(shelf_x-.071,shelf_x+(.082 if plain else .052),*shelf_width,shelf_top-.011,shelf_top,wood)
    for i in range(5):
        cy = (-.345 + i*.162) if plain else (-.274 + i*.124)
        cx = shelf_x + (.030 if plain and i==2 else 0)
        if plain and i >= 3:
            mesh.frustum(cx,cy,shelf_top,.046,.064,.024,ivory,12)
            blue=paint("plate_"+str(i),(61,82,110))
            mesh.frustum(cx,cy,shelf_top+.024,.033,.033,.003,blue,12)
            continue
        if plain:
            cup=paint("stoneware_"+str(i),sample(93-10*i,154+5*i))
            mesh.frustum(cx,cy,shelf_top,.046,.052,.066,cup,12)
            mesh.frustum(cx,cy,shelf_top+.066,.052,.053,.012,ivory,12)
            mesh.frustum(cx,cy,shelf_top+.078,.041,.041,.002,steel,12)
            continue
        mesh.frustum(cx,cy,shelf_top,.047,.050,cup_height,ivory,10)
        mesh.frustum(cx,cy,shelf_top+cup_height,.036,.036,.002,steel,10)

    for i,(u,v) in enumerate(((50,230),(60,225),(70,220),(80,215),(90,210))):
        x,y=location(u,v,.104)
        if plain:
            x -= .113
        elif racer:
            x -= .083
        else:
            y=.010 + (y-.010)*.84
        tint=paint("bottle_"+str(i),sample(u,round(v-32)) if racer or plain else ((109,164,165),(139,172,153),(111,167,163),(138,173,153),(119,171,162))[i])
        body_start=len(mesh.faces)
        mesh.frustum(x,y,.104,.046,.050,.278,tint,10)
        for facet in (9,0,1):
            j=body_start+2+facet
            pts,_,_=mesh.faces[j]
            mesh.faces[j]=(pts,rectify(pts,f"bottle_{i}_print_{facet}",(129,161,150),.113 if plain else (.083 if racer else 0)),
                           [(0,0),(1,0),(1,1),(0,1)])
        mesh.frustum(x,y,.382,.050,.024,.080,tint,10)
        mesh.frustum(x,y,.462,.024,.024,.074,tint,10)
        mesh.frustum(x,y,.536,.026,.026,.017,steel,10)
    if south:
        mirrored=Mesh()
        for pts,mat,uv in mesh.faces:
            mirrored.face([(y-.015625,x+.015625,z) for x,y,z in pts[::-1]],mat,uv[::-1])
        mesh=mirrored
    if plain:
        return mesh,"Five labeled bottles inside the glazed RR-CM locker and three cups and two blue-centered saucers on the upper shelf."
    return mesh,("Racer" if racer else "Singer") + " portrait in a backed stand, books, four drinks on a wooden tray and five labeled bottles."
