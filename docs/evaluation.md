# Independent evaluation for AcWrd2Tx 0.0.2

Can the reader handle a document its authors never used to develop it? Can it recover every character in order? We need separate tests for those questions. We can count how many public documents returned text and how often the reader warned us. We can measure accuracy only when we have independent evidence of what that text should say.

The 144 documents from [version 0.0.1](corpus.md) can reveal regressions. All of them have been examined before. That includes the 58 we set aside for the first release. None counts as a new independent test.

## First results

The independent reviewer tested the [first frozen reader](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/54959a67aa86a31b998193884bfd0fef4f8f0d11) against **3,401 previously unseen public inputs**. It returned text for **3,282**, up from **3,191** in version 0.0.1. Every previously readable input remained readable. All 91 newly readable inputs produced warnings. Twelve other documents that previously produced no warning now did.

Only 26 of these public inputs had a complete comparison prepared before the test. The reader matched **22** exactly. One differed at 45 positions and three yielded no text. The reviewer also created 22 examples with known text outside the public collection. Of those, **20** matched exactly and two yielded no text. The [individual measurements](../corpus/independent.tsv) preserve both trials separately from the [subsequent corrections](#four-documents-that-led-to-corrections).

### How often each reader returned text

The first column records what the inventory indicated **before** extraction. “Clean” means the reader returned text without a warning. “Warning” means it returned text and at least one warning. “No output” includes controls, unsupported layouts and invalid files. Even an empty successful result counts as output.

| Initial identification | Inputs | 0.0.1 clean | 0.0.1 warning | 0.0.1 no output | First clean | First warning | First no output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DOS Word candidate | 13 | 0 | 3 | 10 | 0 | 9 | 4 |
| Classic Macintosh | 51 | 0 | 51 | 0 | 0 | 51 | 0 |
| Early Windows | 35 | 0 | 24 | 11 | 0 | 29 | 6 |
| OS/2 | 8 | 0 | 0 | 8 | 0 | 7 | 1 |
| Word 6 or 95 | 120 | 26 | 87 | 7 | 26 | 89 | 5 |
| Word 97 and later | 3,068 | 2,878 | 119 | 71 | 2,866 | 176 | 26 |
| Unfamiliar Word revision | 29 | 1 | 0 | 28 | 1 | 25 | 3 |
| Compound file without a usable header | 23 | 2 | 0 | 21 | 2 | 0 | 21 |
| Other compound file | 4 | 0 | 0 | 4 | 0 | 1 | 3 |
| Other files and controls | 50 | 0 | 0 | 50 | 0 | 0 | 50 |
| **Total** | **3,401** | **2,907** | **284** | **210** | **2,895** | **387** | **119** |

The 91 gains include 45 files initially classified as Word 2002 and 25 with revision 195. The [unusual header study](extensions.md) explains the evidence for these two groups. We retained the original labels so that changes in our classification could not make either reader appear more successful.

Among the 3,401, we counted 3,099 government or institutional documents with familiar Word headers and 48 additional historical candidates from disks, courses and separate publications. On those **3,147 candidates** the old reader returned text for 3,054 and the first frozen reader for 3,119. Their provenance does not establish which application last wrote each document. We excluded from that count 40 publications with unresolved headers, 47 BinHex test inputs, 158 preservation and regression inputs and nine other controls.

Both versions returned text without warnings for all 256 institutional documents with corroborated non-English language labels. In 254 of those cases only tabs and line feeds changed. Two outputs were identical between versions. We have no complete independent transcription for any of the 256. Comparing the new reader with Antiword revealed two differences limited to spacing and 254 that went beyond spacing.

The first measurements cover [additional documents 1](../corpus/review-evaluation-1.tsv) and [2](../corpus/review-evaluation-2.tsv), [BinHex](../corpus/review-evaluation-binhex.tsv), [DOS](../corpus/review-evaluation-dos.tsv), [Windows 1.x](../corpus/review-evaluation-laboratory.tsv), [OS/2](../corpus/review-evaluation-os2.tsv), [lessons](../corpus/review-evaluation-lessons.tsv) and [tutorials](../corpus/review-evaluation-tutorials.tsv). The [comparison guide](disagreements.md#repeat-the-comparisons) explains how to reproduce the measurements and read each column. It also distinguishes a later comparison on three additional files from the original reader agreements.

### Where the text itself changed

Among the 3,191 cases that both readers could process, 1,828 outputs were identical. In 1,340 only the choice of tabs and line feeds changed. In another 17 the number of these separators changed too. Six cases had other changes. We checked all six.

- Four [Macintosh font changes](macintosh.md#which-characters-changed) affected BinHex entries 21, 139, 158 and 171. In entries 139 and 171, another reader, libmwaw, recovered the same sequence of three Greek letters and nine arrows respectively. In entry 158 all 1,756 characters agreed with libmwaw. In entry 21 AcWrd2Tx replaced a private-use character with the Unicode replacement character and warned. We could not verify the intended glyph.
- In the Word 6 or 95 example whose digest starts with `183379e7`, all 19 changed characters are Cyrillic. After a separate import with LibreOffice Writer, all 19 letters and digits agreed in order. The complete strings differ in length by one character.
- In `2a61c4be`, 20 degree signs became inverted exclamation marks. Writer agreed with the new character and the three characters on each side in all 20 cases. Each mark follows a digit, so a degree sign is plausible. How the original text appeared remains uncertain. See the [character set investigation](word6-research.md#windows-and-macintosh-text-together).

For the last two checks the reviewer used the [isolated Writer import](../tools/review_writer.py), removed binary data from the body and joined each paragraph or heading with a following line feed. Agreement with a second reader is useful evidence, especially where the text changed. It cannot settle an ambiguous original.

## How we set aside Macintosh documents

An independent reviewer assigned the 200 data forks in the [BinHex inventory](../corpus/binhex.tsv) to 60 groups before the reader authors examined any of the new documents. The reviewer compared checksums, archive identifiers, aligned blocks of bytes and sequences of five words. A sequence of words can survive a small insertion that shifts every subsequent byte. For example, entries 8 and 75 shared more than 1,200 five-word sequences even though the aligned block check missed the pair. We kept both together.

We also grouped nearby archive identifiers where a series might have shared a template. That precaution can group unrelated works. Conversely, two editions can escape these checks if the text, encoding or layout changes enough. The groups reduce the chance of testing a close relative twice. They do not prove that the underlying works are unrelated.

We set aside 15 whole groups, including examples of every observed combination of layout and save method. We sorted groups by the lowest SHA-256 digest of any member and aimed to reserve a quarter of the groups in each combination. We favored smaller groups to leave large series available for research. All nine fast saves with the Word 3 layout belong to one series. We reserved that series in full. The [earlier Word 3 fast save](early.md) remained available for research.

| Macintosh layout | Save method | Available for research | Reserved for evaluation |
| --- | --- | ---: | ---: |
| 3 | Full | 3 | 3 |
| 3 | Fast | 0 | 9 |
| 4 | Full | 16 | 6 |
| 4 | Fast | 5 | 3 |
| 5 or 5.1 | Full | 90 | 15 |
| 5 or 5.1 | Fast | 39 | 11 |
| **Total** | | **153** | **47** |

The first six columns of the inventory preserve the decision. To check that record from the repository root, run `cut -f1-6 corpus/binhex.tsv | sha256sum` on Linux. On FreeBSD use `sha256` in place of `sha256sum`. The result must be `f744f8bdd3bb981669ac0a5d29d07a2b5143784de00a9d88b3a87aa6a2bac612`.

## How we group additional collections

The [grouping program](../corpus/reserve.py) does not call any text reader. It checks every document against its recorded SHA-256 digest. It recognizes identical copies across collections, joins editions or translations identified during acquisition, and checks similar names within a source. The program treats a link between two groups as a reason to keep both groups together. It never uses an extraction outcome to decide what to reserve.

For each document, the program compares distinctive aligned 32-byte blocks and five-token sequences. It samples up to 256 fingerprints of each kind. For documents over 64 KiB, it samples the first 32 KiB and 16 KiB each from the middle and end. It ignores fingerprints found in more than eight documents. To link two documents it requires either 12 matching blocks covering at least half the smaller block sample, or eight matching sequences covering at least a fifth of the smaller sequence sample. The sequence check works best for Latin letters and digits. Neither test can reliably identify a translated work, so we keep known related translations together by source.

Documents linked to the earlier collection stay available for research. The Macintosh assignments remain fixed. Where possible we reserve an entire institutional series with broad language coverage. For every layout we then aim to reserve a quarter of the new groups, ordered by digest, while leaving material for research in the same family. The unit of selection is a group. A quarter of the groups can contain considerably more or fewer than a quarter of the documents.

### What we reserved before extraction

The additional collections supplied 11,269 source records. We counted a given sequence of bytes only once and removed files already present in the original collection. That left 11,090 new inputs in 9,188 groups. We made 6,968 groups available for research and reserved 2,220 groups. All 296 new files linked to a previously examined group stayed on the research side.

| Initial header identification | Available for research | Reserved for evaluation |
| --- | ---: | ---: |
| DOS Word candidate | 8 | 3 |
| Classic Macintosh | 12 | 4 |
| Early Windows | 2 | 5 |
| Word 6 or 95 | 299 | 120 |
| Word 97 and later | 7,325 | 3,068 |
| Unfamiliar Word revision in a compound file | 73 | 29 |
| Compound file without a usable header | 48 | 23 |
| Other compound file | 1 | 4 |
| ZIP container | 6 | 1 |
| Unidentified | 19 | 40 |
| **Total** | **7,793** | **3,297** |

These counts describe the initial classification that determined the split. They include controls and uncertain identifications. They exclude the 200 BinHex entries and the 144 original files. The assignment tables ([part 1](../corpus/division-1.tsv), [part 2](../corpus/division-2.tsv), [part 3](../corpus/division-3.tsv) and [part 4](../corpus/division-4.tsv)) give every new digest, the lowest digest in its group, and the decision made before extraction. A group can include an earlier file, so its lowest digest may appear in an earlier inventory.

The 3,297 reserved inputs include 256 documents with publisher language labels corroborated by the vocabulary check. The Convention on Biological Diversity supplied 47 each in Arabic, Chinese, French, Russian and Spanish. Japan's Ministry of Health, Labour and Welfare supplied 21 in Japanese. The other 3,041 had no corroborated language label. A language label cannot determine the encoding of a document or establish the accuracy of the recovered text.

### How to check the assignment

In a terminal at the repository root, first prepare the [original sample cache](corpus.md) in `../samples`, the [Macintosh data forks](macintosh.md#repeat-the-checks) in `../mac-data/forks`, and the [additional documents](collections.md#how-to-verify-the-collection) in `../expanded/files`. Keep the third-party documents outside the repository. The command below uses Python 3.9 or later and makes no network requests. Choose a new output filename if `../split.tsv` already exists.

```sh
python3 corpus/reserve.py ../samples ../mac-data/forks ../expanded/files \
    corpus/expanded.tsv corpus/expanded-govdocs-*.tsv ../split.tsv
awk 'FNR == 1 && NR != 1 { next } { print }' corpus/division-[1-4].tsv | cmp - ../split.tsv
```

The second command combines the four assignment tables, keeps just the first heading and compares the result with your copy. A successful comparison prints nothing. The SHA-256 digest of the complete table is `7498df620925844aeee81e10b4255341a2b046ee32607f31b16192d942749f67`.

## Separate trial with Windows 1.x samples

The [Working Model inventory](../corpus/laboratory.tsv) records another 19 distinct files from Microsoft demonstration disks. We checked their digests against all 11,434 earlier inputs and reviewed template names and shared material before releasing any to the reader authors. For example, `LETTER.DOC` and `LETR.DOC` share substantial content. The authors received both. The reviewer kept the contract and its template together in the reserved set. A demonstration disk can supply useful evidence about a storage format even when its documents share a publisher. Five examples from one distribution cannot establish how the reader will handle arbitrary manuscripts.

| Windows 1.x examples | Available for research | Reserved for evaluation |
| --- | ---: | ---: |
| Ordinary saves | 9 | 3 |
| Fast saves | 5 | 2 |

## Separate trial with OS/2 samples

The [OS/2 assignments](../corpus/division-os2.tsv) cover 22 ordinary saves from the Tutorial and Samples disk. All 22 have distinct SHA-256 digests. None matches any of the 11,453 earlier inputs. We compared names, blocks and phrases with the Windows files before assigning these documents. For example, the OS/2 contract shares content with the reserved Windows contract. The OS/2 brief resembles the brief we made available for research. We kept both pairs on their original sides.

We reserved the contract and seven related examples for addressing envelopes and printing labels. We released the other 14 examples to the reader authors. Six of the eight reserved documents are variations on label templates. This concentration limits what the test can tell us about OS/2 documents in general. The OS/2 assignments have SHA-256 digest `75633da422907e61990537ea2fdc3ac6c92f6e7a58f047840a3cc7e383cd5769`.

## Additional trials with Word for Windows 2.x

The [lessons collection](../corpus/laboratory-lessons.tsv) contains 37 Swedish course documents and 14 files from four other archives. The reviewer grouped related exercises, translations, templates and answer sheets by name and shared material. For example, the apparently different names `BOK.DOC` and `VÄNTAN.DOC` mark files with many phrases in common. The reviewer kept the two together. Among 15 Swedish groups, we reserved the four with the lowest minimum digest. Those four groups include 19 documents. We also reserved the two files from the `UPC12BAW` archive. The other 30 went to the reader authors, including the only fast save in that collection.

The [tutorials collection](../corpus/laboratory-tutorials.tsv) added 23 files. The instructor and self-study editions share substantial passages. We kept all 17 together and made them available for research along with a newsletter and a third document. We reserved the four hardware documents together. Two are fast saves. These two smaller trials give us an independent check on fast saves, with very little evidence about how often the reader will handle other edited documents.

| Word for Windows 2.x | Available for research | Reserved for evaluation |
| --- | ---: | ---: |
| Ordinary saves | 47 | 23 |
| Fast saves | 2 | 2 |
| **Total** | **49** | **25** |

## DOS and Xenix samples

The [DOS and Xenix inventory](../corpus/division-dos.tsv) lists 71 sources for 70 distinct inputs. `CHARTEST.DOC` and `TESTCARA.DOC` have identical bytes. We counted them once. We kept translated examples, related instructions and different editions of the same lesson together. We also kept each mail merge letter with the data it names. For example, the German letter names a separate list of winners. Neither file belongs in an independent test of the other.

The reviewer reserved five of 20 groups. They include two examples from the same Word 2 disk, a graphics document, six newsletters, a separately published Word 5.5 document and nine controls. The other 51 distinct inputs went to the reader authors. The Word 1.10 disk image initially yielded an incorrect copy of the instructions. Removing the extra sector of padding from each track recovered the document and a second control. Both belonged to existing research groups. No reserved input changed.

| Evidence in the source or header | Available for research | Reserved for evaluation |
| --- | ---: | ---: |
| DOS Word, byte at offset 116 equals 0 | 12 | 2 |
| DOS Word, byte equals 4 | 1 | 1 |
| DOS Word, byte equals 5 | 2 | 1 |
| DOS Word, byte equals 7 | 14 | 6 |
| Document attributed to SCO Xenix | 1 | 0 |
| Other files | 21 | 9 |
| **Total** | **51** | **19** |

The byte values identify groups of specimens. Several product versions share the same value. The [single Xenix example](https://archive.org/details/word-test) was available for research. We have no second Xenix document for independent evaluation. The archive's PDF was generated by LibreOffice 6.4, so agreement with that copy provides evidence about how another reader interprets this document.

## Coverage of the reserved collection

The inventories cover 11,619 distinct public inputs. Of those, 144 belong to the original collection and 8,074 were available to develop the new reader. We set aside 3,401 before the reader authors inspected the new material. That count includes controls and files whose identity is uncertain. We count original examples prepared by the reviewer separately.

## How we measure the result

We count a successful exit separately from an exit with warnings. We record refusals and errors even when another program produces text. A reader agreement measures exactly that. Neither reader supplies a missing original.

For controlled documents the reviewer records the expected UTF-8 bytes before running AcWrd2Tx. Every paragraph break and explicit row end contributes a line feed. Every cell ends in a tab, including empty cells and the last cell in a row. The same rules apply inside a nested table. We retain all accents, punctuation, spaces and final line feeds. We do not trim, normalize or change case. Microsoft describes how [row and cell marks differ](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/5b45f0e7-7760-4fdb-af88-0146de2feb4c). AcWrd2Tx chooses how to represent those marks in plain text.

We can also check one public document against a separately saved copy. [Apache POI’s test for Bug 47742](https://github.com/apache/poi/blob/ce98c190cdaf7269c5eda20e466af237e3158b06/poi-scratchpad/src/test/java/org/apache/poi/hwpf/usermodel/TestBugs.java#L398-L410) identifies the [UTF-8 text export](https://github.com/apache/poi/blob/ce98c190cdaf7269c5eda20e466af237e3158b06/test-data/document/Bug47742-text.txt). We verified the export’s 1,871 bytes and recorded the following comparison rule before extraction. Remove its initial UTF-8 byte order mark. Convert each carriage return followed by a line feed, and any remaining single carriage return, to a single line feed. Keep every other character. The 35 converted line endings leave 1,810 characters in 1,833 bytes. Their SHA-256 digest is `7acffc20772c788c9bb7a25a197ef57b874642172819baedf16f656ee3b1c808`. The test description identifies neither the exact application nor its version, so this is evidence of agreement with the saved text.

Once the reader and comparison rules are fixed, the reviewer tests the reserved documents and records the first results. If a failure leads to a correction, the document becomes a regression test. Its later results cannot replace the first measurement.

## Checking individual characters

The reviewer fixed the expected text before testing either reader on the reserved documents. The [complete comparison table](../corpus/independent.tsv) records the first 20 hexadecimal digits of each input's SHA-256 digest, the exit status and the number of Unicode characters expected and received. When there is no output, discrepancy counts are unavailable. A missing result cannot tell us how a reader would have spelled, punctuated or ordered the text.

### Public inputs with an independent comparison

We could compare one input with an existing text export. For another 25 the reviewer reconstructed the text from specific stored positions, without using the AcWrd2Tx implementation or its output. This second check can establish transcription and order for the selected ranges. It can miss a hidden passage, an unusual font or a part outside those ranges. The reviewer chose these examples because they had evidence to check. The proportions below cannot estimate accuracy for the full collection.

| Evidence | Inputs | Exact in 0.0.1 | Exact on first run | Different on first run | No output on first run |
| --- | ---: | ---: | ---: | ---: | ---: |
| Apache text export | 1 | 1 | 1 | 0 | 0 |
| Macintosh character bytes | 5 | 5 | 4 | 1 | 0 |
| Windows 1.x forms | 2 | 0 | 1 | 0 | 1 |
| Swedish Windows 2.x exercises | 8 | 8 | 8 | 0 | 0 |
| Windows 2.x fast saves | 2 | 0 | 2 | 0 | 0 |
| OS/2 templates | 7 | 0 | 6 | 0 | 1 |
| Author's DOS 5.5 original | 1 | 0 | 0 | 0 | 1 |
| **Total** | **26** | **14** | **22** | **1** | **3** |

The 22 exact matches include 21 results with warnings. The Apache document matched without a warning. The first run had **45 substitutions, no missing or extra characters and no reordered passages** in the 23 outputs we could compare. All substitutions came from BinHex entry 158. The reviewer read each stored ASCII `Y` literally. The Symbol font assigns that byte to Greek capital psi. The new reader and libmwaw agree at all 45 positions. We left the comparison against the original expectation unchanged, even though the font evidence favors the new interpretation. Version 0.0.1 had 11 refusals and one discrepancy, 25 extra separators in the Windows price list.

The [independent comparison program](../tools/known_text.py) records the relevant positions. Its most useful checks concern order and boundaries.

- Word for Windows 2.x saved four replacement bytes in `DEC.DOC` at positions 2,477 through 2,480. Word resumes the next passage at 2,203. The reviewer transcribed these ranges in the recorded order. This document and `HPTRAY.DOC` both contain 21 table rows. The first has four columns and the second has two. Both outputs matched, including every cell end and every row end. Neither the old reader nor Antiword produced text for them.
- For the eight Swedish exercises the reviewer decoded the single body with Windows code page 1252 and converted carriage return and line feed pairs to line feeds. For the forms the reviewer counted the columns and rows, kept saved field results and excluded instructions, macros and annotations. Six OS/2 label templates have very little visible text. They mainly test the placement of tabs and line feeds.
- The [author of the DOS example](https://retrocmp.de/software/word55/word55.htm) supplied a DOS original, a Windows conversion and a PDF. The original specifies code page 850. The reviewer copied bytes 128 through 2,083 and converted 44 line endings. The Windows version preserves the non-whitespace characters in order except for a short heading absent from the conversion. The PDF also differs in capitalization. We retained the heading and the original capitalization.

### Original examples prepared for the trial

The [controlled tests](../tests/historical.py) generate the records from the intended text. The reviewer prepared 19 small records representing historical layouts and three tables exported by LibreOfficeDev 26.8.0.0.alpha0, build `2c87e51eeaa2b413ff4ae097b2705eea1995d8e5`. Writer reopened all three exports. The sequence of paragraphs, cells, rows and nested tables agreed with each original. These examples test specific storage conventions. They cannot establish compatibility with every file that a historical installation would write.

| First trial | Exact | Different | No output |
| --- | ---: | ---: | ---: |
| Version 0.0.1 | 15 | 3 | 4 |
| First frozen reader | 20 | 0 | 2 |

The old reader changed seven row ends to tabs and four inner cell ends to line feeds. The three equal-length outputs had 11 substitutions in total, with nothing missing, added or reordered. The new reader recovered all three tables without warnings. It recovered 17 historical examples with warnings, including both Windows fast saves. All 20 outputs matched the expected UTF-8 bytes exactly.

Two of the reviewer's constructed records lacked evidence required for identification. The DOS 5.5 example lacked complete formatting runs. The OS/2 example had no template flag. Both readers refused them. We retained these cases and their intended character counts. The tests now also check that the reader refuses them without producing a partial result.

## Four documents that led to corrections

The reviewer released two DOS documents and two related contract templates for further study after recording the first results. These four became regression inputs. Of the 26 public comparisons, three had been refused. The fourth document, a German newsletter, had no separate transcription until the follow-up.

- The revised reader recovered both [German style sheet examples](dos.md#german-style-sheets-found-during-evaluation) with warnings. The author's original matched all 1,912 expected characters. The newsletter matched a separate conversion of 5,727 characters.
- The [Windows and OS/2 contracts](windows.md) have glossaries with annotations. After the correction both main texts matched all 601 expected characters, including seven line feeds. Both produced warnings.

The reviewer created six further records to check the revised reader. Both German examples matched. The first two glossary examples lacked the list of entry positions present in the real files and were refused. We retained those examples and added two with complete lists. Both of the latter matched. These tests are separate from the first measurements. We had no further independent historical examples of these two specific arrangements.

## Repeat the character checks

Use Python 3.9 or later and run these commands from the repository root. Build the revised command-line program with `cargo build --release --locked`. The first test requires no external reader. The second adds the three Writer exports on Linux, using LibreOffice Writer and permission to run `unshare -rn`. Choose a new directory outside the repository for the exports. Reusing the same directory checks the previous exports.

```sh
python3 tests/historical.py target/release/acwrd2tx
python3 tests/historical.py target/release/acwrd2tx --writer ../historical-tables
```

With the tables included, the revised reader should match 24 examples exactly and refuse four. To reproduce the first measurement, use the [first frozen executable](https://github.com/AlfredoLlaquet/AcWrd2Tx/commit/54959a67aa86a31b998193884bfd0fef4f8f0d11) built separately and add `--first`. The program checks both the output and whether the reader warned.

For the public documents use the [Linux comparison environment](disagreements.md#repeat-the-comparisons). Prepare the [data forks](macintosh.md#repeat-the-checks) in `../mac-data/forks`, the [expanded documents](collections.md#how-to-verify-the-collection) in `../expanded/files`, the [reserved historical samples](laboratory.md#repeat-the-checks) in `../lab` with `--set evaluation`, and the [reserved DOS documents](dos.md#repeating-the-checks) in `../dos-evaluation`. Save the [original Apache text export](https://raw.githubusercontent.com/apache/poi/ce98c190cdaf7269c5eda20e466af237e3158b06/test-data/document/Bug47742-text.txt) unchanged as `../Bug47742-text.txt`. Keep the third-party inputs outside the repository. The checks run offline and print only identifiers and measurements.

```sh
python3 tools/known_text.py target/release/acwrd2tx
python3 tools/known_text.py target/release/acwrd2tx --regressions
```

The first command measures the original 26 cases with the executable supplied. With the revised program it should show 25 exact matches and the one known font difference. The second command selects only the four regression cases. To check a previous version, give its executable path in place of `target/release/acwrd2tx`.
