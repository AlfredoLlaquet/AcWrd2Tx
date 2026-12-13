# AcWrd2Tx — Ancient Word 2 Text

Created and directed by **Alfredo Llaquet-Alsina**. Implemented by **ChatGPT**.

<table>
  <tr>
    <td width="128" valign="middle">
      <a href="https://github.com/AlfredoLlaquet/bsd-first">
        <img src="./bsd-first.svg" alt="BSD first. Seven arrows point out from a multicolored circle." width="128">
      </a>
    </td>
    <td valign="middle">We designed this library for BSD first. We keep operating system requirements in the installers so the same reader can run elsewhere.</td>
  </tr>
</table>

AcWrd2Tx reads an old Microsoft Word document and gives you its text. You can save the text, search it or pass it to another program. The reader works from the contents of the document, so a misplaced filename extension will not fool it.

We built AcWrd2Tx to replace Antiword for one job, plain-text extraction. AcWrd2Tx has its own command line. It does not print documents or reproduce their appearance. The library needs no office suite. Hello Needle is an intended consumer and remains a separate project.

## Contents

- [What you can read](#what-you-can-read)
- [Download version 0.0.1](#download-version-001)
- [Install the reader](#install-the-reader)
- [Recover a document](#recover-a-document)
- [Build from source](#build-from-source)
  - [FreeBSD](#freebsd)
  - [OpenBSD](#openbsd)
  - [Linux](#linux)
  - [macOS](#macos)
  - [Compile on BSD, Linux or macOS](#compile-on-bsd-linux-or-macos)
  - [Windows 10 and 11](#windows-10-and-11)
- [About the Author](#about-the-author)
- [Nerd Section](#nerd-section)
  - [How the library works](#how-the-library-works)
  - [How we tested version 0.0.1](#how-we-tested-version-001)
    - [Historical evidence](#historical-evidence)
    - [Which documents we tried](#which-documents-we-tried)
    - [Languages, encodings and known originals](#languages-encodings-and-known-originals)
    - [Where readers disagree](#where-readers-disagree)
    - [Damaged inputs and interrupted work](#damaged-inputs-and-interrupted-work)
    - [BSD first and the installed libraries](#bsd-first-and-the-installed-libraries)

## What you can read

The best-tested reader handles the Word 97–2003 binary format. Experimental readers handle selected Word 6 and 95 documents and earlier Windows, DOS and Macintosh files. A template or backup can work if the underlying document uses a recognized format.

AcWrd2Tx leaves the original alone. It never runs macros, follows links or opens embedded objects. It refuses encrypted documents. DOCX, RTF, Write, Works and WordPerfect documents are outside its scope.

**Treat recovered text as potentially private.** A document can contain hidden passages and tracked deletions in the active text. AcWrd2Tx may include them. Review the result before sharing it.

## Download version 0.0.1

Each package includes the command, the shared and static libraries, the C header, a C++ example, documentation and the [BSD 2-Clause license](LICENSE). Pick the operating system and processor you use. The [release page](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1) also offers the source code.

| System and processor | Download | Where we tested installation |
| --- | --- | --- |
| FreeBSD 15.1, amd64 | [FreeBSD package](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg) | FreeBSD 15.1-RELEASE |
| OpenBSD 8.0, amd64 | [OpenBSD package](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz) | OpenBSD 8.0 |
| Linux, x86-64 | [Ubuntu archive](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-Ubuntu-24.04-x86_64.tar.gz) | Ubuntu 24.04 |
| macOS 15, Apple silicon | [Disk image with installer](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-macOS-15-arm64.dmg) | macOS 15.8.3 |
| Windows 10 and 11, x64 | [Windows installer](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-Windows-10-11-x64.exe) | Windows Server 2025 x64 and Windows 11 on Arm using x64 emulation. Windows 10 remains untested. |

Download [SHA256SUMS](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/SHA256SUMS) and open it as text. In the folder where you saved the package, calculate its SHA-256 checksum. Replace `FILENAME` with the exact name of the download. Use `sha256 -q FILENAME` on either BSD, `sha256sum FILENAME` on Linux, `shasum -a 256 FILENAME` on macOS or `Get-FileHash FILENAME -Algorithm SHA256` in Windows PowerShell. Compare all 64 characters with the entry for that filename. Capitalization makes no difference. Stop if the values differ.

## Install the reader

**FreeBSD.** Run the following command as root in the download directory. The package manager records the installed files under `/usr/local`.

```sh
pkg add ./acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg
```

**OpenBSD.** We built this local package with the [OpenBSD ports system](https://github.com/AlfredoLlaquet/AcWrd2Tx/tree/v0.0.1/packaging/openbsd). OpenBSD did not sign the package. In a new folder containing only the verified download, restore the package name that the ports system assigned. Then install that copy under `/usr/local`.

```sh
mv acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz acwrd2tx-0.0.1.tgz
doas pkg_add -D unsigned ./acwrd2tx-0.0.1.tgz
```

**Ubuntu.** The following commands install the complete archive for your account. Choose a new directory so you keep any previous installation. The last line adds the command to the search path for the current terminal session. The header goes in `include` and the two libraries in `lib` under the same directory.

```sh
prefix="$HOME/.local/acwrd2tx-0.0.1"
mkdir -p "$HOME/.local"
mkdir "$prefix" && tar -xzf acwrd2tx-0.0.1-Ubuntu-24.04-x86_64.tar.gz --strip-components=1 -C "$prefix"
export PATH="$prefix/bin:$PATH"
```

**macOS.** Open the disk image, then the package inside it. The installer places the command in `/usr/local/bin`, the libraries in `/usr/local/lib` and the header in `/usr/local/include`. Eject the disk image after installation. The installer has no publisher signature or Apple notarization. If your system declines the installer, you can [build from source](#build-from-source).

**Windows.** Run the downloaded installer. The default destination is `%LOCALAPPDATA%\Programs\AcWrd2Tx`. The installer has no publisher signature and leaves your command search path alone. The Start menu entry opens the [Windows instructions](https://github.com/AlfredoLlaquet/AcWrd2Tx/blob/v0.0.1/packaging/windows/README.md).

## Recover a document

In a terminal, open the folder that contains your Word document. Replace `Letter.doc` with its name. **Choose a new name for the text.** The shell empties the destination before starting the reader, even if extraction fails. Never redirect output to the source document.

On FreeBSD, OpenBSD, Ubuntu or macOS, run the following command.

```sh
acwrd2tx "Letter.doc" > "Recovered letter.txt"
```

In Windows Command Prompt, use the path you selected during installation. For the default folder, run the following command.

```bat
"%LOCALAPPDATA%\Programs\AcWrd2Tx\bin\acwrd2tx.exe" "Letter.doc" > "Recovered letter.txt"
```

Open `Recovered letter.txt` in a text editor that reads UTF-8. The program sends warnings to the terminal so they stay out of the text. A warning means you should check the result against the document. For example, a missing character can make a surname impossible to find.

For a file whose name starts with a dash, use `acwrd2tx -- "-Letter.doc"`. To read a stream of bytes, use `acwrd2tx -`. Use `acwrd2tx --help` for the complete command syntax and `acwrd2tx --version` to check the installed version.

## Build from source

You can build the reader and both libraries yourself. You need Rust 1.80 or later, Cargo (the build program that comes with Rust) and your system’s compiler tools. You can run the reader directly from the folder where you build it.

1. Download the [AcWrd2Tx 0.0.1 source code as a ZIP file](https://github.com/AlfredoLlaquet/AcWrd2Tx/archive/refs/tags/v0.0.1.zip). Extract the archive into a folder you can write to.
2. Find the folder named `AcWrd2Tx-0.0.1` that contains `Cargo.toml`, `Cargo.lock` and the `src` folder. This is the **source folder**. Leave those files together.
3. Follow the instructions for your system below. Install any missing tools first. Use your regular account to compile the reader. Once the tools are installed, you can build and run the tests without an Internet connection.

### FreeBSD

On FreeBSD 15.1, open a terminal as root and install Rust. The standard FreeBSD installation supplies the system compiler. You can check it with `cc --version`.

```sh
pkg install rust
```

Return to your regular account and follow [Compile on BSD, Linux or macOS](#compile-on-bsd-linux-or-macos).

### OpenBSD

On OpenBSD 8.0, use an installation that includes the [compiler set](https://www.openbsd.org/faq/faq4.html) (`comp80.tgz`). Check that `cc --version` prints a compiler version. Install Rust with the following command.

```sh
doas pkg_add rust
```

If your account does not use `doas`, run `pkg_add rust` as root. As your regular account, follow [Compile on BSD, Linux or macOS](#compile-on-bsd-linux-or-macos). You only need the ports tree if you want to [build an OpenBSD package](packaging/openbsd/README.md).

### Linux

On Ubuntu or Debian, open a terminal and install the compiler tools and the download program `curl`.

```sh
sudo apt update
sudo apt install build-essential curl
```

On other distributions, use the system package manager to install GCC or Clang, the C library development files and `curl`.

If `rustc --version` reports a version earlier than 1.80 or the command is missing, install Rust with the [official Rust installer](https://rust-lang.org/tools/install/). Run the following command as your regular account, choose the standard installation and reopen the terminal.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Continue with [Compile on BSD, Linux or macOS](#compile-on-bsd-linux-or-macos).

### macOS

Open **Terminal** from **Applications → Utilities**. Run the following command to install Apple’s Command Line Tools. If macOS says the tools are already installed, continue with Rust.

```sh
xcode-select --install
```

Wait for Apple’s installer to finish. If you need Rust, run the following command from the [Rust installation page](https://rust-lang.org/tools/install/). Choose the standard installation, then quit and reopen Terminal.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Continue with [Compile on BSD, Linux or macOS](#compile-on-bsd-linux-or-macos).

### Compile on BSD, Linux or macOS

Open a terminal and go to the source folder. If you extracted the ZIP file directly into your home folder, run `cd "$HOME/AcWrd2Tx-0.0.1"`. Otherwise, use `cd` followed by the path to the folder containing `Cargo.toml`.

Run each command in order. Check that Rust is at least 1.80 and that the tests report no failures before building the release version.

```sh
rustc --version
cargo --version
cargo test --locked --offline
cargo build --release --locked --offline
./target/release/acwrd2tx --version
```

The last command should print `acwrd2tx 0.0.1`. You can now [recover a document](#recover-a-document) without installing the reader. For example, if you have a Word file named `Letter.doc` in your home folder, the following command writes the text to `Recovered letter.txt` in the same folder. Choose a new output name to avoid overwriting an existing file.

```sh
./target/release/acwrd2tx "$HOME/Letter.doc" > "$HOME/Recovered letter.txt"
```

Cargo also puts the static library `libacwrd2tx.a` and the shared library in `target/release`. The shared library is `libacwrd2tx.so` on FreeBSD, OpenBSD and Linux, and `libacwrd2tx.dylib` on macOS. The C header is `include/acwrd2tx.h`.

### Windows 10 and 11

These instructions build the 64-bit x86 version. We tested the build on Windows Server 2025 x64 and ran the resulting program on Windows 11 through x64 emulation. We have not tested Windows 10.

1. Follow [Microsoft’s instructions for installing the C++ Build Tools](https://learn.microsoft.com/en-us/windows/dev-environment/rust/setup). Select **Desktop development with C++** and include the x64 compiler and Windows SDK. Skip this step if you already have those tools.
2. Download and run the [64-bit Rust installer for Windows](https://rust-lang.org/tools/install/). Choose the default installation for an x64 computer with Microsoft’s compiler tools.
3. In File Explorer, open the source folder that contains `Cargo.toml`. Click the address bar, type `cmd` and press Enter. Windows opens Command Prompt in that folder.
4. Run the following commands in order. The `set` command includes the Microsoft runtime in the build. The setting lasts only for this Command Prompt window. Stop if a command fails.

```bat
rustc --version
cargo --version
set "RUSTFLAGS=-C target-feature=+crt-static"
cargo test --locked --offline --target x86_64-pc-windows-msvc
cargo build --release --locked --offline --target x86_64-pc-windows-msvc
target\x86_64-pc-windows-msvc\release\acwrd2tx.exe --version
```

The last command should print `acwrd2tx 0.0.1`. You can now [recover a document](#recover-a-document) in this window. For example, if `Letter.doc` is in your Windows account folder, the following command writes `Recovered letter.txt` beside it. Choose a new output name to avoid overwriting an existing file.

```bat
target\x86_64-pc-windows-msvc\release\acwrd2tx.exe "%USERPROFILE%\Letter.doc" > "%USERPROFILE%\Recovered letter.txt"
```

Cargo puts `acwrd2tx.exe`, the shared library `acwrd2tx.dll`, its import library `acwrd2tx.dll.lib` and the static library `acwrd2tx.lib` in `target\x86_64-pc-windows-msvc\release`. The C header is `include\acwrd2tx.h`.

See the [build and test report](docs/verification.md) for the machines we used and the separate steps for creating installers and system packages.

## About the Author

Alfredo Llaquet-Alsina is a BSD enthusiast and a writer. His literary work is freely available at [www.TheCrumbs.org](https://www.thecrumbs.org/).

## Nerd Section

### How the library works

Word can save the beginning of a letter near the end of a file. A later edit can leave a discarded paragraph intact among the current ones. Looking for printable characters would bring the discarded paragraph back to life. The reader identifies the layout from the bytes, checks the stream boundaries, then follows Word's list of current pieces in reading order where that list exists. The older readers have separate rules for locating the text.

In the later formats AcWrd2Tx returns the body first, then footnotes, running heads and footers, endnotes, text boxes and header text boxes. Table markers become tabs. A paragraph ends with a line feed. Fields contribute their stored results. The reader never evaluates a field instruction. It leaves out the comment story and cannot reproduce page layout. See the [text and encoding rules](docs/encodings.md) for the exact treatment of controls, unresolved characters and blank lines.

The Rust library has no third-party crate dependencies. The [C header](include/acwrd2tx.h) defines a result that owns its UTF-8 text and diagnostics. Pass the original bytes and their length to `acwrd2tx_extract`. Supply a null options pointer for the defaults. Read each returned span using its byte length. Release the result once with `acwrd2tx_free`, even on error. Each call has its own state. The optional callback can wait for a resume signal or cancel the operation. The [C++ example](examples/search.cpp) uses the same interface to find a literal sequence and report its byte position.

| Command status | What a calling program should do |
| --- | --- |
| 0 | Use the recovered text. |
| 1 | Keep the text and show the warnings. |
| 2 | Check the arguments and input or output access. |
| 3, 4, 5 | Report an unsupported format, damaged data or encryption, respectively. |
| 6, 7, 8 | Report a resource limit, cancellation or internal error, respectively. |

### How we tested version 0.0.1

A reader can open a document and still put a footnote in the wrong place. We used public documents to establish which layouts occur in practice, known originals to measure character accuracy and independent programs to investigate disagreements. We then installed the packages and called the libraries from programs outside the Rust build.

#### Historical evidence

The [compatibility matrix](docs/compatibility.md) separates file revisions from the products that might have written them. A modern program can save a much older layout. We found seven unencrypted Word 97 layouts, seven Word 2000, 17 Word 2002, 28 Word 2003 and 33 later binary layouts associated with Word 2007. Two unusual extensions in the 2003 group produced warnings.

The experimental readers recovered text from 20 [Word 6 and 95 files](docs/word6.md), five DOS files, three early Windows files and 14 classic Macintosh files. The [early format notes](docs/early.md) cover Windows 1.x and 2.x, Macintosh 3, 4, 5 and a possible 1.x variant, including a Macintosh document wrapped in MacBinary. A separate HTML edition helped check a 1989 Macintosh Word 4 document. We cannot establish Word 1 for DOS, distinguish Macintosh 5 from 5.1, or promise Xenix, OS/2 or DOS Word 5.5 and 6 support. No genuine backup was verified.

#### Which documents we tried

We selected individual public files and archive members. An independent header reader checked their contents. We kept each source collection together, grouped translations and related templates, removed a byte-for-byte duplicate by SHA-256 and excluded one likely cross-collection relative after comparing repeated blocks. That left **144 distinct public inputs**. Some are published documents and some are test examples. Their [manifest](corpus/manifest.csv) identifies the files without redistributing the documents or their text.

| Collection | Inputs | Outcome |
| --- | ---: | --- |
| Apache POI, Sembiance, Open Preservation Foundation, libmwaw and W3C | 86 | 39 clean extractions, 37 with warnings, four encrypted documents and six comparison files refused |
| LibreOffice Writer, World Intellectual Property Organization and International Telecommunication Union | 58 | All 58 returned text without warnings |

We reserved the second group until the first evaluation. It contained only one Word 6 or 95 file and no early flat documents. Across both groups, **134 unencrypted Word files produced text**. These counts measure successful extraction. They cannot tell us which words were lost. The [collection report](docs/corpus.md) explains the selection and gaps.

#### Languages, encodings and known originals

The two international organizations supplied 18 documents with confirmed language labels, representing 15 distinct works. Four each were in Arabic, Chinese and Russian, and three each in French and Spanish. We counted translated editions separately from distinct works. We kept uncertain language identifications outside those totals.

We also wrote down the expected UTF-8 text before using LibreOffice Writer to make 82 Word documents. The set included 75 language and script combinations across 72 languages, two mixed cases including one with 4,096 paragraphs, and five documents made from 69 public-domain Tatoeba sentences. The [test inputs](tests/data/languages.tsv) cover Latin, Cyrillic, Greek, Hebrew, Arabic, East Asian, South Asian, Southeast Asian and other scripts. Difficult cases included Catalan middle dots, combining accents, Arabic and Hebrew mixed with numbers, and characters stored as two UTF-16 values. We tested logical order. We did not reconstruct old visual order or vertical writing.

Every export had a Word 2002 header. **All 155,558 Unicode code points matched** after the specified conversion of tabs and paragraph endings. There were no missing, extra, substituted or reordered characters. We did not trim whitespace or normalize accents. The C++ consumer found the first expected byte position in each document and rejected 82 absent terms. A separate document tested nine passages across a table, notes and other regions. The label of a hyperlink survived. Its address and a comment stayed out.

These were modern exports. We had no original localized Word installations. We checked 33 single-byte conversion tables and Japanese code page 932 separately against vendor mappings. Choosing a table for an old file remains harder than looking up a character. Four unresolved values in one Japanese document produced replacement characters. Older Chinese, Korean and other multibyte encodings still have gaps. See the [encoding evidence](docs/encodings.md).

#### Where readers disagree

Antiword 0.37-17 and AcWrd2Tx both returned text for 106 public inputs. None matched byte for byte. Six differed only by Antiword's initial line feed and 25 more differed only in spacing. We compared the sequence left after removing ASCII spaces, tabs and line endings for that second count. **The other 75 differed in content or order.** Antiword added more vertical bars in 40 of those cases, often around tables. After keeping just letters and digits, 47 pairs still had neither sequence contained in the other. That comparison discards meaningful punctuation and marks. It cannot settle which reader was right. The [accuracy report](docs/accuracy.md) describes the conflicting readings, original texts, Writer readbacks and comparison scripts.

#### Damaged inputs and interrupted work

We ran 51 Rust unit tests and five integration tests. One integration test generated 4,096 complete early Windows cases, 4,096 shortened copies and 4,096 unrecognized inputs. Each case ran twice in each build profile. All results repeated as expected. The [command-line suite](tests/check_cli.py) exercised 40 cases twice per profile, including encrypted input, partial characters and broken sector chains. No process timed out or changed a read-only input.

The default limits are 64 MiB of input and 32 MiB of output. Tests checked the exact boundaries, work and allocation budgets, nested fields, independent calls, pauses and cancellation. We used AddressSanitizer and UndefinedBehaviorSanitizer on the C consumer with both libraries. The Rust code was outside that instrumentation and the environment prevented leak checking. The [robustness report](docs/robustness.md) gives the budgets and commands. The finite tests leave other inputs unexamined.

#### BSD first and the installed libraries

FreeBSD is the primary target. We kept the reader independent of system packaging, desktop services and office suites so each system could use its own tools. We requested the FreeBSD build first. Two attempts stopped while fetching a virtual machine image. Linux completed the first compilation. With another provider we built and tested natively inside FreeBSD 15.1 and OpenBSD 8.0 guests. FreeBSD's package manager checked the installed files. OpenBSD's ports framework built, tested, packaged and installed the local port.

We also extracted the Ubuntu archive into an empty directory, mounted the macOS image and installed its package, and installed and removed the Windows executable. On all five build systems a C program linked separately to the installed shared and static libraries. A C++ program searched accented, right-to-left and East Asian text and checked that a discarded passage and a field instruction stayed out. A separate Windows 11 machine exercised the x64 installer and command under emulation. See the [verification report and build instructions](docs/verification.md) for architectures, job records, scripts and ways to repeat the checks.
