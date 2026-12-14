"""Verify the historical samples in corpus/laboratory*.tsv. See docs/laboratory.md."""

import argparse
import csv
from functools import lru_cache
import hashlib
from http.client import HTTPException
import io
import os
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = "microsoft-word-for-windows-working-model-1.2m"
DISKS = {
    "Program.img": (WINDOWS, "demo"),
    "Help.img": (WINDOWS, "demo"),
    "Microsoft Word for OS2 - Tutorial and Samples.img": ("microsoft-word-for-os-2-setup", "os2"),
}


# Pin the byte ranges, ZIP member names, document digests and evaluation groups together.
MANIFESTS = {
    "laboratory.tsv": "330c9f3772b31e8bc5e17448bae0dc5f3044ce6c670b29a539a5ee1d4d7e00e0",
    "laboratory-lessons.tsv": "d0c10a9758fbc1e65944a5a1b66020e16484bfa48957fd4f1176a6394312abf6",
    "laboratory-tutorials.tsv": "6a79fc175f70e3ff183d60789bfb308ef32429c4ebe5cf8e7fd53b4db0b052da",
}


def samples():
    rows = []
    for name, digest in MANIFESTS.items():
        data = (ROOT / "corpus" / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name} differs from the list used for the experiment.")
        folder = "tutorial" if name == "laboratory-tutorials.tsv" else "lesson"
        for row in csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"):
            row["folder"] = DISKS[row["disk"]][1] if "disk" in row else folder
            rows.append(row)
    groups = {}
    for row in rows:
        if groups.setdefault(row["group"], row["set"]) != row["set"]:
            raise ValueError(f"{row['group']} appears on both sides of the division.")
    return rows


def verify(data, row, prefix=""):
    if (len(data) != int(row[prefix + "bytes"])
            or hashlib.sha256(data).hexdigest() != row[prefix + "sha256"]):
        raise ValueError("The size or SHA-256 digest differs from the original.")
    return data


def disk_range(row):
    collection, _ = DISKS[row["disk"]]
    url = f"https://archive.org/download/{collection}/" + urllib.parse.quote(row["disk"])
    start, size = int(row["offset"]), int(row["raw_bytes"])
    region = f"{start}-{start + size - 1}"
    request = urllib.request.Request(url, headers={"Range": "bytes=" + region})
    with urllib.request.urlopen(request, timeout=20) as response:
        if (response.status != 206 or not response.url.startswith("https://")
                or response.headers.get("Content-Range") != f"bytes {region}/1228800"):
            raise ValueError("The server did not return the selected part of the disk.")
        return verify(response.read(size + 1), row, "raw_")


@lru_cache(maxsize=13)
def archive(collection, name, size, digest):
    """Remember a failed transfer as well as a successful one for this run."""
    url = f"https://archive.org/download/{collection}/" + urllib.parse.quote(name)
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            if not response.url.startswith("https://"):
                return "The server redirected to an insecure address."
            data = response.read(size + 1)
    except (OSError, HTTPException) as error:
        return f"Could not download {name}. {error}"
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        return "The archive has changed. Its contents were not opened."
    return data


def zip_member(data, name, limit):
    with zipfile.ZipFile(io.BytesIO(data)) as container:
        member = container.getinfo(name)
        if member.file_size > limit:
            raise ValueError("The ZIP member exceeds its recorded size limit.")
        if member.compress_type == 6:
            # Info-ZIP understands the older Implode method used for FONPRINT.DOC.
            with tempfile.TemporaryDirectory() as temporary:
                source = Path(temporary) / "package.zip"
                source.write_bytes(data)
                return subprocess.check_output(
                    ["unshare", "-rn", "--", "unzip", "-p", source, name], timeout=5
                )
        return container.read(member)


def lesson(row):
    data = archive(row["collection"], row["archive"],
                   int(row["archive_bytes"]), row["archive_sha256"])
    if isinstance(data, str):
        raise ValueError(data)
    if row["inner"]:
        data = zip_member(data, row["inner"], 500_000)
    return verify(zip_member(data, row["name"], int(row["bytes"])), row)


