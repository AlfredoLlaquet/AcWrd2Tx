# What happens to the text

AcWrd2Tx returns UTF-8. A search for `l·l` still finds the Catalan middle dot. An accent stored separately from its letter stays separate. A search program that wants to treat `é` and `e` followed by a combining acute accent as equivalent can normalize a copy. AcWrd2Tx preserves the distinction in the extracted text.

The reader keeps case, punctuation, ligatures, nonbreaking spaces, direction marks and the order in which the document stores the characters. It inserts no spaces between East Asian characters. Some older programs stored Arabic and Hebrew in the order the typesetter drew the glyphs. The decoder warns about that possibility on the relevant legacy code pages. It never reverses a line or guesses where numbers and punctuation belong. Page layout, vertical composition and the appearance of font-specific symbols do not survive conversion to plain text.

## How the reader chooses an encoding

A code page tells a reader which character a byte or a pair of bytes represents. The byte `80` in hexadecimal means a euro sign in Windows-1252, a capital Ç in DOS code page 437 and a capital Ä in Mac Roman. The choice comes from the reader for the particular Word format. Changing the computer's language cannot change the result.

| Document family | Evidence and decoding rules | Limits |
| --- | --- | --- |
| Word 97 and later compatible binary documents | Each entry in the active piece table selects UTF-16 little-endian or Word's compressed character set. Both can occur in a single sentence. | Compressed text has exactly 24 exceptions to the rule that a byte represents the Unicode value of the same number. AcWrd2Tx preserves the eight remaining C1 controls and warns. In particular, compressed byte `80` gives U+0080. |
| Word 6 and Word 95 | The reader uses the header, language, direct font changes and some character set changes in pasted text. Its single-byte choices include Windows 874, 1250 through 1258 and Mac Roman. | Font substitutions and inherited styles can change the intended reading. Inferred encodings produce warnings. See [the evidence for these formats](word6-research.md). |
| Japanese Word 6 family | In the observed two-byte layout, each little-endian 16-bit value identifies one code page 932 character. The first byte of a two-byte code goes in the high half of that value. | The reader requires the matching header and font evidence. A valid mapping alone cannot identify the original product or guarantee the intended character. |
| Traditional Chinese Word 6 family | The reader interprets two-byte positions using Windows code page 950, a variant of Big5. | Experimental. Only full Windows saves with revision 101, signature `0xA699`, the two-byte flag and matching font evidence qualify. |
| Early Windows | For recognized language identifiers, the reader selects Windows 874 or 1250 through 1258. | A document can contain several fonts. The early reader uses the document language for the whole text and warns. For Word 1.x language marker 2 it accepts ASCII and interprets 160 as a nonbreaking space. |
| Word for OS/2 | The observed [sample layouts](windows.md) use ASCII and byte 160. | AcWrd2Tx warns about its interpretation of 160 as a nonbreaking space. It refuses other high bytes. |
| Word for SCO Xenix | The [one available example](dos.md) uses ASCII in the document body. | The page identifier 8859 alone cannot establish a regional encoding. The reader accepts only ASCII. |
| Word for DOS | The reader recognizes the explicit code pages 437, 737, 775, 850, 852, 855, 857, 860 through 866, 869 and 874. | When the code page is absent, only bytes in the ASCII range are accepted. Printer-specific symbols remain uncertain. Code page 864 uses the Arabic percent sign at byte `25`. |
| Classic Macintosh | The early reader normally assumes Mac Roman. It also recognizes [specific Symbol and Zapf Dingbats runs](macintosh.md) and warns. In the older flat format byte `DB` gives the currency sign ¤. For the later compound format the same Mac Roman byte gives €. | Apple changed this byte in Mac OS 8.5. Both readings produce a warning because a file rarely establishes the exact system used. See [the early readers](early.md). |

The decoder also contains verified conversion tables for Macintosh Greek, Cyrillic, Romanian, Central European, Icelandic, Turkish and Croatian. A mapping test cannot establish which character set an old document used. The legacy multibyte readers cover the Japanese and Traditional Chinese layouts described above. Later documents can store other writing systems, including Korean, in UTF-16 pieces.

## How the reader handles document structure

A *piece* is a span of text that Word saved together. A *story* is a logical part of the document, such as the main text or a group of footnotes. A story may span many pieces. The reader can join a UTF-16 surrogate pair across two consecutive UTF-16 pieces of the same story. A surrogate pair consists of two 16-bit values representing one character outside the first 65,536 Unicode positions.

