# Which Word documents can AcWrd2Tx 0.0.2 read?

The best clue is the layout inside the document. An author could use one version of Word to save a file for another. A modern copy of Word can also write an old layout. Renaming a file tells us nothing about its contents.

**Verified** means that the reader handled the documented structures in public files and in tests with known answers. **Experimental** means that some examples worked but the product identification, text boundaries or encoding still have important limits. **Unsupported** means the reader has no reliable way to extract that layout. **Inconclusive** identifies a question the available evidence cannot settle.

The counts below refer to the final reader on the [combined collection](comparison.md). They include warnings and successful calls that produced only spaces or paragraph breaks. They count files, including test specimens. A deliberately broken file can have a recognizable header. The [first independent results](evaluation.md) remain separate, including the four examples that prompted further work.

## Before Word used compound documents

| Layout | Status | What we can establish |
| --- | --- | --- |
| [Multi-Tool Word for Xenix](dos.md#sco-xenix-and-multi-tool-word) | Inconclusive | Product histories and manuals do not identify a usable original layout. The later SCO example cannot establish support for this product. |
| [Word for SCO Xenix](dos.md#sco-xenix-and-multi-tool-word) | Experimental | One ASCII document, one exact reconstruction from its stored bytes. The file names the style sheet `normal.stx`, specifies 8859 in the code page field and has two matching formatting maps. No independent second document. |
| [DOS Word 1 through 4](dos.md) | Experimental | Several products share version byte zero. Some files with a style sheet and one early printer layout work. We cannot assign every file to a particular release. |
| DOS Word 5.0 through 5.4 | Experimental | Examples with version bytes 4 and 5 supplied evidence about the page directory, code pages and final paragraph. Two independent formatting maps can confirm a missing final break. |
| DOS Word 5.5 | Experimental | Of 20 distinct revision 7 files on the additional disks and the contributor’s site, 18 yielded text. Verified German style sheet cases include an author’s original. Revision 6 is unconfirmed. |
| DOS Word 6 | Unsupported | The [catalog search](dos.md#why-dos-6-remains-open) did not establish the necessary layout. A signature shared with Microsoft Write is insufficient. |
| [Possible Macintosh Word 1](macintosh.md) | Experimental | One file fits the observed page layout. Its identity remains tentative. |
| Macintosh Word 3 and 4 | Experimental | The 18 Word 3 and 33 Word 4 examples yielded text. Both ordinary and fast saves worked. The package around a data fork is a separate question. |
| Macintosh Word 5 and 5.1 | Experimental | All 178 examples in this family yielded text. The reader also checks a longer header against two sequences of formatting pages. The evidence cannot reliably separate the two product releases. |
| [Windows Word 1.x and 2.x](windows.md) | Experimental | The final reader returned output for all 19 Working Model and 74 lesson and tutorial files, including seven and four fast saves respectively. In the other inventories, five of ten early Windows candidates yielded text. |
| [Word for OS/2](windows.md) | Experimental | All 22 samples from the Tutorial and Samples disk yielded output. The reader requires an ordinary template with one of two observed build values. No support for fast saves or arbitrary regional characters. |

Nine of the 115 additional Windows and OS/2 files yielded only whitespace. Omitting macros, glossaries and field instructions can leave a template with very little printable text. The [laboratory report](laboratory.md) identifies the disks and the limits of the original-software experiments.

DOS and SCO Xenix support covers the main text. An unverified autosave or a separate DOS note table stops extraction. Early Windows and OS/2 readers include the supported notes, headers and footers. They exclude macros, annotations and separate glossary entries. All successful extractions in these families and on classic Macintosh carry warnings.

The classic Macintosh reader uses the data fork, including supported notes and running heads. It recognizes the tested MacBinary wrapper. It can apply specific Symbol and Zapf Dingbats font selections. Other regional encodings remain uncertain. Decode [BinHex](macintosh.md) separately. An AppleDouble header alone contains no document. The reader has no general AppleSingle decoder.

## Compound documents

A compound file holds several named streams of bytes. The table counts identifiable layouts, excluding unclassified containers. The two-byte Traditional Chinese example is included in the Word 6 family after investigation. Other uncertain identifications stay in their inventory groups.

| Layout or header revision | Status | Outputs / candidates | Evidence and limits |
| --- | --- | ---: | --- |
| [Word 6 and 95](word6-research.md), 101 and 104 | Experimental | 430 / 440 | Full and fast saves, including Macintosh, Japanese and Traditional Chinese files. Revision 104 also occurs in Macintosh Word 6. The four unresolved Japanese positions remain visible replacements. |
| Revision 103 and the proposed East Asian signature `0xA698` | Unsupported | — | No verified layout. The [evidence for the Chinese variant](word6-research.md) applies to `0xA699` with additional restrictions. |
| Word 97, `0x00C1` | Verified | 1,310 / 1,328 | Mixed-width text pieces, moved text, fields and secondary stories. One additional `0x00C2` file worked. Treat the adjacent aliases as experimental. |
| [Revision 195](extensions.md), `0x00C3` | Experimental | 98 / 99 | The four extension words must fit the observed pattern. The product that wrote these files is uncertain. |
| Word 2000, `0x00D9` | Verified | 2,773 / 2,811 | The common piece table and indexed stories. |
| Word 2002, `0x0101` | Verified | 2,220 / 2,230 | All 82 [multilingual exports](accuracy.md) also use this revision. The additional four-word extension remains experimental. |
| Word 2003, `0x010C` | Verified | 3,477 / 3,487 | The two nonstandard header extensions described in the [original matrix](compatibility-0.0.1.md) remain experimental. |
| Later binary layout, `0x0112` | Verified | 609 / 629 | This is the legacy binary layout associated with Word 2007. It is not the XML format used in DOCX. |

The later readers recover the main text, footnotes, headers and footers, endnotes, text boxes and header text boxes, in that order. The reader can warn about a missing story index. It does not reconstruct the page. A stored row can have more cells than a merged row displays. The [table investigation](tables.md) explains how the reader distinguishes a tab from a line break.

**Review the text before sharing it.** Old text outside the active pieces stays out of the result. A tracked deletion inside an active piece can still appear. The [deletion notice](extensions.md#what-a-saved-deletion-means) recognizes one explicit formatting pattern. A document can contain hidden passages or other revision marks without producing that notice.

The reader does not open encrypted files, run macros, follow links or accept passwords. A template or backup can work when it contains a supported document. There is no separate guarantee for backups. See the [character conversion rules](encodings.md), [individual disagreements](disagreements.md) and [earlier findings](compatibility-0.0.1.md) before relying on a particular edition.
