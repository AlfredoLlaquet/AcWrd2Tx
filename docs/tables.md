# Where does a table row end?

We created a Word document with a table followed by the words “Closing” and “line” on separate lines. The first row had two cells, “North” and “South.” Version 0.0.1 placed both cells and “Closing” on one line. The final two tabs could just as easily have meant that the writer had left a third cell empty.

In the Word 97 and later binary layouts, Word can store the same character, number 7, after a cell and after a row. A table inside a cell uses a carriage return for both jobs. Counting consecutive markers cannot settle the question. Each paragraph has properties that can tell us what the marker means.

The [reader](../src/word97/tables.rs) looks up the physical byte position of the active marker in the paragraph index. A formatting page describes the paragraphs that end in that region. An edit recorded with the active piece of text can override an earlier property. The reader applies those changes in order, even when the file stores the last row before the first.

- Every cell ends with a tab, including an empty cell and the last cell in a row.
- A row ends with a line feed. When a nested row ends with both a cell flag and a row flag, the row flag takes precedence.
- An ordinary paragraph keeps its line feed. A carriage return inside a paragraph does not inherit the flag at the end of the paragraph.

The reader uses properties stored directly with the paragraph and the active piece. Word can also move an unusually long property list into a separate stream named Data. The reader opens that stream only when the current paragraph needs it. It checks the [record length](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/473fd992-c824-4655-8880-3186bd432f80), rejects repeated locations and follows at most 16 records. It does not reconstruct styles. When Word supplies both a reference to additional table formatting and an inline copy, the reader uses the inline properties. If a formatting page is damaged or the required properties cannot be verified, the reader keeps the basic separators and warns. Cancellation, invalid text ranges and exhausted resource limits still stop extraction. The output preserves stored cells and rows. Merged cells can therefore produce more tabs than a reader counting visible columns would expect.

## What changed in the original collection

LibreOffice Writer reopened all 92 original Word 97 or later documents. It found tables in 33. Those were exactly the 33 documents whose text changed. We compared both versions character by character. The changes were 545 tabs replaced by line feeds and 31 line feeds replaced by tabs. No other character changed. In 30 documents the number of tabs changed to line feeds matched Writer's row count. The other three contained nested tables. Some of their row endings were already line feeds.

For example, the Apache POI specimen named `poi-Bug33519.doc` in the [manifest](../corpus/manifest.csv) had 29 rows and 145 cells. The old reader emitted 174 tabs. The new one emitted 145 tabs and preserved all 29 row endings. In `poi-innertable.doc` the new reader changed three tabs into line feeds and four line feeds into tabs. These measurements establish improvements in structure. They cannot establish the spelling of every word in these documents.

## Checking the additional property lists

The initial fix still warned about paragraph formatting in 465 of the 7,793 research files from the expanded inventory. After the reader learned to follow a long property list, 11 still had that warning. We sorted the 454 other digests and tried to reopen the first 30 files in Writer. One import failed. Two documents needed the [new header exceptions](extensions.md), so the old version produced no output for comparison. In each of the other 27, the difference between the original and new output consisted entirely of separators. The number of tabs changed to line feeds matched Writer's row count in every case, 5,401 rows in all. Without the separate property lists we had identified 4,651 of those rows.

The portable example named “large table rows” contains an empty cell, a fake flag inside another property's operand and a separate property list shared by two rows. The first implementation returned one long line of cells. Both rows now end with a line feed.

## Repeating the checks

From the repository root, run `cargo test --locked --offline --lib word97::`. The [unit tests](../src/word97/tests.rs) include empty cells, nested rows, formatting overrides during fast saves, unrelated property values, malformed records and budget limits. Follow the [controlled test instructions](accuracy.md#reproduce-the-controlled-checks) to generate the [table and note example](../tests/data/stories.fodt) with Writer. The updated test requires a line break after “South.”

The [installed examples](../tests/fixture.py) include a two-row table with an empty cell. The C program checks the entire result with both library builds. The C++ program searches across the second row ending into the next paragraph.

Microsoft documents the [cell and row markers](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/5b45f0e7-7760-4fdb-af88-0146de2feb4c), [paragraph flags](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/484822ee-a9d9-4af4-8423-29fda67a6a58), [formatting pages](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/34aaeaf3-9578-41af-a3f5-c12f6f66bf1b), [record lengths](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/580510b8-df7a-467e-a51c-0d71eb15c7cd) and [the order of overrides](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/61b635c3-2c44-4155-bf17-fec281b30c71).
