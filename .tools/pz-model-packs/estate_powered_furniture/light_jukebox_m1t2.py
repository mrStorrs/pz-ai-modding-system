"""Rounded low-profile M1-T2 jukebox with distinct wood and teal finishes."""

import math

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import (
    BOUNDS,
    PREFIX,
    arch_profile,
    build_e,
    material,
    face_oriented,
    mechanism_finishes,
    project_front,
    scale_height,
)


NAMES = {"robin_furniture_light01_10", "robin_furniture_light01_11"}


def finish_cabinet(mesh, images):
    teal = material(images, "t2_enamel", (36, 133, 131))
    lip = material(images, "t2_lip", (64, 84, 78))
    rear = material(images, "t2_rear", (69, 61, 55))
    vent = material(images, "t2_vent", (36, 32, 31))
    timber = PREFIX + "curved_wood"
    # The second cabinet uses a paler veneer than the open-canopy version.
    veneer = PREFIX + "t2_veneer"
    grain = Image.new("RGBA", (48, 32))
    for y in range(grain.height):
        for x in range(grain.width):
            v = round(3*math.sin(y*0.81+0.22*math.sin(x*0.20)) + 2*math.cos(y*0.36))
            grain.putpixel((x,y),(101+v,86+v,72+v,255))
    images[veneer] = grain
    mesh.faces = [(p, veneer if m == timber else m, uv) for p,m,uv in mesh.faces]
    x0 = BOUNDS[0]
    mesh.box(-0.32,0.067,-0.315,0.315,0.824,0.859,PREFIX+"cyan")
    for y in (-0.405,0.405):
        mesh.box(0.144,0.159,y-0.011,y+0.011,0.052,0.861,teal)
    outer = arch_profile(0.403,0.827,1.164,0.352,16)
    inner = arch_profile(0.348,0.841,1.164,0.296,16)
    for i in range(len(outer)):
        j=(i+1)%len(outer)
        for xx, key, sign in ((0.145,teal,1),(0.120,lip,-1)):
            pts=[(xx,*outer[i]),(xx,*outer[j]),(xx,*inner[j]),(xx,*inner[i])]
            face_oriented(mesh,pts,key,(sign,0,0))
        for profile, key, sign in ((outer,lip,1),(inner,teal,-1)):
            ay,az=profile[i]; by,bz=profile[j]
            face_oriented(mesh,[(0.120,ay,az),(0.145,ay,az),(0.145,by,bz),(0.120,by,bz)],
                          key,(0,(az-bz)*sign,(by-ay)*sign))
    mesh.box(x0-0.008,x0+0.002,-0.30,0.30,0.22,0.73,rear)
    for i in range(7):
        z=0.416+i*0.029
        mesh.box(x0-0.013,x0-0.007,-0.20,0.20,z,z+0.009,vent)
    return {teal,lip,rear,vent,veneer}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    print_key = f"estate_m1t2_{name}_print"
    glass_key = "estate_m1t2_tinted_window"
    field = Image.new("RGBA", (128, 256), (47, 43, 38, 255))
    field.alpha_composite(image, (values[4], values[5]))
    images[print_key] = field
    images[glass_key] = Image.new("RGBA", (4, 4), (46, 133, 127, 48))
    mesh = build_e(images, glass_key, solid_sides=True)
    finishes = finish_cabinet(mesh, images)
    if props["Facing"] == "S":
        # The south sprite mirrors the speaker and equalizer across the housing.
        _, _, y0, y1, _, _ = BOUNDS
        for i,(points,finish,uv) in enumerate(mesh.faces):
            if (all(0.39 <= z <= 0.74 for _,_,z in points)
                and (all(y >= y1-0.007 for _,y,_ in points)
                     or all(y <= y0+0.007 for _,y,_ in points))):
                mirrored=[(x,y0+y1-y,z) for x,y,z in reversed(points)]
                mesh.faces[i]=(mirrored,finish,list(reversed(uv)))
        mesh = mesh.transformed(90)
    mesh = scale_height(mesh, 1.100)
    mesh = project_front(mesh, print_key, {glass_key} | mechanism_finishes() | finishes)
    return (
        mesh,
        "Curved M1-T2 wooden jukebox with separate teal window, supported records, selector and colored equalizer.",
    )
