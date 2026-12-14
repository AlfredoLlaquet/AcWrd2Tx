# Reading Word 6 and Word 95 documents

> This report records version 0.0.1. See the [findings for 0.0.2](word6-research.md) for the additional evidence and current limits.

AcWrd2Tx has **experimental** support for the early compound-file formats. Word 6 and Word 95 saved most document information in one stream called `WordDocument`. The [reader](../src/word6.rs) recognizes two revisions of the file information block, the header that describes the stream. A revision identifies a layout. It cannot tell us for certain which application made the file.

## How the reader finds the current text

A full save places the text between the byte offsets at positions 24 and 28 of the header. The reader checks those offsets against the declared stream length at position 32. The header records the lengths of eight parts of the document starting at position 52. The reader uses those counts to separate the main text, footnotes, headers and footers, macro text, comments, endnotes, text boxes and header text boxes. It omits the macro and comment parts. Word may append one more paragraph mark after the last secondary part. AcWrd2Tx checks that mark and leaves it out.

A fast save can leave both an earlier draft and later edits in the same stream. The reader follows the active piece table at the location recorded in the header at byte 352. The table gives each piece a starting position in the current document and a physical location in the stream. AcWrd2Tx reads the pieces in document order and checks all their extents. A missing or inconsistent table stops extraction. Searching the intervening bytes for more words could resurrect text the writer had removed.

The reader includes stored field results and omits instructions. It preserves the order of the stored header and footer text, including any separator text. It does not interpret Word's page layout, expand list numbering, recreate symbol fonts or apply revisions. Hidden text and tracked deletions can appear if the current text still includes them. AcWrd2Tx never opens a linked document, runs a macro or tries to unlock an encrypted file.

## Which character set to use

The single-byte reader uses the document's character set, writing environment and language. A directly applied font can identify a different Windows code page for a run of text. The reader handles a limited set of character properties and does not resolve inherited styles or every formatting override. AcWrd2Tx reports uncertainty when interpreting non-ASCII text and rejects high bytes for which it has no usable encoding.

The Japanese samples store each character in a two-byte slot, even a plain Latin letter. A slot with value 0x82A0 represents the Japanese character あ in Windows code page 932. Treating the same number as Unicode would produce an unrelated character. The reader requires the Japanese signature, the two-byte flag and a matching font entry. It reports its inference, replaces unassigned codes with U+FFFD and gives a separate warning if any replacement occurs. A Macintosh document can use this layout too.

Other East Asian layouts, mixed regional Macintosh encodings and header revision 103 remain unverified and unsupported. The reader makes no change to the stored reading order. Documents saved in visual order may need separate handling. See [the encoding notes](encodings.md) for the character tables and structural conversions.

## What we checked

The initial development check covered six Apache POI samples and thirteen Sembiance samples. We ran the command-line reader in a Linux process with networking disabled. It returned text for all 19 documents, six without a warning and thirteen with warnings. These counts describe the development set only. Returning text establishes that the reader handled the structure, without certifying every character.

| First four bytes of WordDocument | Header revision | Full saves | Fast saves |
| --- | ---: | ---: | ---: |
| `DC A5 65 00` | 101 | 10 | 1 |
| `DC A5 68 00` | 104 | 5 | 1 |
| `97 A6 65 00` | 101 | 1 | 0 |
| `97 A6 68 00` | 104 | 0 | 1 |

The [sample manifest](../corpus/manifest.csv) identifies each document by its SHA-256 digest. The first 14 digits identify the samples below.

- In `ecd3d9c5c316b0`, 479 pieces refer to data ending as late as byte 66,889, although the original text ended at byte 41,909. In `91c631872a3e02`, two pieces are enough. These examples explain why the full-save end offset cannot bound an incremental edit.
- In `9c2ffbdbbdc98d`, the header names US English, but all 2,016 bytes above 127 occur in runs whose font declares character set 204. Decoding those runs with Windows-1251 produced 1,952 Cyrillic characters. A language-only rule would have chosen the wrong alphabet.
- The Macintosh specimen `6d3fb85a9bd8a9` has 18 pieces containing 17,789 two-byte positions, including a final paragraph mark. All positions map through code page 932. In `d0784b93134da8`, four of 1,756 positions contain the code 0x20A5. Its intended meaning remains unresolved. The reader reported four replacements.
- In nine full saves containing only main text and no field instructions, we separately decoded the declared text slices with Python's Windows-1252 or Windows-1251 codec. We converted structural breaks to line feeds and cell markers to tabs. We omitted picture and reference markers. The resulting strings matched the command-line output exactly. The same developer performed both checks. An independent comparison with the original Word application remains outstanding.

Run `cargo test --lib word6::` to exercise the controlled examples. The tests construct their own small streams with known text. They cover stale text after a fast save, a Macintosh fast save with Japanese characters, language and direct font selection, structural boundaries, malformed tables and encrypted input. A successful controlled example does not verify a particular historical product or locale.

## Sources and interpretation

- The UK National Archives' [PRONOM record fmt/39](https://pronom.nationalarchives.gov.uk/fmt/39) identifies the compound-file family and shared Windows and Macintosh layout.
- Microsoft's [Word 97–2007 binary format specification](https://download.microsoft.com/download/0/b/e/0be8bdd7-e5e8-422a-abfd-4342ed7ad886/word97-2007binaryfileformat%28doc%29specification.pdf) discusses earlier revisions on pages 118 and 134. Revision 104 can occur in more than one product. The later format's table stream and offset rules do not describe these earlier documents.
- [Old File Viewer’s format notes](https://old-file-viewer.bobpritchett.com/docs/word6-format/) provided the initial field locations, property structure, fast-save layout and Japanese storage hypothesis. We checked these against the specimens described above. No parser code was used as a model.
- Microsoft's tables of [language identifiers](https://learn.microsoft.com/en-us/windows/win32/msi/localizing-the-error-and-actiontext-tables), [font character sets](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-wmf/0d0b32ac-a836-4bd2-a112-b6000a1b4fc9) and [code pages](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers) informed the encoding choices. These mappings are an inference when an older writer supplied only a language.
