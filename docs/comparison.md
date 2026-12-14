# What changed between AcWrd2Tx 0.0.1 and 0.0.2?

In one document, the first reader stopped printing most of the manuscript after a hyperlink. It mistook 13 extra characters in Word's instructions for the beginnings of other fields. The new reader checked Word's list of fields and recovered the rest. We compared the [main text](extensions.md#what-happened-to-the-text-after-a-hyperlink) independently with LibreOffice Writer. All 46,779 letters and digits agreed in order. That check leaves punctuation and spacing open.

A case like this is easy to miss. **Both readers returned text.** The number of documents that produced output tells us how often the program could read something. For evidence about what the author wrote, we need a separate comparison.

## Same files, three readings

We reproduced [the original measurements](verification.md) at the [published 0.0.1 revision](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/375e213dbb78f38289f0f97ecdb510aaef38b516). Work on 0.0.2 began at `fe9935cae8d22354be668ed333d577ff6e7ae13b`. Only the guide, the verification report and the project record had changed. The [first frozen reader](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/54959a67aa86a31b998193884bfd0fef4f8f0d11) predates the independent results. The [final reader](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/c27c2f0788de3222856f3c27819d5b350bcd5ea8) includes two subsequent corrections. The source of the reader is the same in the release build.

| Reader on the same 11,619 distinct inputs | No warning | With warnings | No output | All successful calls | Of those, blank or whitespace only |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.0.1 | 9,888 | 1,106 | 625 | 10,994 | 38 |
| First frozen reader | 9,846 | 1,477 | 296 | 11,323 | 47 |
| **0.0.2** | **9,846** | **1,481** | **292** | **11,327** | **47** |

The program returned output for **333 more inputs** and lost no previous successes. Of the 11,327 successful calls, **11,280** returned at least one character other than whitespace. The corresponding number for 0.0.1 was 10,956. A template can hold little beyond macros and field instructions, which the reader omits. Warnings can also increase when the reader recognizes a previously unreported risk, such as a tracked deletion.

| Input group | Distinct inputs | Successful in 0.0.1 | Successful in 0.0.2 | Increase |
| --- | ---: | ---: | ---: | ---: |
| [Original collection](corpus.md) | 144 | 134 | 134 | 0 |
| [Decoded Macintosh data forks](macintosh.md) | 200 | 200 | 200 | 0 |
| [Additional preservation and regression examples](collections.md) | 469 | 337 | 341 | 4 |
| [Govdocs1](collections.md#how-we-acquired-govdocs1-selectively) | 10,132 | 9,756 | 10,015 | 259 |
| [Other institutions](collections.md#which-languages-we-could-corroborate) | 489 | 489 | 489 | 0 |
| [Windows and OS/2 distributions](laboratory.md) | 115 | 70 | 115 | 45 |
| [DOS and Xenix sources](dos.md) | 70 | 8 | 33 | 25 |

The [per-source table](../corpus/comparison.tsv) includes every result. We added 11,475 distinct inputs to the original 144. The additional groups include 30 controls in the DOS collection, deliberately malformed test files and uncertain identifications. Matching binary digests count once. Editions and translations can still contain much the same writing.

Of the 10,621 new files from government archives and institutions, **10,481** had familiar Word headers before testing. These files supply the strongest large body of evidence from outside software test collections. An archive label alone cannot certify who created a document or whether every page survives. We found no reason to transfer the whole Govdocs1 collection. We obtained 10,162 entries through selective requests totaling about 446 MB, including the archive directory. Their hashes identify 10,132 distinct documents.

## Independent tests and subsequent corrections

We held back 3,401 files in groups, keeping related editions together where we could identify them. The 144 original files were all known. The [first evaluation](evaluation.md) compares version 0.0.1 with the first frozen reader.

| Test | 0.0.1 | First frozen reader | Final reader |
| --- | ---: | ---: | ---: |
| Returned output on the 3,401 reserved files | 3,191 | 3,282 | 3,286 |
| Exact match on 26 public comparisons prepared in advance | 14 | 22 | 25 |
| Exact match on 22 examples prepared by the reviewer | 15 | 20 | 20 |
| Exact match on 82 earlier multilingual exports | 82 | 82 | 82 |

**Only the first frozen result is a new independent measurement.** One public answer came from a separate UTF-8 save. The reviewer reconstructed 25 others from specific stored byte ranges without seeing the reader's output. An independent conversion can still misinterpret a font. In one Macintosh file, the expected text contained 45 occurrences of Latin Y where the document selected Symbol. Both the new reader and libmwaw produced capital Greek psi. Their full 1,756-character results agreed. We retained the discrepancy in the score.

After recording the first results we moved four examples to the regression tests. Two German DOS documents named style sheets ending in `.DFV`. A Windows contract and its OS/2 counterpart had annotations inside a separate glossary. Both fixes require matching document boundaries. We reran all 11,619 inputs on all three versions. **Only [those four cases](../corpus/recovery.tsv) changed between the two new readers.** Each now agrees with the separate transcription. Three were among the original 26 comparisons. The newsletter acquired its transcription afterward.

The first 22 constructed examples include three real exports from Writer and 19 hand-built historical layouts. All three tables went from incorrect to exact. Two invented files lacked enough information to verify their format. The final set added six new controls. Of 28 tests, 24 matched exactly and four incomplete or unsupported layouts were refused as expected. The [individual measurements](../corpus/independent.tsv) report omissions, additions, replacements and moves separately. We do not count a refusal as an exact transcription.

## What happened to previously readable text?

The comparison of the 10,994 previous successes found 6,675 byte-identical results. Another 4,263 differed only by exchanging tabs and line feeds. In 34 more, discarding those separators left equal sequences. The remaining 22 included character corrections and the lost manuscript. The [review of the original 106 pairs](disagreements.md) includes one disposition for each of the 47 substantial disagreements and all 59 other comparisons. Fourteen of the 47 reflected output choices, two reflected errors in the comparison reader, 30 had several causes and one extra digit remains unexplained.

We also compared 11,211 first-run outputs with another reader. Only 38 matched byte for byte. Of the others, 232 differed by an initial line feed, 1,791 by other spacing and 9,150 by more than spacing. We retained unmodified output privately and published [measurements and examples](disagreements.md#what-turned-up-in-the-larger-collection). Neither program supplied an answer key. In particular, programs differ in numbering, picture descriptions, reading order, table cells and revision history.

There are genuine uncertainties. Five corrected characters in a Macintosh save reduced agreement with Antiword. In another document, the changed characters agree with Writer but some inverted exclamation marks follow numbers where a degree sign seems plausible. Four [Japanese positions](word6-research.md) still lack an established reading. A missing warning cannot establish that a paragraph was visible when Word last opened the file. The [compatibility guide](compatibility.md) separates verified structures from experimental or unsupported layouts.

## Languages and historical software

The original 18 corroborated non-English documents and the 482 additional ones give **500** with a publisher label and independent language evidence. The totals are 87 Arabic, 98 Chinese, 98 French, 23 Japanese, 96 Russian and 98 Spanish. All returned output. Of these, 256 were reserved. We kept provisional identifications and [Swedish lesson checks](windows.md#character-evidence-and-remaining-questions) separate. More translated copies of the same official forms offered little additional layout coverage and no efficient way to establish complete expected text.

The 82 controlled binary exports cover 72 named languages. All 155,558 Unicode code points matched, including paragraph breaks. All 164 positive and negative C++ searches behaved as expected. Nine separate structural passages appeared once in order. These exports use the Word 2002 layout. No original historical Word installation was available on verified terms. The [laboratory record](laboratory.md) distinguishes historical samples, failed export attempts and independently prepared tests. The SCO Xenix case, for instance, cannot establish compatibility with the first Multi-Tool Word.

## Repeating the work

Use a private working directory on Linux. Keep third-party documents and extracted text out of Git. The tests use Python 3.9 or later, Rust with Cargo, a C11 compiler and a C++17 compiler. The comparison scripts use Linux process limits and network isolation. Consult each source’s terms before downloading. The corpus contains no permission to reuse someone else's writing.

1. Prepare the five private directories beside the repository. Follow the [original acquisition](corpus.md), [Macintosh decoding](macintosh.md#repeat-the-checks), [expanded downloads](collections.md#how-to-verify-the-collection), [laboratory](laboratory.md) and [DOS instructions](dos.md#repeating-the-checks). Use `../samples`, `../mac-data`, `../expanded` and `../lab` as shown there. For this combined check put both DOS groups under `../dos-files` by supplying that path to both DOS commands. The laboratory acquisition needs both `--set development` and a separate run with `--set evaluation`. For a new evaluation, [divide the collection](evaluation.md) before the reader authors open any new inputs.
2. Build the [0.0.1 source](https://github.com/AlfredoLlaquet/AcWrd2Tx/archive/refs/tags/v0.0.1.zip) and the [first frozen source](https://github.com/AlfredoLlaquet/AcWrd2Tx/archive/54959a67aa86a31b998193884bfd0fef4f8f0d11.zip) in separate directories. Run `cargo build --release --locked --offline` in each. Copy each resulting `target/release/acwrd2tx` executable to the paths used below, respectively `../baseline/acwrd2tx` and `../first-reader`, relative to the 0.0.2 source folder.
3. In the 0.0.2 source folder run the following commands. The comparison directory must be new. A successful `cmp` prints nothing.

```sh
cargo build --release --locked --offline
unshare -rn -- python3 tools/regression.py .. ../baseline/acwrd2tx ../first-reader target/release/acwrd2tx ../three-readers
cmp corpus/comparison.tsv ../three-readers/comparison.tsv
cmp corpus/recovery.tsv ../three-readers/recovery.tsv
```

The [comparison program](../tools/regression.py) verifies the document hashes and the first two status codes before comparing text, warnings and errors. The earlier [controlled tests](accuracy.md#reproduce-the-controlled-checks), [new character checks](evaluation.md#repeat-the-character-checks), [independent readers](disagreements.md#repeat-the-comparisons), [character tables](encodings.md) and [bounded tests](robustness.md) have separate instructions.

On Debian 13 with Rust 1.85.1, the final reader passed 102 unit tests and five integration tests in both build profiles, strict Clippy and the formatting check. The command-line suite passed 40 cases using 80 processes. The [installed tests](../tests/installed.sh) compiled consumers against both C libraries and exercised the C++ search program. All 121 portable examples matched. The [preliminary platform run](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49192197158) installed the earlier build on six systems. The [release page](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.2) links to the separate build and verification of the published files. Windows 10 and native x64 Windows 11 remain untested.
