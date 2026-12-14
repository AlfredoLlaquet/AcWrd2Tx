"""Generate small documents with independently chosen text and save histories.

Run with a path to the executable. Every intact file has a known answer.
A second pass removes required bytes. A third limits the output by one byte.
"""

import argparse
from collections import Counter
from pathlib import Path
import random
from struct import pack, pack_into
import subprocess
import sys

from check_cli import linux_limits
from fixture import document

WORD = 3 * 512
TABLE = WORD + 4096


def macintosh(body, version, edited):
    if version == 1:
        data = bytearray(512)
        data[:6] = bytes.fromhex("fe320000ab00")
        pack_into(">IH", data, 14, 128 + len(body), 3)
        pack_into(">H", data, 28, 4)
        data[128:128+len(body)] = body
        pack_into(">II", data, 256, 128, 128 + len(body))
        data[383] = 1
        return data
    data = bytearray(256)
    if version == 3:
        data[:4] = bytes.fromhex("fe340000")
        start, end, size, edits, flag = 120, 14, 124, 114, 1
    else:
        data[:4] = bytes([0xfe, 0x37, 0, 28 if version == 4 else 35])
        start, end, size, edits, flag = 20, 24, 36, 172, 0x2000
    pack_into(">I", data, start, 256)
    pack_into(">I", data, size, len(body))
    if not edited:
        pack_into(">I", data, end, 256 + len(body))
        return data + body
    # The first word was added last. Obsolete material has no current position.
    split = len(body) // 2
    data.extend(body[split:] + b"Removed paragraph.\r")
    pack_into(">I", data, end, len(data))
    offset = len(data)
    data.extend(body[:split])
    pack_into(">H", data, 10, flag)
    pack_into(">IH", data, edits, len(data), 31)
    pos = len(data)
    data.extend(bytes(31))
    pack_into(">BHIIIHIHHIH", data, pos, 2, 28, 0, split, len(body), 0, offset, 0, 0, 256, 0)
    return data


def compound(body, revision, edited, japanese=False):
    data = document()
    if revision < 193:
        width = 2 if japanese else 1
        if japanese:
            body = b"".join(bytes((byte, 0)) for byte in body) + b"\xa0\x82\r\x00"
        word = bytearray(4096)
        pack_into("<HHHH", word, 0, 0xa697 if japanese else 0xa5dc, revision, 0, 0x0409)
        pack_into("<H", word, 10, (0x1000 if japanese else 0) | (4 if edited else 0))
        if japanese:
            pack_into("<II", word, 208, 700, 10)
            word[700:710] = bytes([10, 0, 7, 0, 0, 0, 128, 0, 70, 0])
        count = len(body) // width
        pack_into("<I", word, 52, count)
        pack_into("<III", word, 24, 768, 768 + len(body), len(word))
        if edited:
            split = count // 2
            word[768:768+len(body)] = body[split*width:] + b"!" * (split*width)
            word[1024:1024+split*width] = body[:split*width]
            pack_into("<II", word, 352, 1536, 33)
            pack_into("<BIIIIHIHHIH", word, 1536, 2, 28, 0, split, count, 0, 1024, 0, 0, 768, 0)
        else:
            word[768:768+len(body)] = body
        data[WORD:TABLE] = word
        return data
    # Match the extension and number of pairs for each later binary layout.
    pairs, extra = {193: (93, 0), 217: (108, 2), 257: (136, 2),
                    268: (164, 2), 274: (183, 5)}[revision]
    pack_into("<H", data, WORD + 152, pairs)
    if extra:
        pack_into("<HH", data, WORD + 154 + 8*pairs, extra, revision)
    split = len(body) // 2
    data[WORD + 3072:WORD + 3072 + split] = body[:split]
    units = body[split:].decode("ascii").encode("utf-16le")
    data[WORD + 2048:WORD + 2048 + len(units)] = units
    pack_into("<II", data, WORD + 24, 2048, 3072 + split)
    pack_into("<I", data, WORD + 76, len(body))
    pack_into("<BIIIIHIHHIH", data, TABLE, 2, 28, 0, split, len(body),
              0, 0x40001800, 0, 0, 2048, 0)
    return data


def xenix(plain):
    # A final paragraph can lack its own CR/LF pair. The last paragraph run
    # then covers one logical character past the end of the stored text.
    size = 128 + len(plain)
    data = bytearray(768)
    data[:6] = bytes.fromhex("31be000000ab")
    pack_into("<I6H", data, 14, size, 3, 4, 4, 5, 5, 5)
    data[30:40] = b"normal.stx"
    data[98:101] = b"tty"
    pack_into("<HH", data, 106, 6, 64)
    pack_into("<HBB5H", data, 114, 0, 5, 1, 4, 4, 0, 5, 8859)
    data[128:size] = plain
    for page, end in [(2, size), (3, size + 1)]:
        pack_into("<IIH", data, 128 * page, 128, end, 65535)
        data[128 * page + 127] = 1
    return data


