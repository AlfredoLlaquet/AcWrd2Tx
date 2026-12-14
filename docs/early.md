# Word files from before compound documents

> This report records version 0.0.1. See the [findings for 0.0.2](compatibility.md) for the additional evidence and current limits.

AcWrd2Tx reads a limited set of early Word layouts. Every successful extraction from these formats carries a warning. A document’s header can identify a layout without telling us which application, update, language or computer wrote the document. A DOS version byte of zero spans several releases. Certifying a document as a Word 1.0 original on that evidence would give a single zero the authority of a notary public.

## What we checked

The table describes 22 distinct **development** specimens. The [corpus records](../corpus/) identify the downloads and their hashes. The examples below use the local names in the test collection. We checked the headers, numerical ranges and delimiters independently of the Rust reader. The command-line utility then produced text with warnings for all 22 documents in an isolated Linux test. These are counts of documents that yielded text. The separate comparison below tests the order of the recovered text against a published rendition of one historical document.

| Inferred layout | Public specimens | Evidence and limits |
| --- | --- | --- |
| Word for DOS, version byte 0 | 3, `dos-02` through `dos-04` | Each has a style sheet name and only ASCII text bytes. Their exact Word versions remain unknown. |
| Word for DOS, version byte 5 | 2, `dos-00` and `dos-01` | Both specify code page 437. This byte falls within the 5.0–5.4 family. |
| Word for Windows 1.x | 1, `sembiance-01` | The header starts with `9B A5 21 00`. The text includes a field. |
| Word for Windows 2.0 | 2, `poi-word2` and `sembiance-06` | Both start with `DB A5 2D 00` and have header or footer text. |
| Macintosh, possible Word 1.x | 1, `mwaw-02` | Experimental identification. Its `FE 32 00 00 AB 00` prefix differs from the specific Word 1.0 signature in PRONOM. |
| Macintosh Word 3 | 3, `mac-05`, `mac-06` and `mwaw-01` | Two ordinary saves and one fast save in a MacBinary wrapper. |
| Macintosh Word 4 | 2, `mac-08` and `w3c-proposal` | One ordinary save and one fast save with footnotes and running heads. |
| Macintosh Word 5 or 5.1 | 8, `mac-00`, `mac-03`, `mac-07`, `mac-09`, `mac-10`, `mwaw-00`, `mwaw-03` and `mwaw-04` | Five ordinary saves and three fast saves. These headers do not distinguish 5 from 5.1. |

We also examined a sixth DOS candidate, `dos-05`. Its prefix matched, but the reserved bytes, page number and absent style sheet gave no reliable evidence for a Word file. The reader returned “unsupported” without printing text. That control is outside the 22.

## Where the text comes from

The [reader](../src/early.rs) uses numeric offsets relative to the beginning of the document. Counts refer to stored bytes in these single-byte layouts. A story is one separately counted part of a document, such as the body or a group of footnotes. The reader preserves paragraph breaks, converts tabs and cell boundaries to tabs and includes the secondary stories after the body. It does not interpret font changes, identify hidden runs or apply revision formatting. Extracted text can include words that Word would have hidden or marked as deleted. Physical leftovers from earlier fast saves follow a different rule, explained below.

### DOS and Xenix

