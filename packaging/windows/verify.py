"""Check the installed command and both ways of calling the Windows library."""
from pathlib import Path
import subprocess
import sys


def check(command, expected_status=0, expected_output=None, **options):
    result = subprocess.run(command, capture_output=True, timeout=15, **options)
    if result.returncode != expected_status:
        raise SystemExit(f"{command[0]} returned {result.returncode}. {result.stderr!r}")
    if expected_output is not None and result.stdout != expected_output:
        raise SystemExit(f"{command[0]} returned unexpected bytes. {result.stdout!r}")


if __name__ == "__main__":
    installed = Path(sys.argv[1])
    example = Path("example.doc")
    expected = Path("expected.txt").read_bytes()
    program = installed / "bin" / "acwrd2tx.exe"
    check([program, example], expected_output=expected)
    check([program, "-"], input=example.read_bytes(), expected_output=expected)
    for name in ("shared.exe", "static.exe"):
        check([Path(name).resolve(), example, "expected.txt"])
        check([Path(name).resolve(), "table.doc", "table.txt"])
        check([Path(name).resolve(), "large.doc", "large.txt"])
        for case, description in (("xenix", "Word for SCO Xenix"), ("os2", "Word for OS/2"),
                                  ("edited", "Early Word for Windows")):
            check([Path(name).resolve(), case + ".doc", case + ".txt", description])
    search = Path("search.exe").resolve()
    check([search, "table.doc", "Three\t\nNext"], expected_output=b"Found at byte 10.\r\n")
    check([search, "edited.doc", "Hello again."], expected_output=b"Found at byte 0.\r\n")
    check([search, "xenix.doc", "Last."], expected_output=b"Found at byte 7.\r\n")
    check([search, "edited.doc", "Removed."], expected_status=1)
    check([search, "os2.doc", "Not part"], expected_status=1)
    for word in ("Café", "Català", "España", "سلام", "שלום", "東京", "🌎"):
        offset = expected.index(word.encode("utf-8"))
        check([search, example, word], expected_output=f"Found at byte {offset}.\r\n".encode())
    for word in ("OBSOLETE", "HYPERLINK"):
        check([search, example, word], expected_status=1)
    print("Both input methods, both C libraries and all fourteen C++ searches passed.")
