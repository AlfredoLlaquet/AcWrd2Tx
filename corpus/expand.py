#!/usr/bin/env python3
"""Verify the second public collection. See docs/collections.md before downloading."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
import re
import struct
import sys
import urllib.request
import zipfile

from identify import classify

HERE = Path(__file__).resolve().parent
GOV = "https://digitalcorpora.s3.amazonaws.com/corpora/files/govdocs1/by_type/doc.zip"
VERSION = "BZBgCOtnXHZpTp0OgRSOCkbeHiWAoJHJ"
LENGTH = 17657215491
TAIL = 8388608
TAIL_HASH = "4972beb9d8257ca09a4f20e1af63518427f8a54ebc2bb0ca23f2a5300b8bb913"
LIMIT = 16_000_000

# Each short list checks an independently published language label. Requiring
# different words avoids treating a repeated heading as the whole document.
WORDS = {
    "Spanish": "de la los las del que en con para por se una el al más como sobre sus",
    "French": "de la les des le un du pour est dans et une sur au aux par que en",
    "Russian": "на в с и или для по что о от не года об из также как при до",
    "Arabic": "في من على أو إلى عن التي هذا هذه أن بشأن بين وفي مع ذلك أجل",
    "Chinese": "的 会议 发展 和 为 国际 有关 在 年 生物 世界 国家 对 联合 信息 一个",
    "Japanese": "の する こと ください 日 月 場合 年 者 名 について に 研究 事業 報告 書",
}
ENCODINGS = {
    "Arabic": "cp1256",
    "Russian": "cp1251",
    "Chinese": "gbk",
    "Japanese": "cp932",
}


def corroborated(data, language):
    """Check vocabulary without consulting either reader or returning document text."""
    words = set(WORDS[language].split())
    for codec, start in (("utf-16le", 0), ("utf-16le", 1), (ENCODINGS.get(language, "cp1252"), 0)):
        raw = data[start:].decode(codec, errors="replace").lower()
        if language in {"Chinese", "Japanese"}:
            counts = {word: raw.count(word) for word in words if word in raw}
        else:
            counts = Counter(word for word in re.findall(r"[^\W\d_]+", raw) if word in words)
        if len(counts) >= 5 and sum(counts.values()) >= 15:
            return True
    return False


def probe(data):
    """Use the original header checks but distinguish unknowns from known controls."""
    try:
        family, version, confidence = classify(data)
    except (ValueError, IndexError, struct.error):
        return "Unresolved compound", "unknown", "probe could not locate a usable header"
    if family == "Control":
        if data.startswith(b"PK\x03\x04"):
            return "ZIP container", "unknown", "signature"
        if data.startswith(b"{\\rtf"):
            return "RTF", "unknown", "signature"
        return "Unidentified", "unknown", "no recognized Word header"
    return family, version, confidence


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def records():
    """Each cache filename comes from the digest, never the source URL."""
    tables = ["expanded.tsv"] + [f"expanded-govdocs-{part}.tsv" for part in range(1, 8)]
    for path in (HERE / name for name in tables):
        for row in read_rows(path):
            yield dict(row, name=row["sha256"] + ".doc")


def fetch(url, size, offset=None):
    if not url.startswith("https://") or not 1 <= size <= LIMIT:
        raise ValueError("The address or download size is outside the collection limits.")
    request = urllib.request.Request(url)
    if offset is not None:
        interval = f"{offset}-{offset + size - 1}"
        request.add_header("Range", f"bytes={interval}")
    with urllib.request.urlopen(request, timeout=45) as response:
        if not response.url.startswith("https://"):
            raise ValueError("The download service redirected to an insecure address.")
        if offset is not None and (
            response.status != 206
            or response.headers.get("Content-Range") != f"bytes {interval}/{LENGTH}"
            or response.headers.get("X-Amz-Version-Id") != VERSION
        ):
            raise ValueError("The repository did not return the selected range of the pinned ZIP.")
        data = response.read(size + 1)
    if len(data) != size:
        raise ValueError("The number of downloaded bytes has changed.")
    return data


class SelectedRanges:
    """Let Python's ZIP reader see the central directory and one group of members."""

    def __init__(self):
        self.tail = fetch(GOV, TAIL, LENGTH - TAIL)
        if sha256(self.tail).hexdigest() != TAIL_HASH:
            raise ValueError("The ZIP directory no longer matches the original.")
        self.position = 0
        self.start = 0
        self.window = b""

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = (0, self.position, LENGTH)[whence] + offset
        if not 0 <= self.position <= LENGTH:
            raise ValueError("The ZIP reader sought a position outside the archive.")
        return self.position

    def read(self, size=-1):
        stop = LENGTH if size < 0 else min(LENGTH, self.position + size)
        for start, data in ((LENGTH - TAIL, self.tail), (self.start, self.window)):
            if start <= self.position <= stop <= start + len(data):
                result = data[self.position - start : stop - start]
                self.position = stop
                return result
        raise ValueError("The ZIP member extends beyond the selected range.")


