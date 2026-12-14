# Word for DOS and SCO Xenix

The strongest new evidence comes from documents distributed with Word. The [inventory](../corpus/division-dos.tsv) lists 71 acquisitions and 70 distinct files. Thirty-nine have DOS Word headers, one came from SCO Xenix, and 30 lack the Word header. The [independent selection](evaluation.md#dos-and-xenix-samples) kept ten DOS documents and nine controls out of the reader investigation. The original five successful DOS cases and the later [public collections](collections.md) are separate.

## Where the files came from

Each row counts files before deduplication. A disk label establishes which product shipped a sample. An older edition could have written that sample. In particular, three documents distributed with 5.5 have the earlier revision byte 5. Numbers in the last column give the observed byte at offset 116.

| Source | Examined | With Word header | Revision bytes |
| --- | ---: | ---: | --- |
| [1.00](https://archive.org/details/microsoft-word-1.00-for-dos), Program disk | 1 | 1 | 0 |
| [1.10](https://archive.org/details/microsoft-word-1_10-for-dos_202212), disk 2 | 2 | 1 | 0 |
| [1.15](https://archive.org/details/microsoft-word-1_15_202212), disk 2 | 2 | 0 | None |
| [2.00](https://archive.org/details/microsoft-word-2.00-for-dos-5.25.-7z), disks 2 and 3 | 8 | 8 | 0 |
| [3.00](https://archive.org/details/microsoft-word-for-dos.ver.-3.00.-english), Utilities, Printers and Spell | 4 | 2 | 0 |
| [4.00](https://archive.org/details/microsoft-word-for-dos.ver.-4.00.-english), disks 2 through 6 | 4 | 1 | 0 |
| [5.0](https://archive.org/details/microsoft-word-5.0-for-dos-1989-5.25-360k.-7z), Utilities 1 through 3 and Thesaurus | 8 | 3 | 0, 4 |
| [British 5.5](https://archive.org/details/microsoft_word_v55_dos) | 14 | 8 | 7 |
| [French 5.5](https://archive.org/details/microsoft_word_v55_dos_french) | 12 | 7 | 5, 7 |
| [German 5.5](https://archive.org/details/microsoft_word_5.5_german), including files named `.TXT` | 14 | 8 | 5, 7 |
| [An author's 5.5 original and later conversions](https://retrocmp.de/software/word55/word55.htm), original reserved | 1 | 1 | 7 |
| [SCO Xenix contributor](https://archive.org/details/word-test) | 1 | 1 | 5 |

The French and British character charts are identical. We used the ZIP directories to select documents and checked each compressed member against its stored checksum. For disk images we compared the two copies of the file allocation table, the directory entries and the sequence of disk clusters. The 1.10 image contains a ninth sector filled with `F6` after every eight useful sectors. The first attempt left two such gaps in the instructions. Removing the padding from each track restored both formatting tables to the offsets the document specifies. The verifier replaced the affected research copy before testing. No reserved example moved.

[PCjs lists the same eight names and sizes](https://www.pcjs.org/software/pcx86/app/microsoft/word/2.00/) on Word 2 disks. The [1983 Microsoft brochure](https://archive.org/details/microsoft-multi-tool-word-brochure) describes style sheets and automatic footnotes. The [1.10 manual update](https://archive.org/details/microsoft-word-1.00-for-dos-manual-1.1x-update-manual) explains changes to running heads and printer drivers. Neither gives a reliable byte that separates the early editions. The Word 1.00 example and six research examples from 2.00 all name style sheets. One 3.00 example does too. Another has an empty name and `PLAIN` beginning at byte 96, where Write would store a page count. In the 4.00 example a printer name begins at 98. That variation within the collection makes printer names unsafe as a general version test.

## Why the boundaries matter

[PRONOM for versions 1 through 4](https://pronom.nationalarchives.gov.uk/x-fmt/274) cites Günter Born's [1995 handbook, chapter 16](https://web.archive.org/web/20170206041048id_/http://msxnet.org:80/word2rtf/formats/ffh-dosword5). The original address returned HTTP 503. We recovered the archived chapter, including the footnote section missing from the [Old File Viewer account](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-dos-format/). Sections 16.1 through 16.3.2 describe 128-byte pages, a text end at byte 14, and independent character and paragraph formatting records. Each record specifies where the next run of formatting starts.

For all 30 Word research files, the first character and paragraph runs start at byte 128. Each page continues where the preceding one leaves off. The character runs end at the recorded text limit. The final paragraph extends exactly one position farther. Six files lack the familiar final carriage return and line feed, even allowing a following page break. Requiring that delimiter would lose four revision 7 documents with explicit encodings and the SCO example. Reading through the paragraph limit would add a byte after the text.

The [reader](../src/early/dos.rs) checks both maps for the newly accepted layouts. It also checks the fourteen-byte prefix, document type, style field, page boundaries and autosave flag. A genuine printer description with type 3 cannot pass as a document. The DOS 3.00 case requires the exact printer field we observed, zero padding and a matching final page count. AcWrd2Tx never opens a named style sheet.

- [PRONOM 5.0–5.4](https://pronom.nationalarchives.gov.uk/x-fmt/275) includes 4 and 5. All four revision 4 examples in the public research group have code page 437 and pass both maps. The file whose hash starts with `4fbc42ea` is named `MSWriteOld.wri`. It has a Word style sheet, a printer name, 584 declared and actual pages, code page 850 and both Word formatting maps. It already yielded text in 0.0.1. A separate control named `testWindowsWrite.wri` has a zero at byte 96 too. It lacks the Word evidence and remains unsupported.
- [PRONOM 5.5](https://pronom.nationalarchives.gov.uk/x-fmt/276) lists 6 and 7. We saw 7 in twenty distinct documents and no 6. Ten of the fourteen revision 7 research documents have an empty style field. For revisions 4, 5 and 7 without a style sheet the reader requires a second directory in the header. Byte 120 repeats the page number at 20. The page numbers at 118 and 124 fall in order between the values at 20 and 24. The remaining page numbers, including the count at 106, must fit in the file. The reader also checks these relationships for revisions 4 and 7 with style sheets. We have no evidence for revision 6.
- In the same 18 later-layout research files, including SCO, the summary page named at byte 28 also confirms the length. The word at offset 16 within that page points to a four-byte count equal to the text end minus 128. Born's table 16.19 proposes fixed positions instead. This cross-check was part of the investigation. The reader does not rely on the summary or return personal information from it.

Born's section 16.3.3 describes two note counts, one including deleted entries, and pairs of relative offsets for references and notes. Born describes byte 22 as a section pointer. The later viewer calls it a bookmark pointer. In all 30 examples the page numbers at 20 and 22 are equal. No separate note block could test either interpretation. Until a document with a known surviving and deleted note confirms the order and counts, the reader declines different values. The same caution applies to automatic recovery copies. We need an interrupted edit and an ordinary save of the same words.

## SCO Xenix and Multi-Tool Word

[SCO's conversion instructions](https://www.scosales.com/ta/kb/108718.html) distinguish native saves from the DOS export option in Word 5. [SCO's style documentation](https://www.scosales.com/ta/kb/108738.html) independently identifies `normal.stx`. Our sole contributor-attributed SCO file has exactly that name, revision 5, the value 8859 at byte 126 and two agreeing formatting maps. The reader recognizes this narrow combination only for ASCII. The number 8859 alone does not establish a particular regional encoding.

The verifier read the 277 bytes from offset 128 up to 405, converted seven carriage return and line feed pairs to line feeds and retained the trailing spaces. The resulting 270 bytes matched the program exactly. The Internet Archive PDF agrees in the order of its non-whitespace characters. LibreOffice 6.4 created that derivative. The PDF cannot establish how the original application displayed the document.

We searched the Internet Archive by title and description for Word and Xenix. The independent document surfaced alongside software histories and DOS releases. [WinWorld's later Xenix 3.0 catalog entry](https://winworldpc.com/product/microsoft-word/3x-unix) offers application media. We found neither a separately available sample from the initial Multi-Tool product nor a manual defining its native layout. We did not run commercial Word. A native early save with known text and its DOS export would test the relationship. The later SCO case establishes no compatibility with the 1983 product.

## Why DOS 6 remains open

[PRONOM for DOS 6](https://pronom.nationalarchives.gov.uk/fmt/1688) identifies bytes 8 and 9 and credits the sample contributor. The registry does not supply those documents. [Microsoft article Q113485](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/113485) describes a shared underlying format but warns that the earlier converter loses table structure. Treating every file with that prefix like 5.5 would leave the table behavior untested.

The Internet Archive entry [WORD 6.0](https://archive.org/details/word6.0) describes a DOS release, but its disk inventory includes the Windows executable split across several disks. [SPEEDUP.DOC](https://archive.org/details/speedup_202110) has a compound header and accompanies a Windows support note. Exact title and description searches for Word 6.0 for DOS or MS-DOS yielded no verified native sample. [WinWorld](https://winworldpc.com/download/52cb86c2-b37c-1233-11c3-a7cb86c2bd52) lists commercial DOS media without separately identified samples or a license to run Word. The [laboratory record](laboratory.md) also explains the limitation on Microsoft's DOS 5.5 upgrade. The most useful next comparison is one native DOS 6 table beside a 5.x export and a plain-text copy from the same installation.

## What the research tests showed

| Research cases from the new disk and contributor inventory | Files | Text in 0.0.1 | Text in 0.0.2 |
| --- | ---: | ---: | ---: |
| Revision 0 | 12 | 6 | 7 |
| Revision 4 | 1 | 0 | 1 |
| Revision 5, DOS | 2 | 0 | 2 |
| Revision 7 | 14 | 0 | 13 |
| SCO Xenix | 1 | 0 | 1 |
| **Word total** | **30** | **6** | **24** |

All 24 results carry warnings. Six examples have bytes above 127 and no recorded code page. Two also lack the additional header evidence required for an empty style field. The reader declines all six. Among the fourteen revision 7 files, ten specify 437, three specify 850 and one records zero. A language label on the disk tells us too little to choose an encoding.

We separately imported the 30 examples in LibreOffice Writer. We concatenated the text of body paragraphs and headings in order and removed whitespace from both results for this diagnostic. Eighteen of the 24 recovered documents agreed. In four, Writer inserted the current date at a print-date field. AcWrd2Tx omitted the marker and invented no date. In two character charts Writer kept a single ASCII delete control that AcWrd2Tx omitted with a warning. The comparison leaves spacing, printing, revision marks and the author's intended glyphs unverified. For example, Born describes byte `C4` as a protected hyphen. The same byte can draw a line in a DOS character chart. We retain the code-page character until a controlled example distinguishes the two uses.

## German style sheets found during evaluation

The first evaluation refused two files that named style sheets ending in `.DFV`. Both returned exit code 3 without text. We kept those results and moved just those two documents into the regression collection before examining them.

Rolf Porst and Michael Schneid's [1992 guide to German Word 5.0, pages 37–39](https://www.ssoar.info/ssoar/bitstream/document/6982/1/ssoar-1992-porst_et_al-fragebogen_schreiben_mit_microsoft_word.pdf) describes the section and paragraph styles in a `.DFV` file. The German 5.5 archive lists ten such files. The two recovered documents name two of them, `GLIEDERN.DFV` and `MONATS.DFV`. Both documents have a consistent page directory, character map and paragraph map. The reader now accepts this suffix for revisions 5 and 7 with code page 437 or 850. It always checks both maps and the directory. An incomplete example still fails.

| Input by SHA-256 prefix | Revision and code page | Regression result |
| --- | --- | --- |
| `6c9d3cfc` | 7, 850 | The author's original yielded 1,912 characters. All 1,919 UTF-8 bytes matched the verifier's expected text, including two tabs and 44 line breaks. |
| `2133e6f2` | 5, 437 | All 5,827 UTF-8 bytes matched a separate conversion of the recorded text range. The 50 non-whitespace characters that precede the body are the footer. Writer stored them separately. |

Both results carry warnings. Writer confirmed the order of every non-whitespace character after we included the second document's footer before its body. The author's later Windows and PDF conversions omit one heading from the first document. The original retains it. The two corrected results are regression evidence. Neither case supplies a fresh independent test of the change.

## Repeating the checks

Use Python 3.9 or later from the repository root. Consult the source terms before retrieving the documents. The following commands create a private directory beside the repository, verify the recorded SHA-256 digests, repeat the check offline and run [the generated tests](../src/early/dos_tests.rs).

```sh
python3 corpus/dos.py ../dos-research --fetch
python3 corpus/dos.py ../dos-research
cargo test --locked --lib early::dos_tests
```

The inventory's `edition` field labels the source package language. The `version` field for DOS reports a byte. A ZIP method of 8 means raw compressed document bytes at the specified offset. Method 0 means an individual download. For `floppy`, the offset refers to the image inside the ZIP. For `eight-sectors`, remove the ninth sector of padding first. The tool retains only the selected files, never runs software from the source archives and checks each distinct digest once. Keep the samples and any extracted text private.

For the separate evaluation, use `python3 corpus/dos.py ../dos-evaluation --group evaluation --fetch` only after freezing the reader. Use the [comparison procedure](disagreements.md) with the DOS collection. To reproduce the additional Writer diagnostic on Linux, use the isolated `export` function in [review_writer.py](../tools/review_writer.py) with each research Word input, an empty private output directory and the LibreOffice installation directory. Read the resulting `input.fodt` as XML. In the document body concatenate each paragraph and heading's text including its descendants, strip whitespace from the two sequences and compare. Keep the original program output for all exact checks.
