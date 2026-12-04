"""The stave barrel, bound hoops and overhanging olive liner from garden goods 30."""

from math import pi, sqrt, tau
import numpy as np

from model_geometry import Mesh
from source_fit import K, source_canvas
from .pale_planter import filled_field, finish

SIDES = 24
CU, CV = 62.2, 221.8


def make(values, image, materials):
    canvas = source_canvas(values, image)
    red, green, blue, alpha = canvas.transpose(2, 0, 1)
    y, x = np.indices(red.shape)
    wood = (red > green*1.27) & (green > blue*1.19) & (alpha > 155) & (y > 166)
    metal = (blue > green*.92) & (green > red*.83) & (alpha > 160) & (y >= 170)
    cloth = (green > red*.96) & (red > blue*1.025) & (alpha > 140) & (y < 185) & (abs(x-CU) < 36)
    soil = (red > green*1.10) & (green > blue*1.08) & (alpha > 180) & (y >= 157) & (y <= 171) & (abs(x-CU) < 27)
    fields = {key: filled_field(canvas, mask) for key, mask in
              (("stave", wood), ("hoop", metal), ("liner", cloth), ("earth", soil))}
    angles = np.arange(SIDES)*tau/SIDES
    phi = angles + pi/4
    crest = 63.6 + 4.2*np.sin(phi) + .65*np.cos(3*angles+.3) + .45*np.sin(5*angles)
    radius = 32.7 + 1.1*np.cos(7*angles+.93) + .6*np.sin(9*angles-.2)
    bottom = []
    for angle, r in zip(phi, radius):
        column = round(CU+r*np.cos(angle))
        depth = .5*r*abs(np.sin(angle))
        # The back crest is fully exposed above the earth. Register its
        # uneven silhouette to the first opaque cloth texel in each column.
        if np.sin(angle) < 0:
            rim = np.flatnonzero(cloth[:,column] & (alpha[:,column] > 180))
            if len(rim):
                crest[len(bottom)] = np.clip(CV-depth-rim.min(), 58., 69.)
        candidates = np.flatnonzero(cloth[:, column] & (y[:,column] >= CV-71+depth) & (y[:,column] < CV-51+depth))
        bottom.append(CV+depth-candidates.max() if len(candidates) else 58)
    bottom = np.minimum(np.clip(bottom, 53., 62.), crest-4.)
    sections = (
        (27.5, 0., "hoop"), (29., 4.4, "hoop"), (28.7, 4.6, "hoop"),
        (31.7, 10., "stave"), (31.8, 23., "stave"), (32.05, 23., "hoop"),
        (32.1, 28.8, "hoop"), (31.52, 28.8, "hoop"), (31.8, 41.3, "stave"),
        (32.05, 41.3, "hoop"), (32.05, 47., "hoop"), (31.8, 47., "hoop"),
        (31.8, bottom+1.2, "stave"), (radius, bottom, "liner"),
        (radius+.30, crest-2.4, "liner"), (radius-.1, crest, "liner"),
        (radius-3.5, crest+.3, "liner"), (radius-4.7, crest-1.8, "inside"), (26.5, 49., "inside"))
    # Unwrap each band at constant height. The crop's visible half supplies
    # the hidden grain, with full-width staves through both quarter turns.
    width, height = 196, 72
    turn = np.linspace(0, tau, width)
    across = .82*(2/pi)*np.arcsin(np.sin(2*turn+1.2))
    h = np.linspace(0, 69, height)[:,None]
    for side in ("stave", "hoop", "liner", "inside"):
        r = np.interp(h, [0,5,10,30,55,66], [27.5,29.,31.7,31.8,31.8,32.5])
        if side == "inside":
            r = r-4
        u = CU + r*across
        v = CV-h + (-1 if side=="inside" else 1)*.5*r*np.sqrt(1-across**2)
        field = fields["liner" if side=="inside" else side]
        materials["barrel_"+side] = finish(field[np.rint(v).astype(int),np.rint(u).astype(int)])
    mesh = Mesh()
    offset, depth = (CU-64)/128, (CV-224)/64
    cx, cy = depth+offset, depth-offset

    def ring(radius, rise):
        r = np.broadcast_to(radius,(SIDES,))/(64*sqrt(2))
        z = np.broadcast_to(rise,(SIDES,))/K
        return np.stack([cx+r*np.cos(angles), cy+r*np.sin(angles), z],axis=1)

    rings = [ring(r,z) for r,z,_ in sections]
    for i, (_,_,side) in enumerate(sections[1:], 1):
        low, high = rings[i-1], rings[i]
        for j in range(SIDES):
            k = (j+1)%SIDES
            points = (low[j],low[k],high[k],high[j])
            u = (j/SIDES,(j+1)/SIDES,(j+1)/SIDES,j/SIDES)
            uv = [(s, p[2]*K/69) for s,p in zip(u,points)]
            for tri in ((0,1,2),(0,2,3)):
                mesh.face([points[t] for t in tri],"barrel_"+side,[uv[t] for t in tri])
    mesh.face(rings[0][::-1],"barrel_hoop",[(.45,.035)]*SIDES)
    # The original exposes a narrow soil patch. Reuse its mottling at its
    # measured texel size over the recessed surface.
    sy,sx = np.indices((52,52))
    srcx = 62+18*(2/pi)*np.arcsin(np.sin((sx-26+2*np.sin(sy*.23))/16))
    srcy = 165+3.4*(2/pi)*np.arcsin(np.sin((sy+3*np.cos(sx*.19))/3))
    materials["barrel_earth"] = finish(fields["earth"][np.rint(srcy).astype(int),np.rint(srcx).astype(int)])
    mesh.face(rings[-1],"barrel_earth",[(.5+.49*np.cos(t),.5+.49*np.sin(t)) for t in angles])
    # Two dark pegs protrude just beyond the liner in the native sprite.
    peg = canvas[160:162,25:29,:3]
    materials["barrel_peg"] = finish(peg)
    for bearing, rise, length in ((3*pi/4,61.,.414),(-pi/4-.382,58.6,.387)):
        direction = np.array((np.cos(bearing),np.sin(bearing),0))
        hub = np.array((cx,cy,rise/K))
        mesh.segment(hub+.323*direction,hub+length*direction,.012,"barrel_peg",5)
    return mesh, "Dirt barrel with wrapped weathered staves, two iron hoops, a dark foot and folded olive liner"
