from PIL import Image
from estate_tabletop.robin_light_28 import make
from model_geometry import Mesh, Atlas
from estate_powered_lamps import LampMesh

def build_page(art, props_of):
    names = [f'robin_light_{i}' for i in range(28, 30)]
    images = {}
    result = {}
    for n in names:
        values, base = art[n]
        ov, overlay = art[n.replace('light_', 'light_on_')]
        frame = Image.new('RGBA', tuple(values[6:8]))
        frame.alpha_composite(base, tuple(values[4:6]))
        frame.alpha_composite(overlay, tuple(ov[4:6]))
        off = {}
        on = {}
        mesh = make('Estate 39', n, props_of(n), values, base, off, art)[0]
        powered = frame.crop((values[4], values[5], values[4] + base.width, values[5] + base.height))
        for key, field in off.items():
            part = key.rsplit('_', 1)[0]
            if not (part.endswith('teal') or part.endswith('channel') or part.endswith('teal_shadow')):
                on[key] = field
                continue
            columns = {}
            for x in range(base.width):
                for y in range(base.height):
                    rr, gg, bb, alpha = base.getpixel((x, y))
                    teal = gg > rr + 28 and bb > rr + 20
                    if part.endswith('channel'):
                        matches = max(rr, gg, bb) - min(rr, gg, bb) <= 12 and 165 <= rr + gg + bb < 345
                    elif part.endswith('shadow'):
                        matches = teal and rr + gg + bb < 375
                    else:
                        matches = teal
                    if alpha >= 128 and matches:
                        columns.setdefault(x, []).append(y)
            assert field.width == max(columns) - min(columns) + 1
            lit = field.copy()
            for u in range(field.width):
                x = min(columns, key=lambda x: abs(x - min(columns) - u))
                ys = columns[x]
                for v in range(4):
                    lit.putpixel((u, v), (*powered.getpixel((x, ys[round(v * (len(ys) - 1) / 3)]))[:3], 255))
            on[key] = lit
        import numpy as np
        overlay_frame = Image.new('RGBA', frame.size)
        overlay_frame.alpha_composite(overlay, tuple(ov[4:6]))
        glow = []
        for x in range(base.width):
            occupied = [y for y in range(base.height) if base.getpixel((x, y))[3] >= 128]
            if not occupied:
                continue
            px = x + values[4]
            py = max(occupied) + values[5]
            pixels = [overlay_frame.getpixel((px, y)) for y in range(py, min(py + 7, frame.height))]
            color = max(pixels, key=lambda c: c[3])
            if color[3] >= 64:
                glow.append((x, color))
        assert glow
        underside = n + '_underside'
        strip = Image.new('RGBA', (base.width, 1))
        for x in range(base.width):
            color = min(glow, key=lambda item: abs(item[0] - x))[1]
            strip.putpixel((x, 0), (*color[:3], 255))
        images[underside] = strip
        images.update(off)
        out = Mesh()
        tags = []
        for i, (points, key, uv) in enumerate(mesh.faces):
            normal = np.cross(np.subtract(points[1], points[0]), np.subtract(points[2], points[0]))
            bottom = 'teal_shadow' in key and normal[2] < -0.99 * np.linalg.norm(normal)
            changed = bottom or off[key].tobytes() != on[key].tobytes()
            for tag in ['[!lit]', '[lit]'] if changed else ['shared']:
                mat = key
                if tag == '[lit]':
                    mat = underside if bottom else key + '_powered'
                    if not bottom:
                        images[mat] = on[key]
                out.face(points, mat, uv, mesh.face_normals.get(i))
                tags.append(tag)
        assert '[lit]' in tags
        result[n] = (out, tags)
    group = []
    for name, (mesh, tags) in result.items():
        ordered = LampMesh()
        for i in sorted(range(len(tags)), key=tags.__getitem__):
            ordered.face(*mesh.faces[i], mesh.face_normals.get(i))
            emissive = tags[i] == '[lit]' and mesh.faces[i][1].endswith('_underside')
            ordered.parts.append((tags[i], 'powered_glass' if emissive else 'atlas'))
        group.append((name, ordered))
    return ('estate-lab-track', Atlas(images, 512), group)
