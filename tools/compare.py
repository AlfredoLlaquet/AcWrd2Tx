"""Measure agreement with a separately installed copy of Antiword on Linux.

The two programs read one document at a time in separate, offline processes.
This script records only hashes, counts and outcomes. Public material stays local.
"""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import resource
import subprocess
import tempfile


def restrict():
    for limit, value in (
        (resource.RLIMIT_AS, 768 << 20), (resource.RLIMIT_CPU, 5),
        (resource.RLIMIT_FSIZE, 32 << 20), (resource.RLIMIT_CORE, 0)
    ):
        resource.setrlimit(limit, (value, value))


def read(path, executable, maps=None):
    command = [
        "unshare", "-rn", "--", "bwrap", "--unshare-pid", "--die-with-parent",
        "--clearenv", "--setenv", "LANG", "C.UTF-8", "--dev", "/dev",
        "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/lib", "/lib",
        "--ro-bind", "/lib64", "/lib64", "--ro-bind", executable, "/reader",
        "--ro-bind", path, "/input.doc",
    ]
    if maps is None:
        command += ["--", "/reader", "/input.doc"]
    else:
        command += [
            "--ro-bind", maps, "/mapping", "--setenv", "ANTIWORDHOME", "/mapping",
            "--", "/reader", "-w", "0", "-m", "UTF-8.txt", "/input.doc",
        ]
    with tempfile.TemporaryFile() as output:
        try:
            result = subprocess.run(
                command, timeout=8, stdin=subprocess.DEVNULL, stdout=output,
                stderr=subprocess.DEVNULL, preexec_fn=restrict,
            )
        except subprocess.TimeoutExpired:
            return "timeout", None
        if result.returncode not in ((0, 1) if maps is None else (0,)):
            return str(result.returncode), None
        output.seek(0)
        try:
            return str(result.returncode), output.read().decode("utf-8")
        except UnicodeDecodeError:
            return "invalid UTF-8", None


def comparison(ours, other):
    if ours is None or other is None:
        return "unavailable"
    if ours == other:
        return "identical"
    if other == "\n" + ours:
        return "one initial line feed"
    # This descriptive bucket never counts as an exact match.
    if without_separators(ours) == without_separators(other):
        return "spacing differs"
    if Counter(ours) == Counter(other):
        return "order differs"
    return "content differs"


def without_separators(text):
    return text.translate({ord(c): None for c in " \n\t\r"})


def details(ours, other):
    """Describe discrepancies without treating any shortcut as an exact comparison."""
    if ours is None or other is None:
        return [""] * 5
    first = "".join(c for c in ours if c.isalnum())
    second = "".join(c for c in other if c.isalnum())
    if first == second:
        relation = "same"
    elif first and first in second:
        relation = "only AcWrd2Tx is contained"
    elif second and second in first:
        relation = "only Antiword is contained"
    else:
        relation = "different"
    return [relation, ours.count("|"), other.count("|"), ours.count("�"), other.count("�")]


def compare(folder, cli, antiword, maps, results):
    documents = sorted(p for p in folder.resolve().iterdir() if p.suffix.lower() in {".doc", ".dot"})
    if not documents:
        raise ValueError("The selected directory contains no sample documents.")
    print(f"Comparing {len(documents)} files offline.", flush=True)
    records = []
    for path in documents:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 << 20:
            raise ValueError("Expected regular sample files up to 64 MiB.")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        status, ours = read(path, cli)
        reference, other = read(path, antiword, maps)
        if digest != hashlib.sha256(path.read_bytes()).hexdigest():
            raise RuntimeError("The input changed during comparison.")
        records.append([
            digest, status, reference, comparison(ours, other),
            len(ours) if ours is not None else "", len(other) if other is not None else "",
            *details(ours, other),
        ])
    if len(set(row[0] for row in records)) != len(records):
        raise ValueError("Remove duplicate files from the collection before reporting results.")
    headings = ["sha256", "acwrd2tx", "antiword", "agreement", "characters", "reference_characters"]
    headings += ["letters_and_numbers", "bars", "reference_bars", "replacements", "reference_replacements"]
    with results.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(headings)
        writer.writerows(records)
    for i in [1, 2, 3]:
        print(headings[i], dict(Counter(record[i] for record in records)))
    content = [row for row in records if row[3] == "content differs"]
    print("Character diagnostics for content differences", dict(Counter(row[6] for row in content)))
    print("Antiword used more vertical bars in", sum(row[8] > row[7] for row in content), "of these files.")
    if not any(row[3] != "unavailable" for row in records):
        raise RuntimeError("No outputs could be compared. Check the readers and isolation tools.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local directory with deduplicated test files")
    parser.add_argument("results", type=Path, help="New local table for measurements")
    parser.add_argument("--cli", type=Path, default=Path("target/release/acwrd2tx"))
    parser.add_argument("--antiword", type=Path, default=Path("/usr/bin/antiword"))
    parser.add_argument("--maps", type=Path, default=Path("/usr/share/antiword"))
    args = parser.parse_args()
    compare(args.folder, args.cli.resolve(strict=True), args.antiword.resolve(strict=True),
            args.maps.resolve(strict=True), args.results)
