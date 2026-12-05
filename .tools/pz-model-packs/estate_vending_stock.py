"""Removable MA-VM drink stock, mapped from the two container overlays."""

from statistics import median

from PIL import Image
from map_door_models import rectify
from model_geometry import Mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ("robin_furniture_light01_1","robin_furniture_light01_3","robin_furniture_light01_13","robin_furniture_light01_15"):
        return None
    blue = name.endswith(("_13","_15"))
    if blue:
        from estate_garden_vessels.light01_12 import TRAY_HEIGHTS
    else:
        from estate_furnishings.light_vending_vm01 import TRAY_HEIGHTS
    south = name.endswith(("_3","_15"))
    flat,_,_=rectify(image,*values[4:6],0.5 if south else -0.5,160)
    flat=flat.crop(flat.getbbox())
    mesh=Mesh()
    silver=name+"_tin"
    images[silver]=Image.new("RGBA",(4,4),(133,151,147,255))
    for tier,z in enumerate(reversed(TRAY_HEIGHTS)):
        row=(0,24,45,66,87)[tier]
        for col in range(5):
            left,right=round(col*flat.width/5),round((col+1)*flat.width/5)
            patch=flat.crop((left,row+1,right,row+14))
            colors=[p for p in patch.getdata() if p[3]>=160]
            rgb=tuple(int(median(p[i] for p in colors)) for i in range(3))
            patch.putdata([(*p[:3],255) if p[3]>=160 else (*rgb,255) for p in patch.getdata()])
            label=f"{name}_drink_{tier}_{col}"
            images[label]=patch
            y=-0.248+0.134*(4-col)
            x=0.083 if blue else 0.091
            foot=z+(0.012 if blue else 0.022)
            start=len(mesh.faces)
            mesh.frustum(x,y,foot,0.056,0.061,0.008,silver,10)
            mesh.frustum(x,y,foot+0.008,0.061,0.061,0.162,label,10)
            mesh.frustum(x,y,foot+0.170,0.061,0.056,0.011,silver,10)
            # Each side of the can carries the label; keep adjacent facets continuous.
            for j in range(10):
                i=start+14+j
                points,_,_=mesh.faces[i]
                slot=(j+2)%5
                u0,u1=1-slot/5,1-(slot+1)/5
                mesh.faces[i]=(points,label,[(u0,1),(u1,1),(u1,0),(u0,0)])
    if south:
        mesh=mesh.transformed(90)
    return mesh,"Five rows of labeled, rimmed beverage cans on the five MA-VM display trays."
