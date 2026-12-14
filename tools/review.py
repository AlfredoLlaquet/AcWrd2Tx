"""Compare two AcWrd2Tx builds with independent readers offline on Linux.

Use a private working directory outside the repository. The raw outputs can
contain personal data and third-party text. See docs/disagreements.md.
"""
import argparse
from collections import Counter
import csv
from functools import partial
from hashlib import sha256
import multiprocessing
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from compare import comparison, details, read, restrict

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
HEADINGS = ["input", "old_exit", "new_exit", "reference", "reference_exit",
            "change", "agreement", "letters", "new_length", "reference_length",
            "first_difference", "tabs_to_breaks", "breaks_to_tabs",
            "old_agreement", "old_letters", "old_length"]
PART_SIZE = 2000


def rows(table):
    with table.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def documents(args):
    if args.collection in ("original", "original-mac"):
        for row in rows(CORPUS / "results.tsv"):
            if args.collection == "original-mac":
                if row["family"] != "Classic Mac":
                    continue
                reader = "libmwaw"
            else:
                reader = "Antiword"
            yield args.files / row["set"] / row["name"], row, reader
        return
    if args.collection == "binhex":
        for row in rows(CORPUS / "binhex.tsv"):
            if row["set"] == args.group:
                yield args.files / f"{int(row['index']):03d}.doc", row, "libmwaw"
        return
    if args.collection == "additional":
        # A separate follow-up after the first comparisons. The inventory
        # probe could not classify these containers before the reader ran.
        selected = {row["input"] for table in CORPUS.glob(f"review-{args.group}-[1-4].tsv")
                    for row in rows(table)
                    if row["reference"] == "none" and row["new_exit"] in ("0", "1")}
        for table in sorted(CORPUS.glob("division-[1-4].tsv")):
            for row in rows(table):
                if row["set"] == args.group and row["sha256"][:20] in selected:
                    yield args.files / (row["sha256"] + ".doc"), row, "Antiword"
        return
    if args.collection in ("laboratory", "os2", "dos", "lessons", "tutorials"):
        if args.collection == "dos":
            # The same document can be present in more than one distribution.
            unique = {}
            for row in rows(CORPUS / "division-dos.tsv"):
                if unique.setdefault(row["sha256"], row)["set"] != row["set"]:
                    raise ValueError("A DOS document appears in both sets.")
            selection = unique.values()
        elif args.collection in ("lessons", "tutorials"):
            selection = rows(CORPUS / f"laboratory-{args.collection}.tsv")
        else:
            selection = rows(CORPUS / "laboratory.tsv")
            os2 = args.collection == "os2"
            selection = [r for r in selection if ("OS2" in r["disk"]) == os2]
        for row in selection:
            if row["set"] == args.group:
                if args.collection == "dos" and row["family"] != "DOS Word":
                    reader = "none"
                else:
                    reader = "Antiword"
                yield args.files / (row["sha256"] + ".doc"), row, reader
        return
    assigned = {}
    for path in args.split:
        for row in rows(path):
            if assigned.setdefault(row["sha256"], row["set"]) != row["set"]:
                raise ValueError("An input appears in both sets.")
    selected = {digest for digest, group in assigned.items() if group == args.group}
    # The Macintosh archive uses separate filenames and a separate comparison.
    selected.difference_update(r["sha256"] for r in rows(CORPUS / "binhex.tsv"))
    for path in args.inventory:
        for row in rows(path):
            digest = row["sha256"]
            if digest not in selected:
                continue
            selected.remove(digest)
            if row["family"] == "Classic Mac":
                reader = "libmwaw"
            elif (row["family"] in ("Word 97 and later", "Word 6/95", "Early Windows", "DOS Word")
                  or (row["family"], row["version"]) in {
                      ("Other compound Word", "0x00c3"), ("Other compound", "99a66500")
                  }):
                reader = "Antiword"
            else:
                reader = "none"
            yield args.files / (digest + ".doc"), row, reader
    if selected:
        raise ValueError(f"{len(selected)} assigned documents are missing from the inventory.")


