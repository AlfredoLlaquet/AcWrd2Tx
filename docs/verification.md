# AcWrd2Tx 0.0.1 build and test report

> This report records version 0.0.1. Use the [0.0.1 source](https://github.com/AlfredoLlaquet/AcWrd2Tx/tree/v0.0.1) to repeat the original tests. See the [version comparison](comparison.md) and [installation checks](../README.md#how-we-tested-the-packages) for 0.0.2.

The strongest evidence supports the common Word 97–2003 binary layouts and later saves of that format. The [compatibility matrix](compatibility-0.0.1.md) explains what earlier readers can recover. A successful extraction means the program produced text under the documented rules. Only a comparison with an independent original lets us measure every character.

## What we measured

| Evidence | Outcome | Where to check |
| --- | --- | --- |
| 144 public inputs in eight collections | 97 returned text without warnings and 37 with warnings. The reader refused four encrypted documents and six controls. All 58 reserved files returned text without warnings. | [Individual results](../corpus/results.tsv) and [acquisition instructions](corpus.md) |
| 82 known originals exported with a modern Writer build | 82 exact matches covering 155,558 Unicode code points. All 164 literal searches returned the expected answer. | [Per-language results](../tests/data/controlled.tsv) and [reproduction steps](accuracy.md) |
| One separate Writer export with secondary text | All nine passages appeared once in order. The link target and comment were absent. | [Original document](../tests/data/stories.fodt) |
| Independent comparison with Antiword | 106 pairs, zero exact matches. Only spacing differed in 31 pairs, including six with just one extra initial line feed. The other 75 need a content or order comparison. | [Detailed examples and unresolved discrepancies](accuracy.md) |
| Legacy character conversion | 8,184 single-byte entries and 7,915 Japanese assignments matched their vendor tables. Four unresolved values in one Japanese file still produced replacement characters. | [Mapping tests](encodings.md) |
| Debug and optimized builds on Debian 13 x86-64 | Both passed 51 unit tests, five integration tests and 40 command-line cases run twice. Each build processed 12,288 generated cases twice in the integration suite. | [Limits and memory checks](robustness.md) |

The public results table joins the independent header identification to each reader's exit code by SHA-256. The columns `acwrd2tx` and `antiword` are process status codes. For AcWrd2Tx, 0 and 1 mean text without and with warnings, 3 means unsupported and 5 means encrypted. The remaining columns describe agreement, character counts and differences in letters, digits, vertical bars and replacement characters. The first six columns and the script, language, encoding, product and locale fields let readers group individual results. Each hash in the controlled table identifies the Word export used in that check. Saving the same text again can change metadata and the hash.

Five DOS, 14 early Macintosh and three early Windows cases all produced warnings. Of 20 Word 6 and 95 cases, seven ran without warnings. Of 92 later files, 90 ran without warnings. The exceptions were both Word 2003 layouts. None of the 144 files establishes the precise product and locale that created it. The institutional publishers establish 18 non-English documents in five languages. The [source inventory](corpus.md) distinguishes those from eleven tentative identifications.

We chose a limited, source-separated collection because older files were scarce, the bulk collections mixed many formats and independent texts were more informative than repeated templates. This leaves far fewer public and non-English documents than we had hoped to examine. Controlled multilingual exports cover 72 named languages but all used the Word 2002 binary revision. They cannot establish behavior across localized historical editions. Likewise, passing the code page tests cannot resolve a missing font declaration.

## Native builds and installation

FreeBSD was the first platform requested and guided the dependency choices. Two attempts stopped before booting the guest, while retrieving its disk image. Local Linux compilation succeeded first. We changed guest providers, kept the requested BSD versions and tested each package in its own system. The library uses the Rust standard library, the platform's linker and ordinary system libraries. Only the packaging and testing scripts need tools specific to a particular system.

The table links to the package trials. The [final run](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945) then built all five published packages from [one commit](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/375e213dbb78f38289f0f97ecdb510aaef38b516). All seven jobs passed. The six installations returned identical bytes across the 79 portable examples. The [publication job](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151263246189) verified the draft and downloaded each published package and its checksum list. A second check confirmed the immutable [release](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1), tag and all six SHA-256 digests.

| System | Build environment and evidence |
| --- | --- |
| [FreeBSD 15.1-RELEASE amd64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49169628961/job/151257163783) | Rust 1.98.1 in a fresh guest. The script installed Rust and Python, created a native package, installed it with `pkg add` and ran `pkg check -s`. Neither Antiword nor an office suite was required. |
| [OpenBSD 8.0 amd64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49169628961/job/151257163689) | Rust 1.98.1. The local port used the verified system ports archive. The ports framework ran the tests, created a package and installed it. |
| [Ubuntu 24.04 x86-64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49169628961/job/151257163710) | Rust 1.100.1. The test unpacked the archive into a new directory and used the extracted files. We did not test older system libraries or other distributions. |
| [macOS 15.8.3 arm64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49170127018/job/151258739502) | Rust 1.100.1. The script verified the image, mounted it read-only, installed the package, checked the receipt, ran the consumers and detached the volume. This test did not simulate opening an unsigned browser download in Finder. |
| [Windows Server 2025 x64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49170127018/job/151258739188) | Rust 1.100.1 and the Microsoft x64 tools. Inno Setup installed into a path containing a space. Both C programs and the C++ search used the installed files. The uninstaller removed the program. |
| [Windows 11 Enterprise on Arm](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49170127018/job/151259001436) | Build 26200. The same x64 installer ran under emulation. The command returned the expected UTF-8 bytes and the uninstaller removed it. We did not test a native Arm build, a Windows 10 desktop or a native x64 Windows 11 desktop. |

We chose one architecture per package. The two BSD guests, Ubuntu and native Windows build use 64-bit x86. The available Mac ran on Apple silicon. Other processors need separate builds and installation checks. The installer tests used fresh automated systems and do not establish the behavior of every desktop policy or interactive dialog.

## Repeat the checks

From the repository root, use a Rust toolchain with Cargo, a C11 compiler, a C++17 compiler and Python 3.9 or later. These commands exercise a private staging directory on FreeBSD or Linux. They leave the installed system alone.

```sh
cargo test --locked --offline
cargo test --release --locked --offline
cargo build --release --locked --offline
sh packaging/stage.sh "$PWD/target/test-install"
sh tests/installed.sh "$PWD/target/test-install"
python3 tests/check_cli.py target/release/acwrd2tx
```

The [installed tests](../tests/installed.sh) compare the output from a filename and a pipe, build two copies of the [C consumer](../tests/consumer.c) and link the [search example](../examples/search.cpp) to the shared library. One C program contains the static library and the other loads the installed shared library. The [portable examples](../tests/portable.py) feed four synthetic early layouts and 75 mixed-width Unicode documents to the installed command, checking exit status and exact bytes. The local reference SHA-256 of their concatenated outputs in test order is `55c79e00b3f3ea538582311539a0e411c5a8ac1cdebf92ea2c1f578b874a244b`. Each package job prints the digest for comparison. These generated inputs add no documents to the public sample count.

To rebuild the real distributions, use the matching fresh system. The [workflow](../.github/workflows/packages.yml) gives the runner settings and commands. The FreeBSD, OpenBSD and macOS scripts install software on that system. The Windows test installs and removes the reader in the build account.

- On FreeBSD 15.1 as root, run `pkg install rust python3`, then `sh packaging/freebsd/build.sh`.
- On OpenBSD 8.0 follow the [local port instructions](../packaging/openbsd/README.md).
- On Ubuntu 24.04 install Rust, Python 3, Git and the ordinary C and C++ build tools, then run `sh packaging/linux/build.sh` in a Git checkout.
- On macOS 15 install Rust, Python 3 and the Xcode command line tools. Run `sh packaging/macos/build.sh` in an account that can install packages.
- On Windows follow the [installer build instructions](../packaging/windows/README.md). The separate desktop check reads the same executable from `dist`.

The [release script](../packaging/release.py) checks the exact package names and README links, computes the checksum list and compares the six uploaded files with GitHub's draft asset sizes and digests before publishing. The final check resolves the tag and downloads every asset again. To repeat only that check, use a Git checkout of the verified version with the GitHub command line client, curl and Python installed. Supply the full commit recorded in the release notes in place of `COMMIT`.

```sh
python3 packaging/release.py --verify COMMIT
```

## Separate work for Hello Needle

Hello Needle still uses its existing reader. A future integration should first compare both readers on the same permitted local collection, including real queries whose matches cross a piece boundary. Then connect the C interface to a search worker, pass the existing pause and cancellation signals through the callback and keep warnings distinct from an empty search result. Convert byte offsets to display positions using the recovered UTF-8 text. Compare matches, missing text, memory use and cancellation latency before changing the default reader. Test installation and removal on each target system before retiring the older dependency.
