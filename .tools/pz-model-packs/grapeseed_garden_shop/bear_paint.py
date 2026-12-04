"""Wrap the statue's original paint around each solid cast piece."""

import numpy as np
from PIL import Image

from nearest_pixels import nearest_pixels
from source_fit import project, render


def paint(
    mesh, shell_ranges, values, canvas, materials, swatches, pigment, prefix="bear"
):
    faces = list(mesh.faces)
    for i, (points, _, uv) in enumerate(faces):
        mesh.faces[i] = points, str(i), uv
    _, owner = render(mesh, values, labels=int)
    for shell, members in enumerate(shell_ranges):
        pts = np.array([p for i in members for p in faces[i][0]])
        low = pts.min(axis=0)
        span = np.ptp(pts, axis=0)
        center = low + span / 2
        width = max(12, round(np.pi * (span[0] + span[1]) / 2 * 72))
        height = max(6, round(span[2] * 90))
        fields = {}
        for i in members:
            points, material, _ = faces[i]
            pos = np.array(points)
            theta = np.arctan2(pos[:, 1] - center[1], pos[:, 0] - center[0]) / (
                2 * np.pi
            )
            # Use a periodic gutter so triangles at the azimuth seam interpolate locally.
            theta = (theta + 1) % 1
            if np.ptp(theta) > 0.5:
                theta[theta < 0.5] += 1
            uv = np.stack(
                [theta * width, (1 - (pos[:, 2] - low[2]) / span[2]) * (height - 1)],
                axis=1,
            )
            key = f"{prefix}_{shell}_{material}"
            field = fields.setdefault(key, (material, {}))[1]
            uvs = [
                ((u + 1) / (width + width // 2 + 3), (v + 0.5) / height) for u, v in uv
            ]
            mesh.faces[i] = points, key, uvs
            normals = np.cross(pos[1] - pos[0], pos[2] - pos[0])
            normals /= np.linalg.norm(normals)
            light = 0.79 + 0.21 * max(0, normals @ (0.25, 0.33, 0.91))
            for j in range(1, len(points) - 1):
                a, b, c = uv[[0, j, j + 1]]
                det = np.cross(b - a, c - a)
                if abs(det) < 0.00001:
                    continue
                xs = np.arange(
                    int(np.floor(min(a[0], b[0], c[0]))),
                    int(np.ceil(max(a[0], b[0], c[0]))) + 1,
                )
                ys = np.arange(
                    max(0, int(np.floor(min(a[1], b[1], c[1])))),
                    min(height, int(np.ceil(max(a[1], b[1], c[1]))) + 1),
                )
                u, v = np.meshgrid(xs, ys)
                s = ((u - a[0]) * (c[1] - a[1]) - (v - a[1]) * (c[0] - a[0])) / det
                t = ((b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0])) / det
                ok = (s >= 0) & (t >= 0) & (s + t <= 1)
                screen = np.array([project(p) for p in pos[[0, j, j + 1]]])
                xy = (
                    screen[0]
                    + s[..., None] * (screen[1] - screen[0])
                    + t[..., None] * (screen[2] - screen[0])
                )
                sx, sy = np.moveaxis(xy.astype(int), -1, 0)
                sx = sx.clip(0, owner.shape[1] - 1)
                sy = sy.clip(0, owner.shape[0] - 1)
                ok &= (owner[sy, sx] == i) & (canvas[sy, sx, 3] >= 160)
                for col, row, pixel in zip(u[ok], v[ok], canvas[sy[ok], sx[ok]]):
                    if pigment(material, pixel):
                        field[int(col % width), int(row)] = np.clip(
                            pixel[:3] / light, 0, 255
                        )
        for key, (material, seeds) in fields.items():
            x0, y0, x1, y1 = swatches[material]
            patch = Image.fromarray(canvas[y0:y1, x0:x1, :3].astype(np.uint8))
            patch = patch.resize((width, height), Image.Resampling.BILINEAR)
            base = np.asarray(patch) * 1.13
            base = base * 0.65 + np.median(base, axis=(0, 1)) * 0.35
            if seeds:
                repeated = {
                    (x + k * width, y): rgb
                    for (x, y), rgb in seeds.items()
                    for k in range(3)
                }
                near = np.asarray(
                    nearest_pixels(list(repeated), width * 3, height)
                ).reshape(height, width * 3, 2)[:, width : 2 * width]
                yy, xx = np.indices((height, width))
                distance = np.hypot(near[:, :, 0] - (xx + width), near[:, :, 1] - yy)
                blend = np.exp(-distance / max(1.2, width * 0.052))[:, :, None]
                rgb = np.array(
                    [repeated[tuple(p)] for p in near.reshape(-1, 2)]
                ).reshape(height, width, 3)
                base = rgb * blend + base * (1 - blend)
            pixels = np.take(
                base, np.arange(-1, width + width // 2 + 2) % width, axis=1
            )
            materials[key] = Image.fromarray(
                np.clip(pixels, 0, 255).astype(np.uint8)
            ).convert("RGBA")
