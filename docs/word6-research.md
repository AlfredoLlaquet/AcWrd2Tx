# Word 6 and Word 95 in AcWrd2Tx 0.0.2

In one 23-character document, version 0.0.1 returned `ø` where the writer had used a Czech font. The reader had stopped interpreting the formatting when it reached a letter-spacing instruction. The font change that followed applied to exactly one character. Reading that instruction correctly changed the letter to `ř`. The entire result now agrees with LibreOffice Writer and with a separate reading of the text using Windows code page 1250.

We also found Word documents saved on a Macintosh with Windows text, and a Traditional Chinese document that the original inventory classified as an unidentified compound file. **Support remains experimental.** These results cover the 20 [original specimens](../corpus/manifest.csv) and 300 [development inputs](collections.md), including that one reclassification. The [independent evaluation](evaluation.md) uses separate material. Short identifiers below are the first digits of the document's SHA-256 digest.

| Inputs | Returned text in 0.0.1 | Returned text in 0.0.2 | With warnings in 0.0.2 | Previously readable texts that changed |
| --- | ---: | ---: | ---: | ---: |
| 20 original | 20 | 20 | 13 | 7 |
| 300 additional | 289 | 295 | 236 | 70 |

On the original files the changes were one letter and 225 table separators. On the additional files that both versions could read, 20 character positions changed and 8,220 tabs became line feeds. Six more documents yielded text. Four files still failed the compound storage checks and another failed the check for a final paragraph mark. These counts measure differences. They cannot establish a complete transcription.

## Which version made the document?

The first two 16-bit numbers in Word's `WordDocument` stream identify a layout and header revision. The byte at position 18 identifies the writing environment. We also looked for the application name in property 18 of the separate SummaryInformation stream. The document properties in the last column occupy the space named by the offset and length at bytes 336 and 340 of `WordDocument`. All positions start at zero.

| Signature | Revision | Environment | Full saves | Fast saves | Document properties in bytes |
| --- | ---: | --- | ---: | ---: | ---: |
| `0xA5DC` | 101 | Windows | 54 | 12 | 84 |
| `0xA5DC` | 104 | Windows | 222 | 7 | 88 |
| `0xA5DC` | 104 | Macintosh | 20 | 2 | 88 |
| `0xA697` | 101 | Windows | 1 | 0 | 408 |
| `0xA697` | 104 | Macintosh | 0 | 1 | 408 |
| `0xA699` | 101 | Windows | 1 | 0 | 408 |

The 229 Windows revision 104 files all named Microsoft Word for Windows 95. The 23 Macintosh revision 104 files named Microsoft Word 6.0 in 15 cases and Microsoft Word 6.0.1 in eight. Of 68 revision 101 files, 47 named Microsoft Word 6.0. The rest yielded no usable application name. A program can retain metadata from an earlier save. We use these names as corroboration.

