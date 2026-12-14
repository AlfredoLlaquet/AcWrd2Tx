# Word for Windows 1.x and 2.x and Word for OS/2

A fast save can leave an earlier draft on disk long after the writer changed it. In the Word for Windows 1.x example `DEMO.DOC`, the first 84 bytes still belong at the beginning. Word took the next 45 bytes from two additions, then returned to the original paragraph break. Reading straight through the old draft would lose both additions.

The [reader](../src/early/windows.rs) now follows those instructions in both early Windows layouts. It also recognizes a related OS/2 template layout. **All three remain experimental.** The reader can still include text hidden by formatting or marked for deletion. It cannot reconstruct the printed page.

## Which files we checked

The counts here cover development only. The [evaluation record](evaluation.md) describes the separate groups that the reader authors did not see. An ordinary save stores the text in one continuous range. A fast save specifies a sequence of ranges called pieces.

| Layout | Ordinary saves | Fast saves | Of these files, how many had a separate glossary? | Newly readable since 0.0.1 |
| --- | ---: | ---: | ---: | ---: |
| Windows 1.x | 10 | 5 | 4 | 9 |
| Windows 2.x | 51 | 2 | 6 | 8 |
| OS/2 templates | 14 | 0 | 13 | 14 |

All 82 files produced output with warnings. Eight templates produced only paragraph breaks after the reader omitted macros and glossaries. Of the 51 files that 0.0.1 could read, 41 gave byte-identical results. Only tabs and line feeds changed in the other ten. That comparison includes the three [original Windows examples](early.md). These are extraction counts. There is no independent transcription of all 82 documents.

The [disk records](../corpus/laboratory.tsv) locate the 1990 Windows Working Model examples and the OS/2 Tutorial and Samples disk. The [lessons](../corpus/laboratory-lessons.tsv) and [tutorials](../corpus/laboratory-tutorials.tsv) include a Swedish course, contemporary newsletters and instructional material preserved by the Internet Archive. The [expanded collection](collections.md) contributed two ordinary Windows 2.x examples from LibreOffice and Govdocs1. The [historical software record](laboratory.md) explains access, preparation and testing. The archived examples are evidence about the documents shipped or circulated at the time. We cannot identify the exact program that last edited every one.

## Identifying the document

