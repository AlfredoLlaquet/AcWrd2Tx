"""Check the same synthetic byte sequences against each installed executable."""
import csv
from hashlib import sha256
from pathlib import Path
from struct import pack_into, unpack_from
import subprocess
import sys

from fixture import TABLE_TEXT, document, large_rows, rows
from layouts import layouts

# The byte positions refer to the compound layout in fixture.py.
WORD = 3 * 512
TABLE = WORD + 4096


def multilingual():
    with Path(__file__).with_name("data").joinpath("languages.tsv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            # Keep the compressed first piece. Replace the second, Unicode piece.
            case = document()
            plain = row["input"]
            encoded = (plain + "\r").encode("utf-16le")
            if len(encoded) > 1024:
                raise ValueError("The text is too long for this example layout.")
            start = WORD + 1024
            case[start:start + 1024] = encoded.ljust(1024, b"\0")
            count = unpack_from("<I", case, TABLE + 9)[0] + len(encoded) // 2
            pack_into("<I", case, WORD + 76, count)
            pack_into("<I", case, TABLE + 13, count)
            yield row["id"], case, 0, "Café\tCatalà\n" + plain + "\n"


def historical():
    # The same word appears with different accent bytes in each code page.
    dos = bytearray(512)
    dos[:6] = bytes.fromhex("31be000000ab")
    pack_into("<IHHH", dos, 14, 134, 2, 3, 3)
    dos[30:35] = b"A.STY"
    dos[116] = 5
    pack_into("<H", dos, 126, 437)
    dos[128:134] = b"caf\x82\r\n"
    yield "DOS", dos, 1, "café\n"

    mac = bytearray(256)
    mac[:4] = bytes.fromhex("fe370023")
    pack_into(">II", mac, 20, 256, 261)
    pack_into(">I", mac, 36, 5)
    yield "Mac", mac + b"caf\x8e\r", 1, "café\n"

    win = bytearray(384)
    pack_into("<HHHH", win, 0, 0xa5db, 45, 0, 0x0409)
    pack_into("<III", win, 24, 384, 390, 390)
    pack_into("<I", win, 52, 6)
    yield "Windows", win + b"caf\xe9\r\n", 1, "café\n"

    case = document()
    word = bytearray(4096)
    pack_into("<HHHH", word, 0, 0xa5dc, 101, 0, 0x0409)
    pack_into("<III", word, 24, 768, 773, 4096)
    pack_into("<I", word, 52, 5)
    word[768:773] = b"caf\xe9\r"
    case[WORD:TABLE] = word
    yield "Word 6", case, 1, "café\n"


def run(program):
    digest = sha256()
    cases = [*historical(), *multilingual(), ("table rows", rows(), 0, TABLE_TEXT),
             ("large table rows", large_rows(), 0, TABLE_TEXT)]
    for label, contents, expected, _ in layouts("The new edition"):
        clean = label.startswith("Compound ") and not label.endswith(" Japanese")
        cases.append((label, contents, 0 if clean else 1, expected))
    for name, contents, status, expected in cases:
        result = subprocess.run([program, "-"], input=contents, capture_output=True, timeout=10)
        if result.returncode != status or result.stdout != expected.encode("utf-8"):
            raise SystemExit(f"{name} returned status {result.returncode} and "
                             f"{len(result.stdout)} bytes. Check the encoding and layout.")
        digest.update(result.stdout)
    print(f"All {len(cases)} portable examples matched. Combined SHA-256 {digest.hexdigest()}")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