def unpack(data, row, helper):
    with tempfile.TemporaryDirectory() as temporary:
        source = Path(temporary) / "packed"
        output = Path(temporary) / "unpacked"
        source.write_bytes(data)
        subprocess.run(["unshare", "-rn", "--", helper, source, output], check=True, timeout=5)
        with output.open("rb") as stream:
            return verify(stream.read(int(row["bytes"]) + 1), row)


def check(row, cache, download, helper, suffix=".doc"):
    folder = row["folder"]
    path = cache / folder / (row["sha256"] + suffix)
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError("A symbolic link would lead outside the sample directory.")
    if path.exists() or not download:
        if not path.is_file():
            raise ValueError("The local sample is missing or is not a regular file.")
        with path.open("rb") as stream:
            verify(stream.read(int(row["bytes"]) + 1), row)
        return path
    if folder == "os2" and not helper:
        raise ValueError("Supply the compiled decompressor with --unpack.")
    if folder in ("lesson", "tutorial"):
        data = lesson(row)
    else:
        raw = disk_range(row)
        data = unpack(raw, row, helper) if folder == "os2" else verify(raw, row)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Publish only complete, verified data. A later run can resume after an interruption.
    with tempfile.TemporaryDirectory(dir=path.parent) as temporary:
        ready = Path(temporary) / "sample"
        ready.write_bytes(data)
        ready.chmod(0o400)
        os.link(ready, path)
    return path


def compare_plan(executable, document, row, cache, download):
    """Look for passages in a separately distributed text edition of the same plan."""
    parallel = dict(row, name="BIZPLN21.TXT", bytes=44029,
                    sha256="97682fbc091ec707944c443959d42d68b051dbdf477ba478958c1a50121ec52d")
    edition = check(parallel, cache, download, None, ".txt")
    result = subprocess.run(
        ["unshare", "-rn", "--", executable.resolve(), "--max-output", "262144", document],
        capture_output=True, timeout=5,
    )
    if result.returncode not in (0, 1):
        raise ValueError(f"AcWrd2Tx exited with status {result.returncode} before comparison.")
    source = re.sub(rb"[^a-z]", b"", edition.read_bytes().lower())
    target = re.sub(rb"[^a-z]", b"", result.stdout.lower())
    passages = [source[i:i + 20] for i in range(0, len(source) - 19, 20)]
    positions = [target.index(part) for part in passages
                 if source.find(part) == source.rfind(part) and target.find(part) == target.rfind(part) >= 0]
    print(f"AcWrd2Tx returned {result.returncode} and wrote {len(result.stdout)} bytes.")
    print("Output SHA-256", hashlib.sha256(result.stdout).hexdigest())
    print(f"Found {sum(part in target for part in passages)} of {len(passages)} passages.")
    print(f"{len(positions)} occur once in each edition.")
    if positions:
        print("Their order matches." if positions == sorted(positions) else "Their order differs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="Private directory outside the repository")
    parser.add_argument("--fetch", action="store_true", help="Download missing samples")
    parser.add_argument("--unpack", type=Path, help="Path to the compiled OS/2 decompressor")
    parser.add_argument("--compare-business-plan", type=Path, metavar="ACWRD2TX",
                        help="Compare the sample business plan with its plain-text edition")
    parser.add_argument("--set", choices=["development", "evaluation"], default="development")
    args = parser.parse_args()
    if args.compare_business_plan and args.set != "development":
        parser.error("The business plan belongs to the development collection.")
    cache = args.cache.resolve()
    if ROOT == cache or ROOT in cache.parents:
        parser.error("Keep third-party samples outside the repository.")
    helper = args.unpack.resolve() if args.unpack else None
    rows = [row for row in samples() if row["set"] == args.set]
    failures = []
    for index, row in enumerate(rows, 1):
        print(f"Checking {row['name']} ({index} of {len(rows)}).", flush=True)
        try:
            path = check(row, cache, args.fetch, helper)
            if args.compare_business_plan and row["name"] == "BPMWIN10.DOC":
                compare_plan(args.compare_business_plan, path, row, cache, args.fetch)
        except (OSError, HTTPException, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
            failures.append(row["name"])
            print(error, flush=True)
    if failures:
        raise SystemExit("Could not verify " + ", ".join(failures) + ".")
    print(f"Verified the sizes and digests of all {len(rows)} {args.set} samples.")


if __name__ == "__main__":
    main()
