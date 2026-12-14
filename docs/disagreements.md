# Why two readers disagree

One document in the [original collection](corpus.md) has two rows that Antiword leaves out. Another contains a picture and no words. Antiword supplies a label for the picture. Counting whichever program returned more words as the winner would reward the right reader once and the wrong reader once.

We downloaded all 144 original files again and checked their sizes, SHA-256 digests and format identifications. We repeated the tests with the original AcWrd2Tx reader and Debian Antiword 0.37-17. **All 144 sets of measurements matched the [published records](../corpus/results.tsv).** The original records contain lengths and comparison results. They cannot establish that the text of a new run matches an earlier run byte for byte.

Both programs returned text for 106 documents. No two outputs matched exactly. Six differed by an initial line feed and another 25 differed only in spacing. We reopened all 106 cases, including all 47 in which neither sequence of letters and digits contained the other. The [individual findings](../corpus/review.tsv) give the evidence for each decision.

| Main finding | 47 substantial disagreements | Other 59 comparisons |
| --- | ---: | ---: |
| The readers make different choices about what to print | 16 | 48 |
| The comparison reader interprets characters incorrectly | 3 | 0 |
| More than one cause, sometimes with a question still open | 27 | 11 |
| We could not establish the cause of the extra digit | 1 | 0 |

“Mixed” includes all 33 Word 97 or later documents in which AcWrd2Tx 0.0.1 lost the distinction between row endings and other separators. In 11 of those cases the two readers agreed on the letters and digits. Those 11 would have escaped a review confined to the 47 substantial disagreements. The [table investigation](tables.md) describes the fix and tests. The changes to separators leave the letters and digits untouched.

## How to read the individual findings

Look up a filename in the [manifest](../corpus/manifest.csv) for the source and document digest. In the findings, the span describes **only the ordered letters and digits** returned by the two original readers. Remove all other characters with Python’s `str.isalnum()` test. Count from zero and set aside the longest common prefix, then the longest matching suffix that does not overlap that prefix. For instance, “501 to 608 and 548” means the remaining intervals start at 501 and end just before 608 in AcWrd2Tx and 548 in Antiword. The intervals can contain matching passages between separate differences.

We checked raw differences before using any shortcut. For the spacing check we removed only ASCII spaces, tabs, carriage returns and line feeds. Where the findings mention a picture label, Antiword printed `[pic]`. Where they mention note numbers, we compared references in the text with the labels introducing the notes. For capitalization differences we compared the case of the affected words separately. None of these adjustments counts as exact agreement. The tests preserve the original outputs privately.

“Output policy” includes spacing, generated list numbers and picture labels, saved field results, and where each program places or omits running text. A running head or footer can include a page number or the name under which someone saved the document. An application opening the document today can recalculate those fields. We never treated a recalculated file name as proof of the original field value.

