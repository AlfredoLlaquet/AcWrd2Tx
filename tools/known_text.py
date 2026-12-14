"""Reconstruct selected stored passages from independently inspected source positions.

These checks measure transcription from the specified positions. They cannot
certify how a particular installation would display those positions.
"""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re

from compare import read


def inventory(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def checked(folder, row, name=None):
    path = folder / (name or row["sha256"] + ".doc")
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 << 20:
        raise ValueError(f"{path} must be a regular document of at most 64 MiB.")
    data = path.read_bytes()
    row["path"] = path
    if sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"Incorrect bytes for {row['sha256']}")
    return data


def main_text(data):
    start = int.from_bytes(data[24:28], "little")
    count = int.from_bytes(data[52:56], "little")
    if start != 384 or count > len(data) - start:
        raise ValueError("Check the range of the main text.")
    return data[start:start + count]


def by_row(data, columns, rows, fields):
    # These forms contain flat fields. Keep only the recorded results.
    text, removed = re.subn(rb"\x13[^\x13-\x15]*(?:\x14([^\x13-\x15]*))?\x15",
                            rb"\1", data)
    if removed != fields:
        raise ValueError("Check the number of fields in the specimen.")
    parts = text.replace(b"\r\n", b"\n").split(b"\r\x07")
    if len(parts) != rows * (columns + 1) + 1:
        raise ValueError("Check the width of the table in the specimen.")
    pieces = []
    for index, cell in enumerate(parts[:-1], 1):
        if index % (columns + 1) == 0:
            if cell:
                raise ValueError("The row end contains unexpected text.")
            pieces.append(b"\n")
        else:
            pieces.extend([cell, b"\t"])
    result = b"".join([*pieces, parts[-1]])
    if re.search(rb"[^\t\n -~]", result):
        raise ValueError("A control or regional character needs separate review.")
    return result.decode("ascii")


def stored(corpus, folders, regressions):
    def selected(table):
        for row in inventory(corpus / table):
            if row["set"] != "evaluation":
                continue
            if regressions and row.get("name") not in {"CONTRACT.DOT", "CONTRACT.DT$", "word55.txt"}:
                continue
            yield row

    for row in selected("binhex.tsv"):
        if row["save"] != "full":
            continue
        start = 256
        stop = {27: 1404, 51: 3278, 65: 5482, 73: 1660, 158: 2012}.get(int(row["index"]))
        if stop:
            data = checked(folders["binhex"], row, f"{int(row['index']):03d}.doc")
            found = data[start:stop]
            if re.search(rb"[^\r\t -~]", found):
                raise ValueError("Check the Macintosh character range.")
            yield "Macintosh", row, found.decode("ascii").replace("\r", "\n")

    # Eight exercises have a single continuous text area, no fields or
    # table markers and no separate stories. The language number is 1053.
    names = {"FEBRUARI", "FORMMALL", "HUVUBREV", "MARS", "ORDBEHAN",
             "XAPRIL", "XOFFERT", "XRECEPT"}
    for row in selected("laboratory-lessons.tsv"):
        if Path(row["name"]).stem not in names:
            continue
        data = checked(folders["lessons"], row)
        if int.from_bytes(data[6:8], "little") != 1053 or any(data[56:72]):
            raise ValueError("Check the Swedish language number or the secondary stories.")
        result = main_text(data).decode("cp1252").replace("\r\n", "\n")
        if any(ord(c) < 32 and c not in "\t\n" for c in result):
            raise ValueError("Unexpected control in a Swedish exercise.")
        yield "Swedish Windows 2.x", row, result

    # Each tuple records the number of columns, rows and fields in the form.
    forms = {"PRICELST.DOC": (4, 5, 1), "CONTRACT.DOT": (0, 0, 7),
             "CONTRACT.DT$": (0, 0, 7), "LBL15COT.DT$": (1, 8, 48),
             "LBL1COLT.DT$": (1, 10, 69), "LBL2COL.DT$": (2, 10, 139),
             "LBL2COLT.DT$": (2, 10, 139), "LBL3COL.DT$": (3, 10, 209),
             "LBL3COLT.DT$": (3, 10, 209)}
    for row in selected("laboratory.tsv"):
        if row["name"] not in forms:
            continue
        group = "os2" if "OS2" in row["disk"] else "laboratory"
        data = checked(folders[group], row)
        family = "OS/2" if group == "os2" else "Windows 1.x"
        yield family, row, by_row(main_text(data), *forms[row["name"]])

    # The four-byte replacement in DEC occurs after the old end of the body.
    # Both files have 21 rows. Their tables have different numbers of columns.
    for row in selected("laboratory-tutorials.tsv"):
        if row["save"] != "fast":
            continue
        data = checked(folders["tutorials"], row)
        if row["name"] == "DEC.DOC":
            text = data[384:2199] + data[2477:2481] + data[2203:2456] + data[2456:2458]
            columns = 4
        elif row["name"] == "HPTRAY.DOC":
            text = data[384:1833] + data[1833:1835]
            columns = 2
        else:
            raise ValueError("Unexpected Word for Windows 2.x fast save.")
        yield "Windows 2.x fast", row, by_row(text, columns, 21, 0)

    for row in selected("division-dos.tsv"):
        if row["name"] == "word55.txt":
            data = checked(folders["dos"], row)
            yield "DOS 5.5", row, data[128:2084].decode("cp850").replace("\r\n", "\n")


