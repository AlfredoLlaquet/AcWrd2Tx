"""Count structures after a separate import of each public compound Word file.

The private output folder will contain complete copies of the imported documents.
Use this only on the verified original sample set, outside the repository.
"""
import argparse
from collections import Counter
import csv
from functools import partial
from hashlib import sha256
import multiprocessing
import os
from pathlib import Path
import resource
import subprocess
from xml.etree import ElementTree
import zipfile

from review import CORPUS, rows

ELEMENTS = ("table", "table-row", "table-cell", "covered-table-cell", "header", "footer",
            "list-item", "note", "image", "text-box", "deletion")


def restrict_writer():
    for limit, value in (
        (resource.RLIMIT_AS, 2560 << 20), (resource.RLIMIT_CPU, 25),
        (resource.RLIMIT_FSIZE, 64 << 20), (resource.RLIMIT_CORE, 0)
    ):
        resource.setrlimit(limit, (value, value))


def export(path, destination, office):
    """Offer Writer just one user document, a fresh profile and no network."""
    command = [
        "unshare", "-rn", "--", "bwrap", "--unshare-pid", "--die-with-parent",
        "--clearenv", "--setenv", "LANG", "C.UTF-8", "--setenv", "TZ", "UTC",
        "--setenv", "HOME", "/tmp", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
        "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib",
        "--ro-bind", "/lib64", "/lib64", "--ro-bind", "/bin", "/bin",
        "--ro-bind", "/etc/fonts", "/etc/fonts", "--ro-bind", office, "/office",
        "--ro-bind", path, "/input.doc", "--bind", destination, "/output",
        "--", "/office/program/soffice", "--headless", "-env:UserInstallation=file:///tmp/lo",
        "--convert-to", "fodt", "--outdir", "/output", "/input.doc",
    ]
    try:
        result = subprocess.run(command, timeout=35, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                preexec_fn=restrict_writer)
    except subprocess.TimeoutExpired:
        return "timeout"
    if result.returncode:
        return f"exit {result.returncode}"
    return "exported"


def inspect(row, args):
    digest = row["sha256"]
    path = args.samples / row["set"] / row["name"]
    target = args.output / digest
    target.mkdir(mode=0o700)
    if path.is_symlink() or path.stat().st_size > 3_000_000 or sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{digest} needs an unmodified original document.")
    status = export(path, target, args.office)
    document = target / "input.fodt"
    if status != "exported":
        return [row["name"], status]
    if document.is_symlink() or not document.is_file() or document.stat().st_size > 64 << 20:
        return [row["name"], "no usable export"]
    root = ElementTree.parse(document)
    counts = Counter(element.tag.rsplit("}", 1)[-1] for element in root.iter())
    # This diagnostic is deliberately limited to paragraphs. It can miss tabs,
    # repeat nested content, include revisions, and omit headers and footers.
    # It never establishes an independent transcript.
    body = root.find(".//{*}body")
    for element in body.findall(".//{*}binary-data"):
        element.clear()
    text = "".join("".join(p.itertext()) + "\n" for p in body.iter()
                   if p.tag.rsplit("}", 1)[-1] in ("p", "h"))
    with zipfile.ZipFile(args.comparisons / (digest + ".zip")) as archive:
        old = archive.read("old.txt").decode("utf-8")
    mismatch = sum(a != b for a, b in zip(old, text)) if len(old) == len(text) else ""
    return [row["name"], status, *(counts[x] for x in ELEMENTS), len(text), mismatch]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path, help="The original sample cache")
    parser.add_argument("comparisons", type=Path, help="Private results from review.py original")
    parser.add_argument("output", type=Path, help="New folder for private Writer exports")
    parser.add_argument("--office", type=Path, default=Path("/usr/lib/libreoffice"),
                        help="Directory containing program/soffice")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    args.office = args.office.resolve(strict=True)
    args.output = args.output.resolve()
    if args.output.is_relative_to(CORPUS.parent) or not (args.office / "program/soffice").is_file():
        parser.error("Use a private destination outside the repository and a Writer installation.")
    selected = [r for r in rows(CORPUS / "results.tsv")
                if r["family"] in ("Word 97 and later", "Word 6/95")]
    os.umask(0o077)
    args.output.mkdir(mode=0o700, parents=True)
    failures = 0
    with (args.output / "writer.tsv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["name", "status", *ELEMENTS, "paragraph_characters", "different_positions"])
        with multiprocessing.Pool(args.workers) as pool:
            for i, record in enumerate(pool.imap(partial(inspect, args=args), selected), 1):
                if i == 1 or i % 10 == 0:
                    print(f"Checking Writer export {i} of {len(selected)}.", flush=True)
                if record[1] != "exported":
                    print(f"{record[0]} had no usable export ({record[1]}).", flush=True)
                    failures += 1
                writer.writerow(record)
    print(f"Writer exported {len(selected) - failures} of {len(selected)} inputs.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
