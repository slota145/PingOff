#!/usr/bin/env python3
"""Makes the imported models the same in every build, and smaller, so that an update inside the game carries only what has really changed.

The engine gives every node of an imported model a random number (node_ids) at each import, so untouched models came out different every time and
a player had to download all of them again. Here the numbers follow from the name of the file, and the file is packed again in bigger blocks.
Runs between --import and the export (tools/build.sh). The packer has a fixed version: another one could give other bytes.
Usage: python3 tools/ci/steady_imports.py <.godot/imported>
"""
import hashlib
import multiprocessing
import os
import struct
import sys

import zstandard

ZSTD = 2
BLOCK = 128 * 1024
LEVEL = 19
KEY = b"\x09\x00\x00\x00node_ids\x00"
INTS = 32  # VARIANT_PACKED_INT32_ARRAY in binary resources


def unpack(data):
    mode, block, total = struct.unpack("<3I", data[4:16])
    assert mode == ZSTD, "not zstd"
    count = total // block + 1
    sizes = struct.unpack("<%dI" % count, data[16:16 + 4 * count])
    at, out = 16 + 4 * count, []
    for size in sizes:
        out.append(zstandard.ZstdDecompressor().decompress(data[at:at + size], max_output_size=block))
        at += size
    out = b"".join(out)
    assert len(out) == total and data[at:] == b"RSCC", "unknown format"
    return out


def pack(plain):
    count = len(plain) // BLOCK + 1
    packer = zstandard.ZstdCompressor(level=LEVEL, write_checksum=False, write_content_size=True)
    parts = [packer.compress(plain[i * BLOCK:(i + 1) * BLOCK]) for i in range(count)]
    return b"RSCC" + struct.pack("<3I", ZSTD, BLOCK, len(plain)) + struct.pack("<%dI" % count, *map(len, parts)) + b"".join(parts) + b"RSCC"


def steady(plain, name):
    """Numbers of nodes: from the name of the file and their order. 0 (no number) stays."""
    out, at = bytearray(plain), plain.find(KEY)
    while at >= 0:
        kind, count = struct.unpack("<2I", plain[at + len(KEY):at + len(KEY) + 8])
        if kind == INTS:
            for i in range(count):
                there = at + len(KEY) + 8 + 4 * i
                if out[there:there + 4] != b"\0\0\0\0":
                    number = int.from_bytes(hashlib.md5(b"%s %d" % (name.encode(), i)).digest()[:4], "little") & 0x7FFFFFFF
                    out[there:there + 4] = struct.pack("<I", number or 1)
        at = plain.find(KEY, at + 1)
    return bytes(out)


def work(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"RSCC":
        return len(data), len(data)
    new = pack(steady(unpack(data), os.path.basename(path)))
    if new != data:
        with open(path, "wb") as f:
            f.write(new)
        # the editor imports a file again when it is not what this note says
        note = path[:-len(".scn")] + ".md5"
        with open(note, encoding="utf-8") as f:
            lines = f.read().splitlines()
        lines = ['dest_md5="%s"' % hashlib.md5(new).hexdigest() if line.startswith("dest_md5") else line for line in lines]
        with open(note, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n\n")
    return len(data), len(new)


if __name__ == "__main__":
    folder = sys.argv[1]
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".scn"))
    with multiprocessing.Pool() as pool:
        sizes = pool.map(work, files, 4)
    print("Steady models: %d files, %.1f MB -> %.1f MB" % (len(files), sum(s[0] for s in sizes) / 1e6, sum(s[1] for s in sizes) / 1e6))
