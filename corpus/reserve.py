"""Group related documents and reserve whole groups before anyone tests a reader.

Run in the repository root. See docs/evaluation.md for the input tables and
the limits of these similarity checks. This program never runs a Word reader.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import blake2b, sha256
from itertools import combinations
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).parent
TOKEN = re.compile(rb"[a-z0-9]{2,48}")
# Keep a reproducible sample of the same fragments across related documents.
SAMPLE = 256


def read_table(path, delimiter="\t"):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def verified(path, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 << 20:
        raise ValueError(f"{digest} needs a regular document of at most 64 MiB.")
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"The document no longer matches {digest}.")
    return data


def sketches(data):
    """Match both aligned binary blocks and phrases shifted by an edit."""
    # Bound the work on a long document to its beginning, middle and end.
    spans = [data]
    if len(data) > 65536:
        middle = len(data) // 64 * 32
        end = len(data) // 32 * 32
        spans = [data[:32768], data[middle:middle + 16384], data[end - 16384:end]]
    blocks, phrases = set(), set()
    for part in spans:
        for start in range(0, len(part) - 31, 32):
            block = part[start:start + 32]
            if len(set(block)) >= 8:
                blocks.add(blake2b(block, digest_size=12).digest())
        # These anchors can catch shifts by one or more bytes. They work best
        # on Latin text. They provide no evidence for the document language.
        words = TOKEN.findall(part.replace(b"\0", b"").lower())
        for i in range(len(words) - 4):
            if (words[i][0] + words[i][-1]) % 4 == 0:
                phrase = b" ".join(words[i:i + 5])
                phrases.add(blake2b(phrase, digest_size=12).digest())
    return sorted(blocks)[:SAMPLE], sorted(phrases)[:SAMPLE]


def matches(index, minimum, fraction):
    """Exclude common boilerplate, then count matches within candidate pairs."""
    counts = Counter()
    overlaps = Counter()
    for files in index.values():
        if len(files) <= 8:
            counts.update(files)
            overlaps.update(combinations(files, 2))
    for (a, b), count in overlaps.items():
        if count >= minimum and count >= fraction * min(counts[a], counts[b]):
            yield a, b


def family_name(row):
    """Give revised or numbered copies a common source label."""
    url = urlsplit(row.get("url", ""))
    path = unquote(url.fragment or url.path)
    stem = Path(path).stem.casefold()
    issue = re.match(r"(?:tdf|bnc|bug|fdo)[_-]?\d+", stem)
    if issue:
        return issue[0]
    return re.sub(r"(?:[-_ ](?:copy|v?\d+|rev\d+))+$", "", stem)


def divide(known, candidates):
    """Use a stable component identifier even when the candidate list is reordered."""
    roots = {}
    labels = {}

    def find(item):
        while roots[item] != item:
            roots[item] = roots[roots[item]]
            item = roots[item]
        return item

    def join(one, two):
        low, high = sorted((find(one), find(two)))
        roots[high] = low

    files = {}
    rows = {}
    original = set()
    locked = set()
    for entries, previous in ((known, True), (candidates, False)):
        for row, path in entries:
            digest = row["sha256"]
            roots.setdefault(digest, digest)
            files.setdefault(digest, path)
            rows.setdefault(digest, row)
            if previous:
                original.add(digest)
                if row.get("reserved"):
                    locked.add(digest)
            for label, value in (("declared", row.get("group")), ("name", family_name(row))):
                if value and value not in ("unknown", "download", "none", "-"):
                    join(digest, labels.setdefault((row["source"], label, value), digest))

    aligned, shifted = defaultdict(list), defaultdict(list)
    for position, (digest, path) in enumerate(sorted(files.items()), 1):
        if position == 1 or position % 100 == 0:
            print(f"Checking document {position} of {len(files)}.", flush=True)
        for index, keys in zip((aligned, shifted), sketches(verified(path, digest))):
            for key in keys:
                index[key].append(digest)
    for index, minimum, fraction in ((aligned, 12, 0.5), (shifted, 8, 0.2)):
        for pair in matches(index, minimum, fraction):
            join(*pair)

    # Previously inspected groups stay available to developers. Within each
    # layout, select whole new groups by hash before measuring any outcomes.
    old_groups = {find(digest) for digest in original}
    reserved = {find(digest) for digest in locked}
    if not reserved.isdisjoint({find(digest) for digest in original - locked}):
        raise ValueError("A potential relative crosses an existing division. Review before testing.")
    groups = defaultdict(set)
    families = defaultdict(set)
    for digest, row in rows.items():
        groups[row["family"], row["version"]].add(find(digest))
        families[row["family"]].add(find(digest))

    # Include independently labeled non-English documents whenever an entire
    # meeting series can be held back. Choose by known language coverage,
    # before learning whether an extraction succeeds.
    languages = defaultdict(set)
    for row, _ in candidates:
        group = find(row["sha256"])
        if (group not in old_groups and row.get("kind") == "institutional"
                and row.get("language") not in (None, "", "unknown", "en", "English")):
            languages[group].add(row["language"])
    if languages:
        reserved.add(min(languages, key=lambda group: (-len(languages[group]), group)))

    for bucket, all_groups in sorted(groups.items()):
        eligible = sorted(all_groups - old_groups)
        if eligible and len(families[bucket[0]]) > 1:
            target = max(1, (len(eligible) + 2) // 4)
            for group in eligible:
                if len(reserved & all_groups) >= target:
                    break
                if len(families[bucket[0]] - reserved - {group}) > 0:
                    reserved.add(group)

    for digest in sorted(set(rows) - original):
        group = find(digest)
        role = "evaluation" if group in reserved else "development"
        yield digest, group, role, "yes" if group in old_groups else "no"


def main(args):
    baseline = read_table(HERE / "manifest.csv", ",")
    known = [(row, args.samples / row["set"] / row["name"]) for row in baseline]
    for row in read_table(HERE / "binhex.tsv"):
        row.update(source="libmwaw", family="Classic Mac", reserved=row["set"] == "evaluation")
        known.append((row, args.forks / f"{int(row['index']):03d}.doc"))
    candidates = []
    for row in (r for path in args.candidates for r in read_table(path)):
        if not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]):
            raise ValueError("Provide the SHA-256 digest of every candidate.")
        candidates.append((row, args.files / (row["sha256"] + ".doc")))
    if not candidates:
        raise ValueError("The candidate list is empty.")
    result = list(divide(known, candidates))
    with args.output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["sha256", "component", "set", "related_to_earlier_set"])
        writer.writerows(result)
    print(f"Assigned {len(result)} new documents across {len({r[1] for r in result})} groups.")
    print(f"Reserved {sum(r[2] == 'evaluation' for r in result)} of those documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path, help="Verified 0.0.1 sample directory")
    parser.add_argument("forks", type=Path, help="Decoded Macintosh data forks by archive index")
    parser.add_argument("files", type=Path, help="New documents named by SHA-256 with a .doc suffix")
    parser.add_argument("candidates", type=Path, nargs="+", help="Tab-separated acquisition tables")
    parser.add_argument("output", type=Path, help="New tab-separated assignment table")
    main(parser.parse_args())
