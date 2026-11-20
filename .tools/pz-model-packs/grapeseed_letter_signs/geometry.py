"""Finite mounted letter signs with open counters and original print faces."""

from statistics import median

from PIL import Image

from model_geometry import Mesh

OWNER="42Grapeseed"
PREFIX="grapeseed_letter_signs_"
DECO="grapeseed_deco_01_"
ARCADE="location_gas_paperco_01_"
NAMES=(*(DECO+str(i) for i in (14,15,20,21,22,23)),*(ARCADE+str(i) for i in (48,49,50)))
K=78.383666


def plane(u,v,west,depth):
    d=(u-64)/64
    x,y=(depth,depth-d) if west else (depth+d,depth)
    return x,y,(224+32*(x+y)-v)/K


def tiles(alpha,step):
    occupied={
        (i//step,j//step) for j in range(alpha.height) for i in range(alpha.width)
        if alpha.getpixel((i,j))>=128
    }
    # Fill isolated diagonal junctions so each extruded edge belongs to one shell.
    while True:
        bridges={
            (i+1,j) for i,j in occupied for dy in (-1,1)
            if (i+1,j+dy) in occupied and (i+1,j) not in occupied and (i,j+dy) not in occupied
        }
        if not bridges:
            return occupied
        occupied.update(bridges)


def sequences(values):
    runs=[]
    for value in sorted(values):
        if not runs or value!=runs[-1][1]:
            runs.append([value,value+1])
        else:
            runs[-1][1]+=1
    return tuple(tuple(run) for run in runs)


def covered(x,runs):
    return any(left<=x<right for left,right in runs)


def strip_faces(occupied):
    strips=[]
    for j in range(max(i[1] for i in occupied)+1):
        runs=sequences(i for i,row in occupied if row==j)
        if strips and strips[-1][2]==runs:
            strips[-1]=(strips[-1][0],j+1,runs)
        else:
            strips.append((j,j+1,runs))
    faces=[]
    borders=[]
    for i,(y0,y1,runs) in enumerate(strips):
        above=strips[i-1][2] if i else ()
        below=strips[i+1][2] if i+1<len(strips) else ()
        for left,right in runs:
            top=sorted({left,right,*(p for r in above for p in r if left<p<right)})
            bottom=sorted({left,right,*(p for r in below for p in r if left<p<right)})
            a=b=0
            while a+1<len(top) or b+1<len(bottom):
                if a+1<len(top) and (b+1==len(bottom) or top[a+1]<=bottom[b+1]):
                    faces.append(((top[a],y0),(top[a+1],y0),(bottom[b],y1)))
                    a+=1
                else:
                    faces.append(((top[a],y0),(bottom[b+1],y1),(bottom[b],y1)))
                    b+=1
            borders.extend((((right,y0),(right,y1)),((left,y1),(left,y0))))
            borders.extend(((a,y0),(b,y0)) for a,b in zip(top,top[1:]) if not covered((a+b)/2,above))
            borders.extend(((b,y1),(a,y1)) for a,b in zip(bottom,bottom[1:]) if not covered((a+b)/2,below))
    return faces,borders


def uv_for(point,width,height):
    x,y=point
    return max(0,min(1,(x-.5)/max(1,width-1))),max(0,min(1,(y-.5)/max(1,height-1)))


def make(owner,name,props,values,image,images,source_art=None):
    if owner!=OWNER or name not in NAMES:
        return None
    n=int(name.rsplit("_",1)[1])
    # Arcade lettering spans the east-west storefront even though its picker carries attachedW.
    west=props["Facing"]=="E"
    width,height=image.size
    _,_,_,_,ox,oy,*_=values
    depth=-.465 if n<16 or name.startswith(ARCADE) else -.479
    alpha=image.getchannel("A")
    for step in (3,4,5):
        faces,borders=strip_faces(tiles(alpha,step))
        if len(faces)*2+len(borders)*2<=1450:
            break
    else:
        raise ValueError(f"Wall lettering exceeds the legacy geometry budget: {name}")
    key=PREFIX+name
    colors=[(r,g,b) for r,g,b,a in image.getdata() if a>=180]
    wall=tuple(round(median(ch)) for ch in zip(*colors))
    images[key+"_side"]=Image.new("RGBA",(1,1),(*wall,255))
    images[key+"_front"]=image.copy()
    dark=tuple([max(0,round(v*.73)) for v in range(256)])
    channels=image.split()
    images[key+"_rear"]=Image.merge("RGBA",(*(channel.point(dark) for channel in channels[:3]),channels[-1]))
    mesh=Mesh()
    gx,gy=map(int,props.get("SpriteGridPos","0,0").split(","))
    offset=(gx+gy)*.003
    def point(px,py,d):
        return plane(px+ox+offset,py+oy,west,d)
    for face in faces:
        pixels=[(min(i*step,width),min(j*step,height)) for i,j in face]
        uv=[uv_for(pos,width,height) for pos in pixels]
        rear=[point(x,y,-.50) for x,y in pixels]
        front=[point(x,y,depth) for x,y in pixels]
        mesh.face(rear[::-1],key+"_rear",uv[::-1])
        mesh.face(front,key+"_front",uv)
    for a,b in borders:
        (i,j),(k,l)=a,b
        x,y=min(i*step,width),min(j*step,height)
        u,v=min(k*step,width),min(l*step,height)
        mesh.face([point(x,y,-.50),point(u,v,-.50),point(u,v,depth),point(x,y,depth)],key+"_side")
    return mesh,"Individually modeled raised storefront lettering with its original print and finite backing edges"
