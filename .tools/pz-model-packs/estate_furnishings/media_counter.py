"""Two-cell MF-LCT and MF-MCT media counters with source-matched panels."""

from PIL import Image
from estate_straight_bookcases import opaque_nearest_fill
from model_geometry import Mesh

NAMES = {f"robin_furniture01_{i}" for i in (*range(32,40),*range(56,64))}
K = 78.383666
def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    raised = int(name.rsplit("_",1)[1]) >= 56
    X0,X1=(-.450,1.437) if raised else (-.404,1.483)
    Y0,Y1=(-.451,.086) if raised else (-.224,.313)
    MID=(X0+X1)/2
    HEIGHT=(64 if raised else 38)/K
    bottom=.155 if raised else 0.
    front_top=.729 if raised else .396
    rear_y=-Y0 if raised else Y1
    front_knobs=(56,65,122) if raised else (43,52,108)
    rear_bolts=(15,63,73,121) if raised else (24,72,80,130)
    knob_z=.455 if raised else .224
    bolt_z=(.285,.455,.487,.654) if raised else (.116,.349)
    facing = props["Facing"]
    east = facing in ("E", "W")
    turn = facing in ("W", "N")
    cell = max(map(int, props["SpriteGridPos"].split(",")))
    section = 1 - cell if turn else cell
    prefix = ("estate_mf_mct_" if raised else "estate_mf_lct_") + ("ew_" if east else "sn_")

    def art(label, indices):
        key = prefix + label
        if key not in images:
            canvas = Image.new("RGBA", (202, 288))
            for part, idx in enumerate(indices):
                v, im = source_art[f"robin_furniture01_{idx+(24 if raised else 0)}"]
                local = Image.new("RGBA", (128, 256))
                local.alpha_composite(im, tuple(v[4:6]))
                if east:
                    local = local.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
                        local.size,
                        Image.Transform.AFFINE,
                        (1, 0, 2, 0, 1, 0),
                        Image.Resampling.NEAREST,
                    )
                canvas.alpha_composite(local, (64 * part, 32 * part))
            canvas.putalpha(
                canvas.getchannel("A").point(lambda a: 255 if a >= 192 else 0)
            )
            images[key] = opaque_nearest_fill(canvas)
        return key

    front = art("front", (33, 32) if east else (34, 35))
    rear = art("rear", (37, 36) if east else (38, 39))

    def sample(label, key, bounds):
        out = prefix + label
        images[out] = images[key].crop(bounds)
        return out

    dark = sample("chassis", front, (145,209,148,211) if raised else (72,214,74,216))
    pale = sample("door_edge", front, (48,183,51,188) if raised else (61,221,66,224))
    trim = sample("teal_edge",front,(36,161,38,162) if raised else (58,211,60,212))
    metal = sample("hardware",front,(55,189,58,191) if raised else (42,217,44,219))

    def screen(p):
        x, y, z = p
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z

    def flip(p):
        x, y, z = p
        return X0 + X1 - x, (0 if raised else Y0 + Y1) - y, z

    mesh = Mesh()
    lo, hi = (X0, MID) if section == 0 else (MID, X1)

    def box(xa, xb, ya, yb, za, zb, material, observed=None):
        xa = max(xa, lo)
        xb = min(xb, hi)
        if xa >= xb:
            return
        mesh.box(xa, xb, ya, yb, za, zb, material)
        for idx in range(-6, 0):
            pts, _, _ = mesh.faces[idx]
            if (
                observed
                and idx in observed
                and not (idx == -2 and xa == MID or idx == -1 and xb == MID)
            ):
                key, reverse = observed[idx]
                uv = [
                    ((s - 0.5) / 201, (t - 0.5) / 287)
                    for s, t in (screen(flip(p) if reverse else p) for p in pts)
                ]
                mesh.faces[idx] = (pts, key, uv)
            else:
                mesh.faces[idx] = (pts, material, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def panelside(x):
        return Y1 + (x - 64) / 64

    if raised:
        for xx in (X0+.042,X1-.108):
            for yy in (Y0+.036,Y1-.100):
                box(xx,xx+.067,yy,yy+.064,0,bottom,dark)
    # Both face donors are complete two-cell assemblies. Rotation exposes the opposite donor.
    sides = {-4: (rear, True), -3: (front, False), -2: (rear, True), -1: (front, False)}
    box(X0, X1, Y0 + 0.014, Y1 - 0.014, bottom+.018, HEIGHT - 0.035, dark, sides)
    box(
        X0,
        X1,
        Y0,
        Y1,
        HEIGHT - 0.035,
        HEIGHT - 0.003,
        dark,
        {-5: (rear if turn else front, turn), **sides},
    )
    box(X0 + 0.009, X1 - 0.009, Y0, Y1, bottom, bottom+.018, dark, sides)
    for xa, xb in ((X0, X0 + 0.035), (X1 - 0.035, X1)):
        box(xa, xb, Y1 - 0.014, Y1, bottom+.018, HEIGHT - 0.035, dark, {-3: (front, False)})
        box(xa, xb, Y0, Y0 + 0.014, bottom+.018, HEIGHT - 0.035, dark, {-4: (rear, True)})
    for za, zb in ((bottom+.018, bottom+.062), (front_top, HEIGHT - 0.035)):
        box(X0 + 0.035, X1 - 0.035, Y1 - 0.014, Y1, za, zb, trim, {-3: (front, False)})
        box(X0 + 0.035, X1 - 0.035, Y0, Y0 + 0.014, za, zb, trim, {-4: (rear, True)})
    # Remove painted knobs from their donor before mounting the separate hardware.
    keys = []
    for key, centers in ((front, front_knobs), (rear, rear_bolts)):
        clean = key + "_flat"
        im = images[key].copy()
        for s in centers:
            for z in (knob_z,) if key == front else bolt_z:
                y=(Y1 if key==front else rear_y)-.002
                x = y + (s - 64) / 64
                _, py = screen((x, y, z))
                for col in range(s - 3, s + 4):
                    for row in range(round(py) - 4, round(py) + 5):
                        donor = ({56:49,65:73,122:130,15:22,63:56,73:81,121:114}[s] if raised else (s+6 if s<110 else s-6))
                        im.putpixel(
                            (col, row),
                            images[key].getpixel(
                                (donor, round(row + (donor - col) / 2))
                            ),
                        )
        if raised and key==front:
            for hz in (.303,.467,.629):
                mid_x=panelside(100)
                _,py=screen((mid_x,Y1-.002,hz))
                for col in range(92,109):
                    for row in range(round(py+(col-100)*.5)-3,round(py+(col-100)*.5)+4):
                        im.putpixel((col,row),images[key].getpixel((111,round(row+(111-col)/2))))
        images[clean] = im
        keys.append(clean)
    low_panels=(
        (23.4, 47.6, 0.083, 0.375),
        (48.2, 74.6, 0.083, 0.375),
        (76.6, 101.7, 0.083, 0.221),
        (76.6, 101.7, 0.230, 0.375),
        (103.7, 131.2, 0.083, 0.375),
    )
    raised_panels=((36.8,60.7,.223,.704),(62.2,86.9,.223,.704),(89.8,114.8,.223,.380),(89.8,114.8,.390,.542),(89.8,114.8,.552,.704),(117.3,142.9,.223,.704))
    for sl,sr,zb,zt in raised_panels if raised else low_panels:
        box(
            panelside(sl),
            panelside(sr),
            Y1 - 0.014,
            Y1 - 0.002,
            zb,
            zt,
            pale,
            {-3: (keys[0], False)},
        )
    for sl,sr in (((13,66.4),(69,123.6)) if raised else ((21.7,75),(77.4,132.8))):
        xa,xb=rear_y+(sl-64)/64,rear_y+(sr-64)/64
        box(
            X0 + X1 - xb,
            X0 + X1 - xa,
            Y0 + 0.002,
            Y0 + 0.014,
            .223 if raised else .072,
            .713 if raised else .384,
            pale,
            {-4: (keys[1], True)},
        )
    for s in front_knobs:
        x = panelside(s)
        if lo <= x < hi:
            mesh.segment(
                (x, Y1 - 0.002, knob_z), (x, Y1 + 0.022, knob_z), 0.024, metal, 8
            )
    if raised:
        for z in (.303,.467,.629):
            x=panelside(100)
            for delta in (-.071,.071):
                mesh_pts=(x+delta,Y1-.002,z),(x+delta,Y1+.031,z)
                if lo<=x+delta<hi:mesh.segment(*mesh_pts,.011,metal,7)
            if lo<=x<hi:mesh.segment((x-.071,Y1+.031,z),(x+.071,Y1+.031,z),.015,metal,8)
    for s in rear_bolts:
        x=X0+X1-(rear_y+(s-64)/64)
        for z in bolt_z:
            if lo <= x < hi:
                mesh.segment((x, Y0 + 0.002, z), (x, Y0 - 0.004, z), 0.012, metal, 8)
    for j in range(20):
        x = X0 + 0.056 + j * 0.093
        box(
            x,
            x + 0.014,
            Y0 + 0.016,
            Y1 - 0.016,
            HEIGHT - 0.003,
            HEIGHT,
            dark,
            {-5: (rear if turn else front, turn)},
        )
    # Both end grilles have relief and share the observed finish of the outward-facing end.
    for at_end, near, far in (
        (section == 0, X0 - 0.004, X0),
        (section == 1, X1, X1 + 0.004),
    ):
        if at_end:
            for j in range(12):
                yy = Y0 + 0.021 + j * 0.042
                box_args = (near, far, yy, yy + 0.009,bottom+.071,(.482 if raised else .397))
                mesh.box(*box_args, dark)
                idx = -2 if section == 0 else -1
                pts, _, _ = mesh.faces[idx]
                mesh.faces[idx] = (
                    pts,
                    rear if section == 0 else front,
                    [
                        ((s - 0.5) / 201, (t - 0.5) / 287)
                        for s, t in (
                            screen(flip(p) if section == 0 else p) for p in pts
                        )
                    ],
                )
    result = Mesh()
    for pts, key, uv in mesh.faces:
        if turn:
            pts = [flip(p) for p in pts]
        pts = [(x - cell, y, z) for x, y, z in pts]
        if east:
            pts = [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in pts[::-1]]
            uv = uv[::-1]
        result.face(pts, key, uv)
    return (
        result,
        "Raised two-cell counter on four legs with three drawers, mounted bar pulls and a ribbed top." if raised else "Low two-cell media counter with a ribbed top, inset doors and drawers, fastened rear panels and slatted ends.",
    )
