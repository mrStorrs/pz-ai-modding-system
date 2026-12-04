"""Garden-shop timber shelves with registered pots, flowers and taped stock."""

import numpy as np
from model_geometry import Mesh
from source_fit import K, project, source_canvas
from . import flower_display, pallet_pots
from .nursery_pallet import position
from .pale_planter import filled_field, finish

LEVELS = (10., 74., 137.)
# Far, right, near and left corners projected on the floor.
CORNERS = np.array([position(u,v,0) for u,v in ((62.5,189),(125.4,221),(66.4,252.7),(1.0,221))])


POSTS = ((.004,.076,.001,.082),(.945,.999,.001,.082),
         (.951,1.,.879,.958),(.004,.076,.916,.998))


def timber_point(s,t,h):
    far,right,near,left=CORNERS
    x,y=(1-t)*((1-s)*far+s*right)+t*((1-s)*left+s*near)
    return x,y,h/K


def timber(art, materials):
    c40,c41=[source_canvas(*art[f"location_garden_goods_01_{i}"]) for i in (40,41)]
    same=(np.max(abs(c40-c41),axis=2)<=4)&(c40[:,:,3]>175)
    materials["shelf_wood"]=finish(filled_field(c40,same)[50:254])
    mesh=Mesh()

    def board(s0,s1,t0,t1,low,high,post=False):
        cells=((s0,t0),(s1,t0),(s1,t1),(s0,t1))
        points=[(s,t,z) for z in (low,high) for s,t in cells]
        for face,indices in enumerate(((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))):
            verts=[];uv=[]
            for i in indices:
                s,t,h=points[i]
                verts.append(timber_point(s,t,h))
                if post:
                    # The foremost post exposes both faces over its full length.
                    s=.951+.049*(s-s0)/(s1-s0)
                    t=.879+.079*(t-t0)/(t1-t0)
                    if face==2:t=.958
                    if face==5:s=1.
                else:
                    h=LEVELS[-1] if face<2 else LEVELS[-1]-(high-h)
                    if face==2:t=1
                    if face==5:s=1
                u,v=project(timber_point(s,t,h))
                uv.append((np.clip(u/128,.001,.999),np.clip((v-50)/204,.001,.999)))
            mesh.face(verts,"shelf_wood",uv)
    for level in LEVELS:
        for j in range(4):
            board(0,1,j/4+.001,(j+1)/4-.001,level-10,level)
    for a,b in ((LEVELS[0],LEVELS[1]-10),(LEVELS[1],LEVELS[2]-10)):
        for post in POSTS:
            board(*post,a,b,True)
    return mesh


def carton(canvas,frame,materials):
    z=LEVELS[1]/K
    base=np.array([(*position(u,v,z),z) for u,v in ((79,131.8),(117,150.7),(79.2,169.8),(41.4,151.0))])
    top=base+(0,0,33/K)
    mesh=Mesh()
    quad=((0,0),(1,0),(1,1),(0,1))
    for i,(origin,along,across) in enumerate(((base[1],base[2],top[1]),
                                              (base[2],base[3],top[2]),(top[0],top[1],top[3]))):
        v,u=np.indices((42,48))
        a,b=(u+.5)/48,(v+.5)/42
        xyz=origin+a[:,:,None]*(along-origin)+b[:,:,None]*(across-origin)
        x,y,h=xyz.transpose(2,0,1)
        px=64+64*(x-y)
        py=224+32*(x+y)-K*h
        sample=canvas[py.astype(int),px.astype(int)]
        r,g,blue,alpha=sample.transpose(2,0,1)
        exposed=(alpha>180)&(np.max(abs(sample-frame[py.astype(int),px.astype(int)]),axis=2)>5)
        if i==1:
            exposed&=(px>=74)&(px<=79.5)
            board=(r>117)&(r<182)&(g>r*.72)&(g<r*.84)&(blue>r*.34)&(blue<r*.51)
        elif i==0:
            board=(r>86)&(r<144)&(g>r*.61)&(g<r*.77)&(blue>r*.28)&(blue<r*.47)
        else:
            exposed&=px>76
            board=(r>144)&(r<210)&(g>r*.75)&(g<r*.89)&(blue>r*.40)&(blue<r*.64)
        field=filled_field(sample,board&exposed)
        if i==0:
            # Untaped fibers on the darker face preserve the cardboard grain
            # where the flowerpots hide most of the lighter face.
            fiber=field[:, :18].astype(float)
            fiber-=np.median(fiber,axis=(0,1))
        elif i==1:
            reflected=np.concatenate((fiber,fiber[:,::-1]),axis=1)
            undercoat=np.median(sample[board&exposed,:3],axis=0)
            field=np.where((board&exposed)[:,:,None],sample[:,:,:3],
                           undercoat+reflected[:,np.arange(48)%reflected.shape[1]])
        if i!=1:
            lateral=a if i==0 else b
            strip=(lateral>.39)&(lateral<.63)
            tape=(g>r*.80)&(blue>g*.73)&(r>83)&(r<225)
            if i==2:tape&=(r>165)&(g>r*.82)&(blue>r*.60)
            tape_field=filled_field(sample,tape&strip&exposed)
            field=np.where(strip[:,:,None],tape_field,field)
        materials[f"shelf_carton_{i}"]=finish(field)
    for i in range(4):
        j=(i+1)%4
        mesh.face((base[i],base[j],top[j],top[i]),f"shelf_carton_{int(i%2==0)}",
                  quad if i in (1,2) else ((1,0),(0,0),(0,1),(1,1)))
    mesh.face(top,"shelf_carton_2",quad)
    mesh.face(base[::-1],"shelf_carton_1",quad)
    return mesh


