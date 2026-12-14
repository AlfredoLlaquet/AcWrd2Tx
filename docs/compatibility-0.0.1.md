# Which Word documents can AcWrd2Tx read?

> This report records version 0.0.1. See the [findings for 0.0.2](compatibility.md) for the additional evidence and current limits.

The rows describe file layouts. A program released years later can write an older layout. We use the version stored in the document and report what we could verify independently. The [manifest](../corpus/manifest.csv) records the source, header evidence and identification confidence of each sample.

**Verified** means that the reader handled the specified layout in public files and passed controlled tests of the relevant text structures. A verified row does not certify every extension, locale or feature. **Experimental** means that public examples worked but version identification, character sets or reading order remain uncertain. **Researched** means we have useful evidence without a working reader. **No genuine sample available** marks a specific missing specimen. **Unsupported** means this version cannot extract the format. No row is currently marked **implementation in progress**.

## Evidence by layout

The first count is the number of unencrypted public files used during implementation. The second counts independent evaluation files. The counts exclude the project's generated examples. Revisions in hexadecimal identify the Word file information block. They do not identify the original program or operating system.

| Layout | Status | First set | Reserved set | What was established |
| --- | --- | ---: | ---: | --- |
| Multi-Tool Word for Xenix | No genuine sample available | 0 | 0 | Historical references do not establish its on-disk structure. |
| DOS Word, version byte 0 | Experimental | 3 | 0 | Only ASCII examples with evidence of a Word style sheet. None proves Word 1.0, 2, 3 or 4 compatibility. |
| DOS Word, version byte 5 | Experimental | 2 | 0 | Samples in the 5.0–5.4 family record code page 437. |
| DOS Word 5.5 or 6 | Unsupported | 0 | 0 | No validated extraction path. A shared signature with Microsoft Write is insufficient. |
| Macintosh, possible Word 1.x | Experimental | 1 | 0 | The observed header differs from the specific Word 1.0 registry entry. |
| Macintosh Word 3 | Experimental | 3 | 0 | Two full saves and one fast save in a MacBinary wrapper. |
| Macintosh Word 4 | Experimental | 2 | 0 | One full save and a fast save compared with the Web proposal published by W3C. |
| Macintosh Word 5 or 5.1 | Experimental | 8 | 0 | Five full saves and three fast saves. These headers do not distinguish 5 from 5.1. |
| Windows Word 1.x and 2.0 | Experimental | 3 | 0 | One revision 33 and two revision 45 files. Full saves only. |
| Word for OS/2 | Researched | 0 | 0 | The proposed signature is unconfirmed. The reader declines that signature. |
| Word 6 and 95, revisions 101 and 104 | Experimental | 19 | 1 | Full and fast saves, including Japanese and Macintosh cases. Revision 104 alone cannot confirm Word 95. |
| Word 97, 0x00C1 | Verified | 5 | 2 | Active text pieces in compound files. 0x00C0 and 0x00C2 are unverified aliases. |
| Word 2000, 0x00D9 | Verified | 6 | 1 | The public examples use the common piece and story layout. |
| Word 2002, 0x0101 | Verified | 10 | 7 | The additional controlled Writer exports use this revision. |
| Word 2003, 0x010C | Verified | 5 | 23 | Two atypical extensions worked with warnings. Treat these extensions as experimental. |
| Later legacy binary, 0x0112 | Verified | 9 | 24 | Compatible Word 2007 binary layout. The application that wrote each file is unknown. |
| **Total unencrypted Word documents** | | **76** | **58** | One binary template is included. |

The reader also identified four encrypted Word inputs and refused six controls. Backups and templates use the same path as documents when their bytes match. No backup-specific behavior has been verified. A separate AutoText glossary is unsupported. Four encrypted cases do not test every form of historical protection. There is no password interface.

## Which text survives?

| Family | Main text and secondary text | Important limits |
| --- | --- | --- |
| DOS | The body of a recognized full save, including paragraph breaks. | A separate note table or unverified autosave layout stops extraction. Printer symbols are uncertain. |
| Early Windows | Main text, footnotes and running heads, including footer text stored there. | Macro and annotation parts are skipped. The reader infers one encoding per document. |
| Classic Macintosh | Main text and the supported note and running-head ranges in the data fork. | Mac Roman is an assumption. Resource forks are ignored. Only the tested MacBinary layout is recognized. |
| Word 6 and 95 | Main text, footnotes, headers, footers, endnotes, text boxes and header text boxes. | Some separators remain. No reconstruction of inherited styles. The Japanese reading is experimental. |
| Word 97 and later | Main text, footnotes, headers and footers, endnotes, text boxes and header text boxes, in that order. | The reader skips the comment story, macro data and unused pieces. It can warn and use the logical story range when an index is missing. |

AcWrd2Tx follows active text positions. An abandoned passage in a fast save has no active position. A tracked deletion can still have one. The reader does not apply formatting, accept changes, filter hidden text or reconstruct the visual order of a page. An object, a field instruction and the text Word last displayed for the field are different things. Where fields are recognized, only the saved result is printed. The legacy Mac and DOS readers do not evaluate field structures. No reader follows a link.

## How to check these claims

- The [early format notes](early.md) give the signatures, byte orders, save layouts, MacBinary handling and the historical sources for the inferences.
- The [Word 6 and 95 notes](word6.md) explain the early compound reader and direct font selection.
- The [compound reader](../src/cfb.rs) follows [MS-CFB](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/), sections 2.1 through 2.7. The [later reader](../src/word97.rs) follows [MS-DOC](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/), sections 2.3, 2.4.1, 2.5 and 2.8.35. Its controlled [stream tests](../src/word97/tests.rs) separate stale, mixed-width and active text. These later records do not define the DOS or early Windows layouts.
- The [text contract](encodings.md), [corpus description](corpus.md) and [accuracy report](accuracy.md) separate encodings, genuine documents and controlled exports.
