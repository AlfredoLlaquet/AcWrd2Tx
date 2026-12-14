"""Check every byte of original text across historically distinct storage layouts.

The small constructed records exercise specific storage conventions. They cannot
establish what a historical Word installation would write. See docs/evaluation.md.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into
import subprocess
import xml.etree.ElementTree as ET

from fixture import document


# Give the old data and edited text different addresses in each fast save.
# Character positions name the live pieces in their intended order.
def edited(text, order, mac):
    endian = ">" if mac else "<"
    offsets = []
    position = 0
    for part in order:
        offsets.append(position)
        position += len(text[part])
    positions = pack(endian + "I" * (len(offsets) + 1), *offsets, position)
    pieces = b"".join(pack(endian + "HIH", 0, location, 0) for location in order)
    record = positions + pieces
    return b"\x02" + pack(endian + ("H" if mac else "I"), len(record)) + record


def dos(version, encoding, content):
    data = bytearray(1024)
    data[:6] = bytes.fromhex("31be000000ab")
    pack_into("<I6H", data, 14, 128 + len(content), 3, 5, 5, 6, 6, 7)
    data[30:40] = b"LETTER.STY"
    pack_into("<H", data, 106, 8)
    data[116] = version
    pack_into("<H", data, 126, encoding)
    data[128:128 + len(content)] = content
    return data


def windows(version, language, stories):
    header = bytearray(384)
    kind, revision, previous = (0xA59B, 33, 25) if version == 1 else (0xA5DB, 45, 45)
    pack_into("<7H", header, 0, kind, revision, 0, language, 0, 0, previous)
    body = b"".join(stories)
    pack_into("<III", header, 24, 384, 384 + len(body), 1024)
    pack_into("<5I", header, 52, *map(len, stories))
    return (header + body).ljust(1024, b"\0")


def macintosh(version, fast):
    data = bytearray(1536)
    data[:4] = bytes.fromhex({3: "fe340000", 4: "fe37001c", 5: "fe370023"}[version])
    pieces = {256: b"llet.\r", 768: b"T\x8e ", 808: b"Nota\rCap\r\r"}
    body = pieces[768] + pieces[256] + pieces[808]
    if fast:
        for location, part in pieces.items():
            data[location:location + len(part)] = part
        data[262:273] = b"OLD CONTENT"
        table = edited(pieces, (768, 256, 808), True)
        data[1024:1024 + len(table)] = table
        pack_into(">H", data, 10, 1 if version == 3 else 0x2000)
        pack_into(">IH", data, 114 if version == 3 else 172, 1024, len(table))
        end = 273
    else:
        end = 256 + len(body)
        data[256:end] = body
    pack_into(">I", data, 120 if version == 3 else 20, 256)
    pack_into(">I", data, 14 if version == 3 else 24, end)
    pack_into(">III", data, 124 if version == 3 else 36, 9, 5, 4)
    return data


def compound(revision, fast):
    # Reuse only the compound container. The WordDocument stream is built here.
    sample = document()
    stream = bytearray(4096)
    pieces = {768: b"\x13 DATE \x141994\x15.\r", 1500: b"A\xf1o ", 1800: b"T\xedtulo\r\r"}
    body = pieces[1500] + pieces[768] + pieces[1800]
    pack_into("<7H", stream, 0, 0xA5DC, revision, 0, 0x040A, 0, 4 if fast else 0, 101)
    pack_into("<8I", stream, 52, len(body) - len(pieces[1800]), 0, 7, 0, 0, 0, 0, 0)
    if fast:
        for location, part in pieces.items():
            stream[location:location + len(part)] = part
        stream[900:909] = b"OLD DRAFT"
        table = edited(pieces, (1500, 768, 1800), False)
        stream[2600:2600 + len(table)] = table
        pack_into("<II", stream, 352, 2600, len(table))
        end = 909
    else:
        end = 768 + len(body)
        stream[768:end] = body
    pack_into("<III", stream, 24, 768, end, len(stream))
    sample[1536:5632] = stream
    return sample


def early_edits(version):
    # The table lists the surviving beginning last on disk. A deleted fragment
    # sits next to the retained middle and must never appear in the output.
    data = windows(version, 0x409, [b"gone\r\n"] + [b""] * 4)
    parts = {384: b" in ", 512: b"rain.\r", 700: b"\nTop\r\n\r\n", 732: b"Tea"}
    order = [732, 384, 512, 700]
    for location, part in parts.items():
        data[location:location + len(part)] = part
    data[388:396] = b"old text"
    pack_into("<H", data, 4, 0x2076 if version == 1 else 0x4021)
    pack_into("<H", data, 10, 0x14)
    pack_into("<I", data, 28, 396)
    pack_into("<3I", data, 52, 14, 0, 5)
    table = pack("<5I", 0, 3, 7, 13, 21)
    for location in order:
        table += pack("<HIH", 0, location, 0)
    record = pack("<BH", 2, len(table)) + table
    data[832:832 + len(record)] = record
    pack_into("<IH", data, 274 if version == 1 else 286, 832, len(record))
    return data


def additional():
    german = dos(7, 850, "Fuß\tStraße\r\nHöhe".encode("cp850"))
    german[30:40] = b"BRIEFE.DFV"
    pack_into("<B4H", german, 117, 1, 5, 5, 0, 6)
    yield "DOS-5.5", german, "Fuß\tStraße\nHöhe"

    os2 = windows(1, 2, [b"Margin\r\n", b"", b"Top\r\n", b"omit\r\n", b""])
    pack_into("<3H", os2, 0, 0xA59C, 33, 0x2040)
    end = int.from_bytes(os2[28:32], "little")
    os2[end:end + 2] = b"\r\n"
    pack_into("<I", os2, 28, end + 2)
    yield "OS2", os2, "Margin\nTop\n"
    for version in (1, 2):
        yield f"Windows-{version}-edited", early_edits(version), "Tea in rain.\nTop\n"


def originals():
    yield "DOS-early", dos(0, 0, b"Day 1.\r\n\r\nDay 2!\r\n"), "Day 1.\n\nDay 2!\n"
    yield "DOS-5", dos(5, 437, "Été\t2\r\n".encode("cp437")), "Été\t2\n"
    yield "DOS-5-850", dos(5, 850, "Àngels\t3\r\n".encode("cp850")), "Àngels\t3\n"
    yield "Windows-1", windows(1, 0x409, [
        b"Ask \x13 REF label\x14Ms. O\x92Neil\x15.\r\n", b"Note.\r\n", b"Top\r\n",
        b"SKIP ONE\r\n", b"SKIP TWO\r\n",
    ]), "Ask Ms. O’Neil.\nNote.\nTop\n"
    yield "Windows-2", windows(2, 0x408, [
        "Αύριο\r\nχθες\r\n".encode("cp1253"), b"", b"", b"", b"",
    ]), "Αύριο\nχθες\n"
    for fast in (False, True):
        save = "edited" if fast else "full"
        for version in (3, 4, 5):
            yield f"Mac-{version}-{save}", macintosh(version, fast), "Té llet.\nNota\nCap\n"
        for revision in (101, 104):
            yield f"Word-{revision}-{save}", compound(revision, fast), "Año 1994.\nTítulo\n"


def formatted_german(version, page, words):
    # The character run stops at the stored end. The final paragraph extends
    # one byte farther. A directory word counts all eight 128-byte pages.
    content = words.encode(f"cp{page}")
    result = dos(version, page, content)
    result[30:40] = b"ZEILEN.DFV"
    pack_into("<6H", result, 18, 3, 4, 4, 5, 6, 6)
    pack_into("<B4H", result, 117, 1, 4, 4, 0, 5)
    for index in (2, 3):
        start = index * 128
        pack_into("<IIH", result, start, 128, 128 + len(content) + index - 2, 0xFFFF)
        result[start + 127] = 1
    return result


def glossary(os2, include_positions=False):
    # Only the main story should appear. Word stored the glossary at the
    # second 512-byte boundary, followed by its own annotation and delimiter.
    heading = b"Order\r\n"
    body = b"No. \x13 REF item\x1437\x15.\r\n"
    extra = b"Unused entry\r\n"
    note = b"\r\n" if os2 else b"Old note\r\n"
    result = bytearray(2048)
    kind, product = (0xA59C, 0x2040) if os2 else (0xA59B, 0x2064)
    for start, page, flags, text, annotation in [
        (0, 2, 1, heading + body, b""),
        (1024, 0, 2, extra, note),
    ]:
        first = start + 384
        stored = text + (annotation + b"\r\n" if annotation else b"")
        pack_into("<7H", result, start, kind, 33, product, 2, page, flags, 25)
        pack_into("<3I", result, start + 24, first, first + len(stored), len(result))
        pack_into("<5I", result, start + 52, len(text), 0, 0, 0, len(annotation))
        result[first:first + len(stored)] = stored
    if include_positions:
        # The last two positions mark the final paragraph and the end
        # of the glossary, including its notes and closing paragraph.
        pack_into("<IH", result, 1024 + 148, 1800, 12)
        pack_into("<III", result, 1800, 0, len(extra) - 2, len(extra) + len(note) + 2)
    return result


def followup():
    yield "DOS-5-DFV", formatted_german(5, 437, "Fünf\r\nGrüße\r\n"), "Fünf\nGrüße\n"
    yield "DOS-5.5-DFV", formatted_german(7, 850, "März\t§ 7"), "März\t§ 7"
    yield "Windows-glossary", glossary(False), "Order\nNo. 37.\n"
    yield "OS2-glossary", glossary(True), "Order\nNo. 37.\n"
    yield "Windows-indexed", glossary(False, True), "Order\nNo. 37.\n"
    yield "OS2-indexed", glossary(True, True), "Order\nNo. 37.\n"


def tables(folder):
    from international import HEADER, FOOTER, writer

    def para(text):
        return "<text:p>" + text + "</text:p>"

    def grid(name, rows):
        result = [f'<table:table table:name="{name}">',
                  f'<table:table-column table:number-columns-repeated="{len(rows[0])}"/>']
        for row in rows:
            result.append("<table:table-row>")
            for cell in row:
                result.extend(["<table:table-cell>", cell, "</table:table-cell>"])
            result.append("</table:table-row>")
        return "".join(result) + "</table:table>"

    blank = para("")
    cases = {
        "empty": (grid("Cells", [[blank, para("B"), blank], [blank] * 3,
                                 [para("C"), blank, para("E")]]),
                  "\tB\t\t\n\t\t\t\nC\t\tE\t\n"),
        "paragraphs": (grid("Rows", [[para("One") + para("Two"), para("é")],
                                     [para("三"), para("Now") + blank]]),
                       "One\nTwo\té\t\n三\tNow\n\t\n"),
        "nested": (grid("Outer", [[para("Start") +
                   grid("Inner", [[para("a"), blank], [blank, para("b")]]) +
                   para("End"), para("Next")], [blank, para("Last")]]),
                   "Start\na\t\t\n\tb\t\nEnd\tNext\t\n\tLast\t\n"),
    }
    source, binary, reference = (folder / p for p in ("source", "doc", "reference"))
    header = HEADER.replace('office:version', 'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" office:version')
    if not folder.exists():
        for path in (source, binary, reference):
            path.mkdir(parents=True)
        for label, (table, _) in cases.items():
            xml = header + para("Before") + table + para("After") + FOOTER
            (source / (label + ".fodt")).write_bytes(xml.encode())
        writer(folder, sorted(source.glob("*.fodt")), binary, "doc:MS Word 97")
        writer(folder, sorted(binary.glob("*.doc")), reference, "fodt")
    for label, (table, expected) in cases.items():
        def structure(root):
            tokens = []
            for node in root:
                tag = node.tag.split("}")[-1]
                if tag == "p":
                    tokens.append(("p", "".join(node.itertext())))
                elif tag in ("table", "table-row", "table-cell"):
                    tokens.extend([tag, *structure(node), "/" + tag])
            return tokens
        original = ET.fromstring(header + para("Before") + table + para("After") + FOOTER)
        reopened = ET.parse(reference / (label + ".fodt"))
        if structure(original.find(".//{*}text")) != structure(reopened.find(".//{*}text")):
            raise ValueError(f"Writer changed the structure of the {label} example.")
        yield label, (binary / (label + ".doc")).read_bytes(), "Before\n" + expected + "After\n"


def check(cases, program):
    errors = 0
    exact = 0
    refused = 0
    combined = sha256()
    for name, data, expected in cases:
        result = subprocess.run([program, "-"], input=data, capture_output=True, timeout=8)
        # Preserve the original attempts that lacked necessary structure.
        # A refusal does not establish that the intended text was recovered.
        if name in ("DOS-5.5", "OS2", "Windows-glossary", "OS2-glossary"):
            if not result.stdout and result.returncode in (3, 4):
                refused += 1
                print(f"{name} was refused without output.")
                continue
        else:
            status = 0 if name in ("empty", "paragraphs", "nested") else 1
            if result.stdout == expected.encode() and result.returncode == status:
                exact += 1
                combined.update(result.stdout)
                continue
        print(f"{name} returned status {result.returncode} and {len(result.stdout)} bytes.")
        errors += 1
    print(f"{exact} exact matches, {refused} refusals. Combined SHA-256 of exact results {combined.hexdigest()}")
    if errors:
        raise SystemExit(f"{errors} examples need review.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path)
    parser.add_argument("--writer", type=Path, help="Create or reuse controlled table exports in this directory")
    parser.add_argument("--first", action="store_true", help="Run only the cases prepared before the first measurement")
    args = parser.parse_args()
    cases = [*originals(), *additional()]
    if args.writer:
        cases.extend(tables(args.writer.resolve()))
    if not args.first:
        cases.extend(followup())
    check(cases, args.program.resolve(strict=True))
