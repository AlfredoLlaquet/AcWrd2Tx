"""Generate controlled Word binaries and compare them with independent UTF-8 originals.

Run from the repository root on Linux with LibreOffice Writer and unshare installed.
Only the project-owned inputs below ever reach Writer. No public binary is opened.
"""
import argparse
import csv
import hashlib
import itertools
import os
from pathlib import Path
import subprocess
import tempfile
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
        for batch in itertools.batched(paths, 30):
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
    print("Writing Word 97 documents with", version.decode().strip(), flush=True)
    writer(folder, sorted(source.glob("*.fodt")), binary, "doc:MS Word 97")
    print("Reading the exported files back as UTF-8 with Writer.", flush=True)
    writer(folder, sorted(binary.glob("*.doc")), reference, "txt:Text (encoded):UTF8,LF,,,false,false")


def measure(folder, rows, cli, search):
    fields = ["id", "language", "script", "sha256", "size", "characters",
              "writer_exact", "exit", "exact", "positive_search", "negative_search"]
    results = []
    for name, language, script, needle, text in rows:
        document = folder / "doc" / f"{name}.doc"
        source = (text + "\n").encode()
        raw = document.read_bytes()
        if raw[:8] != bytes.fromhex("D0CF11E0A1B11AE1"):
            raise ValueError(f"Writer did not produce a compound file for {name}.")
        reference = (folder / "reference" / f"{name}.txt").read_bytes()
        extracted = offline([cli, document], 5)
        positive = offline([search, document, needle], 5)
        negative = offline([search, document, "NoSuchMatch-9031"], 5)
        correct_offset = f"Found at byte {source.index(needle.encode())}.\n".encode()
        results.append([
            name, language, script, hashlib.sha256(raw).hexdigest(), len(raw), len(text) + 1,
            reference == source, extracted.returncode, extracted.stdout == source,
            positive.returncode == 0 and positive.stdout == correct_offset,
            negative.returncode == 1 and negative.stdout == b"No match.\n",
        ])
    with (folder / "results.tsv").open("w", encoding="utf-8", newline="") as stream:
        report = csv.writer(stream, delimiter="\t")
        report.writerow(fields)
        report.writerows(results)
    for column in (6, 8, 9, 10):
        count = sum(row[column] for row in results)
        print(f"{fields[column]} {count}/{len(results)}")
    exceptions = [row[0] for row in results if row[7] != 0 or not all(row[8:]) or not row[6]]
    if exceptions:
        print("Review these cases in results.tsv:", ", ".join(exceptions))
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="New folder for generated files and results")
    parser.add_argument("--reuse", action="store_true", help="Retest the original exports")
    parser.add_argument("--cli", type=Path, default=Path("target/release/acwrd2tx"))
    parser.add_argument("--search", type=Path, default=Path("target/release/search"))
    args = parser.parse_args()
    folder = args.folder.resolve()
    rows = list(cases())
    if not args.reuse:
        generate(folder, rows)
    measure(folder, rows, args.cli.resolve(), args.search.resolve())