def windows(members, wanted):
    """Group adjacent selected members. Never download an intervening document."""
    batch = []
    stop = 0
    for index, info in enumerate(members):
        start = info.header_offset
        stop = members[index + 1].header_offset if index + 1 < len(members) else LENGTH - TAIL
        if batch and (info.filename not in wanted or stop - batch[0].header_offset > TAIL):
            yield batch, start
            batch = []
        if info.filename in wanted:
            batch.append(info)
    if batch:
        yield batch, stop


def verify(row, data):
    if len(data) != int(row["bytes"]) or sha256(data).hexdigest() != row["sha256"]:
        raise ValueError("The document size or digest changed.")
    if probe(data) != (row["family"], row["version"], row["confidence"]):
        raise ValueError("The document header disagrees with the catalog.")
    if row["language_evidence"] == "publisher and vocabulary" and not corroborated(data, row["language"]):
        raise ValueError("The vocabulary check failed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="A private folder outside the repository")
    parser.add_argument("--fetch", action="store_true", help="Download missing samples")
    parser.add_argument("--source", help="Check one source, such as Govdocs1")
    args = parser.parse_args()
    cache = args.cache.resolve()
    files = cache / "files"
    if cache.is_relative_to(HERE.parent) or files.is_symlink():
        parser.error("Choose a private cache outside the repository without a files symlink.")
    rows = [r for r in records() if not args.source or r["source"] == args.source]
    if not rows or len(rows) > 16000 or sum(int(r["bytes"]) for r in rows) > 3_000_000_000:
        parser.error("This selection is empty or beyond the collection limits.")
    if args.fetch:
        files.mkdir(parents=True, exist_ok=True)
    ready = set()
    wanted = {}
    failures = 0

    def save(row, data):
        verify(row, data)
        path = files / row["name"]
        with path.open("xb") as stream:
            stream.write(data)
        path.chmod(0o400)
        ready.add(row["sha256"])

    for i, row in enumerate(rows, 1):
        if i == 1 or i % 100 == 0:
            print(f"Checking source record {i} of {len(rows)}.", flush=True)
        if not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) or not 1 <= int(row["bytes"]) <= LIMIT:
            raise ValueError("A document identifier or length is outside the collection limits.")
        path = files / row["name"]
        try:
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise ValueError("The cache entry must be an ordinary file.")
            if path.exists() or not args.fetch:
                with path.open("rb") as stream:
                    verify(row, stream.read(int(row["bytes"]) + 1))
                ready.add(row["sha256"])
            elif row["source"] == "Govdocs1":
                address, _, member = row["url"].partition("#")
                if address != GOV or row["revision"] != VERSION or not member:
                    raise ValueError("The recorded member does not identify the pinned ZIP.")
                wanted[member] = row
            else:
                print(f"Downloading record {i} from {row['source']}.", flush=True)
                save(row, fetch(row["url"], int(row["bytes"])))
        except (OSError, ValueError, HTTPException) as exc:
            failures += 1
            print(f"Check record {i}. {exc}", file=sys.stderr)
    if wanted:
        print("Reading the Govdocs1 ZIP directory.", flush=True)
        try:
            remote = SelectedRanges()
            directory = zipfile.ZipFile(remote)
        except (OSError, ValueError, HTTPException, zipfile.BadZipFile) as exc:
            print(f"Govdocs1 could not be opened. {exc}", file=sys.stderr)
            return 1
        with directory as archive:
            for i, (batch, stop) in enumerate(windows(archive.infolist(), wanted), 1):
                print(f"Downloading Govdocs1 range {i} for {len(batch)} records.", flush=True)
                try:
                    remote.start = batch[0].header_offset
                    remote.window = fetch(GOV, stop - remote.start, remote.start)
                    for info in batch:
                        row = wanted[info.filename]
                        if info.file_size != int(row["bytes"]):
                            raise ValueError("A Govdocs1 member changed size.")
                        if row["sha256"] not in ready:
                            save(row, archive.read(info))
                except (OSError, ValueError, HTTPException, zipfile.BadZipFile) as exc:
                    failures += 1
                    print(f"Check Govdocs1 range {i}. {exc}", file=sys.stderr)
    missing = {row["sha256"] for row in rows} - ready
    print(
        f"Verified {len(ready)} distinct files from {len(rows)} records. "
        f"{len(missing)} files still need verification. {failures} checks failed."
    )
    return int(bool(failures or missing))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Stopped. Run the same command to reuse verified files.", file=sys.stderr)
        sys.exit(130)
