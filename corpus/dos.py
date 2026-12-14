#!/usr/bin/env python3
"""Verify the DOS and Xenix samples, optionally retrieving missing documents.

The default group excludes all independent evaluation documents. See docs/dos.md
for the source inventories, limitations, and procedure for repeating comparisons.
"""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import os
from pathlib import Path
import re
from urllib.parse import urldefrag
from urllib.request import Request, urlopen
import zlib

INVENTORY = Path(__file__).with_name("division-dos.tsv")
REPOSITORY = INVENTORY.resolve().parents[1]


def download(row):
    """Retrieve a ZIP member, part of a floppy image, or one standalone document."""
    source = urldefrag(row["url"]).url
    method = row["method"]
    start, size, stored = (int(row[key]) for key in ("offset", "bytes", "compressed"))
    if not (0 <= start < 4 << 20 and 0 < size <= 65536 and 0 < stored <= 65536):
        raise ValueError("The sample exceeds the recorded acquisition limits.")
    if not source.startswith(("https://archive.org/download/", "https://retrocmp.de/software/")):
        raise ValueError("Unrecognized document source.")
    if method == "8":
        # The offsets point directly to the compressed document data, after
        # the member name and local ZIP header. No programs are extracted.
        interval = f"bytes={start}-{start + stored - 1}"
        with urlopen(Request(source, headers={"Range": interval}), timeout=45) as response:
            if response.status != 206:
                raise ValueError("The archive did not serve a partial response.")
            raw = response.read(stored + 1)
        stream = zlib.decompressobj(-15)
        result = stream.decompress(raw, size + 1)
        if len(raw) != stored or not stream.eof or stream.unused_data:
            raise ValueError("The archived document is incomplete or has trailing data.")
        return result
    if method == "0" and not start:
        with urlopen(source, timeout=45) as response:
            return response.read(size + 1)
    if method not in ("floppy", "eight-sectors") or start + size > 368640:
        raise ValueError("The floppy sample has an invalid location.")
    # The archive supplies an individual floppy image as a sequential stream.
    # Retain only the document. The Word 1.10 image adds a ninth, unused sector
    # to each eight-sector track. Offsets refer to its original logical bytes.
    result = bytearray()
    position = 0
    with urlopen(source, timeout=45) as response:
        while position < start + size:
            block = response.read(4096)
            if not block:
                raise ValueError("The floppy image ended before the document did.")
            if position + len(block) > start:
                result.extend(block[max(0, start - position):start + size - position])
            position += len(block)
            if method == "eight-sectors" and position < start + size:
                if response.read(512) != b"\xf6" * 512:
                    raise ValueError("The expected padding after a Word 1.10 track is absent.")
    return bytes(result)


def check(row, directory, fetch):
    digest = row["sha256"]
    if not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Invalid SHA-256 digest.")
    target = directory / (digest + ".doc")
    if target.is_symlink():
        raise ValueError(f"{target} must be a regular file.")
    cached = target.exists()
    if cached:
        if not target.is_file() or target.stat().st_size != int(row["bytes"]):
            raise ValueError(f"Unexpected sample size or type for {target}.")
        data = target.read_bytes()
    elif fetch:
        data = download(row)
    else:
        raise FileNotFoundError(f"Missing sample {digest}. Use --fetch to retrieve it.")
    if len(data) != int(row["bytes"]) or sha256(data).hexdigest() != digest:
        raise ValueError(f"The bytes of {row['name']} differ from the inventory.")
    if not cached:
        with target.open("xb") as stream:
            stream.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Private sample directory outside the repository")
    parser.add_argument("--group", choices=("development", "evaluation"), default="development")
    parser.add_argument("--fetch", action="store_true", help="Download missing samples")
    args = parser.parse_args()
    directory = args.directory.resolve()
    if directory.is_relative_to(REPOSITORY):
        parser.error("Choose a private directory outside the repository.")
    os.umask(0o077)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with INVENTORY.open(encoding="utf-8", newline="") as stream:
        samples = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            prior = samples.setdefault(row["sha256"], row)
            if row["set"] != prior["set"]:
                raise ValueError("Duplicate samples occur in different groups.")
    selection = [r for r in samples.values() if r["set"] == args.group]
    totals = Counter()
    failures = 0
    for index, row in enumerate(selection, 1):
        print(f"Checking {index} of {len(selection)}. {row['source']} {row['name']}", flush=True)
        try:
            check(row, directory, args.fetch)
            totals[row["family"]] += 1
        except (OSError, ValueError, zlib.error) as error:
            print(f"Could not verify {row['sha256']}. {error}", flush=True)
            failures += 1
    for family, count in sorted(totals.items()):
        print(f"Verified {count} in the {family} group.")
    print(f"{failures} sample checks failed.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
