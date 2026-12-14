# Independent evaluation for AcWrd2Tx 0.0.2

Can the reader handle a document its authors never used to develop it? Can it recover every character in order? We need separate tests for those questions. We can count how many public documents returned text and how often the reader warned us. We can measure accuracy only when we have independent evidence of what that text should say.

The 144 documents from [version 0.0.1](corpus.md) can reveal regressions. All of them have been examined before. That includes the 58 we set aside for the first release. None counts as a new independent test.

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

In a terminal at the repository root, first prepare the [original sample cache](corpus.md) in `../samples`, the [Macintosh data forks](../corpus/binhex_audit.py) in `../mac-data/forks`, and the [additional documents](../corpus/expand.py) in `../expanded/files`. Keep the third-party documents outside the repository. The command below uses Python 3.9 or later and makes no network requests. Choose a new output filename if `../split.tsv` already exists.

```sh
python3 corpus/reserve.py ../samples ../mac-data/forks ../expanded/files \
    corpus/expanded.tsv corpus/expanded-govdocs-*.tsv ../split.tsv
awk 'FNR == 1 && NR != 1 { next } { print }' corpus/division-*.tsv | cmp - ../split.tsv
```

The second command combines the four assignment tables, keeps just the first heading and compares the result with your copy. A successful comparison prints nothing. The SHA-256 digest of the complete table is `7498df620925844aeee81e10b4255341a2b046ee32607f31b16192d942749f67`.

## Separate trial with Windows 1.x samples

The [Working Model inventory](../corpus/laboratory.tsv) records another 19 distinct files from Microsoft demonstration disks. We checked their digests against all 11,434 earlier inputs and reviewed template names and shared material before releasing any to the reader authors. For example, `LETTER.DOC` and `LETR.DOC` share substantial content. The authors received both. The reviewer kept the contract and its template together in the reserved set. A demonstration disk can supply useful evidence about a storage format even when its documents share a publisher. Five examples from one distribution cannot establish how the reader will handle arbitrary manuscripts.

| Windows 1.x examples | Available for research | Reserved for evaluation |
| --- | ---: | ---: |
| Ordinary saves | 9 | 3 |
| Fast saves | 5 | 2 |

## How we measure the result

We count a successful exit separately from an exit with warnings. We record refusals and errors even when another program produces text. A reader agreement measures exactly that. Neither reader supplies a missing original.

For controlled documents the reviewer records the expected UTF-8 bytes before running AcWrd2Tx. Every paragraph break and explicit row end contributes a line feed. Every cell ends in a tab, including empty cells and the last cell in a row. The same rules apply inside a nested table. We retain all accents, punctuation, spaces and final line feeds. We do not trim, normalize or change case. Microsoft describes how [row and cell marks differ](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/5b45f0e7-7760-4fdb-af88-0146de2feb4c). AcWrd2Tx chooses how to represent those marks in plain text.

We can also check one public document against a separately saved copy. [Apache POI’s test for Bug 47742](https://github.com/apache/poi/blob/ce98c190cdaf7269c5eda20e466af237e3158b06/poi-scratchpad/src/test/java/org/apache/poi/hwpf/usermodel/TestBugs.java#L398-L410) identifies the [UTF-8 text export](https://github.com/apache/poi/blob/ce98c190cdaf7269c5eda20e466af237e3158b06/test-data/document/Bug47742-text.txt). We verified the export’s 1,871 bytes and recorded the following comparison rule before extraction. Remove its initial UTF-8 byte order mark. Convert each carriage return followed by a line feed, and any remaining single carriage return, to a single line feed. Keep every other character. The 35 converted line endings leave 1,810 characters in 1,833 bytes. Their SHA-256 digest is `7acffc20772c788c9bb7a25a197ef57b874642172819baedf16f656ee3b1c808`. The test description identifies neither the exact application nor its version, so this is evidence of agreement with the saved text.

Once the reader and comparison rules are fixed, the reviewer tests the reserved documents and records the first results. If a failure leads to a correction, the document becomes a regression test. Its later results cannot replace the first measurement.
