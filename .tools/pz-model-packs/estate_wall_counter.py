"""Estate 39's wall-mounted MK-WCL and MK-BCL counters in its four furniture facings."""

from statistics import median

from model_geometry import Mesh
from nearest_pixels import nearest_pixels


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or props.get("GroupName") not in {"Ro-Miku MK-WCL", "Ro-Miku MK-BCL"}:
        return None
    height = int(props["Surface"]) / 96 * 2.4494896
    ox, oy = values[4:6]
    top = [(x, y) for y in range(image.height) for x in range(image.width)
           if image.getpixel((x, y))[3] > 220 and min(image.getpixel((x, y))[:3]) > 120]
    left = min(x for x, y in top)
    right = max(x for x, y in top)
    ridge = {x:min(y for u,y in top if u==x) for x in range(left,right+1)}
    high = min(ridge.values())
    apex = median(x for x,y in ridge.items() if y==high)

    def world(u,v):
        total=(oy+v-224+78.383666*height)/32
        delta=(ox+u-64)/64
        return (total+delta)/2,(total-delta)/2

    x0,y0=world(apex,high)
    x1=x0+(right-apex)/64
    y1=y0+(apex-left)/64
    source=name+"_paint"
    seeds=[(x,y) for y in range(image.height) for x in range(image.width)
           if image.getpixel((x,y))[3]==255]
    paint=image.copy()
    paint.putdata([image.getpixel(p) for p in nearest_pixels(seeds,*image.size)])
    images[source]=paint
    center=round((left+right)/2)
    stone=name+"_stone"
    black=name+"_wood"
    images[stone]=image.crop((center-6,ridge[center]+5,center+6,ridge[center]+11))
    dark_rows=[y for y in range(image.height) if image.getpixel((center,y))[3]>225
               and max(image.getpixel((center,y))[:3])<65]
    cy=round(median(dark_rows))
    images[black]=image.crop((center-3,cy-1,center+3,cy+2))
    m=Mesh()
    def panel(x0,x1,y0,y1,base,cap,finish):
        a,b,c,d=(x0,y0,base),(x1,y0,base),(x1,y1,base),(x0,y1,base)
        e,f,g,h=(x0,y0,cap),(x1,y0,cap),(x1,y1,cap),(x0,y1,cap)
        for points,visible in (((a,d,c,b),False),((e,f,g,h),True),((a,b,f,e),False),
                               ((b,c,g,f),True),((c,d,h,g),True),((d,a,e,h),False)):
            if visible:
                coords=[((64+64*(x-y)-ox-0.5)/(image.width-1),
                         (224+32*(x+y)-78.383666*z-oy-0.5)/(image.height-1))
                        for x,y,z in points]
                # Sample a half texel inside the painted silhouette to keep the edge opaque.
                mid=tuple(sum(uv[i] for uv in coords)/4 for i in range(2))
                uv=[tuple(min(1,max(0,v+(mid[i]-v)*0.045)) for i,v in enumerate(p)) for p in coords]
                m.face(points,source,uv)
            else:
                m.face(points,finish,[(0,0),(1,0),(1,1),(0,1)])
    panel(x0,x1,y0,y1,height-0.070,height,stone)
    panel(x0+0.012,x1-0.012,y0+0.012,y1-0.012,height-0.267,height-0.070,black)
    return m,"Wall-mounted mottled stone worktop on a recessed charcoal wood apron, at the original crafting surface."