def mac_read(path, executable, library):
    """Run mwaw2text with its own library and a single read-only data fork."""
    command = [
        "unshare", "-rn", "--", "bwrap", "--unshare-pid", "--die-with-parent",
        "--clearenv", "--setenv", "LANG", "C.UTF-8", "--dev", "/dev",
        "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/lib", "/lib",
        "--ro-bind", "/lib64", "/lib64", "--ro-bind", executable, "/reader",
        "--ro-bind", library, "/local/libmwaw-0.3.so.3",
        "--setenv", "LD_LIBRARY_PATH", "/local",
        "--ro-bind", path, "/input.doc", "--", "/reader", "/input.doc",
    ]
    with tempfile.TemporaryFile() as output:
        try:
            result = subprocess.run(
                command, timeout=8, stdin=subprocess.DEVNULL, stdout=output,
                stderr=subprocess.DEVNULL, preexec_fn=restrict,
            )
        except subprocess.TimeoutExpired:
            return "timeout", None
        if result.returncode:
            return str(result.returncode), None
        output.seek(0)
        try:
            return "0", output.read().decode("utf-8")
        except UnicodeDecodeError:
            return "invalid UTF-8", None


def verify_original(row, old_status, old, status, other):
    """Check all measurements published with the original 144 documents."""
    values = [
        old_status, status, comparison(old, other),
        len(old) if old is not None else "", len(other) if other is not None else "",
        *details(old, other),
    ]
    columns = ["acwrd2tx", "antiword", "agreement", "characters", "reference_characters",
               "letters_and_numbers", "bars", "reference_bars", "replacements",
               "reference_replacements"]
    differences = [key for key, value in zip(columns, values)
                   if row[key] != (str(value) if value != "" else "unavailable")]
    return ", ".join(differences)


def change(old, new):
    if old is None:
        return ("neither read" if new is None else "newly read"), "", ""
    if new is None:
        return "now refused", "", ""
    if old == new:
        return "identical", 0, 0
    if old.replace("\t", "\n") != new.replace("\t", "\n"):
        # A row ending in a line feed can remove the need for the separator
        # that AcWrd2Tx would otherwise insert before the next document part.
        remove = {9: None, 10: None}
        if old.translate(remove) == new.translate(remove):
            return "separator count", "", ""
        return "text differs", "", ""
    line = sum(a == "\t" and b == "\n" for a, b in zip(old, new))
    return "separators", line, line + new.count("\t") - old.count("\t")


def measure(item, args):
    path, row, reader = item
    digest = row["sha256"]
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 << 20:
        raise ValueError(f"{digest} needs a regular document of at most 64 MiB.")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"The input no longer matches {digest}.")
    old_status, old = read(path, args.baseline)
    status, new = read(path, args.cli)
    if reader == "libmwaw":
        reference_status, other = mac_read(path, args.mwaw, args.library)
    elif reader == "Antiword":
        reference_status, other = read(path, args.antiword, args.maps)
    else:
        reference_status, other = "-", None
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise RuntimeError(f"An input changed during comparison of {digest}.")
    problem = ""
    if args.collection == "original":
        problem = verify_original(row, old_status, old, reference_status, other)
    # Private digests can identify very short passages. Publish the change
    # categories and counts, while keeping these digests with the raw results.
    hashes = [digest]
    with zipfile.ZipFile(args.output / (digest + ".zip"), "x", zipfile.ZIP_DEFLATED,
                         compresslevel=1) as archive:
        for key, value in (("old", old), ("new", new), ("reference", other)):
            if value is None:
                hashes.append("")
            else:
                raw = value.encode("utf-8")
                hashes.append(sha256(raw).hexdigest())
                archive.writestr(key + ".txt", raw)
    category, to_break, to_tab = change(old, new)
    agreement = comparison(new, other)
    letters = details(new, other)[0].replace("Antiword", "reference")
    first = ""
    if new is not None and other is not None and new != other:
        first = next((i for i, (a, b) in enumerate(zip(new, other)) if a != b),
                     min(len(new), len(other)))
    return [
        digest[:20], old_status, status, reader, reference_status, category,
        agreement, letters, len(new) if new is not None else "",
        len(other) if other is not None else "", first, to_break, to_tab,
        comparison(old, other), details(old, other)[0].replace("Antiword", "reference"),
        len(old) if old is not None else "",
    ], problem, hashes


