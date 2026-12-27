#!/usr/bin/env python3
"""Keeps the models of the last release when the new ones differ by a speck only.

Computers of the build service have different processors, and these round the last digit of a corner of a model in different ways: a few bytes in
a whole model, seen by nobody, but the file is another one and every player would download it again (50 MB of models). Here a model that differs from
the released one in so few bytes, and in each of them so little, is replaced by the released one. After steady_imports.py, before the export.
Usage: python3 tools/ci/keep_old.py <.godot/imported> <game.pck of the last release>
"""
import hashlib
import os
import struct
import sys

from steady_imports import unpack

MOST = 200  # bytes in one model
STEP = 4  # how far the last digit may be


def released(path):
    """The files of a pack: {name: (place, size)}."""
    with open(path, "rb") as f:
        head = f.read(40)
        assert head[:4] == b"GDPC", "not a pack"
        base, where = struct.unpack("<2Q", head[24:40])
        f.seek(where)
        out = {}
        for _ in range(struct.unpack("<I", f.read(4))[0]):
            name = f.read(struct.unpack("<I", f.read(4))[0]).rstrip(b"\0").decode()
            place, size = struct.unpack("<2Q", f.read(16))
            f.read(20)
            out[name.removeprefix("res://")] = (base + place, size)
        return out


def speck(a, b):
    """Is the difference so small that it is only rounding?"""
    if len(a) != len(b):
        return False
    count = 0
    for at in range(0, len(a), 4096):
        x, y = a[at:at + 4096], b[at:at + 4096]
        if x == y:
            continue
        for p, q in zip(x, y):
            if p != q:
                count += 1
                if min((p - q) % 256, (q - p) % 256) > STEP or count > MOST:
                    return False
    return True


if __name__ == "__main__":
    folder, pack = sys.argv[1:]
    files = released(pack)
    same = kept = changed = 0
    with open(pack, "rb") as f:
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            place = files.get(".godot/imported/" + name)
            if not name.endswith(".scn") or not place:
                continue
            f.seek(place[0])
            old = f.read(place[1])
            with open(path, "rb") as g:
                new = g.read()
            if new == old:
                same += 1
            elif old[:4] == new[:4] == b"RSCC" and speck(unpack(old), unpack(new)):
                kept += 1
                with open(path, "wb") as g:
                    g.write(old)
                note = path[:-len(".scn")] + ".md5"
                with open(note, encoding="utf-8") as g:
                    lines = g.read().splitlines()
                with open(note, "w", encoding="utf-8") as g:
                    g.write("\n".join('dest_md5="%s"' % hashlib.md5(old).hexdigest() if line.startswith("dest_md5") else line for line in lines) + "\n\n")
            else:
                changed += 1
                print("changed: " + name)
    print("Models of the last release: %d the same, %d kept, %d changed" % (same, kept, changed))
