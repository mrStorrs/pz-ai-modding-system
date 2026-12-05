"""Nine individually finished alloy wheels for the SGT-WR showroom rack."""
import math
from PIL import Image
from model_geometry import Mesh

WHEELS = (
    (((90,107,91),(170,52,108),5),((138,89,45),(184,135,61),5),((103,110,119),(174,132,51),5)),
    (((23,117,119),(68,120,166),7),((111,120,132),(186,145,63),5),((192,104,126),(158,40,48),8)),
    (((212,200,177),(207,157,54),7),((129,149,124),(176,45,150),7),((126,116,99),(197,150,57),5)),
)


def make(owner,name,props,values,image,images,source_art=None):
    if owner!="Estate 39" or name not in {f"robin_furniture03_{i}" for i in (17,19,21,23)}:
        return None
    index=int(name.rsplit("_",1)[1])
    south=index in (21,23)
    cell=int(index in (17,23))
    mesh=Mesh()
    canvas=Image.new("RGBA",(128,256))
    canvas.alpha_composite(image,tuple(values[4:6]))
    def material(label,color):
        key="estate_sgt_wheels_"+label
        images.setdefault(key,Image.new("RGBA",(2,2),(*color,255)))
        return key
    barrel=name+"_cast_alloy"
    silver=[pixel for pixel in image.getdata() if pixel[3]>220 and 120<min(pixel[:3]) and max(pixel[:3])-min(pixel[:3])<15]
    silver.sort(key=lambda pixel: sum(pixel[:3]))
    strip=Image.new("RGBA",(16,8))
    for x in range(16):
        for y in range(8):
            q=(.17+.65*math.sin((x+.4)*math.pi/16)+.06*math.sin(y*2+x*.4))
            strip.putpixel((x,y),silver[int(q*(len(silver)-1))])
    images[barrel]=strip
    dark=material("hub_recess",(55,51,48))
    disc=material("brake_disc",(106,104,99))
    graphite=material("display_foot",(43,43,44))
    for row,wheels in enumerate(WHEELS):
        deck=(.135,.835,1.535)[row]
        for col,(color,brake,spokes) in enumerate(wheels):
            if (col==0)!=bool(cell): continue
            cy=(1.177,.545,-.085)[col]-cell
            radius=.278
            cz=deck+.020+radius
            front,back=.178,-.146
            metal=material(f"rim_{row}_{col}",color)
            accent=material(f"caliper_{row}_{col}",brake)
            def ring_point(x,r,a):
                return (x,cy+r*math.cos(a),cz+r*math.sin(a))
            def tube(a,b,outer,inner,outer_mat,inner_mat,cap_mat):
                for i in range(16):
                    t=i*math.tau/16
                    u=(i+1)*math.tau/16
                    p,q=ring_point(a,outer,t),ring_point(a,outer,u)
                    v,w=ring_point(b,outer,t),ring_point(b,outer,u)
                    pi,qi=ring_point(a,inner,t),ring_point(a,inner,u)
                    vi,wi=ring_point(b,inner,t),ring_point(b,inner,u)
                    mesh.face([p,q,w,v],outer_mat,[(0,0),(0,1),(1,1),(1,0)])
                    mesh.face([pi,vi,wi,qi],inner_mat)
                    mesh.face([v,w,wi,vi],cap_mat)
                    mesh.face([p,pi,qi,q],cap_mat)
            tube(back,front,radius,radius-.027,barrel,dark,metal)
            tube(.022,.042,.193,.048,disc,dark,disc)
            mesh.box(.015,.049,cy-.163,cy-.032,cz-.024,cz+.002,dark)
            mesh.box(.043,.072,cy-.184,cy-.122,cz-.071,cz+.077,accent)
            hub_start=len(mesh.faces)
            mesh.segment((.025,cy,cz),(.146,cy,cz),.054,metal,10)
            points,_,_=mesh.faces[hub_start+1]
            u=(73,115,159)[col]-80+64*cell
            v=(229,173,116)[row]-(0,21,43)[col]-32*cell
            if south: u=126-u
            key=f"{name}_hub_{row}_{col}"
            hub=Image.new("RGBA",(9,9),(*color,255))
            hub.alpha_composite(canvas.crop((u-4,v-4,u+5,v+5)))
            images[key]=hub
            mesh.faces[hub_start+1]=(points,key,[(.5+(y-cy)/.11,.5-(z-cz)/.11) for x,y,z in points])
            for i in range(spokes):
                t=math.tau*i/spokes+.2
                start=ring_point(.135,.038,t)
                elbow=ring_point(.145,.145,t+.085)
                mesh.segment(start,elbow,.016,metal,4)
                for shift in (-.085,.095):
                    mesh.segment(elbow,ring_point(front-.003,.258,t+shift),.011,metal,4)
            mesh.box(back-.008,front+.011,cy-.095,cy+.095,deck,deck+.023,graphite)
    if south:
        out=Mesh()
        for pts,mat,uv in mesh.faces:
            out.face([(y,x,z) for x,y,z in pts[::-1]],mat,uv[::-1])
        mesh=out
    mesh.smooth({barrel})
    return mesh,"Showroom alloy wheels with open barrels, individually colored split spokes, brake discs and calipers."
