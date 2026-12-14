#!/usr/bin/env python3
"""Check the pinned libmwaw Word ZIP and separate both Macintosh forks outside Git."""

import argparse
import base64
import binascii
import csv
import hashlib
import io
import struct
import sys
import zipfile
from pathlib import Path

from acquire import archive, load_manifest

INVENTORY = Path(__file__).with_name("binhex.tsv")
ARCHIVE_NAME = "mswrdfuzzer_seed_corpus.zip"
HEADER = b"(This file must be converted with BinHex 4.0)"
# RFC 1741, Appendix A. The printed gap before the digit zero is not a symbol.
ALPHABET = b"""!"#$%&'()*+,-012345689@ABCDEFGHIJKLMNPQRSTUVXYZ[`abcdefhijklmpqr"""
TO_BASE64 = bytes.maketrans(ALPHABET, b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(payload):
    """Check the envelope independently of the Word parser. Reject trailing data."""
    lines = payload.splitlines()
    if not lines or lines[0] != HEADER:
        raise ValueError("The BinHex identification line is missing.")
    body = b"".join(lines[1:])
    if body[:1] != b":" or body[-1:] != b":" or body[1:-1].strip(ALPHABET):
        raise ValueError("The BinHex delimiters or alphabet are invalid.")
    encoded = body[1:-1].translate(TO_BASE64)
    packed = base64.b64decode(encoded + b"=" * (-len(encoded) % 4), validate=True)
    if base64.b64encode(packed).rstrip(b"=") != encoded:
        raise ValueError("The final BinHex group has nonzero padding bits.")
    raw = bytearray()
    stream = iter(packed)
    for byte in stream:
        if byte != 0x90:
            raw.append(byte)
        else:
            count = next(stream, None)
            if count == 0:
                raw.append(0x90)
            elif count is None or count < 2 or not raw:
                raise ValueError("The BinHex repetition count is invalid.")
            else:
                raw.extend(raw[-1:] * (count - 1))
        if len(raw) > 3_000_000:
            raise ValueError("The decoded member exceeds the size limit.")

    def section(start, length):
        end = start + length
        data = bytes(raw[start:end])
        if end + 2 > len(raw) or binascii.crc_hqx(data, 0) != struct.unpack_from(">H", raw, end)[0]:
            raise ValueError("A BinHex section is incomplete or fails its checksum.")
        return data, end + 2

    if not raw or not 1 <= raw[0] <= 63:
        raise ValueError("The BinHex filename length is invalid.")
    fields, pos = section(0, raw[0] + 20)
    version, kind, creator, flags, size, resources = struct.unpack_from(">B4s4sHII", fields, raw[0] + 1)
    if version != 0:
        raise ValueError("The BinHex version byte is unfamiliar.")
    data, pos = section(pos, size)
    resource, pos = section(pos, resources)
    if pos != len(raw):
        raise ValueError("There are bytes after the resource checksum.")
    return fields[1:1 + raw[0]], kind, creator, flags, data, resource


def cross_check(payload, decoded):
    """Python 3.10 still supplies an independent BinHex reader with checksum checks."""
    import binhex

    reader = binhex.HexBin(io.BytesIO(payload))
    data = reader.read()
    reader.close_data()
    resource = reader.read_rsrc()
    reader.close()
    info = reader.FInfo
    if decoded != (reader.FName, info.Type, info.Creator, info.Flags, data, resource):
        raise ValueError("Python's BinHex reader disagrees about the metadata or the forks.")


def resource_types(resource):
    """Read only the resource directory and check each referenced data range."""
    if not resource:
        return "absent"
    start, offset, length, size = struct.unpack_from(">4I", resource)
    if start + length > len(resource) or offset + size > len(resource):
        raise ValueError("The resource fork has an invalid directory.")
    directory = resource[offset:offset + size]
    types = struct.unpack_from(">H", directory, 24)[0]
    count = struct.unpack_from(">h", directory, types)[0] + 1
    if count < 0:
        raise ValueError("The resource type count is invalid.")
    result = []
    for i in range(count):
        label, last, references = struct.unpack_from(">4shH", directory, types + 2 + i * 8)
        if last < 0:
            raise ValueError("The resource count is invalid.")
        for index in range(last + 1):
            entry = types + references + index * 12
            at = struct.unpack_from(">I", directory, entry + 4)[0] & 0xFFFFFF
            extent = struct.unpack_from(">I", resource, start + at)[0]
            if at + 4 + extent > length:
                raise ValueError("A resource extends beyond its declared data area.")
        result.append(f"{label.decode('ascii').replace(' ', '_')}({last + 1})")
    return ",".join(result) or "empty"


def keep(path, data):
    if path.is_symlink():
        raise ValueError("A cache path is a symbolic link.")
    if path.exists():
        if path.stat().st_size != len(data) or path.read_bytes() != data:
            raise ValueError("A cached file differs from the verified bytes. Choose a new folder.")
    else:
        with path.open("xb") as stream:
            stream.write(data)
        path.chmod(0o400)


def record(index, payload, expected, folder, check):
    decoded = decode(payload)
    if check:
        cross_check(payload, decoded)
    _, kind, creator, flags, data, resources = decoded
    version = {b"\xfe4\0\0": "3", b"\xfe7\0\x1c": "4", b"\xfe7\0#": "5"}.get(data[:4])
    if not version:
        raise ValueError("The data fork does not have a known Macintosh Word signature.")
    mask, table = (1, 118) if version == "3" else (0x2000, 176)
    fast = bool(struct.unpack_from(">H", data, 10)[0] & mask)
    if fast != bool(struct.unpack_from(">H", data, table)[0]):
        raise ValueError("The fast-save flag and the size of the edit table disagree.")
    row = dict(index=str(index), sha256=digest(data), group=expected["group"], set=expected["set"],
               version=version, save="fast" if fast else "full", data_bytes=str(len(data)),
               resource_bytes=str(len(resources)), resource_sha256=digest(resources),
               resources=resource_types(resources), type_hex=kind.hex(), creator_hex=creator.hex(),
               finder_flags=f"{flags:04x}", envelope_sha256=digest(payload))
    if any(row[key] != value for key, value in expected.items()):
        raise ValueError("The fork or metadata disagrees with the inventory.")
    keep(folder / f"{index:03d}.doc", data)
    keep(folder / f"{index:03d}.rsrc", resources)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="A private folder outside the repository")
    parser.add_argument("--fetch", action="store_true", help="Download the ZIP if missing")
    parser.add_argument("--cross-check", action="store_true", help="Also compare with Python 3.10's binhex module")
    args = parser.parse_args()
    cache = args.cache.resolve()
    folder = cache / "forks"
    if cache.is_relative_to(INVENTORY.resolve().parents[1]) or folder.is_symlink():
        parser.error("Choose a private cache outside the repository without a link named forks.")
    if args.cross_check and sys.version_info[:2] != (3, 10):
        parser.error("Use Python 3.10 for the independent check.")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    baseline = load_manifest()
    source = next(row for row in baseline if row["source"] == "libmwaw")
    path = cache / ARCHIVE_NAME
    if args.fetch and not path.exists():
        print("Downloading the libmwaw Word archive.", file=sys.stderr)
        keep(path, archive(source["url"].split("#")[0], source["revision"]))
    if path.is_symlink() or path.stat().st_size > 3_000_000:
        parser.error("The archive must be a regular file no larger than 3 MB.")
    raw = path.read_bytes()
    if digest(raw) != source["revision"]:
        parser.error("The archive differs from the original. No member was opened.")
    with INVENTORY.open(encoding="utf-8", newline="") as stream:
        expected = list(csv.DictReader(stream, delimiter="\t"))
    if len(expected) != 200:
        parser.error("The inventory must list exactly 200 envelopes.")
    seen = {row["sha256"] for row in baseline}
    failures = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as zipped:
        members = zipped.infolist()
        if len(members) != 205:
            parser.error("The archive must contain 205 members.")
        for i in range(5):
            if digest(zipped.read(members[i])) not in seen:
                parser.error("A raw member differs from the original collection.")
        for index, row in enumerate(expected, 5):
            if index % 25 == 5:
                print(f"Checking archive entries {index} through {index + 24}.", file=sys.stderr)
            try:
                result = record(index, zipped.read(members[index]), row, folder, args.cross_check)
                if result["sha256"] in seen:
                    raise ValueError("The data fork duplicates an earlier document.")
                seen.add(result["sha256"])
            except (ValueError, OSError, struct.error, zipfile.BadZipFile) as error:
                print(f"Member {index} failed verification. {error}", file=sys.stderr)
                failures += 1
    print(f"Verified {200 - failures} of 200 BinHex entries. Issues to review — {failures}.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
