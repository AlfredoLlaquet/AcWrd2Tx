# What we investigated for AcWrd2Tx 0.0.2

The [0.0.1 release](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1) identifies commit `375e213dbb78f38289f0f97ecdb510aaef38b516`. We began at `fe9935cae8d22354be668ed333d577ff6e7ae13b`. We compared both source trees. Only the guide, the verification notes and the project record differed. We kept the original [manifest](../corpus/manifest.csv), [measurements](../corpus/results.tsv) and [accuracy report](accuracy.md) intact. All 144 original files now serve as regression tests.

## Who checked what

| Assignment | Evidence and state of the investigation | What still needs checking |
| --- | --- | --- |
| Coordinator | The original reader passed 56 Rust tests, 79 portable examples and 40 command-line cases on Debian 13. | Repeat the known-text tests, review changes and verify the installed distributions. |
| Public collections | The [original inventory](corpus.md) identifies 144 files from eight sources. The new survey is under way. | Reconcile every candidate with the old hashes and document the Govdocs1 trial. |
| Classic Macintosh | The archived ZIP matched the recorded digest. An independent decoder read all 200 BinHex entries and found 25 nonempty resource forks. | Check both forks, duplicates, versions and extraction results after the split. |
| Accuracy | The original comparison records 106 pairs, including 47 substantial disagreements. | Reproduce them and account for each difference before using new evidence to judge either reader. |
| Independent verification | The previous evaluation covered only compound documents. | Group related new files and reserve independent cases before any reader author sees them. |
| DOS and Xenix | [Earlier findings](early.md) leave the oldest products and later DOS layouts open. The follow-up is pending. | Check the version evidence, save layouts, code pages and notes. |
| Early Windows and OS/2 | The first three Windows specimens are ordinary saves. The follow-up is pending. | Seek fast saves and independent evidence for the proposed OS/2 identifier. |
| Word 6 and 95 | The [earlier investigation](word6.md) left four Japanese positions unresolved. The follow-up is pending. | Check revision 103, complex edits, inherited styles and regional encodings. |
| Historical fixtures | The [82 controlled exports](accuracy.md) all use a modern layout. The historical experiments are pending. | Check access to period software and record the provenance and limits of each experiment. |
