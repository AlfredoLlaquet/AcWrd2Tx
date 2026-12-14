"""Reopen selected development documents in Writer and count disputed passages.

These diagnostics discard punctuation and spacing. Run review.py separately
to compare the complete output. Keep all document copies outside the repository.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import os
from pathlib import Path
from xml.etree import ElementTree

from compare import read
from review import CORPUS, rows
from review_writer import export

CASES = (
    "a263d7c30ef3dea81ace", "90052e0c101cd56e5c9b", "5018339a0d03fd23cbd3",
    "bf14a9b381c65aeb75d7", "3f60a1436cd40b2d33e6", "e7114746961ea3a777c6",
    "afa41f58f0758729994e", "b636fb4e3f6d278e9ca2", "d2e23051aa747a4b444d",
    "5585193e89cd53687b8c", "47ff8c99d08ba375f35d", "4aa826b6ff4941205082",
    "59fe582f2b2c23530cab", "e2e07b9b860d80dbe5e6", "ee6c3d6c3c64c8c94928",
    "efe08c3e6981b023287f",
    "b1d2049206a058426fff", "9234f2b413fc9302e530", "940f20e9a2aea40811b4",
    "e64ab848912c24b8a5b7",
    "bf0e46d6cbcc96af3be8", "0427bc7b8c9aa5d37123", "0626a0f7f8430b87d693",
    "3f812b69a0bd4e2524e9", "265b09db1543ec46a5ee", "050ff1c9293c4a0d1f90",
    "7957ab3f71142bb61b87",
)


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


def letters(text):
    return "".join(character for character in text if character.isalnum())


def paragraphs(element, exclude=(), inside=False):
    """Walk paragraphs and headings exactly once, including nested paragraphs."""
    if tag(element) in exclude:
        return ""
    inside = inside or tag(element) in ("p", "h")
    parts = [element.text or ""] if inside else []
    for child in element:
        parts.append(paragraphs(child, exclude, inside))
        if inside:
            parts.append(child.tail or "")
    return "".join(parts)


def numeric_prefixes(ours, other):
    """Report only when every difference is an extra leading number."""
    first = list(filter(None, map(letters, ours.splitlines())))
    second = list(filter(None, map(letters, other.splitlines())))
    if len(first) != len(second):
        return "", ""
    count = digits = 0
    for left, right in zip(first, second):
        if left != right:
            prefix = right[:-len(left)]
            if not right.endswith(left) or not prefix.isdecimal():
                return "", ""
            count += 1
            digits += len(prefix)
    return count, digits


def portions(body, name, absent_from=None):
    candidates = {letters(paragraphs(e)) for e in body.iter() if tag(e) == name}
    return [s for s in candidates if len(s) >= 12 and (absent_from is None or s not in absent_from)]


def inspect(root, ours, other):
    for element in root.findall(".//{*}binary-data"):
        element.clear()
    body = root.find(".//{*}body")
    counts = Counter(tag(e) for e in body.iter())
    first, second = letters(ours), letters(other)
    whole = letters(paragraphs(body))
    main = letters(paragraphs(body, ("text-box", "tracked-changes", "annotation")))
    visible = letters(paragraphs(body, ("tracked-changes",)))
    running = [letters(paragraphs(e)) for e in root.iter()
               if tag(e) in ("header", "footer", "header-left", "footer-left")]
    boxes = [letters(paragraphs(e)) for e in body.iter() if tag(e) == "text-box"]
    non_ascii = ["".join(c for c in value if not c.isascii()) for value in (whole, first, second)]
    labels, digits = numeric_prefixes(ours, other)
    result = {
        "reader_letters": len(first), "antiword_letters": len(second),
        "writer_body_letters": len(whole), "body_equals_reader": whole == first,
        "main_letters": len(main), "reader_starts_with_main": first.startswith(main) if main else "",
        "running_letters": sum(map(len, running)), "text_boxes": counts["text-box"],
        "list_items": counts["list-item"], "numbered_lines": labels, "extra_digits": digits,
        "page_numbers": counts["page-number"], "deletions": counts["deletion"],
        "same_letter_counts_between_readers": Counter(first) == Counter(second),
        "same_letter_counts_as_writer": Counter(first) == Counter(whole),
        "boxes_in_reader": sum(bool(s) and s in first for s in boxes),
        "boxes_in_antiword": sum(bool(s) and s in second for s in boxes),
        "non_ascii_body_letters": len(non_ascii[0]),
        "non_ascii_reader_matches_body": non_ascii[0] == non_ascii[1] if non_ascii[0] else "",
        "non_ascii_antiword_matches_body": non_ascii[0] == non_ascii[2] if non_ascii[0] else "",
    }
    for name, sequences in (("rows", portions(body, "table-row")),
                            ("deleted", portions(body, "deletion", visible))):
        result[name] = len(sequences)
        result[name + "_in_reader"] = sum(s in first for s in sequences)
        result[name + "_in_antiword"] = sum(s in second for s in sequences)
    return result


def compare(digest, args):
    source = args.files / (digest + ".doc")
    if (source.is_symlink() or not source.is_file() or source.stat().st_size > 64 << 20
            or sha256(source.read_bytes()).hexdigest() != digest):
        raise ValueError(f"Expected an unchanged copy of {digest}.")
    directory = args.output / digest
    directory.mkdir(mode=0o700)
    status = export(source, directory, args.office)
    document = directory / "input.fodt"
    if (status != "exported" or document.is_symlink() or not document.is_file()
            or document.stat().st_size > 64 << 20):
        raise ValueError(f"No usable Writer export for {digest}.")
    _, ours = read(source, args.cli)
    _, other = read(source, args.antiword, args.maps)
    if ours is None or other is None or sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Both comparison readers must finish on an unchanged copy of {digest}.")
    return inspect(ElementTree.parse(document).getroot(), ours, other)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, help="Verified additional files named by SHA-256")
    parser.add_argument("output", type=Path, help="New folder for private Writer exports")
    parser.add_argument("--cli", type=Path, default=Path("target/release/acwrd2tx"))
    parser.add_argument("--office", type=Path, default=Path("/usr/lib/libreoffice"))
    parser.add_argument("--antiword", type=Path, default=Path("/usr/bin/antiword"))
    parser.add_argument("--maps", type=Path, default=Path("/usr/share/antiword"))
    args = parser.parse_args()
    for field in ("cli", "office", "antiword", "maps", "files"):
        setattr(args, field, getattr(args, field).resolve(strict=True))
    args.output = args.output.resolve()
    if args.output.is_relative_to(CORPUS.parent):
        parser.error("Choose a private destination outside the repository.")
    selected = [r["sha256"] for path in CORPUS.glob("division-[1-4].tsv") for r in rows(path)
                if r["set"] == "development" and r["sha256"][:20] in CASES]
    by_key = {digest[:20]: digest for digest in selected}
    if set(by_key) != set(CASES) or len(selected) != len(CASES):
        parser.error("Each selected document must have one development assignment.")
    os.umask(0o077)
    args.output.mkdir(mode=0o700, parents=True)
    records = []
    for key in CASES:
        print("Checking", key, flush=True)
        records.append(dict(input=key, **compare(by_key[key], args)))
    with (args.output / "cases.tsv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
