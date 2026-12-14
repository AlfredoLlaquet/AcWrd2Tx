"""Generate controlled Word binaries and compare them with independent UTF-8 originals.

Run from the repository root on Linux with LibreOffice Writer and unshare installed.
Writer opens only the controlled XML and the Word documents it creates.
"""
import argparse
import bz2
import csv
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree
from xml.sax.saxutils import escape

DATA = Path(__file__).parent / "data"
HEADER = """<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.3"
 office:mimetype="application/vnd.oasis.opendocument.text">
<office:body><office:text>"""
FOOTER = "</office:text></office:body></office:document>"


def cases():
    with (DATA / "languages.tsv").open(encoding="utf-8") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            yield row["id"], row["language"], row["script"], row["needle"], row["input"]
    yield "mixed", "Multilingual", "Mixed", "漢字\tمكتبة", (
        "B-7\t漢字\tمكتبة (12:45)\tשלום\nCafé\u00a0≠ Cafe\u0301\n"
        "A\u200fב\u200e2\t🥨\t𐐷\t𠮷\nحرف\u200cها\t🧭"
    )
    yield "long", "Multilingual", "Mixed", "4095 — llibre", "\n".join(
        f"{i:04d} — llibre, βιβλίο, 書籍, كتاب, 📚." for i in range(4096)
    )


def external_cases(archives):
    """Use only the selected CC0 sentences if their combined text is unchanged."""
    with (DATA / "tatoeba.tsv").open(encoding="utf-8") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            code = row["id"]
            archive = archives / f"{code}_sentences_CC0.tsv.bz2"
            if archive.stat().st_size > 500_000:
                raise ValueError(f"{code} exceeds the selected download size.")
            selected = row["sentences"].split(",")
            lines = {}
            with bz2.open(archive, "rb") as stream:
                raw = stream.read(4_000_001)
                if len(raw) > 4_000_000:
                    raise ValueError(f"{code} exceeds the unpacked size limit.")
                for line in raw.decode().splitlines():
                    key, language, sentence, _ = line.split("\t")
                    if language == code and key in selected:
                        lines[key] = sentence
            if len(lines) != len(selected):
                raise ValueError(f"{code} no longer contains all selected CC0 sentences.")
            text = "\n".join(lines[key] for key in selected)
            if hashlib.sha256((text + "\n").encode()).hexdigest() != row["utf8_sha256"]:
                raise ValueError(f"The selected {code} text has changed.")
            yield code, row["language"], row["script"], lines[selected[-1]], text


def flat_document(text):
    paragraphs = []
    for line in text.split("\n"):
        escaped = escape(line).replace("\t", "<text:tab/>")
        paragraphs.append("<text:p>" + escaped + "</text:p>")
    return HEADER + "".join(paragraphs) + FOOTER


def offline(command, timeout):
    return subprocess.run(
        ["unshare", "-rn", "--", *command], capture_output=True, timeout=timeout,
        env={**os.environ, "LC_ALL": "C.UTF-8", "TZ": "UTC"},
    )


def writer(folder, paths, output, conversion):
    with tempfile.TemporaryDirectory(dir=folder) as profile:
        command = [
            "soffice", "--headless", "-env:UserInstallation=" + Path(profile).as_uri(),
            "--convert-to", conversion, "--outdir", output,
        ]
        for start in range(0, len(paths), 30):
            batch = paths[start:start + 30]
            result = offline([*command, *batch], 40)
            if result.returncode:
                raise RuntimeError(f"Writer exited with status {result.returncode}.")


def generate(folder, rows):
    source, binary, reference = (folder / part for part in ("source", "doc", "reference"))
    for directory in source, binary, reference:
        directory.mkdir(parents=True)
    for name, _, _, needle, text in rows:
        if needle not in text:
            raise ValueError(f"{name} has no match for its search term.")
        (source / f"{name}.fodt").write_bytes(flat_document(text).encode())
        (source / f"{name}.txt").write_bytes((text + "\n").encode())
    version = offline(["soffice", "--version"], 8).stdout
    (folder / "writer.txt").write_bytes(version)
    print("Using the MS Word 97 export filter with", version.decode().strip(), flush=True)
    writer(folder, sorted(source.glob("*.fodt")), binary, "doc:MS Word 97")
    print("Reading the exported files back as UTF-8 with Writer.", flush=True)
    writer(folder, sorted(binary.glob("*.doc")), reference, "txt:Text (encoded):UTF8,LF,,,false,false")


