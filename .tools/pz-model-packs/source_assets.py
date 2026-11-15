#!/usr/bin/env python3
"""Read source tile properties and cropped artwork without changing game assets."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw


def tiledefs(path):
    data = path.read_bytes()
    if data[:4] != b"tdef":
        raise ValueError("tiledef must start with tdef")
    pos = 8

    def integer():
        nonlocal pos
        value = struct.unpack_from("<i", data, pos)[0]
        pos += 4
        return value

    def line():
        nonlocal pos
        end = data.index(b"\n", pos)
        raw = data[pos:end]
        try:
            value = raw.decode("utf-8").strip()
        except UnicodeDecodeError:
            value = raw.decode("cp1252").strip()
        pos = end + 1
        return value

    result = {}
    for _ in range(integer()):
        name, _image = line(), line()
        _w, _h, _number, count = integer(), integer(), integer(), integer()
        for index in range(count):
            props = {}
            for _ in range(integer()):
                key, value = line(), line()
                props[key] = value
            result[f"{name}_{index}"] = props
    if pos != len(data):
        raise ValueError("tiledef has trailing data")
    return result


def texturepack(path, wanted=None):
    data = path.read_bytes()
    if data[:4] == b"PZPK":
        version, count = struct.unpack_from("<ii", data, 4)
        if version not in (0, 1):
            raise ValueError("unsupported PZPK version")
        pos = 12
    else:
        version = 0
        count = struct.unpack_from("<i", data, 0)[0]
        pos = 4

    def integer():
        nonlocal pos
        value = struct.unpack_from("<i", data, pos)[0]
        pos += 4
        return value

    def string():
        nonlocal pos
        size = integer()
        if size < 0:
            raise ValueError("negative pack string length")
        value = data[pos : pos + size].decode()
        pos += size
        return value

    result = {}
    for _ in range(count):
        _page, entries, _alpha = string(), integer(), integer()
        rows = [(string(), [integer() for _ in range(8)]) for _ in range(entries)]
        if version == 1:
            size = integer()
            begin = pos
            pos += size
            end = pos
        else:
            begin = pos
            if data[pos : pos + 8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError("legacy pack is missing PNG signature")
            pos += 8
            while True:
                size = struct.unpack_from(">I", data, pos)[0]
                kind = data[pos + 4 : pos + 8]
                pos += size + 12
                if kind == b"IEND":
                    break
            end = pos
            if data[pos : pos + 4] != b"\xef\xbe\xad\xde":
                raise ValueError("legacy PNG sentinel missing")
            pos += 4
        selected = [
            (name, values) for name, values in rows if wanted is None or name in wanted
        ]
        if selected:
            image = Image.open(io.BytesIO(data[begin:end])).convert("RGBA")
            for name, values in selected:
                x, y, width, height, *_ = values
                result[name] = (values, image.crop((x, y, x + width, y + height)))
    if pos != len(data):
        raise ValueError("texture pack has trailing data")
    return result
