"""Small surface-local finishes for the objects in scrapyard assemblies."""

from PIL import Image


def worn_finish(images, color, role="paint"):
    rgb = tuple(min(255, (value // 16) * 16 + 8) for value in color)
    key = "junk_" + role + "_" + bytes(rgb).hex()
    if key in images:
        return key
    size = 12
    pixels = []
    for y in range(size):
        for x in range(size):
            grain = ((x * 17 + y * 31 + x * y * 7) % 13) - 6
            if role == "wood":
                grain += (y * 7 % 13) - 6
            elif role == "cloth":
                grain += 3 if (x + y) % 2 else -3
            pixels.append(tuple(max(0, min(255, c + grain)) for c in rgb) + (255,))
    finish = Image.new("RGBA", (size, size))
    finish.putdata(pixels)
    images[key] = finish
    return key