The National Archives describes the [Windows 1.0 signature](https://pronom.nationalarchives.gov.uk/fmt/37) and the [Windows 2.0 signature](https://pronom.nationalarchives.gov.uk/fmt/38). We also checked the next two bytes, the start of the text, the declared extent of the document and the separately counted parts of the text. All offsets below start at zero. Word stores the least significant byte of a number first.

| Layout | First four bytes in hexadecimal | Byte offset of the edit directory entry |
| --- | --- | ---: |
| Windows 1.x | `9B A5 21 00` | 274 |
| Windows 2.x | `DB A5 2D 00` | 286 |
| OS/2 | `9C A5 21 00` | 274, empty in every example |

The OS/2 signature was a tentative identification in the [Old File Viewer notes](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-windows2-format/). The [OS/2 sample disk](https://archive.org/details/microsoft-word-for-os-2-setup) confirms that the signature occurs in this product. The examples share the Windows 1.x text layout, including the table records and a separate glossary. All 14 development headers have product value `2040` or `2042` in hexadecimal at byte 4, language value 2 and backward version 25. The disk contains 21 names ending in `.DT$` and one in `.DC$`. Even `EXAMPLES.DC$` has the template flag and a 97,309-byte macro section. The reader checks the product, language and backward version values and requires an ordinary save with the template flag. It declines OS/2 fast saves. We have no evidence that the first two bytes alone identify every OS/2 document.

Bytes 24, 28 and 32 give the start of the original text, its exclusive end and the length Word recorded. The text starts at byte 384. Some disk files contain additional bytes beyond the recorded length. No offset may use that space. Five counts starting at byte 52 delimit the main text, footnotes, headers and footers, macros, and annotations. AcWrd2Tx prints the first three parts in that order. Two Windows 1.x examples have a footnote range. In `REPORT.DOC` the range contains just a paragraph break. In `EXECSUM.DOC` the range contains 96 bytes, with a matching reference marker in the body. The running heads follow in both cases. Field instructions stay out of the result, even if a field has no saved answer. The reader never runs a macro.

A nonzero page number at byte 8 can point to a second document in an ordinary template. In all 23 such examples, the page number times 512 locates a matching header marked as a glossary. It has a separate body starting 384 bytes later and no further link. AcWrd2Tx checks those bounds, omits the glossary and warns. It declines longer chains and combinations with fast saves.

### Two contracts examined after the first independent test

The first evaluation reader refused two related contract templates, one from the Windows Working Model and one from the OS/2 sample disk. Both glossaries contained a separate annotation section. The 23 earlier glossaries had none. The verifier recorded the refusals before releasing just these two examples for regression testing.

| Contract | Glossary starts at byte | Body bytes in glossary | Annotation bytes | Extra paragraph mark | Total text bytes in glossary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Windows 1.x | 5,120 | 6,928 | 228 | 2 | 7,158 |
| OS/2 | 4,608 | 6,957 | 2 | 2 | 6,961 |

In each case the position table named at byte 148 of the second header supplies a separate check. Its last two positions mark the start of the body's closing paragraph mark and the end of the entire glossary text. Both are measured from the first byte of that text. The reader now accepts this arrangement only in the two revision 33 layouts. It checks the three paragraph endings, the counts and the increasing positions. It still excludes the entire glossary.

After the fix, both outputs matched the verifier's 601-character answer, including the seven line feeds. Each primary body contains seven fields without saved results. The reader omitted those instructions, the macros and all annotations. These are regression results. The original evaluation still records both refusals.

## Following the current draft

[Microsoft article Q59147](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/59147) explains why even Word's own search could find deleted passages. The edit flag at byte 10, mask 4, must agree with the presence of the edit table. Each directory entry gives a four-byte offset and a two-byte size. Inside the table, a one-byte tag and two-byte length introduce each record. Zero or more formatting records with tag 1 precede the final record with tag 2.

For *n* pieces, that last record contains *n* + 1 four-byte positions followed by *n* eight-byte descriptions. The first position is zero. Successive positions increase, and their difference gives the number of bytes to take from the offset at byte 2 of the corresponding description. Each piece must lie between the header and the table. The reader stops on an invalid reference. It never prints the older draft as a substitute.

| Development example | Formatting records | Pieces | Original range in bytes | Final position |
| --- | ---: | ---: | ---: | ---: |
| `DEMO.DOC` | 1 | 10 | 439 | 477 |
| `DEMO.DOT` | 0 | 16 | 1,645 | 2,172 |
| `LEARN.DOT` | 0 | 8 | 1,157 | 1,193 |
| `REPORT.DOC` | 1 | 8 | 6,085 | 6,085 |
| `LETR.DOC` | 0 | 6 | 1,703 | 1,700 |
| `WINAPI.DOC` | 3 | 194 | 21,649 | 25,797 |
| `BPMWIN10.DOC` | 0 | 13 | 35,505 | 35,505 |

The last two examples use Windows 2.x. The secondary notes describe two extra bytes at the end of the piece list. We found a carriage return and line feed beyond the counts only when the document had a second part. In `DEMO.DOC`, which has only a body, the last position equals the body count exactly. That difference matters when checking whether Word saved the entire final paragraph.

Antiword returned no output for the seven fast saves or the OS/2 examples. We made a separate comparison with LibreOfficeDev 26.8.0.0.alpha0, build `2c87e51eeaa2b413ff4ae097b2705eea1995d8e5`. For `WINAPI.DOC` the active list moves backward in the file 18 times. Of 4,933 distinct sequences of 24 letters or digits found in the extraction but absent from the old range, 4,779 occur in Writer's body paragraphs. None of the 2,071 sequences unique to the old range in that comparison occur in Writer's paragraphs.

To repeat that diagnostic, import the original through the isolated `export` function in [review_writer.py](../tools/review_writer.py). Remove embedded binary data from the exported body and concatenate the text of its paragraph and heading elements in document order. Compare three strings, the Writer text, the AcWrd2Tx output and the original byte range decoded as Windows-1252. Keep case and only characters for which Python's `str.isalnum()` is true. Form a set of every overlapping 24-character sequence for each string. Subtract the old set from the recovered set and vice versa, then intersect each difference with Writer's set. The test measures evidence for changed passages. It cannot verify punctuation, spacing, repetitions or the complete reading order. The [business plan comparison](laboratory.md) uses a separate published text.

## Tables

Word marks both the end of a cell and the end of a row with a carriage return and byte 7. Version 0.0.1 printed a newline and a tab for every pair. The [table reader](../src/early/windows_tables.rs) looks up the active mark's physical offset in the paragraph index at byte 166. A 512-byte formatting page gives the end of each run and the location of its paragraph properties. Property 24 marks a table paragraph. The following property 25 with value 1 marks a row end. AcWrd2Tx prints one tab per cell and one line feed per row. When the properties are unreadable, it keeps a tab and warns.

| Layout | Files with table marks | Stored cells | Row ends |
| --- | ---: | ---: | ---: |
| Windows 1.x | 7 | 61 | 23 |
| Windows 2.x | 10 | 1,422 | 320 |
| OS/2 | 5 | 154 | 29 |

We checked these totals separately against the column counts in row definitions, operation 152 in the earlier records and 154 in Windows 2.x. A field can contain table marks that do not appear in the output. Writer imported the same number of rows in each of the ten Windows 2.x files.

In each of two related Access lessons, `TABLES_I.DOC` and `3_TABLES.DOC`, Writer reported 313 cells where the row definitions describe 315. The discrepancy is confined to row 46. All three cells in that row have the same right edge. The first carries merge flag 1 and the other two carry flag 2. Writer counted one merged cell. AcWrd2Tx preserves all three stored cell boundaries.

In `064219.doc` the index names the first of 109 consecutive paragraph pages. The separate page number and count at bytes 320 and 324 lead to all 72 rows. Writer independently found 72 rows and 360 cells.

## Character evidence and remaining questions

The English Windows 1.x and OS/2 examples record 2 at byte 6. Interpreting that value as a [modern language identifier](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-lcid/63d3d639-7fd2-4afb-abbe-0d5b5551eef8) would select Bulgarian Cyrillic. For these headers the reader accepts ASCII and byte 160 in printable parts. [Microsoft article Q81148](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/81148) identifies 160 as a nonbreaking space in Word for Windows. The spacing in two OS/2 examples suggests the same interpretation. The reader warns about that inference.

The 18 Swedish development lessons have [language identifier 041D](https://learn.microsoft.com/en-us/windows/win32/menurc/varfileinfo-block). A separate Python conversion of the counted body and running heads matched all 43,077 output characters, including 541 lowercase å, 728 ä and 537 ö. Four more occurrences of å belong to a field instruction in `STANDARD.DOC`, which accounts for the difference from the [raw count of 545](laboratory.md#what-the-swedish-bytes-tell-us). We used Windows-1252, kept two saved field results, converted paragraph and soft breaks to line feeds, retained optional hyphens and applied the six two-cell rows Writer found in `SMÅKRYP.DOC`. This checks the byte conversion on known material. Other localized editions and changes of alphabet within a document need their own examples.

The [January 1991 BYTE review](https://www.worldradiohistory.com/Archive-Byte/90s/1991/Byte-1991-01.pdf#page=168) describes the Presentation Manager product. Microsoft lists OS/2 releases [1.10, 1.10a and 1.10b](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/67616) and [localized editions](https://helparchive.huntertur.net/document/55108). [WinWorld](https://winworldpc.com/product/microsoft-word/10-os-2) and the [Word and Excel collection](https://archive.org/details/MicrosoftWordExcelOS2) list commercial disks. We found no grant to run those copies. A licensed installation could establish which build writes each product value and whether ordinary documents and fast saves use the template conventions.

The Internet Archive restricts access to [the Windows 2.0 manual](https://archive.org/details/microsoftwordfor0000vari) and [Michael Boom's introductory book](https://archive.org/details/learnwordforwind0000boom).

We followed the [preservation survey](https://www.dpconline.org/docs/digital-preservation/member-projects/50-survey-and-assessment-of-sources-of-information-on-file-formats-and-software-documentation/file#page=35) to an [archived transcription of chapter 16](https://web.archive.org/web/20170206041048id_/http://msxnet.org:80/word2rtf/formats/ffh-dosword5) of Günter Born’s *The File Formats Handbook*. Section 16.4, table 16.20 supports the two Windows signatures and the locations of the next page, encryption flag and text offsets. Born says the full specification required a license. The chapter gives no edit table layout. Old File Viewer mentions a Microsoft 2.0 developer note. We could not locate a public copy. Microsoft's current [binary specification](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/) begins with Word 97.

From the repository root, run `cargo test --locked --offline --lib early::windows_tests` for the [new examples](../src/early/windows_tests.rs) and `cargo test --locked --offline --lib early::tests::windows` for the original Windows checks. They use independently written text and exercise reordered edits, field results, table rows, glossaries, damaged inputs, cancellation and memory limits.