def nursery_pot(kind,art,materials):
    # On the open shelf the complete lip is visible. Isolate it from the
    # mottled compost and the post that crosses the foremost brown pot.
    old={}
    mesh=pallet_pots.vessel(kind,35.8/K,art,old)
    stamp=pallet_pots.source_pot(kind,art)
    if kind==38:
        c40,c41=(source_canvas(*art[f"location_garden_goods_01_{i}"]) for i in (40,41))
        changed=np.max(abs(c40-c41),axis=2)>4
        crops=[];valid=[]
        for u,v in ((45,94),(4,140),(76,144)):
            crops.append(c40[v:v+82,u:u+50])
            valid.append(changed[v:v+82,u:u+50])
        samples=np.stack(crops);valid=np.stack(valid)
        confidence=valid.astype(float)
        for j in range(3):
            confidence[j]+=((np.max(abs(samples-samples[j]),axis=3)<5)&valid).sum(0)
        yy,xx=np.indices(valid.shape[1:])
        stamp=samples[confidence.argmax(0),yy,xx].copy()
        stamp[:,:,3]*=valid.any(0)
    r,g,b,a=stamp.transpose(2,0,1)
    y,x=np.indices(r.shape)
    brown=kind==38
    pigment=(r>g*1.30)&(g>b*1.3) if brown else (g>=r*.99)&(g>b*1.13)
    mask=pigment&(a>150)&(abs(x-21.7)<20)&(y>=26)&(y<78)
    field=filled_field(stamp,mask)
    wave=.83*2/np.pi*np.arcsin(np.sin(np.linspace(0,4*np.pi,126)+.58))
    cosine=np.sqrt(1-wave**2)
    rows=[]
    for j,((r0,_),(r1,_)) in enumerate(zip(pallet_pots.WALL,pallet_pots.WALL[1:])):
        t=np.linspace(0,1,9)[:,None]
        rad=r0*(1-t)+r1*t
        border=39.4+12.7*cosine+(1.35 if brown else 0)
        ranges=((72.5+7.0*cosine,border+2.2),(border+2.2,border+1.8),
                (border+1.8,border),(border,border-.5),
                (39.8-11*cosine,40.4-8.8*cosine))
        low,high=ranges[j]
        v=low*(1-t)+high*t
        rows.append(field[np.rint(v).astype(int),np.rint(21.6+rad*wave).astype(int)])
    key=f"shelf_pot_{kind}"
    materials[key]=finish(np.concatenate(rows))
    materials[key+"_earth"]=old[f"pallet_pot_{kind}_earth"]
    for j,(points,label,uv) in enumerate(mesh.faces):
        mesh.faces[j]=points,key+("_earth" if label.endswith("_earth") else ""),uv
    return mesh


def make(name,values,image,art,materials):
    idx=int(name.rsplit("_",1)[1])
    mesh=timber(art,materials)
    # Centres fitted to the registered stamps with clearance from the
    # corner posts, neighbouring rims and the edge under each foot.
    stock={40:((0,39,.2063,.2125),(0,38,-.2811,.2607),(0,38,.2944,-.2248),
               (1,39,-.2781,.2594),(1,39,.2297,-.2484),(1,38,.2284,.2203)),
           41:((0,39,-.2234,.2976),)}
    units={kind:nursery_pot(kind,art,materials) for kind in {row[1] for row in stock[idx]}}
    for tier,kind,x,y in stock[idx]:
        mesh.add(units[kind].transformed(dx=x,dy=y,dz=LEVELS[tier]/K))
    if idx==41:
        mesh.add(carton(source_canvas(values,image),source_canvas(*art["location_garden_goods_01_40"]),materials))
        for tier,kind,positions in ((0,12,((.1512,.3406),(.2578,-.1922),(.3272,.0889))),
                                    (1,10,((.1953,.3391),(-.0625,.3469),(-.3139,.3517),(-.2720,.1155)))):
            ref=f"location_garden_goods_01_{kind}"
            unit=flower_display.flower_unit(kind,ref,*art[ref],materials)
            for x,y in positions:
                mesh.add(unit.transformed(dx=x,dy=y,dz=LEVELS[tier]/K))
    return mesh, ("Three-tier timber shelf with " +
                  ("six seated brown and olive nursery pots" if idx==40 else "a taped carton, seven flowering pots and an olive nursery pot"))