def run(args):
    inputs = list(documents(args))
    # A new acquisition may list mirrors or editions in a different order.
    if args.collection == "expanded":
        inputs.sort(key=lambda item: item[1]["sha256"])
    keys = [r["sha256"] for _, r, _ in inputs]
    if not keys or len(set(k[:20] for k in keys)) != len(keys):
        raise ValueError("The selection is empty or has a repeated document identifier.")
    if not all(re.fullmatch(r"[a-f0-9]{64}", k) for k in keys):
        raise ValueError("Each document must have a complete SHA-256 digest.")
    if args.part is not None:
        start = (args.part - 1) * PART_SIZE
        inputs = inputs[start:start + PART_SIZE]
        if args.part < 1 or not inputs:
            raise ValueError("Choose an existing part, starting at 1.")
    args.output = args.output.resolve()
    if args.output.is_relative_to(CORPUS.parent):
        raise ValueError("Keep the outputs outside the repository.")
    readers = {reader for _, _, reader in inputs}
    required = ["baseline", "cli"]
    if "Antiword" in readers:
        required += ["antiword", "maps"]
    if "libmwaw" in readers:
        required += ["mwaw", "library"]
    for field in required:
        setattr(args, field, getattr(args, field).resolve(strict=True))
    os.umask(0o077)
    args.output.mkdir(mode=0o700, parents=True)
    changed = Counter()
    agreement = Counter()
    failures = 0
    with (args.output / "checks.tsv").open("x", encoding="utf-8", newline="") as stream, \
            (args.output / "hashes.tsv").open("x", encoding="utf-8", newline="") as fingerprints:
        hashes = csv.writer(fingerprints, delimiter="\t", lineterminator="\n")
        hashes.writerow(["input_sha256", "old_sha256", "new_sha256", "reference_sha256"])
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADINGS)
        with multiprocessing.Pool(args.workers) as pool:
            print(f"Comparing {len(inputs)} documents offline.", flush=True)
            for i, (record, problem, digests) in enumerate(pool.imap(partial(measure, args=args), inputs), 1):
                writer.writerow(record)
                hashes.writerow(digests)
                changed[record[5]] += 1
                agreement[record[6]] += 1
                if problem:
                    print(f"{record[0]} differs from the original report in {problem}.", flush=True)
                    failures += 1
                if i % 100 == 0:
                    stream.flush()
                    fingerprints.flush()
                    print(f"Checked {i} of {len(inputs)} documents.", flush=True)
    print("Changes since 0.0.1", dict(changed))
    print("Agreement with the other readers", dict(agreement))
    if failures:
        raise SystemExit("Check the tools and the results before using these measurements.")
    if readers != {"none"} and agreement["unavailable"] == len(inputs):
        print("No paired output. Check the reference reader and its support for this format.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", choices=("original", "original-mac", "binhex", "expanded",
                                              "laboratory", "os2", "dos", "lessons", "tutorials",
                                              "additional"))
    parser.add_argument("files", type=Path, help="Local folder with the verified inputs")
    parser.add_argument("output", type=Path, help="New private folder for outputs and counts")
    parser.add_argument("--baseline", type=Path, required=True, help="Version 0.0.1 executable")
    parser.add_argument("--cli", type=Path, default=Path("target/release/acwrd2tx"))
    parser.add_argument("--antiword", type=Path, default=Path("/usr/bin/antiword"))
    parser.add_argument("--maps", type=Path, default=Path("/usr/share/antiword"))
    parser.add_argument("--mwaw", type=Path, default=Path("/usr/bin/mwaw2text"))
    parser.add_argument("--library", type=Path, default=Path("/usr/lib/x86_64-linux-gnu/libmwaw-0.3.so.3"))
    parser.add_argument("--group", choices=("development", "evaluation"), default="development")
    parser.add_argument("--inventory", type=Path, nargs="+", help="Tables of new inputs")
    parser.add_argument("--split", type=Path, nargs="+", help="Assignments from corpus/reserve.py")
    parser.add_argument("--part", type=int, help="Compare one group of 2,000 documents, starting at 1")
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=2)
    args = parser.parse_args()
    if args.collection == "expanded" and not (args.inventory and args.split):
        parser.error("Provide both --inventory and --split for the expanded collection.")
    run(args)
