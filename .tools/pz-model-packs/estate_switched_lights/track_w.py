from PIL import Image
from estate_garden_vessels.robin_light_38 import make, build
from model_geometry import Mesh, Atlas
from estate_powered_lamps import LampMesh

def build_page(art, props_of):
    names = [f'robin_light_{i}' for i in range(38, 40)]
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
        cropped = frame.crop((values[4], values[5], values[4] + base.width, values[5] + base.height))
        lit = build(on, n, cropped)
        assert mesh.faces == lit.faces
        centers = [(27, 49), (45, 41), (63, 32)] if n.endswith('_38') else [(98, 50), (80, 42), (62, 33)]
        images.update(off)
        out = Mesh()
        tags = []
        for i, (points, key, uv) in enumerate(mesh.faces):
            cap = key.endswith('lamp_rim') and len(points) == 10
            changed = cap or off[key].tobytes() != on[key].tobytes()
            for tag in ['[!lit]', '[lit]'] if changed else ['shared']:
                mat = key
                if tag == '[lit]':
                    mat = key + '_powered'
                    images[mat] = on[key]
                    if cap:
                        cx = sum((p[0] for p in points)) / len(points)
                        cy = sum((p[1] for p in points)) / len(points)
                        sx, sy = centers.pop(0)
                        mat = f'{n}_{sx}_lit_lens'
                        images[mat] = frame.crop((sx - 2, sy, sx + 3, sy + 1)).convert('RGB').convert('RGBA')
                        tip = (cx, cy, points[0][2] - 2 / 78.383666)
                        ring = [(cx + 0.77 * (x - cx), cy + 0.77 * (y - cy), z - 1 / 78.383666) for x, y, z in points]
                        for j in range(len(points)):
                            k = (j + 1) % len(points)
                            out.face([points[j], points[k], ring[k], ring[j]], mat)
                            tags.append(tag)
                            out.face([ring[j], ring[k], tip], mat)
                            tags.append(tag)
                        continue
                out.face(points, mat, uv, mesh.face_normals.get(i))
                tags.append(tag)
        assert not centers and '[lit]' in tags
        result[n] = (out, tags)
    group = []
    for name, (mesh, tags) in result.items():
        ordered = LampMesh()
        for i in sorted(range(len(tags)), key=tags.__getitem__):
            ordered.face(*mesh.faces[i], mesh.face_normals.get(i))
            emissive = tags[i] == '[lit]' and mesh.faces[i][1].endswith('_lit_lens')
            ordered.parts.append((tags[i], 'powered_glass' if emissive else 'atlas'))
        group.append((name, ordered))
    return ('estate-track-w', Atlas(images, 512), group)