def normalized(source):
    if source.is_symlink() or not source.is_file() or source.stat().st_size != 1871:
        raise ValueError("The Apache export must be the original 1,871-byte text document.")
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != "4489f5e16b4052c3f1a15805bd9f1f03cbab11b999d86db54677d87cbc03c487":
        raise ValueError("Check the copy of the Apache text export.")
    return raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def examples(corpus, args):
    folders = {
        "binhex": args.forks, "lessons": args.lab / "lesson", "os2": args.lab / "os2",
        "tutorials": args.lab / "tutorial", "laboratory": args.lab / "demo", "dos": args.dos,
    }
    yield from stored(corpus, folders, args.regressions)
    if args.regressions:
        # The newsletter entered the transcription study after its first refusal.
        row = next(r for r in inventory(corpus / "division-dos.tsv") if r["name"] == "OKTOBER.TXT")
        data = checked(args.dos, row)
        words = data[128:5909].decode("cp437").replace("\r\n", "\n")
        yield "DOS newsletter", row, words.translate({11: 10, 12: 10, 14: 10})
    else:
        row = {"sha256": "1a669e07ed942a41d36cb4249a96916673ed9aa64e7f594736588f76dd6128a4"}
        checked(args.files, row)
        yield "Apache export", row, normalized(args.export)


def compare(args):
    corpus = Path(__file__).resolve().parents[1] / "corpus"
    cases = list(examples(corpus, args))
    if len(cases) != (4 if args.regressions else 26):
        raise ValueError("Check the inventories. The number of cases has changed.")
    program = args.program.resolve(strict=True)
    exact = 0
    refused = 0
    for family, row, expected in cases:
        path = row["path"]
        status, actual = read(path, program)
        if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"{path} changed during the comparison.")
        if actual is None:
            result = "no text"
            refused += 1
        elif actual == expected:
            result = f"all {len(expected)} characters matched"
            exact += 1
        elif len(expected) == len(actual):
            changed = sum(a != b for a, b in zip(expected, actual))
            result = f"{changed} positions differ"
        else:
            result = f"expected {len(expected)} characters and received {len(actual)}"
        print(f"{row['sha256'][:20]}  {family}  status {status}  {result}")
    print(f"{len(cases)} documents, {exact} exact matches, {refused} without text.")
    # This is a measurement. The ASCII check for entry 158 deliberately leaves
    # out the historical symbol font. See the discussion in docs/evaluation.md.


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="AcWrd2Tx executable")
    parser.add_argument("--forks", type=Path, default=Path("../mac-data/forks"), help="BinHex data forks")
    parser.add_argument("--lab", type=Path, default=Path("../lab"), help="Historical sample cache")
    parser.add_argument("--dos", type=Path, default=Path("../dos-evaluation"), help="Reserved DOS samples")
    parser.add_argument("--files", type=Path, default=Path("../expanded/files"), help="Public collection cache")
    parser.add_argument("--export", type=Path, default=Path("../Bug47742-text.txt"), help="Apache text export")
    parser.add_argument("--regressions", action="store_true", help="Measure the four cases released for corrections")
    compare(parser.parse_args())
