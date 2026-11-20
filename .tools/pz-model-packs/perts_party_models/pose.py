"""Source-measured dimension and alignment corrections before cell clipping."""

FITS = {
    "pert_gross_stuff_01_0": ((0.5, 0), (0.885, 1.378, 0.705, 0.0, 0.016, 0.0, 0.1188)),
    "pert_gross_stuff_01_2": (
        (0, 0.5),
        (1.345, 0.893, 0.705, 0.099, 0.0, -0.04095, 0.0),
    ),
    "pert_gross_stuff_01_4": (
        (0.5, 0),
        (0.885, 1.385, 0.705, 0.0, 0.008, 0.0, 0.16965),
    ),
    "pert_gross_stuff_01_6": (
        (0, 0.5),
        (1.272, 0.885, 0.705, 0.115, 0.0, -0.03735, 0.0),
    ),
    "pert_gross_stuff_01_10": (
        (0, 0.5),
        (1.345, 0.885, 0.705, 0.082, 0.0, 0.04455, 0.0),
    ),
    "pert_gross_stuff_01_8": ((0.5, 0), (0.885, 1.36, 0.713, 0.0, 0.008, 0.0, 0.15525)),
    "pert_halloween_02_21": (
        (0, 0),
        (0.901, 1.041, 0.984, 0.008, -0.008, -0.0072, 0.0),
    ),
    "pert_re-phoenix_5_30": ((0, 0.5), (1.18, 0.917, 0.917, 0.065, 0.0, -0.01485, 0.0)),
}


def fit_mesh(mesh, name):
    fit = FITS.get(name)
    if fit is None:
        return
    (px, py), (sx, sy, sz, dx, dy, lean_x, lean_y) = fit

    def transform(x, y, z):
        return (
            px + (x - px) * sx + dx + z * lean_x,
            py + (y - py) * sy + dy + z * lean_y,
            z * sz,
        )

    mesh.faces = [
        ([transform(*point) for point in points], key, uvs)
        for points, key, uvs in mesh.faces
    ]