[Microsoft's binary format specification](https://www.loc.gov/preservation/digital/formats/digformatspecs/Word97-2007BinaryFileFormat%28doc%29Specification.pdf#page=118) says Macintosh Word 6 could write revision 103 or 104. Its summary on page 134 also assigns 104 to 32-bit Word 6 and Word 95. Page 122 places a change to the document properties at revision 103. None of our samples had revision 103. Changing two bytes in a revision 104 sample cannot establish its predecessor's text layout. The [reader](../src/word6.rs) still declines 103.

[Microsoft's exchange instructions](https://helparchive.huntertur.net/document/96029) and [PRONOM fmt/39](https://pronom.nationalarchives.gov.uk/fmt/39) describe a shared format. [Günter Born's handbook, section 16.4](https://web.archive.org/web/20170206041048id_/http://msxnet.org:80/word2rtf/formats/ffh-dosword5) lists the outer compound signature alongside earlier Windows headers. The table distinguishes the platform, text character set and internal character set. Its 384-byte header description does not locate the text in these compound files. [Microsoft's Word 97 conversion notes](https://ftp.zx.net.nz/pub/Patches/ftp.microsoft.com/MISC/KB/en-us/162/602.HTM) also describe an export option that produced Rich Text Format with a `.doc` extension. We checked the stream in each case.

## Which edits survived?

Three of the 22 fast saves failed the compound storage checks. In 18 of the other 19, the active pieces reached past the end of the original text. We separately reconstructed the pieces using the [original field locations](word6.md). An offset can move backward between two successive pieces. We followed the order of the descriptors.

- In `53c9c5c44dc` and `deb599fa58d`, 20 and seven pieces gave 11,602 and 6,464 characters. Python's Windows-1252 decoding matched the reader exactly after converting paragraph, line and page breaks to line feeds. Writer's paragraph text agreed when we omitted the two page breaks in each document.
- In `59e1c7117b8`, 450 pieces included 218 moves to a lower offset. Separately decoding the main text with Windows-1251, dropping a picture marker and converting the paragraph and table separators reproduced the main text. Writer agreed on all 425,380 characters remaining after we removed whitespace from both versions. That comparison cannot check the separators.
- In `6e5ee6bdde0`, 91 pieces gave 9,396 Macintosh positions. Mac Roman decoding, removal of a picture marker and conversion of the breaks matched the 9,395-character result. Writer differed in whitespace.

Two **full** revision 101 saves, `8e370647fd5` and `efa335395f7`, contained two extra carriage returns. Both had only main text, footnotes and headers. In each, the final two positions in the footnote index were two below and four above the declared footnote length. The header index ended one below and two above its own length. The reader checks those relationships, the ordered indexes and both final marks before keeping only the declared text. It warns. Writer also found text in both documents. The number of blank lines remains uncertain. In `cf42153e7b9` the extra byte was `0x18`, so extraction still stops.

## Where a row ends

In 78 single-byte files we found 59,995 active instances of byte 7. A cell can be empty, so adjacent markers alone prove little. The [table reader](../src/word6/tables.rs) checks the paragraph index at byte 192 and the referenced 512-byte formatting page. A row marker occupies its own one-byte paragraph. After the two-byte style number, properties 24 and 25 must both have value 1. We require this pair at the start of the properties. An identical sequence embedded in another instruction has no effect.

The reader checks the active piece before relying on those flags. In `42f5271da24`, a section property alone applied to all 52 markers. Writer confirmed nine rows. If an unknown edit could change the row or the page is damaged, the reader retains the basic tabs and warns. Two-byte layouts retain their earlier treatment.

We reopened all 78 documents separately in Writer. For 77, its row counts matched ours exactly, totaling 9,090. In `42940efb372`, all 167 markers occurred in the text box portion. Their paragraph properties indicated 34 rows. Writer imported no tables there. Those 34 remain unconfirmed. Including them, the change to table handling alone turned 9,124 tabs into line feeds, including 679 in three newly readable documents.

## Where the alphabet changes

The [style description on pages 34–37](https://www.loc.gov/preservation/digital/formats/digformatspecs/Word97-2007BinaryFileFormat%28doc%29Specification.pdf#page=35) distinguishes the paragraph style, character style and direct changes. We followed base styles in the saved style sheet and compared their fonts and language numbers with the character runs in the active text. [Old File Viewer's format notes](https://old-file-viewer.bobpritchett.com/docs/word6-format/) helped locate the earlier property numbers.

- In `c66189b6abf`, the Czech example, property 96 has a two-byte operand. Property 97 selects language `0x0405` and property 93 selects a font with character set 238 at position 11. That font maps `0xF8` to `ř`.
- In `39dc33af3d3`, the Normal style supplies Russian language `0x0419`. All 70 bytes above 127 also have a directly assigned Cyrillic font. In `6f80c86d2d8`, the style lists a Japanese font but a direct Western font covers the 14 high bytes. Neither establishes how to handle a conflicting inherited font **without** a direct assignment. We did not add a general style interpreter. A controlled save that differs only in the base style would test that case.

### Windows and Macintosh text together

In `d1743220e34`, `dc576e9eabf` and `f7bcabecb48`, Macintosh Word 6.0.1 supplied character set 0 for text and 256 for internal tables. The [Microsoft specification](https://www.loc.gov/preservation/digital/formats/digformatspecs/Word97-2007BinaryFileFormat%28doc%29Specification.pdf) describes the two fields at bytes 20 and 22 and a separate override for pasted text under `sprmCChs`. We inferred the earlier property number 73 from the saved runs. We accept the mixed header only with revision 104, a Western Windows language, a Macintosh font and matching table metadata.

In the last document, 119 bytes above 127 carried the override `49 01 00 01` in hexadecimal. The final two bytes mean 256. Of 74 occurrences of `D5`, 73 stood between letters. Mac Roman gives an apostrophe. Applying Windows-1252 throughout, as Writer did, gives `Õ`. The same document contains ten Windows apostrophes at `92` outside those runs. Writer and AcWrd2Tx agree exactly on all 48,329 positions in `dc576e9eabf`.

Four other documents with Windows headers contained 18 high bytes marked for Mac Roman. They are `c8f2db0bf8a`, `e3ec2e46a88`, `ef8415386c7` and `f50b9dc57a5`. The reverse change, from Macintosh to Windows, accounts for two positions in `4c87a520ae1`. The reader warns about inferred encodings. We have no original printout for these cases.

[Microsoft's list of localized editions](https://helparchive.huntertur.net/document/55108) includes Japanese Macintosh Word 6.0.1. Its [WorldScript notice](https://unicode.org/mail-arch/unicode-ml/Archives-Old/UML024/0877.html) explains why one Macintosh edition cannot stand in for every locale. We found no evidence for selecting a regional Macintosh alphabet solely from the operating system or a font name.

### Two-byte text

In `5b37047e27d`, the LibreOffice regression document `ooo8726-1.doc`, a Windows revision 101 header pairs signature `0xA699` with flag `0x1000` and two fonts carrying character set 136. The 13 positions occupy 26 bytes. Reading each position as a little-endian number and decoding it with Windows code page 950 agreed exactly with Writer. Code `0xF9E6` gives U+2552, a box corner that Python's plain Big5 codec rejects. The [mapping tests](encodings.md) check every code against Microsoft's table. This single example supports only the observed full-save layout. We found no `0xA698` example and cannot assign that signature a language.

The four Japanese codes in `d0784b93134` remain unresolved. Positions 1403, 1444, 1511 and 1681 all begin paragraphs. The third character formatting page assigns the same Japanese font and language to the four runs as to adjacent text. No separate symbol instruction identifies the glyph. The full value `0x20A5` is absent from [Microsoft's Japanese table](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP932.TXT). Discarding the high byte would leave `0xA5`, a halfwidth middle dot in that table, a yen sign in Windows-1252 and a bullet in Mac Roman. Writer returned yen signs. The positions suggest list marks, but they cannot settle the glyph. We retain the replacement character and warning.

## What we could verify independently

The Internet Archive catalog for [Microsoft Word 6 for the Macintosh Step by Step](https://archive.org/details/microsoftword6fo00incc_0) describes a practice disk. The book has access restrictions and the item lists no separate disk image. The [Japanese Word 6 listing](https://archive.org/details/ms-word60-jpn) offers installation media without an established right to run the program here. A catalog search for the Japanese readme's title located a hybrid disc collection, identifier `ComicOnWindowsMac`. Its file list provided no separate transcription of the readme. We confined that check to metadata. The [laboratory report](laboratory.md) records the other installation and export trials. A verified revision 103 save and an original rendering of the four marks remain the strongest missing evidence.

To repeat the controlled checks, run `cargo test --locked --offline --lib word6::` at the repository root. The [tests](../src/word6/tests.rs) include files constructed from known values, 8,192 single-byte changes under tight limits, and the complete code page 950 checksum. For the public comparisons, follow the [collection instructions](collections.md) and [separate Writer import procedure](disagreements.md). For the simple paragraph comparisons above we expanded spaces, tabs and line breaks in the Writer export, omitted note elements within the paragraph, and added a line feed per paragraph or heading. We counted table-row elements separately. Keep the documents and their text outside the repository.