def windows_edit(plain, version):
    # The visible text begins with a field result from the last edit.
    split = len(plain) // 2
    tail = plain[split:] + b"\r\n"
    data = bytearray(384) + b"Removed. " + tail
    header = (0xa59b, 33, 0, 2) if version == 33 else (0xa5db, 45, 0x402f, 0x0409)
    pack_into("<HHHH", data, 0, *header)
    data[10] = 0x24
    original_end = len(data)
    opening = b"\x13code\x14" + plain[:split] + b"\x15"
    data.extend(opening)
    at = len(data)
    data.extend(pack("<BHHBH", 1, 2, 0, 2, 28))
    data.extend(pack("<III", 0, len(opening), len(opening) + len(tail)))
    for offset in (original_end, 393):
        data.extend(pack("<HIH", 0x200, offset, 0))
    pack_into("<III", data, 24, 384, original_end, len(data))
    pack_into("<I", data, 52, len(opening) + len(tail))
    pack_into("<IH", data, 0x112 if version == 33 else 0x11e, at, len(data) - at)
    return data


def os2(plain):
    body = plain + b"\r\n"
    macro = b"Not part of this document.\r\n"
    data = bytearray(384) + body + macro + b"\r\n"
    pack_into("<7H", data, 0, 0xa59c, 33, 0x2040, 2, 0, 1, 25)
    pack_into("<III", data, 24, 384, len(data), len(data))
    pack_into("<IIII", data, 52, len(body), 0, 0, len(macro))
    return data


def glossary(plain, on_os2):
    # The glossary and its annotation have their own header and final positions.
    data = bytearray(512)
    body = plain + b"\r\n"
    data[384:384 + len(body)] = body
    pack_into("<7H", data, 0, 0xa59c if on_os2 else 0xa59b, 33,
              0x2040 if on_os2 else 0, 2, 1, 1, 25)
    pack_into("<II", data, 24, 384, 384 + len(body))
    pack_into("<I", data, 52, len(body))
    data.extend(data[:384])
    pack_into("<HH", data, 520, 0, 2)
    entries = b"Unrelated entry.\r\n"
    notes = b"\r\n" if on_os2 else b"Editorial note.\r\n"
    data.extend(entries + notes + b"\r\n")
    end = len(data)
    data.extend(pack("<III", 0, len(entries) - 2, end - 896))
    pack_into("<I", data, 32, len(data))
    pack_into("<III", data, 536, 896, end, len(data))
    pack_into("<I", data, 564, len(entries))
    pack_into("<I", data, 580, len(notes))
    pack_into("<IH", data, 660, end, 12)
    return data


def long_macintosh(body):
    data = bytearray(2560)
    data[:4] = bytes.fromhex("fe370023")
    data[13] = 25
    # The symbol font changes qG into the two Greek letters theta and gamma.
    raw = b"qG" + body
    end = 512 + len(raw)
    pack_into(">II", data, 20, 512, end)
    pack_into(">I", data, 36, len(raw))
    pack_into(">HH", data, 184, 2, 1)
    data[512:end] = raw
    for page, start, stop in [(2, 512, 514), (3, 514, end), (4, 512, end)]:
        pack_into(">II", data, page * 512, start, stop)
        data[(page + 1) * 512 - 1] = 1
    data[1032] = 30
    data[1084:1089] = bytes([4, 0, 0x10, 0, 1])
    for field, page in [(118, 2), (124, 4)]:
        pack_into(">IH", data, field, len(data), 10)
        data.extend(pack(">IIH", 512, end, page))
    font = b"\0\x01\0\0\0\x01\x06Symbol"
    pack_into(">IH", data, 194, len(data), len(font))
    data.extend(font)
    return data


def chinese(plain):
    data = compound(plain, 101, False, True)
    pack_into("<H", data, WORD, 0xa699)
    data[WORD + 706] = 136
    data[WORD + 768:WORD + 770] = b"\xa4\xa4"
    data[WORD + 770:WORD + 772] = b"\xe5\xa4"
    data[WORD + 772:WORD + 774] = b"\xe6\xf9"
    at = WORD + 768 + 2 * len(plain)
    data[at:at + 2] = b"A\0"
    return data


