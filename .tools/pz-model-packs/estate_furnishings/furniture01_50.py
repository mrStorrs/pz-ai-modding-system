"""Build a finite three-tier RF-BE02 shelf from its original packed art."""

import hashlib

from estate_straight_bookcases import build, full_canvas


OWNER = "Estate 39"
NAME = "robin_furniture01_50"
VALUES = (611, 507, 93, 203, 0, 36, 128, 256)
SOURCE_SHA256 = "7ec4cdeed44f7dc7892eedf0e0b33a1e5bf3ee9886d7c8d5791fe6b8981abea0"
PREFIX = "estate_furniture01_50_"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES:
        raise ValueError("Shelf packing values changed")
    if (
        props.get("Facing") != "E"
        or props.get("CustomName") != "Shelves"
        or props.get("GroupName") != "Ro-PZ RF-BE02"
        or props.get("container") != "shelves"
    ):
        raise ValueError("Unexpected shelf source identity or properties")
    source = full_canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original full-canvas source image changed")
    mesh = build(source, images, PREFIX)
    return (
        mesh,
        "Three source-projected wood shelves with a closed backboard and three open bays",
    )