“Reference reader” describes the result of that particular comparison. [Antiword’s manual](https://manpages.debian.org/trixie/antiword/antiword.1.en.html) lists a limited range of Word versions. Outside that range, an incorrect interpretation tells us why the outputs differ. It does not imply a failure to deliver promised support. We kept those comparisons to reproduce the original experiment. We also used [mwaw2text](https://packages.debian.org/trixie/libmwaw-tools) from libmwaw 0.3.22-1+b2 for classic Macintosh files. It returned text for 13 of the original 14 Macintosh documents. The MacBinary example produced no comparison. Two tools using the same library would count as one witness.

## What the separate checks established

LibreOfficeDev 26.8.0.0.alpha0, build `2c87e51eeaa2b413ff4ae097b2705eea1995d8e5`, imported all 112 unencrypted compound files, including all 20 Word 6 or 95 examples. We saved each import locally as flat OpenDocument XML so that we could examine the document structure. The [counts](../corpus/review-writer.tsv) identify table rows, cells, lists, notes and other elements. A count of image elements can include several representations of a single picture.

- **Missing rows.** In `poi-Bug33519.doc`, rows 9 and 11 in Writer’s document order contain 32 and 28 letters and digits. Both sequences occur in AcWrd2Tx and neither occurs in Antiword. Writer’s paragraphs agree with AcWrd2Tx on all 3,393 letters and digits in order.
- **Reading order.** In `poi-innertable.doc`, Writer finds two tables. Its paragraph order agrees with AcWrd2Tx on all 14 letters and digits. Antiword moves one cell ahead of the inner table. The different positions of the cell delimiters are a separate problem.
- **DOS character sets.** The two disputed documents record 437 at byte 126. We decoded the bytes from 128 up to the exclusive end recorded at byte 14 using Python’s `cp437` and `cp850` codecs. The first reproduces the AcWrd2Tx letters and digits. The second reproduces Antiword’s after removing its picture label where present.
- **Japanese characters.** In `sembiance-19.doc`, Writer and AcWrd2Tx 0.0.1 differ at exactly four of 1,756 positions after adding one line feed per Writer paragraph. Writer returns U+00A5, the yen sign, where AcWrd2Tx warns and returns U+FFFD. All four values are at paragraph starts, at positions 1403, 1444, 1511 and 1681. The stored number is 0x20A5. A second reader’s choice cannot establish what the original typeface displayed.
- **Unresolved heading.** In `sembiance-14.doc`, Antiword inserts a digit before a heading. Writer identifies lists and three footers. We could not establish which numbering Word displayed. During testing, an early version of the new table reader warned on an unrelated carriage return inside a paragraph. The corrected reader leaves the ordinary break intact.

For the XML diagnostic, we took the text inside each paragraph and heading in the body, excluding binary data and adding a line feed after each. The last column of the counts compares positions only when the two strings have equal lengths. The method can omit tabs, repeat text nested inside another paragraph and include revisions. It is suitable for the simple Japanese example after inspection. It cannot provide a general answer key. Neither a warning-free extraction nor agreement with another reader establishes a complete transcription.

## Repeat the comparisons

Use a Linux machine with Python 3.9 or later, Bubblewrap, `unshare`, Antiword, LibreOffice Writer and the Debian libmwaw tools. The comparison programs need permission to create user and network namespaces. Run the commands from the repository root. Start with the [verified sample cache](corpus.md#reproduce-the-collection) in `../samples`. Build the [original release](https://github.com/AlfredoLlaquet/AcWrd2Tx/tree/v0.0.1) separately and put its command-line program at `../baseline/acwrd2tx`.

**Keep the output folders private.** They can contain deleted passages, personal information and complete copies of copyrighted documents. Each command requires a new output folder outside the repository. The readers work offline, one read-only input per process.

```sh
cargo build --release --locked --offline
python3 tools/review.py original ../samples ../pairs --baseline ../baseline/acwrd2tx
python3 tools/review_writer.py ../samples ../pairs ../writer-check
python3 tools/review.py original-mac ../samples ../mac-check --baseline ../baseline/acwrd2tx
```

The [comparison program](../tools/review.py) accepts `--antiword` and `--maps` for alternative Antiword locations. Supply `--mwaw` and `--library` for the path to `mwaw2text` and its shared library. The [Writer check](../tools/review_writer.py) accepts `--office` for the LibreOffice folder containing `program/soffice`. Writer gets a fresh profile for each input, a 35-second timeout, 25 CPU seconds, 2.5 GiB of address space and a 64 MiB limit per output file. The other readers use the [original process limits](accuracy.md#reproduce-the-public-comparison).

The first command that runs `review.py` checks the old reader against every published measurement. In the new `checks.tsv`, the first 20 hexadecimal digits identify the input. The program checks for collisions in the selected collection. The old and new exit codes record each AcWrd2Tx outcome. Zero means success, one means success with warnings. The reference column names the other reader. “Change” compares the two AcWrd2Tx versions. “Agreement” and the first differing character position compare the new reader with the other program. The position counts Unicode characters from zero. Each private ZIP uses the full input digest as its name and contains the available outputs as `old.txt`, `new.txt` and `reference.txt`. A missing output is distinct from an empty file.