def layouts(phrase):
    plain = phrase.encode("ascii")
    expected = phrase + "\n"
    body = plain + b"\r"
    for version in (0, 5):
        data = bytearray(512)
        data[:6] = bytes.fromhex("31be000000ab")
        pack_into("<IHHH", data, 14, 129 + len(body), 2, 3, 3)
        data[30:35] = b"A.STY"
        data[116] = version
        pack_into("<H", data, 126, 437 if version else 0)
        data[128:129 + len(body)] = body + b"\n"
        yield f"DOS {version}", data, expected, 128
    for version in (4, 7):
        data = xenix(body + b"\n")
        data[30:40] = b"A.STY" + bytes(5)
        data[116] = version
        pack_into("<H", data, 126, 437)
        yield f"DOS {version}", data, expected, 128
    data = xenix(body + b"\n")
    data[30:128] = bytes(98)
    data[28] = 6
    data[96:101] = b"PLAIN"
    yield "DOS printer name", data, expected, 128
    for version, page in [(5, 437), (7, 850)]:
        data = xenix(body + b"\n")
        data[30:40] = b"BRIEF.DFV\0"
        data[116] = version
        pack_into("<H", data, 126, page)
        yield f"German DOS {version}", data, expected, 128
    yield "Windows glossary", glossary(plain, False), expected, 384
    yield "OS/2 glossary", glossary(plain, True), expected, 384
    yield "SCO Xenix", xenix(plain), phrase, 128
    yield "Word for OS/2", os2(plain), expected, 384
    for signature, version in ((0xa59b, 33), (0xa5db, 45)):
        data = bytearray(384) + body + b"\n"
        pack_into("<HHHH", data, 0, signature, version, 0, 0x0409)
        pack_into("<III", data, 24, 384, len(data), len(data))
        pack_into("<I", data, 52, len(body) + 1)
        yield f"Windows {version}", data, expected, 384
        yield f"Windows {version} edited", windows_edit(plain, version), expected, 384
    yield "Mac extended", long_macintosh(body), "θΓ" + expected, 512
    for version in (1, 3, 4, 5):
        yield f"Mac {version}", macintosh(body, version, False), expected, 128
        if version != 1:
            data = macintosh(body, version, True)
            yield f"Mac {version} edited", data, expected, len(data) - 31
    for rev in (101, 104):
        for edited in (False, True):
            label = f"Compound {rev}" + (" edited" if edited else "")
            yield label, compound(body, rev, edited), expected, WORD
            yield label + " Japanese", compound(plain, rev, edited, True), phrase + "あ\n", WORD
    data = compound(b"A\x07\x07B\x07\x07", 101, False)
    pack_into("<II", data, WORD + 192, 700, 10)
    pack_into("<IIH", data, WORD + 700, 768, 774, 2)
    pack_into("<5I", data, WORD + 1024, 768, 770, 771, 773, 774)
    data[WORD + 1051] = data[WORD + 1065] = 250
    data[WORD + 1524:WORD + 1531] = bytes([3, 0, 0, 24, 1, 25, 1])
    data[WORD + 1535] = 4
    yield "Compound 101 table", data, "A\t\nB\t\n", WORD
    yield "Traditional Chinese", chinese(plain), "中文╒" + phrase[3:] + "A\n", WORD
    for revision, pairs, marker in ((195, 108, 229), (257, 136, 260)):
        data = compound(body, 257, True)
        pack_into("<H", data, WORD + 12, 191)
        data[WORD + 18:WORD + 24] = bytes([1, 17, 0, 1, 0, 1])
        pack_into("<H", data, WORD + 152, pairs)
        pack_into("<5H", data, WORD + 154 + 8*pairs, 4, revision, 15, marker, 1)
        yield f"Four-word extension {revision}", data, expected, WORD
    for rev in (193, 217, 257, 268, 274):
        yield f"Compound {rev} mixed widths", compound(body, rev, True), expected, WORD


def exercise(program, rounds):
    seed = random.Random(19052026)
    totals = Counter()
    limits = {"preexec_fn": linux_limits} if sys.platform == "linux" else {}
    for trial in range(rounds):
        if trial % 8 == 0:
            print(f"Checking generated documents, round {trial + 1} of {rounds}.", flush=True)
        phrase = "".join(seed.choice("Abc xYz\t789.,?") for _ in range(seed.randint(3, 98)))
        for label, data, expected, minimum in layouts(phrase):
            answer = expected.encode("utf-8")
            cut = seed.randrange(minimum, min(len(data), minimum + 31))
            for name, contents, options, codes, output in (
                ("intact", data, [], (0, 1), answer),
                ("shortened", data[:cut], [], (3, 4), b""),
                ("limited", data, ["--max-output", str(len(answer) - 1)], (6,), b""),
            ):
                check = subprocess.run([program, *options, "-"], input=contents, capture_output=True,
                                       timeout=5, **limits)
                if check.stdout != output or check.returncode not in codes:
                    raise RuntimeError(f"{label} failed in round {trial + 1} ({name}). "
                                       f"Exit code {check.returncode}. {check.stderr!r}")
                totals[name] += 1
    print(f"All {sum(totals.values())} checks passed in {len(list(layouts('ABC')))} layouts.")
    print(dict(totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path)
    parser.add_argument("--rounds", default=32, type=int)
    args = parser.parse_args()
    if not 1 <= args.rounds <= 1024:
        parser.error("Choose between 1 and 1,024 rounds.")
    exercise(args.program.resolve(strict=True), args.rounds)
