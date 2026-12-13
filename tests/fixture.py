"""Construct a small Word 97 binary fixture and its independent expected text.

The compound directory contains a document stream and a table stream. The
first piece is physically last. Unreferenced text between pieces must stay
out of the result. The visible field value and result include no target URL.
"""

from pathlib import Path
from struct import pack, pack_into
import sys

EXPECTED = "Caf\u00e9\tCatal\u00e0\nEspa\u00f1a \u0633\u0644\u0627\u0645 \u05e9\u05dc\u05d5\u05dd \u6771\u4eac \U0001f30e\n"
END, FREE, FAT = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD


def entry(name, kind, start, size, child=FREE, left=FREE):
    record = bytearray(128)
    title = (name + "\x00").encode("utf-16le")
    record[:len(title)] = title
    pack_into("<HBBIII", record, 64, len(title), kind, 1, left, FREE, child)
    pack_into("<IQ", record, 116, start, size)
    return record


def document():
    # MS-CFB version 3. Sectors 0 and 1 hold the FAT and directory.
    header = bytearray(512)
    header[:8] = bytes.fromhex("D0CF11E0A1B11AE1")
    pack_into("<5H", header, 24, 0x3E, 3, 0xFFFE, 9, 6)
    pack_into("<9I", header, 40, 0, 1, 1, 0, 4096, END, 0, END, 0)
    pack_into("<109I", header, 76, 0, *([FREE] * 108))
    fat = pack("<128I", FAT, END, *range(3, 10), END, *range(11, 18), END, *([FREE] * 110))
    directory = (entry("Root Entry", 5, END, 0, child=1)
                 + entry("WordDocument", 2, 2, 4096, left=2)
                 + entry("1Table", 2, 10, 4096) + bytes(128))
    directory[2 * 128 + 67] = 0  # Red leaf in the directory tree.

    # MS-DOC FibBase, FibRgLw97 and the 34th offset/length pair (Clx).
    word = bytearray(4096)
    table = bytearray(4096)
    first = b"Caf\xe9\x07Catal\xe0\r"
    second = ("\x13 HYPERLINK https://example.invalid/ \x14Espa\u00f1a\x15 "
              "\u0633\u0644\u0627\u0645 \u05e9\u05dc\u05d5\u05dd \u6771\u4eac \U0001f30e\r").encode("utf-16le")
    total = len(first) + len(second) // 2
    pack_into("<6H", word, 0, 0xA5EC, 0xC1, 0, 0x409, 0, 0x1204)
    pack_into("<IIH", word, 24, 1024, 3072 + len(first), 14)
    pack_into("<HI", word, 62, 22, len(word))
    pack_into("<I", word, 76, total)
    pack_into("<H", word, 152, 93)
    pack_into("<II", word, 418, 0, 33)
    word[1024:1024 + len(second)] = second
    word[2048:2056] = b"OBSOLETE"
    word[3072:3072 + len(first)] = first
    pack_into("<BIIIIHIHHIH", table, 0, 2, 28, 0, len(first), total,
              0, 0x40000000 + 3072 * 2, 0, 0, 1024, 0)
    return header + fat + directory + word + table


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "example.doc").write_bytes(document())
    (folder / "expected.txt").write_bytes(EXPECTED.encode("utf-8"))
