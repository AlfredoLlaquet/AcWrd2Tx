# What we investigated for AcWrd2Tx 0.0.2

The [0.0.1 release](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1) identifies commit `375e213dbb78f38289f0f97ecdb510aaef38b516`. We began at `fe9935cae8d22354be668ed333d577ff6e7ae13b`. We compared both source trees. Only the guide, the verification notes and the project record differed. We kept the original [manifest](../corpus/manifest.csv), [measurements](../corpus/results.tsv) and [accuracy report](accuracy.md) intact. All 144 original files now serve as regression tests.

## Who checked what

| Assignment | Evidence and state of the investigation | What still needs checking |
| --- | --- | --- |
| Coordinator | The original reader passed 56 Rust tests, 79 portable examples and 40 command-line cases on Debian 13. | The 82 exact comparisons, 164 searches and nine passages passed again. Verify the complete distributions after integrating the reader changes. |
| Public collections | The [inventory](collections.md) adds 11,090 distinct files. In the first 1,634 Govdocs1 entries, 64 older headers justified focused expansion. We stopped after recovering 10,132 distinct files from 446 MB of selective transfers. | We corroborated 482 new non-English documents. Repeated translated templates without a reliable transcription would add little. The 27 unavailable ITU records remain blocked. Compare the successful acquisitions by family. |
| Classic Macintosh | The archived ZIP matched the recorded digest. An independent decoder read all 200 BinHex entries and found 25 nonempty resource forks. | Both decoders agree. The [Macintosh investigation](macintosh.md) identified 67 fast saves, font changes and three longer headers. Test the final reader on the 47 reserved files. |
| Accuracy | We reproduced the original 144 results, including 106 pairs and 47 substantial disagreements. [Table tests](tables.md) explain changes in 33 documents. | The [106 individual findings](disagreements.md) cover every pair. Compare both versions on the expanded collection. |
| Independent verification | The verifier divided the Macintosh archive into 60 groups and set aside 47 documents. | The next 11,090 files form 9,188 groups. The verifier set aside 3,297 files before any extraction. Separate groups hold five of 19 early Windows files and eight of 22 OS/2 files. |
| DOS and Xenix | [Earlier findings](early.md) leave the oldest products and later DOS layouts open. The specialist is checking contemporary sources. | Check the version evidence, save layouts, code pages and notes. |
| Early Windows and OS/2 | The first three Windows specimens are ordinary saves. The specialist is checking contemporary sources. | Five research files have edit lists. Check their active text and the OS/2 tutorial files separately. |
| Word 6 and 95 | The [earlier investigation](word6.md) left four Japanese positions unresolved. The specialist is checking contemporary sources. | Check revision 103, complex edits, inherited styles and regional encodings. |
| Historical fixtures | The [82 controlled exports](accuracy.md) all use a modern layout. The historical software survey located a Windows demonstration set. | Check the disk provenance, permitted use, save histories and remaining opportunities for controlled saves. |