| Stored item | Plain text result |
| --- | --- |
| Paragraph, line, page, column or section break | One line feed. Early Windows, OS/2, DOS and SCO Xenix carriage return plus line feed pairs count as one break, even across pieces. Existing blank lines and the final paragraph break survive. |
| Tab or table marker (`07`) | A tab remains a tab. Each cell ends with a tab, including an empty cell. The reader writes a line feed for a recognized row ending in [early Windows and OS/2](windows.md), [single-byte Word 6 and 95 documents](word6-research.md) and [Word 97 and later documents](tables.md). An unrecognized row marker can look like an empty cell. |
| Nonbreaking and optional hyphen markers (`1E`, `1F`) | U+2011 and U+00AD, respectively. |
| Picture, note, separator and annotation marks (`01` through `05`, `08`) | The placeholder disappears. Each format reader separately decides which text stories to recover. Classic Macintosh formula marker `06` becomes a backslash. |
| Field in Windows, OS/2 or compound Word formats | Only its stored result appears. A field without a stored result contributes no text. Nested fields inside instructions remain hidden. AcWrd2Tx never evaluates instructions, fetches hyperlinks or opens attached objects. |
| Start of the next story | A line feed separates two nonempty outputs if the preceding one has no final line feed. Field state and pending surrogate halves cannot cross this boundary. |

These rules interpret character markers without reconstructing the full formatting tree. A damaged field can hide text up to the end of its story. The reader warns about unmatched markers and stops if a document nests fields more than 64 levels deep. A field's last stored result can be out of date. Text still in active pieces can include hidden writing and tracked deletions. Inspect the result before sharing it.

An unpaired UTF-16 surrogate, an undefined byte in a known table or an unassigned Japanese or Traditional Chinese code produces U+FFFD and a warning. A literal U+FFFD already in a UTF-16 document survives as written. The reader retains private Unicode characters and warns that their appearance depends on the font. It drops unrecognized low control characters and the delete control with a warning. An unsupported encoding can prevent extraction altogether. The library returns each distinct warning once per document.

## Reproducing the checks

The [table generator](../tools/generate_tables.py) queries Python's standard character codecs. It writes numerical mappings without incorporating an outside Word parser. The checked-in Rust tables let the library build without Python, network access or a system character conversion library.

Run the following commands at the repository root. The first three work offline. The last downloads missing reference data into a directory outside the repository. Future checks can omit `--fetch` to use that directory offline.

```sh
cargo test --offline --lib text::tests
cargo test --offline --lib word6::tests
python3 tools/generate_tables.py
python3 tools/generate_tables.py --verify ../encoding-references --fetch
```

The Python checks passed with Python 3.12.16 and 3.13.5. All **8,184 entries** in the vendor references for 33 single-byte maps matched, including **128 undefined positions**. Microsoft lists all 256 positions per table. Apple's eight tables each list 223 positions and leave out the 33 low and delete controls. The Rust regression test covers all 8,448 byte positions before structural conversion, treating Apple's omitted controls as their numeric equivalents.

For Japanese, the generator considers all 65,536 possible 16-bit values. The **7,915 assignments** retained by AcWrd2Tx match the complete set in Microsoft's CP932 table, version 2.01. Python also accepts five additional single bytes and 1,880 private mappings. AcWrd2Tx excludes those extensions because the vendor table leaves their interpretation open. A separate Rust test checks all 65,536 results against a checksum derived directly from that vendor table and checks individual Japanese characters and unassigned values.

For Traditional Chinese, the generator retains all **13,631 assignments** in [Microsoft's CP950 table](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP950.TXT), version 2.01. Python accepts 249 additional codes in the range from `0xC6A1` through `0xC8FF`. The reader leaves those codes unassigned. A separate Rust test compares all 65,536 positions with a checksum calculated from the Microsoft table.

The generator checks the SHA-256 digests of the Japanese and Traditional Chinese references individually. It checks the other 33 reference files together in alphabetical filename order. The script records all three digests. Maintainers can regenerate the tables with `--write --verify ../encoding-references` after reviewing any differences. Reference downloads stay outside the source tree.

### Sources

- Microsoft [MS-DOC, revision 12.5](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/), particularly [text retrieval](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/01d5d8c4-cf9c-4ef9-80fd-439e763cfe01), [compressed characters](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/aa2e55a2-f4f2-4795-bab5-6d9d7a0ed249), [fields](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/751b09bb-72f0-45ef-8e87-666dea68219f), [table markers](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/5b45f0e7-7760-4fdb-af88-0146de2feb4c) and [pictures](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/85d6d318-0afc-4e6f-83f9-54d8444e3c35).
- The Unicode Consortium hosts the [Microsoft DOS](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/PC/), [Microsoft Windows](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/) and [Apple](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/) reference tables. [Apple's Roman notes](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/ROMAN.TXT) document the currency sign change. [Microsoft's code page identifiers](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers) give the numeric names.
- Old File Viewer describes marker conventions in [early Windows](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-windows2-format/), [DOS](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-dos-format/) and [Macintosh](https://old-file-viewer.bobpritchett.com/docs/word-mac-format/) files. These are secondary historical notes. The conversions above describe what AcWrd2Tx does with the markers.