The National Archives describes DOS signatures for [1.x–4.0](https://pronom.nationalarchives.gov.uk/x-fmt/274), [5.0–5.4](https://pronom.nationalarchives.gov.uk/x-fmt/275), [5.5](https://pronom.nationalarchives.gov.uk/x-fmt/276) and [6.0](https://pronom.nationalarchives.gov.uk/fmt/1688). The [DOS layout notes](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-dos-format/) explain the overlap with Microsoft Write. We checked the following features against files from [Sembiance](https://sembiance.com/fileFormatSamples/document/wordDocDOS/).

- All five positives have the 14-byte Word prefix, a printable, zero-terminated name ending in `.STY` at byte 30, and a zero word at byte 96. The reader never tries to open that style sheet.
- The text starts at byte 128. Its exclusive end at byte 14 precedes the paragraph and note pages named at bytes 18 and 20. A final page break can follow the last carriage return and line feed. The reader preserves that break and leaves running heads in storage order.
- In all five examples, the note and bookmark page numbers at bytes 20 and 22 coincide. That leaves no space for a separate note table. When the page numbers differ, the reader declines the document because it cannot reliably distinguish surviving notes from deleted ones.
- Byte 116 selects the version family. Only values 0 and 5 have passed the specimen checks. The reader declines autosaves marked by bit 1 at byte 117. An explicit supported DOS code page at byte 126 selects a mapping. With no code page, high bytes cause an unsupported result. Support for other mappings in the [text module](../src/text.rs) does not establish that a specific DOS product wrote them.

PRONOM’s DOS history mentions Multi-Tool Word on Xenix. We found neither a verified Xenix document nor enough information to interpret its storage. The reader has no Xenix identification rule. The current evidence also cannot establish individual DOS 1, 2, 3 or 4 compatibility. DOS 5.5 and 6 remain unsupported.

### Early Windows and OS/2

We used [PRONOM 37](https://pronom.nationalarchives.gov.uk/fmt/37), [PRONOM 38](https://pronom.nationalarchives.gov.uk/fmt/38) and [the early Windows layout notes](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-windows2-format/). The three ordinary saves all begin their text at byte 384. The file records the exclusive end at byte 28 and story lengths starting at byte 52. The lengths delimit body, footnotes, running heads, macros and annotations in that order. The reader skips the last two. Both files with secondary stories have one extra carriage return and line feed outside the counts. The reader excludes that final delimiter.

The language identifier at byte 6 can suggest a Windows code page. The reader reports the inference. An unknown language permits only ASCII text bytes. Neither right-to-left visual order nor font-specific mappings have been verified for these Windows files. A template with the same layout can follow the ordinary document path. A synthetic test exercises that case.

The Windows encryption flag returns a protected-document result. A glossary chain, a fast-save flag or a nonempty edit table stops extraction. We could not independently verify a Windows 1.x or 2.0 fast save. The candidate OS/2 signature `9C A5` comes from the secondary notes. It yields an unsupported result. No genuine OS/2 document confirmed that attribution.

### Classic Macintosh

We compared [PRONOM’s Word 1.0](https://pronom.nationalarchives.gov.uk/fmt/346), [3.0](https://pronom.nationalarchives.gov.uk/x-fmt/1), [4.0](https://pronom.nationalarchives.gov.uk/x-fmt/64) and [5.0](https://pronom.nationalarchives.gov.uk/x-fmt/65) signatures with [Macintosh layout notes](https://old-file-viewer.bobpritchett.com/docs/word-mac-format/) and the specimens. Numbers in this family are big-endian. The reader assumes Mac Roman and warns about that assumption. It has no evidence for regional Mac encodings, font substitutions or separate encryption markers here.

The possible Word 1.x specimen has 27 pages of 128 bytes. Its recorded text starts at byte 128 and ends just before byte 737. The two character-formatting pages independently cover the ranges 128–232 and 233–736. The page count, paragraph page and adjacent character runs must agree before the reader accepts this layout. A file with the separate `FE 32 00 C1` signature remains unsupported. The reader makes no repairs to documents damaged by text-mode transfers.

Word 3 and the later Mac layouts in this collection begin the original text at byte 256. Word 3 stores the first offset at byte 120, the end at 14 and three story counts at 124. Word 4 and 5 place these values at 20, 24 and 36. We verified body, note and running-head boundaries against carriage returns. An extra final carriage return outside the counts can follow secondary stories.

Fast saves append edits and keep older text on disk. A table assigns file offsets to the surviving pieces in reading order. Comparing the headers with the tables showed that the word at byte 10 had bit mask `0x0001` for the fast-saved Word 3 sample and `0x2000` for the four later fast saves. In ordinary saves those bits were clear. The reader requires the corresponding table length at byte 118 or 176 to agree with the flag. After skipping length-prefixed formatting groups, it checks that character positions start at zero and increase, that the descriptor array fits and that each selected range lies between the header and the table. It never falls back to printing the original contiguous area if reconstruction fails.

| Specimen | Text pieces | Preceding formatting groups |
| --- | ---: | ---: |
| `mac-06` | 114 | 0 |
| `w3c-proposal` | 202 | 14 |
| `mwaw-00` | 81 | 0 |
| `mwaw-03` | 497 | 15 |
| `mwaw-04` | 214 | 4 |

The data fork contains the document. In `mac-06`, the [MacBinary header](https://old-file-viewer.bobpritchett.com/docs/macbinary-format/) identifies type `WDBN` and creator `MSWD`, and the four bytes starting at byte 83 specify the data fork length. The reader restricts all Word offsets to that fork and ignores resources. MacBinary secondary headers are unsupported. An [AppleDouble header](https://www.rfc-editor.org/rfc/rfc1740.html#appendix-B) carries no document data. Its companion file can be read directly. AppleSingle and BinHex packages require separate unpacking.

## Independent comparison with the Web proposal

The World Wide Web Consortium publishes [the binary proposal](https://www.w3.org/History/1989/proposal) and [a hand conversion to HTML](https://www.w3.org/History/1989/proposal.html). This unusually useful pair lets us check the order of 202 scattered pieces against a human transcription. The document declares 29,688 bytes of main text, 791 of footnotes and 42 of running heads. One extra carriage return brings the last piece position to 30,522.

We kept case and punctuation. We treated consecutive word characters as one token and each remaining non-whitespace character as a separate token. This comparison tests sequence and leaves differences in spacing unmeasured. The extracted text contained 5,834 tokens and the HTML contained 5,857. The comparison matched **5,649 tokens in order**. The first 198 unmatched HTML tokens introduce the historical document. The last 149 unmatched extracted tokens start precisely where the footnotes begin and include the running heads. The other differences involve 22 literal list bullets and quotation marks, including marks encoded as letters in the HTML. We left those differences in the counts.

To repeat the comparison, check out the binary specimen through the [corpus instructions](corpus.md), save the HTML separately as `proposal.html` and extract the binary into `proposal.txt` in an isolated environment. Exit code 1 indicates that the reader produced text with a warning. Run the following Python 3 code in the directory containing those two files. It prints only counts.

```python
from difflib import SequenceMatcher
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re


class Body(HTMLParser):
    def __init__(self):
        super().__init__()
        self.started = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.started = True

    def handle_data(self, data):
        if self.started:
            self.parts.append(data)


source = Path("proposal.html").read_bytes()
assert sha256(source).hexdigest() == "d74149d3e170535ab9f33d35c94a9f92812e4b31bf89b4611bc75bcf730c64ac"
page = Body()
page.feed(source.decode("iso-8859-1"))
tokens = re.compile(r"\w+|[^\s\w]")
output = tokens.findall(Path("proposal.txt").read_text(encoding="utf-8"))
reference = tokens.findall(" ".join(page.parts))
matches = SequenceMatcher(None, output, reference, autojunk=False)
print(len(output), len(reference), sum(block.size for block in matches.get_matching_blocks()))
```

The [unit tests](../src/early/tests.rs) complement this comparison with exact expected strings for small, independently constructed records. They exercise encodings, fields, a template flag, out-of-order edits, stale text exclusion, both byte orders, truncated records, inconsistent ranges, an allocation limit and a misleading resource fork. These records are generated for the tests. They do not establish which historical programs could produce each combination.
