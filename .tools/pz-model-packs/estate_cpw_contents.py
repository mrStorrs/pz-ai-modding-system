"""Books, portrait, candles, flowers and split wood on the CP-W mantel."""
import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

K=78.383666
IDS=(29,27,25,33,35,37)


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name not in {f"robin_furniture02_{i}" for i in IDS}: return None
    index=int(name.rsplit("_",1)[1])
    south=index>=33
    section=IDS.index(index)%3
    src=Image.new("RGBA",(128,256))
    src.alpha_composite(image,tuple(values[4:6]))
    mesh=Mesh()
    def finish(label,rgb):
        key=name+"_"+label
        images[key]=Image.new("RGBA",(2,2),rgb+(255,))
        return key
    wood=finish("wood",(131,92,57))
    pages=finish("paper",(198,178,146))
    pink=finish("wax",(199,154,138))
    rim=finish("frame",(152,116,72))
    leaf=finish("leaves",(86,94,41))
    gold=finish("petals",(219,161,40))
    seed=finish("seeds",(101,74,43))
    def point(u,x,z):
        return x,x-(u-64)/64,z
    def projection(p):
        x,y,z=p
        u=64+64*(x-y)
        return (126-u if south else u),224+32*(x+y)-K*z
    def printed(points,label,background,art_quad=None):
        key=name+"_"+label
        q=[projection(p) for p in points] if art_quad is None else [(126-u if south else u,v) for u,v in art_quad]
        a,b,c,d=q
        size=(max(2,round(math.dist(a,b))),max(2,round(math.dist(a,d))))
        patch=src.transform(size,Image.Transform.QUAD,(*a,*d,*c,*b),Image.Resampling.NEAREST)
        out=Image.new("RGBA",size,background+(255,));out.alpha_composite(patch);images[key]=out
        return key
    def item(u,width,depth,h,x,z,cover,label,lean=0):
        _,y,_=point(u,x,z)
        k=len(mesh.faces)
        mesh.box(x-depth,x,y-width/64,y,z,z+h,cover)
        for j in range(6):
            pts,mat,uv=mesh.faces[k+j]
            if lean: pts=[(a+lean if c>z else a,b,c) for a,b,c in pts]
            if j==5:
                mat=printed(pts,label+"_spine",(100,75,66))
                uv=[(0,0),(1,0),(1,1),(0,1)]
            elif j==1 and h>.1:
                mat=name+"_"+label+"_page_edges"
                cap=Image.new("RGBA",(14,24),images[cover].getpixel((0,0)))
                ImageDraw.Draw(cap).rectangle((2,2,11,21),fill=(198,178,146,255))
                images[mat]=cap
            mesh.faces[k+j]=(pts,mat,uv)
    z=1.2155
    if section==2:
        for j,(u,w,h,col) in enumerate(((45,5,.259,(101,36,43)),(50,5,.278,(126,39,57)),(55,5,.313,(46,57,92)))):
            item(u+6,w,.151,h,-.325,z,finish("book"+str(j),col),"b"+str(j))
        item(40,7,.074,.202,-.378,z,wood,"leaning",-.032)
    if section==1:
        for j in range(4):
            item(7.5,11.5,.164,.041,-.223,z+j*.041,pages if j%2 else wood,"stack"+str(j))
        x=-.218
        _,y,_=point(23,x,z)
        k=len(mesh.faces)
        mesh.box(x-.027,x,y-.239,y,z,z+.238,rim)
        for j in range(6):
            pts,mat,uv=mesh.faces[k+j]
            pts=[(a-.061 if c>z else a,b,c) for a,b,c in pts]
            if j==5:
                mat=printed(pts,"portrait",(132,104,73),[(44,118),(30,125),(19,104),(32,97)]);uv=[(0,0),(1,0),(1,1),(0,1)]
            mesh.faces[k+j]=(pts,mat,uv)
        mesh.segment((x-.055,y-.117,z+.157),(x-.114,y-.117,z),.014,wood,6)
        for j,(u,h,xx) in enumerate(((48,.158,-.31),(53,.119,-.210),(58,.238,-.282))):
            xx,yy,_=point(u,xx,z)
            mesh.frustum(xx,yy,z,.044,.046,h,pink,12)
            mesh.frustum(xx,yy,z+h,.007,.006,.015,seed,6)
    if section==0:
        for j,(u,w,h,col) in enumerate(((8,5,.255,(57,48,46)),(14,5,.211,(94,61,80)),(20,5,.258,(102,39,43)),(25,4,.27,(48,42,40)))):
            item(u,w,.145,h,-.342,z,finish("book"+str(j),col),"b"+str(j))
        xx,yy,_=point(5,-.282,z)
        mesh.frustum(xx,yy,z,.051,.074,.131,finish("pot",(155,150,137)),12)
        for j,(dx,dy,h) in enumerate(((.015,.011,.228),(-.024,.023,.259),(.019,-.036,.208))):
            center=(xx+dx,yy+dy,z+h)
            mesh.segment((xx,yy,z+.12),center,.009,leaf,6)
            for q in range(6):
                angle=q*math.tau/6
                mesh.ellipsoid(center[0],center[1]+.026*math.cos(angle),center[2]+.026*math.sin(angle),.012,.018,.018,gold,6,2)
            mesh.ellipsoid(center[0]+.009,center[1],center[2],.012,.017,.017,seed,6,2)
        cx,cy=-.264,-.066
        bark=finish("bark",(124,103,82))
        split=finish("split",(190,162,128))
        def grain(key,quad,tone):
            a,b,c,d=[(126-u if south else u,v) for u,v in quad]
            patch=src.transform((36,9),Image.Transform.QUAD,(*a,*d,*c,*b),Image.Resampling.NEAREST)
            base=Image.new("RGBA",patch.size,tone+(255,));base.alpha_composite(patch);images[key]=base
        grain(bark,((26,181),(49,157),(53,159),(31,183)),(125,103,83))
        grain(split,((44,184),(63,158),(67,160),(48,186)),(191,161,127))
        for j,(dx,zz,radius,material) in enumerate(((-.074,.124,.082,bark),(.061,.128,.085,split),(-.050,.263,.078,split),(.058,.270,.070,split),(-.055,.401,.081,bark))):
            a=(cx+dx-(.053 if j==3 else 0),cy-.303,zz+(.103 if j>=2 else .012));b=(cx+dx,cy+.303,zz)
            mesh.segment(a,b,radius,material,9 if material==bark else 5)
    if south:
        out=Mesh()
        for pts,mat,uv in mesh.faces:out.face([(b,a,c) for a,b,c in pts[::-1]],mat,uv[::-1])
        mesh=out
    return mesh,"Stocked mantel with bound volumes, framed art, candles, potted flowers and split logs."
