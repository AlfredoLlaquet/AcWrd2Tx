#!/usr/bin/env python3
"""Check or acquire the public test files listed in manifest.csv. See docs/corpus.md."""

import argparse
import csv
import hashlib
import io
import re
import struct
import sys
import urllib.parse
import urllib.request
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

from identify import block_signatures, classify, similar_pairs

MANIFEST = Path(__file__).with_name("manifest.csv")
SETS = ("development", "evaluation")
MAX_FILE = 3_000_000
MAX_COLLECTION = 32_000_000


def load_manifest():
    with MANIFEST.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or sum(int(row["bytes"]) for row in rows) > MAX_COLLECTION:
        raise ValueError("The collection is empty or over the download budget.")
    for field in ("name", "sha256"):
        if len({row[field] for row in rows}) != len(rows):
            raise ValueError(f"The manifest repeats a {field} value.")
    for field in ("group", "source"):
        members = {}
        for row in rows:
            if members.setdefault(row[field], row["set"]) != row["set"]:
                raise ValueError(f"A {field} appears on both sides of the split.")
    for row in rows:
        if (
            row["set"] not in SETS
            or not re.fullmatch(r"[a-zA-Z0-9._-]+\.(?:doc|dot)", row["name"])
            or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"])
            or not 1 <= int(row["bytes"]) <= MAX_FILE
            or not row["url"].startswith("https://")
        ):
            raise ValueError("A manifest entry is invalid.")
    return rows


def download(url, limit):
    with urllib.request.urlopen(url, timeout=20) as response:
        if not response.url.startswith("https://"):
            raise ValueError("The server redirected to an insecure address.")
        return response.read(limit + 1)


@lru_cache(maxsize=1)
def archive(url, revision):
    content = download(url, MAX_FILE)
    if len(content) > MAX_FILE or hashlib.sha256(content).hexdigest() != revision:
        raise ValueError("The archive has changed. Its contents were not opened.")
    return content


def fetch(row):
    size = int(row["bytes"])
    url, fragment = urllib.parse.urldefrag(row["url"])
    if not fragment:
        return download(url, size)
    if not re.fullmatch(r"member=[0-4]", fragment):
        raise ValueError("The requested archive member is outside the selection.")
    # Read a single pinned member into memory. Never unpack archive paths onto disk.
    with zipfile.ZipFile(io.BytesIO(archive(url, row["revision"]))) as compressed:
        member = compressed.infolist()[int(fragment[7:])]
        if member.file_size != size:
            raise ValueError("The selected archive member has an unexpected length.")
        with compressed.open(member) as stream:
            return stream.read(size + 1)


def inspect(row, cache, allow_download):
    directory = cache / row["set"]
    path = directory / row["name"]
    if directory.is_symlink() or path.is_symlink():
        raise ValueError("The cache entry is a symbolic link.")
    new = not path.exists()
    if new and allow_download:
        data = fetch(row)
    else:
        with path.open("rb") as stream:
            data = stream.read(int(row["bytes"]) + 1)
    if len(data) != int(row["bytes"]) or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError("The size or SHA-256 digest differs from the original.")
    if classify(data) != (row["family"], row["version"], row["confidence"]):
        raise ValueError("The probe and the catalog disagree about the header.")
    if new:
        directory.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    return block_signatures(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="A private sample directory outside the repository")
    parser.add_argument("--set", choices=SETS, help="Check just one collection")
    parser.add_argument("--fetch", action="store_true", help="Download missing samples")
    args = parser.parse_args()
    cache = args.cache.resolve()
    if cache.is_relative_to(MANIFEST.resolve().parents[1]):
        parser.error("Choose a cache outside the source tree.")
    rows = [r for r in load_manifest() if not args.set or r["set"] == args.set]
    signatures = {}
    counts = Counter()
    failures = 0
    for i, row in enumerate(rows, 1):
        name = row["name"]
        print(f"Checking {i} of {len(rows)} — {name}", file=sys.stderr, flush=True)
        try:
            signatures[name] = inspect(row, cache, args.fetch)
            counts[row["family"]] += 1
        except (OSError, ValueError, IndexError, struct.error, zipfile.BadZipFile) as error:
            print(f"{name} could not be verified. {error}", file=sys.stderr)
            failures += 1
    if not args.set and not failures:
        groups = {r["name"]: r["group"] for r in rows}
        pairs = list(similar_pairs(signatures))
        print(f"The similarity check found {len(pairs)} candidate pairs.")
        for left, right in pairs:
            if groups[left] != groups[right]:
                print(f"Review the grouping of {left} and {right}.", file=sys.stderr)
                failures += 1
    for family, count in sorted(counts.items()):
        print(f"{count:3}  {family}")
    print(f"Verified {len(signatures)} of {len(rows)} samples. Issues to review — {failures}.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
