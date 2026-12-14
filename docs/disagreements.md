# Why two readers disagree

One document in the [original collection](corpus.md) has two rows that Antiword leaves out. Another contains a picture and no words. Antiword supplies a label for the picture. Counting whichever program returned more words as the winner would reward the right reader once and the wrong reader once.

We downloaded all 144 original files again and checked their sizes, SHA-256 digests and format identifications. We repeated the tests with the original AcWrd2Tx reader and Debian Antiword 0.37-17. **All 144 sets of measurements matched the [published records](../corpus/results.tsv).** The original records contain lengths and comparison results. They cannot establish that the text of a new run matches an earlier run byte for byte.

Both programs returned text for 106 documents. No two outputs matched exactly. Six differed by an initial line feed and another 25 differed only in spacing. We reopened all 106 cases, including all 47 in which neither sequence of letters and digits contained the other. The [individual findings](../corpus/review.tsv) give the evidence for each decision.

| Main finding | 47 substantial disagreements | Other 59 comparisons |
| --- | ---: | ---: |
| The readers make different choices about what to print | 14 | 47 |
| The comparison reader interprets characters incorrectly | 2 | 0 |
| More than one cause, sometimes with a question still open | 30 | 12 |
| We could not establish the cause of the extra digit | 1 | 0 |

“Mixed” includes all 39 documents where AcWrd2Tx 0.0.1 lost the distinction between row endings and other separators. In 12 of those cases the readers agreed on the letters and digits. Those 12 would have escaped a review confined to the 47 substantial disagreements.

## What changed in the original documents

The [new measurements](../corpus/review-original.tsv) use the same inputs and the same Antiword command. The new reader returned text in all 134 previously successful cases. It warned on 38 instead of 37. The extra warning concerns tracked deletions in `lo-import-changes-in-footnote.doc`. The output for that document did not change. Both AcWrd2Tx versions declined the same six controls and four encrypted files.

Of the 134 successful extractions, 92 remained byte-for-byte identical and 42 changed.

