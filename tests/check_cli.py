"""Check an AcWrd2Tx executable in separate, time-limited processes."""

import argparse
import os
from pathlib import Path
import stat
from struct import pack_into
import subprocess
import sys
import tempfile

from fixture import EXPECTED, document


def linux_limits():
    import resource

    def cap(kind, ceiling):
        soft, hard = resource.getrlimit(kind)
        if soft == resource.RLIM_INFINITY or soft > ceiling:
            resource.setrlimit(kind, (ceiling, hard))

    cap(resource.RLIMIT_CPU, 2)
    cap(resource.RLIMIT_AS, 512 * 1024 * 1024)


def cases(data, name):
    text = EXPECTED.encode("utf-8")
    yield "file", [name], b"", 0, text
    yield "standard input", ["-"], data, 0, text
    yield "name starting with a dash", ["--", "-letter.doc"], b"", 0, text
    yield "exact limits", [
        "--max-input", str(len(data)), "--max-output", str(len(text)), name
    ], b"", 0, text
    for option, length in [("--max-input", len(data)), ("--max-output", len(text))]:
        for source in [name, "-"]:
            yield f"{option} on {source}", [option, str(length - 1), source], data, 6, b""
    yield "invalid limit", ["--max-input", "negative", name], b"", 2, b""
    yield "unknown option", ["--other", name], b"", 2, b""
    yield "missing file", ["absent.doc"], b"", 2, b""
    yield "extra file", [name, name], b"", 2, b""
    yield "empty input", ["-"], b"", 3, b""
    yield "plain text", ["-"], b"Hello\n", 3, b""
    yield "RTF", ["-"], b"{\\rtf1 example}", 3, b""
    yield "ZIP signature", ["-"], b"PK\x03\x04", 3, b""

    # The fixture has a 512-byte header followed by the sector table,
    # directory and two 4,096-byte streams. Cut before the first sector and
    # at each sector boundary, then cut one byte short of the complete file.
    for cutoff in [8, 511, *range(512, len(data), 512), len(data) - 1]:
        yield f"truncated at {cutoff}", ["-"], data[:cutoff], 4, b""

    word = 3 * 512
    encrypted = bytearray(data)
    encrypted[word + 11] |= 1
    yield "encryption flag", ["-"], encrypted, 5, b""

    broken = bytearray(data)
    pack_into("<I", broken, word + 422, 4097)
    yield "index longer than its stream", ["-"], broken, 4, b""

    # Replace the high half of the globe with the letter X. The remaining
    # low surrogate must cause a warning as well as a visible replacement.
    broken = bytearray(data)
    globe = "\U0001f30e"
    pack_into("<H", broken, data.index(globe.encode("utf-16le")), ord("X"))
    replacement = EXPECTED.replace(globe, "X\ufffd").encode("utf-8")
    yield "unpaired surrogate", ["-"], broken, 1, replacement


def check(program, folder):
    data = bytes(document())
    files = [folder / "Document with spaces.bin", folder / "-letter.doc"]
    for path in files:
        path.write_bytes(data)
        path.chmod(stat.S_IREAD)
    original = [path.stat().st_mtime_ns for path in files]
    count = 0
    policy = {"preexec_fn": linux_limits} if sys.platform == "linux" else {}
    try:
        for label, args, stdin, status, expected in cases(data, files[0].name):
            previous = None
            for _ in range(2):
                result = subprocess.run(
                    [os.fspath(program), *args], input=stdin, cwd=folder,
                    capture_output=True, timeout=5, check=False, **policy
                )
                observation = result.returncode, result.stdout, result.stderr
                if result.returncode != status or result.stdout != expected:
                    raise RuntimeError(
                        f"{label} returned status {result.returncode} and "
                        f"{len(result.stdout)} text bytes. Expected status "
                        f"{status} and {len(expected)} matching bytes."
                    )
                if bool(result.stderr) != (status != 0):
                    raise RuntimeError(f"{label} reported an unexpected diagnostic state.")
                result.stderr.decode("utf-8")
                if previous is not None and observation != previous:
                    raise RuntimeError(f"The two runs of {label} differed.")
                previous = observation
                count += 1
        for path, modified in zip(files, original):
            if path.read_bytes() != data or path.stat().st_mtime_ns != modified:
                raise RuntimeError(f"The reader changed {path.name}.")
        if set(folder.iterdir()) != set(files):
            raise RuntimeError("The reader left unexpected files in its working folder.")
    finally:
        for path in files:
            if path.is_file():
                path.chmod(stat.S_IREAD | stat.S_IWRITE)
    print(f"Passed {count // 2} cases in {count} processes. Both input files were unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="Path to the acwrd2tx executable")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        check(options.program.resolve(), Path(work))
