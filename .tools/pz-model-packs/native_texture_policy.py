"""Apply the same source texture sizing to pack and family exports."""

from PIL import Image

FULL_RESOLUTION_LABELS = (
    "sign",
    "poster",
    "painting",
    "plaque",
    "billboard",
    "blackboard",
    "wallboard",
    "menu board",
    "wall light",
    "neon",
    "casino slots",
    "photo",
)


def size_source_textures(textures, name, trim, properties, description, triangles):
    label = (properties.get("GroupName", "") + " " + properties.get("CustomName", "")).lower()
    detailed_panel = description.startswith(
        ("LiuDing reference carved wood", "LiuDing reference mortuary hatch")
    )
    if (
        tuple(trim[6:]) != (128, 256)
        or detailed_panel
        or triangles <= 8
        or any(word in label for word in FULL_RESOLUTION_LABELS)
    ):
        return
    for key in (name, name + "_opaque"):
        if key in textures:
            image = textures[key]
            textures[key] = image.resize(
                (max(1, image.width // 2), max(1, image.height // 2)),
                Image.Resampling.BOX,
            )
