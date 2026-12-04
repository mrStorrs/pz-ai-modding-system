"""Measured timber pickets, rails and corner posts from the Grapeseed fence sheet."""

import numpy as np
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from source_fit import K, project, render, source_canvas, source_silhouette

NAMES = tuple(f"grapeseed_fences_01_{i}" for i in range(8))


def runs(mask):
    indices = np.flatnonzero(mask)
    return [(part[0], part[-1]) for part in np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1) if part.size]


def framework(mask):
    mesh = Mesh()
    uprights = runs(mask.sum(axis=0) > 55)
    left, right = max(uprights, key=lambda span: span[1] - span[0])
    post_u = (left + right + 1) / 2
    mounts = {}
    for left, right in uprights:
        u = (left + right + 1) / 2
        width = (right - left + 1) / 64
        direction = 1 if u < post_u else -1
        if u == post_u:
            dx = dy = width / 2
        else:
            dx, dy = (0.034, width - 0.034) if direction == 1 else (width - 0.034, 0.034)
        ys = np.where(mask[:, left:right+1])[0]
        ground_v = ys.max() + 0.76 - 16 * width
        height = (ys.max() - ys.min() + 0.52 - 32 * width) / K
        x = (u - 64) / 128 + (ground_v - 224) / 64
        y = (ground_v - 224) / 64 - (u - 64) / 128
        mesh.box(x-dx/2, x+dx/2, y-dy/2, y+dy/2, 0, height, "timber")
        if u != post_u:
            mounts.setdefault(direction, []).append(x if direction == 1 else y)

    for direction, centers in mounts.items():
        fixed = min(centers) + 0.025
        outer_pixels = np.flatnonzero(mask.any(axis=0))
        outer = outer_pixels[0] if direction == 1 else outer_pixels[-1] + 1

        def along(u):
            return fixed + (64 - u) * direction / 64

        # Rails continue into the next tile's post, including across a corner or end cap.
        near = along(post_u) - 0.03
        far = max(0.542, along(outer + direction * 0.6))
        sample = int((post_u + outer) / 2)
        while mask[:, sample].sum() > 30:
            sample += 1
        rails = runs(mask[:, sample])
        if len(rails) != 2:
            raise ValueError("Expected two exposed fence rails between the pickets")
        ground_v = 224 + 32 * (fixed + along(sample + 0.5))
        for top, bottom in rails:
            low = (ground_v - bottom + 0.5) / K
            high = (ground_v - top - 1.1) / K
            bounds = (fixed-0.016, fixed+0.016, near, far)
            if direction == -1:
                bounds = (*bounds[2:], *bounds[:2])
            mesh.box(*bounds, low, high, "timber")
    return mesh


def finish(mesh, name, values, image, images):
    for i, (points, _, uv) in enumerate(mesh.faces):
        mesh.faces[i] = points, str(i), uv
    _, owners = render(mesh, values, labels=int)
    canvas = source_canvas(values, image)
    opaque = canvas[:, :, 3] >= 170
    # Each timber has one visible face per axis. Reflect its grain onto the opposing face.
    for first in range(0, len(mesh.faces), 6):
        faces = mesh.faces[first:first+6]
        points = np.array([p for vertices, _, _ in faces for p in vertices])
        center = (points.max(axis=0) + points.min(axis=0)) / 2
        for hidden, visible, axis in ((0,1,2), (2,3,1), (4,5,0)):
            samples = (owners == first + visible) & opaque
            if not samples.any():
                samples = np.isin(owners, [first+1, first+3, first+5]) & opaque
            ys, xs = np.where(samples)
            left, top = xs.min(), ys.min()
            width, height = int(xs.max()-left+1), int(ys.max()-top+1)
            seeds = list(zip((xs-left).tolist(), (ys-top).tolist()))
            nearest = np.asarray(nearest_pixels(seeds, width, height))
            rgb = canvas[top+nearest[:,1], left+nearest[:,0], :3]
            key = f"{name}_{first}_{visible}"
            pixels = np.clip(rgb * 1.12, 0, 255).astype(np.uint8).reshape(height, width, 3)
            images[key] = Image.fromarray(pixels).convert("RGBA")
            for index in (visible, hidden):
                vertices = faces[index][0]
                projected = np.array(vertices)
                if index == hidden:
                    projected[:, axis] = 2 * center[axis] - projected[:, axis]
                uv = [(np.clip((u-left-0.5)/max(1,width-1),0,1),
                       np.clip((v-top-0.5)/max(1,height-1),0,1)) for u,v in map(project, projected)]
                mesh.faces[first+index] = vertices, key, uv


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "42Grapeseed" or name not in NAMES:
        raise ValueError(f"Unexpected Grapeseed picket section: {name}")
    index = NAMES.index(name)
    mesh = framework(source_silhouette(values, image))
    finish(mesh, name, values, image, images)
    finish_name = "Brown stained" if index < 4 else "Gray weathered"
    part = ("west picket section", "north picket section", "joined picket corner", "end post")[index % 4]
    return mesh, f"{finish_name} timber {part} with original wood grain"
