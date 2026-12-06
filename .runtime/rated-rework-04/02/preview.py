"""Render each exported OBJ and reassemble the exported pieces for seam review."""

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from build import HERE, NAMES, PLACEMENT, ROOT, references

CATALOG = ROOT / ".runtime/all-model-family-review"
sys.path.insert(0, str(CATALOG))
import previews


def render(obj, angle, width, height, reference=None, scale=1, factor=1):
    texture = previews.texture(previews.atlas(obj))
    views = np.empty((4, height, width, 3), np.uint8)
    views[:] = (43, 49, 55)
    limit = 1000
    if reference:
        limit = (
            min(
                (width - 18) * factor / reference.width,
                (height - 18) * factor / reference.height,
            )
            * scale
        )
    zoom = previews.native(
        os.fsencode(obj),
        angle,
        texture.ctypes.data,
        texture.shape[1],
        texture.shape[0],
        views.ctypes.data,
        width,
        height,
        limit,
    )
    if zoom <= 0:
        raise ValueError((obj, angle, zoom))
    panels = []
    if reference:
        ref_size = tuple(
            max(1, round(p * zoom / scale / factor)) for p in reference.size
        )
        ref = reference.resize(ref_size, Image.Resampling.NEAREST)
        panel = Image.new("RGB", (width, height), (43, 49, 55))
        panel.paste(ref, ((width - ref.width) // 2, (height - ref.height) // 2), ref)
        panels.append(panel)
    for array in views:
        if np.count_nonzero(np.any(array != (43, 49, 55), axis=2)) < 50:
            raise ValueError(f"Empty preview of {obj} at {angle}")
        panels.append(Image.fromarray(array))
    strip = Image.new("RGB", (width * len(panels), height))
    for index, panel in enumerate(panels):
        strip.paste(panel, (index * width, 0))
    return strip


def assembly(indices, output, files):
    lines = ["mtllib placeables.mtl", "usemtl atlas"]
    vertex_offset = uv_offset = 0
    for index in indices:
        _, gx, gy = PLACEMENT[index]
        nv = nt = 0
        for line in files[NAMES[index]].read_text().splitlines():
            if line.startswith("v "):
                x, y, z = map(float, line.split()[1:4])
                lines.append(f"v {x + gx:.7f} {y + gy:.7f} {z:.7f}")
                nv += 1
            elif line.startswith("vt "):
                lines.append(line)
                nt += 1
            elif line.startswith("f "):
                pairs = [token.split("/") for token in line.split()[1:]]
                lines.append(
                    "f "
                    + " ".join(
                        f"{int(pair[0]) + vertex_offset}/{int(pair[1]) + uv_offset}"
                        for pair in pairs
                    )
                )
        vertex_offset += nv
        uv_offset += nt
    output.write_text("\n".join(lines) + "\n")


def compare():
    new = HERE / "new"
    new.mkdir(exist_ok=True)
    jobs = {
        job[-1]: job
        for job in json.loads((CATALOG / "jobs.json").read_text())
        if job[-1] in NAMES and job[-2] == "cjsRaccoonCity3DModels"
    }
    files = {name: HERE / "assets" / (name + ".obj") for name in NAMES}
    sheet = Image.new("RGB", (1125, 4 * 529), (43, 49, 55))
    labels = ImageDraw.Draw(sheet)
    for index, name in enumerate(NAMES):
        _, angle, scale, ref, factor, pack, _ = jobs[name]
        with Image.open(ROOT / ref) as source:
            strip = render(
                files[name], angle, 180, 200, source.convert("RGBA"), scale, factor
            )
        strip.save(new / (name + ".webp"), format="WEBP", quality=89, method=0)
        before = Image.open(CATALOG / "images" / pack / (name + ".webp"))
        y = index * 529
        labels.text(
            (8, y + 4), f"{name}    source / prior at 0°, 90°, 180°, 270°", fill="white"
        )
        labels.text(
            (8, y + 267),
            f"{name}    source / replacement at 0°, 90°, 180°, 270°",
            fill="white",
        )
        sheet.paste(before.resize((1125, 250), Image.Resampling.NEAREST), (0, y + 15))
        with Image.open(new / (name + ".webp")) as exported:
            sheet.paste(
                exported.resize((1125, 250), Image.Resampling.NEAREST), (0, y + 278)
            )
    sheet.save(HERE / "comparison.png")

    inspection = Image.new("RGB", (1440, 1470), (43, 49, 55))
    labels = ImageDraw.Draw(inspection)
    art = references()
    for ix, indices in enumerate(((0, 1), (2, 3))):
        obj = HERE / "assets" / f"assembly-{ix}.obj"
        assembly(indices, obj, files)
        # Use actual tile positions, ordering the near tile last for source occlusion.
        combined = Image.new("RGBA", (264, 330))
        for index in sorted(indices, key=lambda i: sum(PLACEMENT[i][1:])):
            _, gx, gy = PLACEMENT[index]
            values, image = art[NAMES[index]]
            combined.alpha_composite(
                image, (values[4] + 64 + 64 * (gx - gy), values[5] + 32 * (gx + gy))
            )
        combined = combined.crop(combined.getbbox())
        top = 735 * ix
        labels.text(
            (10, top + 5),
            f"Facing {'E' if ix else 'S'}    source / assembled exported tiles at pack angles",
            fill="white",
        )
        inspection.paste(render(obj, 0, 288, 350, combined), (0, top + 22))
        labels.text(
            (10, top + 375),
            "Assembled quarter turns at 45° offsets for straight-on faces and ends",
            fill="white",
        )
        inspection.paste(render(obj, 45, 360, 343), (0, top + 392))
    inspection.save(HERE / "assembled-review.png")


if __name__ == "__main__":
    compare()