def measure(folder, rows, cli, search):
    fields = ["id", "language", "script", "sha256", "size", "characters",
              "writer_exact", "exit", "exact", "positive_search", "negative_search"]
    results = []
    previous = {}
    report_path = folder / "results.tsv"
    if report_path.exists():
        with report_path.open(encoding="utf-8") as history:
            previous = {r["id"]: r["sha256"] for r in csv.DictReader(history, delimiter="\t")}
    for name, language, script, needle, text in rows:
        document = folder / "doc" / f"{name}.doc"
        source = (text + "\n").encode()
        raw = document.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if previous and previous.get(name) != digest:
            raise ValueError(f"The original export for {name} has changed.")
        if (folder / "source" / f"{name}.txt").read_bytes() != source:
            raise ValueError(f"The expected source for {name} has changed.")
        if raw[:8] != bytes.fromhex("D0CF11E0A1B11AE1"):
            raise ValueError(f"Writer did not produce a compound file for {name}.")
        reference = (folder / "reference" / f"{name}.txt").read_bytes()
        extracted = offline([cli, document], 5)
        positive = offline([search, document, needle], 5)
        negative = offline([search, document, "NoSuchMatch-9031"], 5)
        correct_offset = f"Found at byte {source.index(needle.encode())}.\n".encode()
        results.append([
            name, language, script, digest, len(raw), len(text) + 1,
            reference == source, extracted.returncode, extracted.stdout == source,
            positive.returncode == 0 and positive.stdout == correct_offset,
            negative.returncode == 1 and negative.stdout == b"No match.\n",
        ])
    with report_path.open("w", encoding="utf-8", newline="") as stream:
        report = csv.writer(stream, delimiter="\t")
        report.writerow(fields)
        report.writerows(results)
    print("Unicode code points including paragraph endings", sum(row[5] for row in results))
    for column in (6, 8, 9, 10):
        count = sum(row[column] for row in results)
        print(f"{fields[column]} {count}/{len(results)}")
    exceptions = [row[0] for row in results if row[7] != 0 or not all(row[8:]) or not row[6]]
    if exceptions:
        print("Review these cases in results.tsv:", ", ".join(exceptions))
        raise SystemExit(1)


def check_stories(folder, cli, reuse):
    """Check named document regions independently of Writer's paragraph padding."""
    binary = folder / "doc"
    reference = folder / "reference"
    document = binary / "stories.doc"
    if not reuse:
        binary.mkdir(parents=True)
        reference.mkdir()
        writer(folder, [DATA.resolve() / "stories.fodt"], binary, "doc:MS Word 97")
        writer(folder, [document], reference, "fodt")
    # Verify that the independent writer can still find the intended features
    # after exporting and reopening the binary. Skip no missing feature silently.
    root = ElementTree.parse(reference / "stories.fodt")
    expected = [
        ("a", "over here"), ("annotation", "Annotation not copied"),
        ("table-cell", "North"), ("table-cell", "South"),
        ("note-body", "Bottom of page"), ("header", "Header — sky"),
        ("footer", "Footer — grass"), ("note-body", "End of document"),
        ("text-box", "In the box"),
    ]
    for tag, phrase in expected:
        if not any(phrase in "".join(e.itertext()) for e in root.findall(".//{*}" + tag)):
            raise ValueError(f"Writer could not recover the expected {tag} from its export.")
    recovered = offline([cli, document], 5)
    body = recovered.stdout.decode("utf-8")
    ordered = [
        "Key and lock.", "Look over here.", "North\tSouth\t\n", "Closing\nline",
        "Bottom of page", "Header — sky", "Footer — grass", "End of document", "In the box",
    ]
    position = 0
    for phrase in ordered:
        if body.count(phrase) != 1 or body.find(phrase, position) < 0:
            raise ValueError("A document region is missing, duplicated or out of order.")
        position = body.index(phrase, position) + len(phrase)
    if recovered.returncode or "example.invalid" in body or "Annotation not copied" in body:
        raise ValueError("Unexpected status, field instruction or annotation in extracted text.")
    print("All nine passages appeared once in order. The link target and comment were absent.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="New folder for generated files and results")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stories", action="store_true", help="Check secondary text and table structure instead")
    mode.add_argument("--tatoeba", type=Path, help="Use CC0 exports from this directory instead of the original cases")
    parser.add_argument("--reuse", action="store_true", help="Retest the original exports")
    parser.add_argument("--cli", type=Path, default=Path("target/release/acwrd2tx"))
    parser.add_argument("--search", type=Path, default=Path("target/release/search"))
    args = parser.parse_args()
    folder = args.folder.resolve()
    if args.stories:
        check_stories(folder, args.cli.resolve(), args.reuse)
        raise SystemExit(0)
    rows = list(external_cases(args.tatoeba) if args.tatoeba else cases())
    if not args.reuse:
        generate(folder, rows)
    measure(folder, rows, args.cli.resolve(), args.search.resolve())
