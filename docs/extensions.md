# Two unfamiliar headers and a missing manuscript

## Identifying the document layout

The original reader turned down 176 documents in the research selection because their headers did not follow one of the recorded layouts. Of these, 174 came from Govdocs1 and two from Apache POI. The [individual measurements](../corpus/extensions.tsv) identify them by SHA-256 digest. The files carry a common Word 97 prefix. The [version extension](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/fe661052-9c88-4ae1-aec4-44799b2b4777) has **four** 16-bit values in each of these files.

| Documents | Number of offset and length pairs | Revision | Other three values, in order |
| ---: | ---: | ---: | --- |
| 73 | 108 | 195 | 15, 229, then 0, 1 or 2 |
| 103 | 136 | 257 | 15, 260, then 0, 1 or 2 |

The base revision is 193 and the backward compatibility value is 191. Bytes 18 through 23 are `01 11 00 01 00 01` in hexadecimal. These details let us narrow the exception. We cannot identify the original application from these bytes. In particular, the first layout falls outside the usual [revision table](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/175d2fe1-92dd-45d2-b091-1fe8a0c0d40a).

In 140 files one piece holds the entire text. The other 36 have multiple pieces. In every case the active list ended at the position specified by the combined text lengths, including the final paragraph mark when needed. The reader retains the ordinary checks on encryption, offsets, lengths and order. The new reader returned text with a warning for all 176. The [synthetic test](../src/word97/tests.rs) writes a quotation mark, an accented letter and a Chinese character in two pieces in reverse physical order. It also checks that changing any one of several identification values disqualifies the exception.

## Checking the single-byte characters

A Macintosh indicator in a header raises a practical question. Should the reader decode a single-byte text piece as Mac Roman? We checked the following two interpretations against an independent import with LibreOffice Writer.

For each high byte with four ASCII neighbors on each side inside one piece, we looked for the nine-character sequence in Writer's paragraphs and headings. We excluded identical interpretations and the eight byte values where the Word compressed character convention differs from Windows-1252 or where Python cannot supply that Windows character. We counted occurrences in the input, even if the same sequence occurred several times. A matching sequence anywhere in the import qualified.

Writer exported 175 documents. One process exited with status 134. Across 151 documents, **6,523** source positions yielded matches for the Word interpretation. None yielded a match for the Mac Roman interpretation. Several pieces had no suitable comparison. The check supports the decoding choice. It cannot certify an entire document or tell us how a particular symbol font looked on screen.

To repeat the check on Linux, first [prepare the verified cache](collections.md#how-to-verify-the-collection). Install the [comparison tools](disagreements.md) and supply the LibreOffice directory containing `program/soffice`. The output folder must be new. Keep its contents private. From the repository root, run the following command, substituting the installation directory if necessary.

```sh
python3 tools/extensions.py ../expanded/files /usr/lib/libreoffice ../private-imports > ../extensions.tsv
```

The [probe](../tools/extensions.py) reads only the documents named in the published measurements. It uses a separate reader for the compound streams. A different Writer version or different process limits can change which imports finish.

## What happened to the text after a hyperlink

The [field index](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/751b09bb-72f0-45ef-8e87-666dea68219f) lists character positions in a document. Each field can contain both an instruction and the result a reader saw. AcWrd2Tx prints the result. In the file whose digest begins with `a263d7c30ef3dea81ace`, 13 extra start characters appeared inside instructions. The old program took the rest of the manuscript for part of an unfinished instruction. The entire output contained just 4,156 letters and digits.

The main part has 65,571 positions. Its index records 155 starts, 155 separators and 155 ends. Every one matches the stored character at the indicated position. The first unlisted start is at position 8,154, counting from zero. The [reader](../src/word97/fields.rs) discounts only unlisted starts inside indexed instructions and warns. It first checks every indexed marker and their nesting. It abandons the correction for a missing or contradictory index, other kinds of disagreement, or more than 32 extra starts. The usual handling of imperfect field markers then applies. For example, `90052e0c101cd56e5c9b` lacks the necessary index and `67c10a91a1d8517c9a00` contradicts it.

For the corrected file we independently imported the document with Writer, removed embedded binary data and text boxes from the body and joined its paragraphs and headings. We compared letters and digits only, in order and with case preserved. All 46,779 body characters in that comparison matched the beginning of the corrected output. Including running text and text boxes, the output contains 46,939 letters and digits. This leaves punctuation, spacing and the ordering of other parts to verify.

Run `cargo test --locked --offline --lib word97::` for the invented document in which an unlisted control hides “READ me” across two pieces. The test originally returned an empty string. Corrupting any of the three indexed positions or marker types still rules out the correction.

## What a saved deletion means

Word can leave a tracked deletion inside an active piece. A check of the edit order alone cannot distinguish the two views of that paragraph. The [example with 421 deletion elements](disagreements.md) had 1,306 character formatting runs beginning with an explicit deletion flag. It previously returned text without a specific deletion notice. The new [formatting check](../src/word97/revisions.rs) reports that Word recorded tracked deletions. The text remains available for review.

The reader checks the [character formatting page](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/f5f10f04-d4cc-4ebd-86df-0de6d227675c), its bounds and the leading [character property](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/7022285b-9621-42e9-ad4d-4e02c115ef18). It does not interpret every override or style, or decide which revision an author approved. A missing warning cannot establish that the text is safe to share.
