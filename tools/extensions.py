"""Recheck the 176 four-word extensions against isolated Writer imports."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree

from review_writer import CORPUS, export

sys.path.insert(0, str(CORPUS))
from identify import number, sample_stream, short


def pieces(word, raw):
    name = "1Table" if short(word, 10) & 512 else "0Table"
    table = sample_stream(raw, name, 16 << 20)
    start = number(word, 418)
    edits = table[start:start + number(word, 422)]
    while edits[:1] == b"\x01":
        edits = edits[3 + short(edits, 1):]
    count = (len(edits) - 9) // 12
    if edits[:1] != b"\x02" or count < 1 or len(edits) != 9 + 12 * count:
        raise ValueError("Missing or incomplete list of pieces.")
    total = sum(number(word, at) for at in (76, 80, 84, 92, 96, 100, 104))
    if number(edits, 5 + count * 4) != total + int(total > number(word, 76)):
        raise ValueError("The recorded character counts disagree.")
    for i in range(count):
        at = number(edits, 11 + 4 * count + 8 * i)
        length = number(edits, 9 + 4 * i) - number(edits, 5 + 4 * i)
        if at & 0x40000000:
            offset = (at & 0x3fffffff) // 2
            yield word[offset:offset + length]
        else:
            yield b""


def compare(document, runs):
    if document.is_symlink() or document.stat().st_size > 64 << 20:
        raise ValueError("Unexpected Writer output.")
    body = ElementTree.parse(document).find(".//{*}body")
    text = "\n".join("".join(p.itertext()) for p in body.iter()
                     if p.tag.rsplit("}", 1)[-1] in ("p", "h"))
    matches = [0, 0]
    for run in runs:
        for i in range(4, len(run) - 4):
            # Ignore values where Word compressed text and Windows-1252 differ.
            if run[i] < 128 or run[i] in (128, 129, 141, 142, 143, 144, 157, 158):
                continue
            region = run[i - 4:i + 5]
            if not (region[:4].isascii() and region[-4:].isascii()):
                continue
            candidates = [region.decode(codec) for codec in ("cp1252", "mac_roman")]
            if candidates[0] != candidates[1]:
                for index, value in enumerate(candidates):
                    matches[index] += int(value in text)
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path)
    parser.add_argument("office", type=Path, help="LibreOffice folder containing program/soffice")
    parser.add_argument("output", type=Path)
    parser.add_argument("--reuse", action="store_true", help="Use the private imports already made.")
    args = parser.parse_args()
    args.output.mkdir(mode=0o700, exist_ok=args.reuse)
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["sha256", "revision", "pieces", "writer", "word_matches", "mac_matches"])
    for row in csv.DictReader((CORPUS / "extensions.tsv").read_text().splitlines(), delimiter="\t"):
        digest = row["sha256"]
        path = (args.files / (digest + ".doc")).resolve()
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Unexpected document under {digest}.")
        word = sample_stream(raw, "WordDocument", 16 << 20)
        revision = short(word, 156 + 8 * short(word, 152))
        runs = list(pieces(word, raw))
        folder = (args.output / digest).resolve()
        document = folder / "input.fodt"
        status = row["writer"] if args.reuse else "exported"
        if not args.reuse:
            folder.mkdir(mode=0o700)
            status = export(path, folder, args.office.resolve())
        if status == "exported" and not document.is_file():
            status = "missing"
        matches = compare(document, runs) if status == "exported" else ("", "")
        writer.writerow([digest, revision, len(runs), status, *matches])


if __name__ == "__main__":
    main()
