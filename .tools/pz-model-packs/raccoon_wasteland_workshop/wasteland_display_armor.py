"""Source-shaped closed armor pieces and its wood display plinth."""

import math
import sys
from pathlib import Path
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
from model_geometry import Mesh

NAMES = {"shisan_wasteland_116", "shisan_wasteland_117"}
PREFIX = "wasteland_display_armor_"


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _sample(images, name, source, box):
    key = PREFIX + name
    if key not in images:
        art = source["shisan_wasteland_116"][1]
        pixels = [p[:3] for p in art.crop(box).getdata() if p[3] > 220]
        rgb = tuple(round(sum(p[c] for p in pixels) / len(pixels)) for c in range(3))
        if name == "steel":
            rgb = tuple(min(255, round(c * 1.24)) for c in rgb)
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _band(mesh, a, b, rx, ry, color, sides=10):
    mesh.segment(a, b, (rx + ry) / 2, color, sides=sides)
    for point in (a, b):
        mesh.ellipsoid(*point, rx, ry, (rx + ry) / 2, color, sides=sides, rings=4)


def _figure(mesh, silver, shadow, plume, trim):
    # Body underlayer stays visible in the articulation gaps between plates.
    mesh.ellipsoid(0, 0, 1.285, 0.145, 0.095, 0.255, shadow, sides=10, rings=5)
    mesh.ellipsoid(0, -0.003, 1.495, 0.205, 0.125, 0.075, silver, sides=12, rings=5)
    mesh.ellipsoid(0, -0.008, 1.385, 0.15, 0.108, 0.14, silver, sides=12, rings=5)
    # Overlapping articulated waist/fauld plates.
    for z, rx, ry in (
        (1.265, 0.155, 0.11),
        (1.225, 0.145, 0.105),
        (1.185, 0.125, 0.095),
    ):
        mesh.ellipsoid(0, -0.005, z, rx, ry, 0.035, silver, sides=12, rings=4)
    # Back shell provides a real body volume behind the breastplate.
    mesh.ellipsoid(0, 0.068, 1.42, 0.155, 0.075, 0.19, silver, sides=10, rings=5)
    # Neck and closed helmet with brow, face plate and narrow eye opening.
    mesh.ellipsoid(0, -0.005, 1.57, 0.063, 0.06, 0.065, shadow, sides=8, rings=4)
    mesh.ellipsoid(0, -0.012, 1.675, 0.094, 0.088, 0.124, silver, sides=12, rings=6)
    mesh.ellipsoid(0, -0.083, 1.654, 0.065, 0.035, 0.073, trim, sides=10, rings=5)
    mesh.box(-0.046, 0.046, -0.119, -0.109, 1.667, 1.677, shadow)
    mesh.ellipsoid(0, -0.01, 1.789, 0.035, 0.032, 0.024, trim, sides=8, rings=4)
    # A pale swept plume/hair mass trails from the helmet toward the shoulder.
    _band(mesh, (-0.025, 0.045, 1.77), (-0.125, 0.13, 1.55), 0.041, 0.043, plume, 8)
    _band(mesh, (-0.125, 0.13, 1.55), (-0.10, 0.115, 1.43), 0.031, 0.032, plume, 8)
    # Distinct rounded pauldrons and articulated arms; elbow and wrist gaps remain open.
    for s in (-1, 1):
        x = s
        mesh.ellipsoid(
            x * 0.196, 0, 1.505, 0.095, 0.11, 0.073, silver, sides=10, rings=5
        )
        mesh.ellipsoid(
            x * 0.247, -0.006, 1.45, 0.065, 0.078, 0.06, trim, sides=8, rings=4
        )
        shoulder = (x * 0.23, 0, 1.44)
        elbow = (x * 0.265, -0.005, 1.285)
        wrist = (x * 0.25, -0.028, 1.085)
        _band(mesh, shoulder, elbow, 0.048, 0.053, silver, 8)
        mesh.ellipsoid(
            x * 0.267, -0.01, 1.28, 0.054, 0.063, 0.047, trim, sides=8, rings=4
        )
        _band(mesh, (x * 0.267, -0.01, 1.245), wrist, 0.042, 0.046, silver, 8)
        mesh.ellipsoid(
            x * 0.25, -0.042, 1.045, 0.047, 0.046, 0.067, silver, sides=8, rings=4
        )
        # Small flared cuff and closed gauntlet are supported by the forearm.
        mesh.ellipsoid(
            x * 0.25, -0.03, 1.105, 0.05, 0.051, 0.025, trim, sides=8, rings=4
        )
        mesh.ellipsoid(
            x * 0.25, -0.052, 0.99, 0.043, 0.044, 0.047, silver, sides=8, rings=4
        )
    # Separate legs with visible dark inner openings, knee cops and long greaves.
    for s in (-1, 1):
        x = s * 0.09
        mesh.ellipsoid(x, 0, 1.135, 0.072, 0.08, 0.085, silver, sides=9, rings=5)
        mesh.ellipsoid(x, -0.006, 1.00, 0.067, 0.075, 0.09, shadow, sides=9, rings=5)
        mesh.ellipsoid(x, -0.034, 1.005, 0.073, 0.058, 0.068, silver, sides=10, rings=5)
        _band(mesh, (x, 0, 0.985), (x * 0.99, -0.003, 0.73), 0.052, 0.061, silver, 9)
        mesh.ellipsoid(x, -0.012, 0.728, 0.056, 0.063, 0.052, trim, sides=9, rings=4)
        _band(mesh, (x, -0.01, 0.705), (x, -0.022, 0.615), 0.048, 0.052, silver, 8)
        # Sabaton toe projects forward on the pedestal top.
        mesh.ellipsoid(x, -0.067, 0.595, 0.059, 0.108, 0.041, silver, sides=10, rings=5)
        mesh.ellipsoid(x, -0.121, 0.584, 0.047, 0.052, 0.029, trim, sides=8, rings=4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Armor"
        or props.get("GroupName") != "Display"
        or props.get("Facing") not in ("S", "E")
    ):
        raise ValueError("Armor source metadata changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both source orientations are required")
    silver = _sample(images, "steel", source_art, (15, 4, 42, 39))
    wood = _sample(images, "wood", source_art, (4, 109, 41, 143))
    dark = _mat(images, "joint_shadow", (43, 39, 35))
    trim = _mat(images, "polished_edges", (181, 181, 172))
    plume = _mat(images, "pale_plume", (169, 168, 160))
    woodedge = _mat(images, "wood_edge", (87, 42, 20))
    m = Mesh()
    # Four square stepped plinth courses; each is a finite closed shell and grounded.
    m.box(-0.30, 0.30, -0.30, 0.30, 0, 0.055, woodedge)
    m.box(-0.28, 0.28, -0.28, 0.28, 0.055, 0.087, wood)
    m.box(-0.25, 0.25, -0.25, 0.25, 0.087, 0.125, woodedge)
    m.box(-0.232, 0.232, -0.232, 0.232, 0.125, 0.475, wood)
    m.box(-0.25, 0.25, -0.25, 0.25, 0.475, 0.515, woodedge)
    m.box(-0.285, 0.285, -0.285, 0.285, 0.515, 0.555, wood)
    _figure(m, silver, dark, plume, trim)
    # Canonical model front is -Y; E source displays the rotated side view.
    if props["Facing"] == "E":
        m = m.transformed(270)
        shift = -0.07
    else:
        shift = 0.07
    # The source trim anchors differ by facing. Align the serialized projected center
    # without fitting a camera origin; slight XY compression matches the measured art.
    fitted = Mesh()
    for ps, material, uv in m.faces:
        fitted.face(
            [
                (x * 0.86 + shift - 0.085, y * 0.86 - shift - 0.085, max(0, z * 0.955))
                for x, y, z in ps
            ],
            material,
            uv,
        )
    m = fitted.smooth([silver, plume, trim])
    return (
        m,
        "Closed articulated silver plate armor with dark joints, pale swept helmet plume, paired grounded sabatons and six-tier square walnut plinth",
    )
