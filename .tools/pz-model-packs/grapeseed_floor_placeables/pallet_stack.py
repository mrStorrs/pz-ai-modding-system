"""Four-plank freight pallets fitted to the repeating courses in the Paper Co artwork."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project

COURSES = {5: 7, 6: 4, 7: 11, 13: 3, 14: 5, 15: 14}


def make(name, values, image, images):
    courses = COURSES[int(name.rsplit("_", 1)[1])]
    pixels = np.asarray(image)
    images[name] = finish(filled_field(pixels, pixels[...,3] > 150))
    # The four top boards run toward decreasing screen X. Their near ends carry nail heads.
    x0, x1 = -.506, .464
    y0, y1 = -.457, .48
    top = (224+32*(x0+y0)-values[5]-.5)/K
    pitch = 13/K
    mesh = Mesh()
    for layer in range(courses):
        upper = top-(courses-1-layer)*pitch
        lower = upper-pitch if layer else 0
        rail_z = upper-8.2/K
        plank_z = upper-4.9/K
        for lo,hi in ((y0+.018,y0+.175),(y1-.175,y1-.018)):
            profile = ((x0+.016,lower),(x0+.183,lower),(x0+.183,rail_z),
                       (x1-.183,rail_z),(x1-.183,lower),(x1-.016,lower),
                       (x1-.016,plank_z),(x0+.016,plank_z))
            near = [(x,lo,z) for x,z in profile]
            far = [(x,hi,z) for x,z in profile]
            for corners in ((0,1,2,7),(7,2,3,6),(6,3,4,5)):
                mesh.face([near[i] for i in corners],name)
                mesh.face([far[i] for i in reversed(corners)],name)
            for i in range(8):
                j=(i+1)%8
                mesh.face([near[j],near[i],far[i],far[j]],name)
        for board in range(4):
            left = x0+(x1-x0)*board/4+.004
            right = x0+(x1-x0)*(board+1)/4-.004
            mesh.box(left,right,y0,y1,plank_z,upper,name)
    w,h = image.size
    for i,(points,material,_) in enumerate(mesh.faces):
        p = np.array(points)
        normal = np.cross(p[1]-p[0],p[2]-p[0])
        uv = []
        for x,y,z in points:
            if normal[2]:
                z = top
            elif normal[0]:
                x = x1 if normal[0]>0 else x1+x0-x
            elif normal[1]<0:
                y = y0+y1-y
            u,v = project((x,y,z))
            uv.append((np.clip((u-values[4]-.5)/(w-1),0,1),
                       np.clip((v-values[5]-.5)/(h-1),0,1)))
        mesh.faces[i] = points,material,uv
    return mesh, "Stacked four-plank pallets with source nail heads, timber runners and open fork entries"
