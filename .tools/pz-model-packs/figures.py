"""Solid static Halloween display figures, without NPC or animation logic."""

from model_geometry import Mesh, COLORS
from authored_models import project_front
from PIL import Image


def make(owner, name, props, values, image, solid):
    if owner != "PertsPartyTiles" or not name.startswith("pert_halloween_02_"):
        return None
    m = Mesh()
    group = props.get("GroupName")
    label = props.get("CustomName")
    if group == "Skeleton" and label == "Abe":
        m.frustum(0, 0, 0.61, 0.14, 0.19, 0.40, "black", 8)
        m.ellipsoid(0, 0, 1.15, 0.105, 0.095, 0.13, "beard", 8, 3)
        m.frustum(0, 0, 1.28, 0.17, 0.17, 0.025, "black", 12)
        m.frustum(0, 0, 1.305, 0.115, 0.105, 0.25, "black", 12)
        for x in (-0.105, 0.105):
            m.segment((x, 0, 0.67), (x, 0.31, 0.45), 0.055, "black", 6)
            m.segment((x, 0.31, 0.45), (x, 0.36, 0.08), 0.048, "black", 6)
            m.ellipsoid(x, 0.42, 0.07, 0.065, 0.12, 0.05, "black", 8, 3)
            side = -1 if x < 0 else 1
            m.segment(
                (side * 0.17, 0, 0.97), (side * 0.24, 0.11, 0.73), 0.045, "black", 6
            )
            m.segment(
                (side * 0.24, 0.11, 0.73), (side * 0.13, 0.33, 0.59), 0.03, "black", 6
            )
            m.ellipsoid(side * 0.13, 0.33, 0.59, 0.035, 0.05, 0.025, "beard", 6, 2)
        m.box(-0.16, 0.16, -0.12, 0.12, 0.53, 0.60, "black")
        m.face([(-0.08, 0.155, 1.0), (0, 0.17, 0.79), (0.08, 0.155, 1.0)], "white")
    elif group == "Ghost" and label == "Lloyd":
        m.frustum(0, 0, 0.80, 0.14, 0.19, 0.50, "maroon", 8)
        m.ellipsoid(0, 0, 1.47, 0.105, 0.10, 0.14, "skin", 8, 3)
        m.ellipsoid(0, -0.025, 1.56, 0.11, 0.10, 0.07, "darkwood", 8, 3)
        for x in (-0.09, 0.09):
            m.segment((x, 0, 0.83), (x, 0.02, 0.12), 0.06, "darkmetal", 8)
            m.ellipsoid(x, 0.08, 0.07, 0.07, 0.14, 0.05, "black", 8, 3)
            side = -1 if x < 0 else 1
            m.segment(
                (side * 0.18, 0, 1.22), (side * 0.22, 0.02, 0.92), 0.05, "maroon", 8
            )
            m.segment(
                (side * 0.22, 0.02, 0.92), (side * 0.20, 0.07, 0.77), 0.035, "maroon", 8
            )
            m.ellipsoid(side * 0.20, 0.07, 0.75, 0.035, 0.03, 0.06, "skin", 6, 2)
        m.face([(-0.065, 0.16, 1.28), (0, 0.17, 1.07), (0.065, 0.16, 1.28)], "white")
    elif label == "Meat-man":
        m.segment((0, 0, 0.80), (0, 0, 1.42), 0.045, "red", 8)
        m.ellipsoid(0, 0, 1.61, 0.085, 0.08, 0.11, "beard", 8, 3)
        for z in (1.05, 1.15, 1.25, 1.35):
            m.torus(0, 0, z, 0.105, 0.012, "beard", 8, 4)
        for side in (-1, 1):
            for a, b in [
                ((side * 0.1, 0, 1.38), (side * 0.26, 0, 1.72)),
                ((side * 0.26, 0, 1.72), (side * 0.23, 0.02, 1.97)),
                ((side * 0.07, 0, 0.86), (side * 0.11, 0.02, 0.48)),
                ((side * 0.11, 0.02, 0.48), (side * 0.15, 0.04, 0.08)),
            ]:
                m.segment(a, b, 0.022, "beard", 6)
            m.ellipsoid(side * 0.23, 0.02, 1.99, 0.03, 0.035, 0.05, "red", 6, 2)
            m.ellipsoid(side * 0.15, 0.09, 0.06, 0.04, 0.09, 0.035, "red", 6, 2)
    else:
        return None
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    if group == "Ghost":
        alpha = image.getchannel("A").getextrema()[1]
        faces = []
        for ps, material, uv in m.faces:
            key = "ghost_" + material
            solid.setdefault(
                key, Image.new("RGBA", (8, 8), COLORS[material] + (alpha,))
            )
            faces.append((ps, key, uv))
        m.faces = faces
        return m.transformed(degrees), "translucent solid static display figure"
    return (
        project_front(m.transformed(degrees), name, values, image, solid),
        "solid static display figure",
    )
