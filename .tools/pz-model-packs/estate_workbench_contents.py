"""Pegged hand tools, hardware tray and packaged supplies for the SGT-TR."""
import math
from PIL import Image
from model_geometry import Mesh

K=78.383666


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name not in {f"robin_furniture03_{i}" for i in (25,27,29,31)}:
        return None
    index=int(name.rsplit("_",1)[1]);south=index in (29,31)
    drawer=index in (25,31)
    src=Image.new("RGBA",(128,256));src.alpha_composite(image,tuple(values[4:6]))
    mesh=Mesh()
    def mat(label,rgb):
        key=name+"_"+label
        images[key]=Image.new("RGBA",(2,2),(*rgb,255))
        return key
    steel=mat("steel",(174,178,173))
    dark=mat("iron",(66,70,66))
    teal=mat("enamel",(63,132,135))
    def rod(a,b,r,material):
        mesh.segment(a,b,r,material,6)
    def ring(x,y,z,r,material,horizontal=False):
        temp=Mesh()
        temp.torus(0,0,0,r,.011,material,10,4)
        for pts,m,uv in temp.faces:
            mesh.face([(x+(a if horizontal else c),y+(b if horizontal else a),z+(c if horizontal else b)) for a,b,c in pts],m,uv)
    def patch(face,quad,label,rgb):
        pts,_,_=mesh.faces[face]
        key=name+"_"+label
        a,b,c,d=[(126-u if south else u,v) for u,v in quad]
        texture=src.transform((24,28),Image.Transform.QUAD,(*a,*d,*c,*b),Image.Resampling.NEAREST)
        out=Image.new("RGBA",texture.size,(*rgb,255));out.alpha_composite(texture);images[key]=out
        mesh.faces[face]=(pts,key,[(0,0),(1,0),(1,1),(0,1)])
    surface=.892
    if drawer:
        for i,y in enumerate((.301,.170,.039,-.094,-.225,-.354)):
            top=1.637
            length=.303+i*.032
            x=-.304
            material=teal if i in (0,1,4,5) else steel
            inverted=i<2 or i in (4,5)
            ring_z=top-.038 if inverted else top-length
            jaw_z=top-length if inverted else top-.04
            peg_z=ring_z+.025+i*.002 if inverted else jaw_z-.033
            rod((-.352,y,peg_z),(x+.009,y,peg_z),.012,dark)
            ring(x,y,ring_z,.032+i*.002,material)
            rod((x,y,min(ring_z,jaw_z)+.027),(x,y,max(ring_z,jaw_z)-.027),.017,material)
            sign=-1 if inverted else 1
            for side in (-1,1):
                joint=(x,y+side*.030,jaw_z)
                rod((x,y,jaw_z-sign*.032),joint,.014,steel)
                rod(joint,(x,y+side*.037,jaw_z+sign*.039),.012,steel)
        for i in range(4):
            y=.275-i*.073
            rod((-.349,y,1.151),(-.292,y,1.151),.010,dark)
            rod((-.302,y,1.099),(-.302,y,1.205),.009,steel)
            rod((-.302,y,1.069),(-.302,y,1.122),.019,teal)
        for j,y in enumerate((-.102,-.296)):
            mesh.box(-.341,-.281,y-.062,y+.062,.978,1.052,teal)
            mesh.box(-.353,-.334,y-.035,y+.035,1.000,1.034,dark)
        x0,x1=-.22,.098
        y0,y1=-.329,.343
        mesh.box(x0,x1,y0,y1,surface,surface+.019,dark)
        for a,b in ((x0,x0+.014),(x1-.014,x1)):
            mesh.box(a,b,y0,y1,surface+.019,surface+.046,steel)
        for a,b in ((y0,y0+.014),(y1-.014,y1)):
            mesh.box(x0+.014,x1-.014,a,b,surface+.019,surface+.046,steel)
        for j in range(4):
            ring(x0+.079,y0+.091+j*.144,surface+.030,.032,steel,True)
        for j in range(2):
            y=y0+.115+j*.293
            rod((x1-.081,y,surface+.032),(x1-.081,y+.161,surface+.032),.013,steel)
    else:
        for i in range(4):
            x=-.307;y=-.235+(i%2)*.047;z=1.606-i*.137
            rod((-.348,y+.264,z),(x+.008,y+.264,z),.012,dark)
            rod((x,y+.024,z),(x,y+.357,z),.015,steel)
            rod((x,y+.024,z),(x,y+.153,z),.022,teal)
            rod((x,y+.351,z-.048),(x,y+.387,z+.050),.024,steel)
        boxes=(
            (-.112,.315,.171,.156,.225,51,151,(67,148,139)),
            (-.263,.203,.143,.139,.195,57,146,(79,155,144)),
            (-.110,.104,.169,.159,.212,62,139,(192,126,72)),
            (-.254,-.104,.162,.165,.229,75,133,(61,141,156)),
            (-.09,-.185,.146,.138,.190,81,137,(85,147,163)),
            (.055,.147,.110,.115,.139,64,152,(153,56,71)),
            (.055,-.039,.110,.115,.140,72,148,(147,54,65)),
            (.055,-.226,.110,.115,.142,84,142,(139,50,65)),
            (.055,-.350,.092,.101,.135,91,138,(150,56,65)))
        labels=(
            ((36,158),(30,161),(30,150),(36,147)),
            ((24,155),(19,158),(19,146),(24,144)),
            ((49,150),(44,153),(44,140),(49,137)),
            ((64,132),(59,135),(59,128),(64,126)),
            ((56,139),(51,141),(51,135),(56,132)),
            ((58,158),(53,161),(53,153),(58,150)),
            ((65,154),(61,157),(61,149),(65,147)),
            ((73,149),(68,152),(68,145),(73,142)),
            ((80,146),(76,148),(76,141),(80,138)))
        for j,(cx,cy,w,d,h,u,v,color) in enumerate(boxes):
            finish=mat("pack"+str(j),color)
            mesh.box(cx-d/2,cx+d/2,cy-w/2,cy+w/2,surface,surface+h,finish)
            patch(-1,labels[j],"label"+str(j),color)
            if j>=5:
                left,bottom=labels[j][1]
                _,top=labels[j][2]
                patch(-3,[(left-5,bottom-3),(left-5,top-3),(left,top),(left,bottom)],"side_label"+str(j),color)
            cap=mat("cap"+str(j),((43,104,87),(50,113,97),(151,62,32),(53,112,127),(42,105,125),(84,65,61),(84,65,61),(84,65,61),(84,65,61))[j])
            mesh.frustum(cx,cy,surface+h,.022,.022,.021,cap,8)
        mesh.box(-.32,.104,-.330,.347,.091,.241,mat("case",(71,98,123)))
        patch(-1,[(91,205),(52,223),(52,209),(91,188)],"case_print",(76,103,130))
        mesh.box(.102,.109,-.326,.342,.154,.165,steel)
        mesh.box(.103,.113,-.025,.037,.143,.183,dark)
    if south:
        out=Mesh()
        for pts,material,uv in mesh.faces:out.face([(y,x,z) for x,y,z in pts[::-1]],material,uv[::-1])
        mesh=out
    return mesh,"Stocked SGT-TR workbench with hooked wrenches and drivers, loose tray hardware, labeled supplies and a latched tool case."
