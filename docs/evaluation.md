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

## How we measure the result

We count a successful exit separately from an exit with warnings. We record refusals and errors even when another program produces text. A reader agreement measures exactly that. Neither reader supplies a missing original.

For controlled documents the reviewer records the expected UTF-8 bytes before running AcWrd2Tx. Every paragraph break and explicit row end contributes a line feed. Every cell ends in a tab, including empty cells and the last cell in a row. The same rules apply inside a nested table. We retain all accents, punctuation, spaces and final line feeds. We do not trim, normalize or change case. Microsoft describes how [row and cell marks differ](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/5b45f0e7-7760-4fdb-af88-0146de2feb4c). AcWrd2Tx chooses how to represent those marks in plain text.

Once the reader and comparison rules are fixed, the reviewer tests the reserved documents and records the first results. If a failure leads to a correction, the document becomes a regression test. Its later results cannot replace the first measurement.
