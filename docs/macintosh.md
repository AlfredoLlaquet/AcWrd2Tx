# Recovering text from classic Macintosh Word documents

The same byte can stand for **q**, **θ**, or **❑**. On a Macintosh, Word could change the letter into a mathematical symbol or a checkbox just by changing the font. Version 0.0.1 reported a successful extraction with a warning in all three cases and printed **q** every time.

We also found three documents that the old reader declined. Their text begins 512 bytes into the document, twice as far in as the other Word 5 examples. We checked the recorded start and end against two independent sets of formatting records before teaching the reader to recognize this layout.

## What was inside the 200 BinHex files

A classic Macintosh file can have two parts. Word puts its document in the **data fork**. The **resource fork** can hold other information such as icons or pictures. BinHex packages both parts and some Macintosh file information as printable characters for transmission.

We downloaded the [libmwaw Word test archive](https://sourceforge.net/projects/libmwaw/files/corpus/mswrdfuzzer_seed_corpus.zip/download) on December 14, 2026. Its SHA-256 digest matched the digest from the [original manifest](../corpus/manifest.csv), `afa4940744e8b29c451af600b20dac2c6038f7b263d0d0f4fae4257b7d44cdf0`. Entries 0 through 4 were the five documents already tested. The [inventory](../corpus/binhex.tsv) accounts for every remaining entry by its position in that ZIP, starting at 5.

| Layout inferred from the data fork | Ordinary saves | Fast saves | Distinct files |
| --- | ---: | ---: | ---: |
| Word 3 | 6 | 9 | 15 |
| Word 4 | 22 | 8 | 30 |
| Word 5 or 5.1 | 105 | 50 | 155 |
| **Total** | **133** | **67** | **200** |

Python 3.10.22's BinHex reader decoded all 200. Our [independent check](../corpus/binhex_audit.py) follows [RFC 1741, Appendix A](https://www.rfc-editor.org/rfc/rfc1741.html#appendix-A). It checks the alphabet, expansion of repeated bytes, declared lengths, and the separate checksums for the header and both forks. Both readers agreed byte for byte on both forks and on every filename, file type, creator code and set of Finder flags. We retained the original ZIP and separate forks outside Git. Only measurements and identifiers appear in the inventory.

- **All 200 data forks are distinct** by SHA-256, with no match among the 144 original files. Together they occupy 2,773,071 bytes. All carry a familiar Word signature and agree with the corresponding fast-save test in the [early format notes](early.md). We found no damaged envelopes, other formats or unidentified layouts. The archive is a collection of test inputs. Neither the file count nor the signatures establish that 200 independent authors used the original Word applications.
- **197** envelopes give the Macintosh file type `WDBN` and creator `MSWD`. The remaining three have zeros in both fields. We could still identify the layout from each data fork.
- **175** files have no resource bytes. The other 25 contain 20,813 bytes altogether. We checked the resource directories and the extent of every entry using [Apple's Resource Manager description, pages 1-121 through 1-125](https://vintageapple.org/inside_r/pdf/More_Macintosh_TB_1993.pdf#page=151). Eighteen directories are empty. Entries 14 and 70 include version records, with icons in 70. Entries 47 and 48 carry section, alias and link records. Entries 55 and 142 contain international settings and strings. Entry 108 contains two pictures. The two version records both begin with `01 02` and identify no Word release we could corroborate. No resource was needed to identify the document layout or locate its text. Pictures and linked material could carry additional information outside that text. We did not open the pictures or resolve the links.

An independent reviewer [assigned whole groups of related files](evaluation.md) before the reader authors examined any of the new documents. Both AcWrd2Tx versions returned text with warnings for all 153 documents available for research. In the [comparison with libmwaw](disagreements.md), 27 of the new reader’s outputs matched exactly, 75 differed only in spacing and 51 had other differences. For example, the readers sometimes put running heads in different positions. The reviewer kept the other 47 separate. The [evaluation report](evaluation.md) distinguishes those first results from checks on documents used to improve the reader.

### Other libmwaw collections

We compared the [2016 regression archive](https://sourceforge.net/projects/libmwaw/files/libmwaw-regression.tar.bz2/download) with the [MicrosoftWord folder at commit 14515257](https://sourceforge.net/p/libmwaw/libmwaw-regression/ci/14515257d4cb50fb61db7aaa920c68218cf512c2/tree/MicrosoftWord/). The archive's SHA-256 digest is `8cb2747546208c9c4a36bd96f3643feb36d6015557d2dae05413ad64cc441c2b`. Each collection contains five originals, three renditions of each and a test list. All five originals match entries 0 through 4. We obtained five useful comparisons and no additional documents. The [other seed archives](https://sourceforge.net/projects/libmwaw/files/corpus/) cover different applications, including Microsoft Works and MacWrite.

The current HTML renditions give us a second interpretation of the text. The command-line comparison program `mwaw2text` uses that same library, so the two comparisons count as one witness. In the HTML we kept the text inside the body, excluding superscript reference labels. We removed whitespace from both results for this diagnostic. Only the two results for entries 0 and 4 matched under that rule. AcWrd2Tx included 12 and 63 additional non-space characters in entries 1 and 2, respectively. Their intended treatment remains unresolved. Entry 3 had 45 character substitutions and four extra characters. After the font correction, the four extra characters remain.

## Which characters changed

Word 3 and 4 record font numbers. We require both an explicit choice in the character formatting and the corresponding number in the document's font list. [Apple's historical assignments](https://savagetaylor.com/TIL/TIL02938.pdf) identify 13 as Zapf Dingbats and 23 as Symbol. Word 5 provides names. The [font reader](../src/early/mac_fonts.rs) uses a unique, exact name and the number assigned to that name in that document. In one of the new documents the number for Symbol is 1. In another, 23 means Braggadocio.

A formatting page describes consecutive runs of bytes in the file. In Word 3 those pages are 128 bytes long. In Word 4 and 5 they occupy 512 bytes each. A full save usually puts each run in reading order. A fast save can keep obsolete text and put the newest paragraph at the end of the file even when the writer inserted it at the beginning. We follow the surviving pieces in reading order and look up their fonts by the original byte positions. An explicit font choice in an edit can override that earlier choice.

We checked the [published layout description](https://old-file-viewer.bobpritchett.com/docs/word-mac-format/) against the actual page boundaries and font records. The reader accepts a font change alone or immediately after a table membership flag. It leaves unfamiliar edit instructions and inherited styles under the Mac Roman assumption. If the optional font records conflict, the reader warns and discards the partial font map. In entry 115, several record offsets point inside the table of run boundaries. We left that document under the Mac Roman assumption.

Ten ordinary Word 4 saves give a final directory limit one byte beyond the text. In nine of them the formatting pages otherwise agree with the text range. Eight include a final empty run without properties. We accept the extra position only at the end of an ordinary Word 4 document when the last formatting boundary matches the text end. The reader never adds the extra byte to the output.

| Documents already readable in 0.0.1 | Characters changed | What the formatting showed |
| --- | ---: | --- |
| `mwaw-03` | 45 | Greek letters and mathematical minus signs, including 12 font changes recorded in fast-save edits |
| `mac-03` | 2 | Diamond symbols |
| BinHex 12, 31, 45 and 190 | 134 | List marks and boxes in Zapf Dingbats |
| BinHex 161 and 189 | 9 | Three bullets and six arrows in Symbol |
| Govdocs1, digest starting `fa5d53d1` | 5 | Three less-than-or-equal signs and two Greek letters |
| **Total across nine documents** | **195** | **All nine still produce warnings** |

The mappings follow Apple's [Symbol](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/SYMBOL.TXT) and [Zapf Dingbats](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/DINGBATS.TXT) tables. We checked every printable byte against the published mappings. We keep the base character for three symbols whose second Unicode value specifies a design variant. For Symbol's two private glyphs and the euro assignment added in Mac OS 8.5, the reader prints a replacement character and warns. Unassigned slots receive the same treatment. The [independent examples](../src/early/mac_font_tests.rs) cover conflicting names, font changes during edits, repeated use of a byte in different fonts, invalid offsets and the limits on memory, work and output.

For each of those nine documents, we kept only the characters that the new font rules introduced, including any earlier occurrences of the same symbols. The resulting sequence matched the one from libmwaw. In `fa5d53d1`, removing whitespace gave the same character sequence. These comparisons cannot establish every word of the original text.

## Three documents that begin at byte 512

All three examples come from [Govdocs1](https://digitalcorpora.org/corpora/file-corpora/files/). Their first four bytes are `FE 37 00 23`. Each specifies 25 at byte 12 and contains only zeros from byte 256 through 511. At byte 20 the recorded text start is 512. The stored end agrees with the lengths of the main text, footnotes and running heads, allowing one final paragraph mark when a secondary part is present.

The character and paragraph directories at bytes 118 and 124 each point to a ten-byte record containing the first position, the position immediately after the text and the first page number. The two numbers at bytes 184 and 186 give the page counts in the table below. Each set of pages independently describes one uninterrupted sequence of increasing positions, from 512 to the exact end of the text. The paragraph pages begin immediately after the character pages. The [reader](../src/early.rs) requires these checks and declines fast saves with this extended header.

| Govdocs1 identifier | SHA-256 prefix | First byte after the text | Character pages | Paragraph pages |
| --- | --- | ---: | ---: | ---: |
| 059918 | `860922a1` | 908 | 1 | 1 |
| 511360 | `8c11eadb` | 38,583 | 9 | 31 |
| 223358 | `b3161981` | 35,387 | 9 | 7 |

Version 0.0.1 reported inconsistent text offsets in all three. The new reader returns text with warnings in all three. We compared each with libmwaw 0.3.22 and examined the positions of the differences.

- **059918.** We copied bytes 512 through 907 independently and converted carriage returns to line feeds. All 396 ASCII bytes matched the new output. The other reader omitted the final line feed.
- **511360.** We counted each sequence of word characters and each individual non-space punctuation mark or symbol as a token. The first 7,424 tokens from AcWrd2Tx match the body from the other reader. AcWrd2Tx then includes 35 tokens of running text. The other reader puts the first 12 of those tokens before the body and omits the remaining 23.
- **223358.** The other reader inserts 16 bracketed note labels numbered 1 through 8. After replacing those labels with spaces, both outputs contain 6,909 tokens. Five groups of notes totaling 206 tokens appear next to their references in the other output. The same groups occur together in the same order at the end of the AcWrd2Tx output. The document assigns number 1 to Symbol and selects that font in 147 runs. Both readers recover, among other characters, 50 mathematical asterisks, 42 minus signs and 15 lowercase betas.

The token comparison uses Python's `re.findall(r"\w+|[^\w\s]", text)`. It helps explain the order of the words but cannot measure spacing. No complete author-approved transcript was available for these documents.

## What the evidence says about each version

- **Word 1 and 1.05.** The libmwaw regression collection puts `mwaw-02` in its 1.0 folder. Its name ends in `.hqx`, yet the file is a raw data fork. Its header starts with `FE 32 00 00`, a variant also reported by [Old File Viewer](https://old-file-viewer.bobpritchett.com/docs/word-mac-format/). [PRONOM fmt/346](https://pronom.nationalarchives.gov.uk/fmt/346) specifies `FE 32 00 C1`. We checked the earlier [formatting pages](early.md#classic-macintosh) but could not attribute this document to a particular product. The registered variant remains unsupported.
- **Word 3.** [PRONOM x-fmt/1](https://pronom.nationalarchives.gov.uk/x-fmt/1) lists both `FE 34 00 00` and `FE 34 00 C1`. The new examples all use the first. [Microsoft's article Q145121](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/145121) describes a shared layout with Microsoft Write on the Mac. The signature alone cannot establish the writing application.
- **Word 4.** We found both full and fast saves with [the registered `FE 37 00 1C` signature](https://pronom.nationalarchives.gov.uk/x-fmt/64). The 1989 edition of [Working with Word](https://archive.org/details/mac_Working_with_Word_second_edition_version_4_1989), chapter 3, explains how a fast save adds corrections and why a later save can rewrite the whole document. The piece tables and [1989 Web proposal](early.md#independent-comparison-with-the-web-proposal) give independent evidence of the resulting storage order.
- **Word 5 and 5.1.** [PRONOM x-fmt/65](https://pronom.nationalarchives.gov.uk/x-fmt/65) associates `FE 37 00 23` with 5.0. Old File Viewer associates the same signature with both editions. [Microsoft Q92427](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/92427) distinguishes the two product packages. [A contemporary illustration of Word 5.1's Save As dialog](https://vintageapple.org/macbooks/pdf/Live_Wired_Networking_Made_Simple_1993.pdf#page=128) shows several older output formats. Neither source identifies a unique 5.1 byte pattern. A matching pair of full saves from licensed installations, repeated with a feature introduced in 5.1, could help distinguish the two. The 512-byte start alone cannot do so.

[Microsoft Q94884](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/94884) says Word 3 through 5.1 did not use Apple's WorldScript system. [Q78514](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/78514) describes localized editions of Word 5. [Q95067](https://helparchive.huntertur.net/document/55108) lists Finnish 5.10 and Italian 5.10a among the available editions in July 1996. Those publications do not establish which bytes an edition wrote. In particular, Greek letters set in Symbol give no evidence for a Greek regional encoding. We still need documents from known local installations paired with the characters the authors saw. Mac Roman remains an explicit assumption for ordinary text in all four historical layouts.

### Sources that still need an original application

Appendix C of the [1985 Microsoft manual](https://archive.org/details/MicrosoftWord1.00forMacintosh_1985_Manual) identifies a folder of sample documents on the master disk. The Internet Archive catalogs disk images for [1.00](https://archive.org/details/MicrosoftWord1.00forMacintosh_3.5-400k), [1.05](https://archive.org/details/MicrosoftWord1.05forMacintosh_3.5-800k) and [3.01](https://archive.org/details/microsoft-word-3.01-macintosh-1987-07-english-3.5-800-k). The listings offered no separate Word documents and established no permission to run the software. The [Macintosh Repository catalog](https://www.macintoshrepository.org/1110-microsoft-word-3-01-4-0-5-0-5-1-5-1a-personalize-word-1-0) also lists 4.0, 5.0 and 5.1. We could not establish permission to install or run any of these copies of Word. We therefore could not use them to create new documents with independently known text. The accessible [catalog and preview of Günter Born's handbook](https://books.google.com/books/about/The_file_formats_handbook.html?id=lj1RAAAAMAAJ) did not establish any Macintosh layout details.

### Packages and their limits

[Apple's MacBinary description](https://savagetaylor.com/TIL/TIL07328.pdf) and the original `mac-06` example support reading the declared data fork after the simple 128-byte wrapper. The reader still declines secondary headers. [RFC 1740](https://www.rfc-editor.org/rfc/rfc1740.html) distinguishes an AppleSingle package, which can carry both forks, from an AppleDouble header, whose data fork travels separately. The reader directs anyone who supplies an AppleDouble header to the companion data file. Unpack AppleSingle or BinHex before using AcWrd2Tx. All 200 BinHex examples came from one test archive, and the separate decoder recovered their data forks. We kept BinHex outside the production reader.

## Repeat the checks

Use Python 3.9 or later. Open a terminal in the repository root and choose a private folder outside the repository. The following commands use `../mac-data`. The first downloads the original archive if it is missing. Both verify its digest and check the two forks against the inventory. They preserve any cached copies that disagree. The output folder `../mac-data/forks` contains paired files such as `005.doc` and `005.rsrc`.

```sh
python3 corpus/binhex_audit.py ../mac-data --fetch
python3 corpus/binhex_audit.py ../mac-data
```

With Python 3.10 available, run `python3.10 corpus/binhex_audit.py ../mac-data --cross-check` for the second decoding. Python can warn that its old BinHex module is deprecated. Both runs should report 200 verified entries and zero issues.

For the comparison, follow the [offline preparation and limits](disagreements.md#repeat-the-comparisons). From the repository root, run the following command after building both versions. The output folder must be new and private because it will contain the recovered text. The command selects only the 153 documents used for research.

```sh
python3 tools/review.py binhex ../mac-data/forks ../mac-pairs --baseline ../baseline/acwrd2tx --group development
```

Use `cargo test --locked --offline --lib early::mac_font_tests` for the independent, locally generated examples. Those tests need neither downloaded documents nor a historical Word installation.
