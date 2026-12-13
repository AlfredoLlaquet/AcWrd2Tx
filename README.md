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

## What you can read

The principal reader handles the Word 97–2003 binary format. There are also readers for selected Word 6 and 95 documents and experimental readers for earlier Windows, DOS and Macintosh files. A template or backup can work if the underlying document uses a recognized format.

AcWrd2Tx leaves the original alone. It never runs macros, follows links or opens embedded objects. It refuses encrypted documents. DOCX, RTF, Write, Works and WordPerfect documents are outside its scope.

**Treat recovered text as potentially private.** A document can contain hidden passages and tracked deletions in the active text. AcWrd2Tx may include them. Review the result before sharing it.

## Build and run

Version 0.0.1 is undergoing package tests. To build the source on FreeBSD, install Rust with `pkg install rust` as root. As an ordinary account, open the source directory in a terminal and run the following commands. The same Cargo commands work on other systems with Rust 1.80 or later and a native linker.

```sh
cargo test --locked --offline
cargo build --release --locked --offline
target/release/acwrd2tx "Letter.doc" > "Letter.txt"
```

Replace `Letter.doc` with the path to your Word document. Choose a new name for the output. The shell empties the destination before starting the program, even if the program cannot read the document. Never redirect output to the source document.

The program writes UTF-8 text to standard output and reports problems separately. Use `acwrd2tx --help` for limits and exit codes. A status of 1 means the program recovered text with warnings.

## About the Author

Alfredo Llaquet-Alsina is a BSD enthusiast and a writer. His literary work is freely available at [www.TheCrumbs.org](https://www.thecrumbs.org/).

## Nerd Section

The Rust library builds without third-party crates. The [public header](include/acwrd2tx.h) specifies how an application supplies bytes, limits the work, pauses or cancels extraction and releases the result. The [C++ example](examples/search.cpp) searches for a literal UTF-8 sequence. The reader follows the current text pieces in logical order, so an old passage abandoned by a fast save stays out of the result.

The [installed-library checks](tests/installed.sh) compare command-line output from a file and a pipe, compile C programs against both libraries and test accented, right-to-left and East Asian searches. A [generated example](tests/fixture.py) stores its text pieces in reverse physical order. It also contains an obsolete passage and a field. The obsolete passage and the field instruction must be absent. The saved field result must remain.