- **Table endings.** In 33 [Word 97 and later documents](tables.md), 545 tabs became line feeds and 31 line feeds became tabs. In six [Word 6 or 95 documents](word6-research.md), 225 tabs became line feeds. In each of the six, the number of replacements matches Writer’s row count. The other characters stayed the same.
- **Macintosh symbols.** The [stored font choices](macintosh.md#which-characters-changed) account for two diamonds in `mac-03.doc` and 45 mathematical and Greek characters in `mwaw-03.doc`. We also compared [all 14 original Macintosh documents with libmwaw](../corpus/review-original-mac.tsv).
- **Czech spelling.** In `poi-Bug60936.doc`, a [direct font change](word6-research.md) identifies the intended letter as ř. The original reader returned ø. All 23 characters now match Writer.

All 106 original pairs still fall in their original agreement categories. Even the test limited to letters and digits puts the same 47 documents in the substantial group. Antiword returned no text for either `mwaw-03.doc` or `poi-Bug60936.doc`. The unchanged comparison totals conceal all 42 corrections.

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

## The first comparison of both versions

We froze the new reader at [commit `54959a6`](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/54959a67aa86a31b998193884bfd0fef4f8f0d11). These are the first results, before any changes prompted by the reserved documents. The [independent evaluation](evaluation.md) describes the selection and how to interpret later regression checks.

The [comparison records](../corpus/) comprise `review-original.tsv`, ten tables beginning with `review-development-` and eight beginning with `review-evaluation-`. Each of the 11,619 distinct input digests has exactly one entry in these tables. Controls and damaged documents remain in the totals.

| Collection | Version | Inputs | No warning | With warnings | No text returned | Both programs returned text | Identical | Only initial line feed | Other spacing | Other differences |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 0.0.1 | 144 | 97 | 37 | 10 | 106 | 0 | 6 | 25 | 75 |
| Original | Frozen | 144 | 96 | 38 | 10 | 106 | 0 | 6 | 25 | 75 |
| New research inputs | 0.0.1 | 8,074 | 6,884 | 785 | 405 | 7,635 | 29 | 163 | 1,241 | 6,202 |
| New research inputs | Frozen | 8,074 | 6,855 | 1,052 | 167 | 7,850 | 29 | 168 | 1,285 | 6,368 |
| Reserved inputs | 0.0.1 | 3,401 | 2,907 | 284 | 210 | 3,176 | 8 | 55 | 466 | 2,647 |
| Reserved inputs | Frozen | 3,401 | 2,895 | 387 | 119 | 3,255 | 9 | 58 | 481 | 2,707 |

The first three outcome columns describe AcWrd2Tx. The final four divide the pairs according to agreement with the separate reader. Only byte-for-byte matches count as identical. No difference in punctuation or spacing qualifies. All 38 exact agreements in the frozen run were with libmwaw. The absence of exact agreement with Antiword reflects substantial differences in what these readers return, even in simple cases. An opening line feed alone accounts for 232 disagreements.

**How the two versions differ.** Of the 10,994 documents already readable, 6,675 gave identical text. Another 4,263 changed only by substituting tabs and line feeds for one another. In 34 more, discarding tabs and line feeds altogether left equal sequences. The remaining 22 include character changes and a repaired field. The reader recovered text from 329 more documents. None of the previously readable documents became unreadable.

Among the development documents, a change to the [interpretation of Macintosh text](word6-research.md) made agreement with Antiword worse in `e3ec2e46a88e1cdf43ce`. The two readers had previously differed only in spacing. Five characters changed in the new output. Four became paired quotation marks and one became an en dash. The stored override supports that reading. The original printed page remains unavailable. Conversely, in two classic Macintosh documents, the [font changes](macintosh.md#which-characters-changed) brought the two readers into agreement apart from spacing.

### Choosing a comparison reader

For new classic Macintosh documents we used libmwaw. For Word 2.x and later Windows layouts we used Antiword. The comparison includes the [compound layout with revision 195](extensions.md), the Word 6 or 95 variant beginning with `99 A6 65 00`, and later binary layouts outside the versions explicitly named in the manual. Results outside Antiword’s stated coverage, including DOS, early Windows 1.x and OS/2, are exploratory. We also tried Antiword on OS/2 to check whether the related Windows layout led to any usable output. The 14 research documents yielded no pairs. For those families, see the independent [Windows and OS/2 checks](windows.md) and [DOS and Xenix checks](dos.md). Among 24 recovered texts in the DOS and Xenix research sample, Writer agreed on all non-whitespace characters in 18. The remaining differences concern print dates and a control character.

The initial identification probe left some compound files unclassified. Another had revision 194. The frozen reader returned text for 13 such files. We compared them with Antiword separately, retaining the first counts above. Across [ten research inputs](../corpus/review-additional-development.tsv) and [three reserved inputs](../corpus/review-additional-evaluation.tsv), one differed by an initial line feed, one by other spacing and nine by more than spacing. Antiword returned no text for the remaining two. The [additional original Macintosh checks](../corpus/review-original-mac.tsv) are also separate. Reusing the same input for a second comparison does not enlarge the collection.

## What turned up in the larger collection

A long list of extra characters can conceal an omission. We looked first for empty results, large differences in either direction and documents where very few characters appeared to overlap. For this search only, we also tried removing Antiword’s picture labels and bracketed note numbers. That shortcut can remove words an author typed, so it never changes the reported comparison.

We [reopened 27 examples](../corpus/review-cases.tsv) from the development set in Writer. These are selected examples of different problems. They cannot tell us how often the problems occur. In the counts below, *letters and digits* means the ordered sequence after Python’s `str.isalnum()` test. We retained case. This time we counted text inside nested paragraphs only once and omitted embedded binary data. We counted a passage as present when its whole sequence occurred consecutively anywhere in a reader’s result. Such a match cannot establish punctuation, boundaries or position.

### A field that hid most of the manuscript

In `a263d7c30ef3dea81ace`, the original program returned just 4,156 letters and digits. [Thirteen stray field starts](extensions.md#what-happened-to-the-text-after-a-hyperlink) caused it to hide the text that followed. After the correction, the 46,779 letters and digits in Writer’s main paragraphs match the beginning of the new output. That check excludes text boxes, annotations and revision records. All three text boxes together supply a further 93 letters and digits. The running text contributes 67.

In `90052e0c101cd56e5c9b`, the field index needed for that correction is missing. AcWrd2Tx warns about incomplete fields. We found 3,593 null characters in the text. Writer produced 3,593 page number elements. AcWrd2Tx returned 579 letters and digits, Antiword 4,275 and Writer 9,330 in the body alone. We do not know what the author saw.

### Lost rows and additional list numbers

We compared distinct table rows with at least 12 letters and digits each. A repeated row counts once. In the first two documents the entire sequence in Writer’s body also matches AcWrd2Tx. The second document contains 12 text boxes. In the third, Writer’s body matches the beginning of the output, followed by 56 letters and digits from running text.

| First 20 digits of the document digest | Distinct rows checked | Found in AcWrd2Tx | Found in Antiword |
| --- | ---: | ---: | ---: |
| `bf14a9b381c65aeb75d7` | 20 | 20 | 2 |
| `3f60a1436cd40b2d33e6` | 64 | 64 | 7 |
| `e7114746961ea3a777c6` | 41 | 41 | 3 |
| `afa41f58f0758729994e` | 40 | 40 | 5 |

In `5018339a0d03fd23cbd3`, Writer’s body and AcWrd2Tx agree on 114,834 letters and digits. We kept each reader’s line breaks, dropped lines with no letters or digits and compared the 1,036 remaining lines in order. All 2,363 additional characters from Antiword were decimal digits at the start of 1,003 lines. Writer identifies 1,003 list items.

### Text boxes, running text and deleted passages

In `d2e23051aa747a4b444d` and `5585193e89cd53687b8c`, every letter and digit in Writer’s body occurs inside a text box. AcWrd2Tx matches the sequences of 9,617 and 3,548 characters respectively. Antiword repeats passages. Take 50 letters and digits from each sequence, starting at positions 2,646 and 1,939 respectively, counting from zero. The first run appears four times in Antiword and the second three times. Each appears once in Writer and AcWrd2Tx. The intended visual reading order of the boxes remains uncertain.

In six examples, neither Writer’s body nor Antiword contains a single letter or digit. AcWrd2Tx supplies between 5 and 122. Writer puts text in the running heads or footers of all six documents. In four, the sequences there account for the entire difference. The other two contain fields whose original display we cannot confirm.

**Deleted text can survive extraction.** Writer records 421 deletion elements in the body of `b636fb4e3f6d278e9ca2`. We took each deletion’s paragraph text, retained distinct sequences of at least 12 letters and digits and discarded sequences that also appeared in the body outside revision records. Of the 56 remaining sequences, 55 occur in AcWrd2Tx and 49 in Antiword. Neither reader’s plain text tells us which changes the author meant to accept. The new reader warns about tracked deletions in this document. Treat recovered text as potentially sensitive, even after a successful extraction.

### Same characters in a different order

In `b1d2049206a058426fff`, the readers returned the same 396,216 letters and digits with the same frequencies. Their sequences first differ at position 173,198, counting from zero. Writer agrees with AcWrd2Tx throughout. The next three examples in the measurements show the same pattern. The four documents contain tables. Equal counts cannot tell us whether two adjacent cells traded places.

The seven remaining examples cover six languages. We compared the sequence of letters and digits outside the ASCII range to see whether differences affected those characters. In the first four, all three readers agreed on that sequence. The samples had labels for Arabic, Chinese, French and Russian, respectively. Their counts ranged from 18 to 1,311. In the Spanish sample, Writer and AcWrd2Tx agree on the four such characters. Converting both sequences of 149 letters and digits to lowercase reconciles the difference. This narrow comparison omits letters in the basic Latin alphabet, punctuation, combining marks, spacing and direction controls.

Two examples illustrate the limits of comparisons across text boxes. In the Arabic document `050ff1c9293c4a0d1f90`, both readers preserve the sequence inside each of Writer’s 23 boxes. Antiword has 58 additional letters and digits after the first 16. In the Japanese document `7957ab3f71142bb61b87`, AcWrd2Tx preserves all four sequences and Antiword preserves three. The two readers return identical counts of each letter and digit in the Japanese document. Neither reader reproduces Writer’s complete sequence in either document. Establishing which passage belongs first would require better evidence of how the author arranged the page.

## Repeat the comparisons

Use a Linux machine with Python 3.9 or later, Bubblewrap, `unshare`, Antiword, LibreOffice Writer and the Debian libmwaw tools. The comparison programs need permission to create user and network namespaces. Run the commands from the repository root. Start with the [verified sample cache](corpus.md#reproduce-the-collection) in `../samples`. To reproduce the first measurements, build the new reader at the frozen commit above and run the current comparison scripts with `--cli` pointing to that executable. Build the [original release](https://github.com/AlfredoLlaquet/AcWrd2Tx/tree/v0.0.1) separately and put its command-line program at `../baseline/acwrd2tx`.

**Keep the output folders private.** They can contain deleted passages, personal information and complete copies of copyrighted documents. Each command requires a new output folder outside the repository. The readers work offline, one read-only input per process.

```sh
cargo build --release --locked --offline
python3 tools/review.py original ../samples ../pairs --baseline ../baseline/acwrd2tx
python3 tools/review_writer.py ../samples ../pairs ../writer-check
python3 tools/review.py original-mac ../samples ../mac-check --baseline ../baseline/acwrd2tx
```

The [comparison program](../tools/review.py) accepts `--antiword` and `--maps` for alternative Antiword locations. Supply `--mwaw` and `--library` for the path to `mwaw2text` and its shared library. The [Writer check](../tools/review_writer.py) accepts `--office` for the LibreOffice folder containing `program/soffice`. Writer gets a fresh profile for each input, a 35-second timeout, 25 CPU seconds, 2.5 GiB of address space and a 64 MiB limit per output file. The other readers use the [original process limits](accuracy.md#reproduce-the-public-comparison).

The first command that runs `review.py` checks the old reader against every original measurement. In the new `checks.tsv`, the first 20 hexadecimal digits identify the input. The program checks for collisions in the selected collection. The old and new exit codes record each AcWrd2Tx outcome. Zero means success, one means success with warnings. The reference column names the other reader. “Change” compares the two AcWrd2Tx versions. “Agreement” and the first differing character position compare the new reader with the other program. The position counts Unicode characters from zero. The `old_agreement` and `old_letters` columns compare the original output with the same independent reader. The `hashes.tsv` table preserves SHA-256 digests of the complete UTF-8 outputs. Keep that table private. A digest can identify a short passage by confirming a guess about its contents. Each private ZIP uses the full input digest as its name and contains the available outputs as `old.txt`, `new.txt` and `reference.txt`. A missing output is distinct from an empty file.

### Additional collections

Prepare the [verified inventory](collections.md#how-to-verify-the-collection) and [Macintosh data forks](macintosh.md#repeat-the-checks). We used `../expanded/files` and `../mac-data/forks`. The expanded comparison joins the four [assignment tables](evaluation.md#how-to-check-the-assignment) to the inventories by SHA-256 digest and sorts the chosen documents by that digest. The following commands run the development checks in batches of at most 2,000 documents. Use a fresh private directory for each batch.

```sh
for part in 1 2 3 4
do
    python3 tools/review.py expanded ../expanded/files "../comparison-$part" \
        --baseline ../baseline/acwrd2tx --part "$part" \
        --split corpus/division-[1-4].tsv \
        --inventory corpus/expanded.tsv corpus/expanded-govdocs-*.tsv
done
python3 tools/review_cases.py ../expanded/files ../cases
python3 tools/review.py binhex ../mac-data/forks ../binhex-pairs --baseline ../baseline/acwrd2tx
```

The [selected case check](../tools/review_cases.py) accepts the same location options for Writer and Antiword. The `cases.tsv` measurements refer only to the 27 development examples above. For the [historical samples](laboratory.md), we used `../lab` as the root of the cache. The [DOS acquisition procedure](dos.md#repeating-the-checks) puts the research files in `../dos-research`. The two entries with the same digest need only one copy.

```sh
python3 tools/review.py laboratory ../lab/demo ../demo-pairs --baseline ../baseline/acwrd2tx
python3 tools/review.py os2 ../lab/os2 ../os2-pairs --baseline ../baseline/acwrd2tx
python3 tools/review.py lessons ../lab/lesson ../lesson-pairs --baseline ../baseline/acwrd2tx
python3 tools/review.py tutorials ../lab/tutorial ../tutorial-pairs --baseline ../baseline/acwrd2tx
python3 tools/review.py dos ../dos-research ../dos-pairs --baseline ../baseline/acwrd2tx
```

For the independent evaluation, use the [reserved copies](evaluation.md) and add `--group evaluation` to each `review.py` command for the additional collections. Choose new output folders. For `expanded`, use only parts 1 and 2. A reader returning an error, a timeout or invalid UTF-8 gives no text for comparison. An empty successful output still counts as a result.


The separate follow-up selects only those expanded inputs that the original inventories left without a comparison reader and for which the frozen program returned text. It uses the published first results to preserve that selection.

```sh
python3 tools/review.py additional ../expanded/files ../other-research --baseline ../baseline/acwrd2tx
python3 tools/review.py additional ../expanded/files ../other-reserved --baseline ../baseline/acwrd2tx --group evaluation
```
