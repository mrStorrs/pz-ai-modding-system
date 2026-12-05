"""Timber end post for the Estate lattice window corner."""
from PIL import Image
from model_geometry import Mesh


WALL_POSTS = {f"robin_wall01_{i}" for i in (3, 7, 19, 23, 35, 51, 55)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or (name != "robin_wallspecial01_3" and name not in WALL_POSTS):
        return None
    if "WallSE" not in props or tuple(values[2:6]) != (6,196,60,0):
        raise ValueError("Unexpected lattice corner artwork")
    mesh = Mesh()
    near = (195.5 - 224) / 64
    if name in WALL_POSTS:
        # Reach the endpoints of both adjacent wall planes at the shared grid corner.
        near = -.5 + 2/64
    height = 192 / 78.383666
    mesh.box(near-4/64, near, near-2/64, near, 0, height, name)
    for index,(points,_,uv) in enumerate(mesh.faces):
        key=f"{name}_{index}"
        if index < 2:
            images[key] = image.crop((2,0,4,1)).convert("RGB").convert("RGBA")
        else:
            axis = 0 if index in (2,3) else 1
            patch = image.crop((0,2,4,194) if axis == 0 else (4,2,6,194))
            images[key] = patch.convert("RGB").convert("RGBA")
            width = (4 if axis == 0 else 2)/64
            uv = [((near-p[axis])/width, 1-p[2]/height) for p in points]
        mesh.faces[index]=(points,key,uv)
    if name in WALL_POSTS:
        return mesh, "Solid wall end post with source-textured front, rear, ends and caps."
    return mesh,"Solid full-height lattice end post with the original light and shaded timber grain on opposite pairs of faces."
