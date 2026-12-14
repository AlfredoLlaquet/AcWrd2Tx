# The public document collection

> This report records version 0.0.1. See the [findings for 0.0.2](collections.md) for the additional evidence and current limits.

The [manifest](../corpus/manifest.csv) identifies 144 distinct files, totaling 17,740,633 bytes. The files came from eight public collections. Some are published historical documents. Others are examples or regression tests. The collection includes 134 apparently unencrypted Word files, four encrypted Word files and six comparison files. A recognized header alone cannot establish that a document is intact or that a particular version of Microsoft Word wrote it.

## Reproduce the collection

Use Python 3.9 or later and its standard library. The library and the command-line reader do not use Python or download anything. The following commands run from the project root. Choose a private cache directory outside the repository. Review the sources and their terms before fetching documents.

```sh
python3 corpus/acquire.py ../samples --fetch --set development
python3 corpus/acquire.py ../samples --set development
```

The first command downloads missing files and checks them. The second runs offline. Each row gives the directory under the cache in `set` and the local filename in `name`. The catalog uses stable local names, even for files that had no extension or a misleading one. The download address preserves the original name. Every file must match its recorded size, SHA-256 digest and format identification. A failed check leaves existing files alone. Press Ctrl+C to stop between downloads. Repeating the command reuses verified files.

Freeze the code and comparison rules before examining the evaluation set. Fetch that set separately, then check the complete collection offline.

```sh
python3 corpus/acquire.py ../samples --fetch --set evaluation
python3 corpus/acquire.py ../samples
```

The full check also looks for related files across the two sets. The catalog check verified all 144 cached files. A separate download check reproduced five entries from five sources, including a member of the ZIP archive. Public addresses can change or disappear. If a download fails, report the missing entry and the number actually tested. A newer file at the same address needs a separate review.

Treat downloaded files as untrusted. Keep the originals read-only when testing. Run readers in an isolated environment with networking disabled. Never run macros, follow links, open attachments or include document text, author fields or local paths in public test logs.

## Sources and rights

The acquisition date was December 13, 2026. The revision field holds a Git commit, an archive digest, an institutional document identifier or a reference to the individual snapshot digest. The project keeps the third-party files and their extracted text out of Git and its distributions. The manifest's `use` field states the project's limited use. The BSD license for AcWrd2Tx does not grant rights to the source documents.

| Source | Count | Set | What the selection covers |
| --- | ---: | --- | --- |
| [Apache POI](https://github.com/apache/poi/tree/ce98c190cdaf7269c5eda20e466af237e3158b06/test-data/document) | 38 | Development | Early Windows, both compound families, notes, tables, fields, edits and encryption |
| [Sembiance](https://sembiance.com/fileFormatSamples/document/wordDoc/) | 34 | Development | Includes [DOS](https://sembiance.com/fileFormatSamples/document/wordDocDOS/), [Macintosh](https://sembiance.com/fileFormatSamples/document/wordMac/), Windows, Japanese variants and misleading extensions |
| [Open Preservation Foundation](https://github.com/openpreserve/format-corpus/tree/366f068cec399d0cdfd61fa473de3ab6dc858098) | 8 | Development | Word samples and non-Word controls with a `.doc` extension |
| [libmwaw](https://sourceforge.net/projects/libmwaw/files/corpus/) | 5 | Development | Five raw Macintosh files from the Word sample ZIP |
| [World Wide Web Consortium](https://www.w3.org/History/1989/proposal.html) | 1 | Development | A 1989 proposal in the Macintosh Word 4 layout, with a separately published HTML version |
| [LibreOffice Writer](https://github.com/LibreOffice/core/tree/16667fe67edeaf4a0390555d7bc12bb22953f07f/sw/qa/extras) | 40 | Evaluation | Selected Word import and export cases, including document templates, complex tables, footnotes, fields and text boxes |
| [World Intellectual Property Organization](https://www.wipo.int/meetings/es/details.jsp?meeting_id=10264) | 13 | Evaluation | Thirteen different documents from the 2006 assemblies, one language per document |
| [International Telecommunication Union](https://www.itu.int/net/wsis/documents/doc_multi.asp?id=2266%7C2267&lang=en) | 5 | Evaluation | Two 2005 Tunis summit texts across five translations |

The Open Preservation Foundation gives CC0 as its default with exceptions. Project licenses for Apache POI and LibreOffice do not establish the rights to each submitted specimen. No blanket redistribution grant was established for Sembiance, libmwaw or the archived W3C document. The World Intellectual Property Organization supplied unmodified originals. See [WIPO's terms](https://www.wipo.int/en/web/terms-of-use/index) for the limits of its open access policy, which postdates these meeting papers. The Executive Secretariat of the World Summit on the Information Society holds the [summit site's copyright](https://www.itu.int/net/wsis/legal_notice.html). AcWrd2Tx attributes both institutional collections here.

For all 86 Git-hosted specimens, the downloaded bytes also matched the blob identifiers in the source listings. The libmwaw ZIP contained 205 entries. The five selected members begin with an identifiable flat Word signature. The remaining 200 began with a BinHex envelope and were left out. A `#member=N` suffix records a zero-based archive index. The downloader checks the whole archive digest before reading any member.

## Keeping the two sets separate

The initial selection produced 146 inputs. The Open Preservation Foundation's `NEWSSLID.DOC` had exactly the same SHA-256 digest as the Sembiance copy. Only one was kept. One LibreOffice candidate, `tdf76349_textboxMargins.doc`, shared unusually many blocks with two Apache POI headers-and-macros examples. The candidate was excluded before evaluation. Shared bytes may reflect a template or formatting defaults. They do not prove that the prose was identical.

Every source collection stayed on one side of the split. Related editions, template variants and translations share a group in the manifest. The [independent probe](../corpus/identify.py) also compares sets of distinct 32-byte blocks aligned to the start of each file. It skips blocks with fewer than eight distinct byte values and blocks found in more than eight files. A pair warrants review if at least twelve blocks match and the matches cover at least half the smaller set. All nine remaining candidate pairs were inside groups on the same side. Reflowed or differently encoded copies can evade that comparison. The source split and the grouping reduce overlap without proving complete independence.

The final split contains 86 development inputs and 58 evaluation inputs. Only the latter were set aside from parser development. The evaluation set consists of 57 later Word files and one Word 6/95 file. The rarer flat formats have no independent holdout in this collection.

## What the headers establish

The [probe](../corpus/identify.py) is separate from the extraction library. It checks flat signatures or locates the root-level `WordDocument` stream using Microsoft's [compound file specification](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/). It reads at most 2 KiB of that stream. Its restricted directory and allocation limits are sufficient for this collection. The probe does not validate the rest of the file.

| Family | Count | Evidence and limits |
| --- | ---: | --- |
| DOS Word | 5 | Shared DOS header plus style-sheet evidence. The exact product releases remain unknown. |
| Classic Macintosh | 14 | One possible Word 1 variant, three Word 3, two Word 4 and eight Word 5 or 5.1 layouts. One Word 3 data fork is inside MacBinary. |
| Early Windows | 3 | One 1.x and two 2.x headers. |
| Word 6/95 | 20 | The first four stream bytes appear as `dca56500` in 11 files, `dca56800` in seven and `97a66500` or `97a66800` in one each. Product names in filenames are unreliable. |
| Word 97 and later | 92 | The effective file revision corresponds to 97 in seven files, 2000 in seven, 2002 in 17, 2003 in 28 and the 2007 binary layout in 33. |
| Encrypted Word | 4 | Only the base header is classified. No password was attempted. |
| Controls | 6 | Four examples cataloged as IBM DisplayWrite or WordPerfect, one ambiguous DOS file and one unrecognized Macintosh candidate. |

For the modern files, the extension can supersede the base version as explained in [MS-DOC §2.5.14](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/fe661052-9c88-4ae1-aec4-44799b2b4777). The [revision table](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/175d2fe1-92dd-45d2-b091-1fe8a0c0d40a) describes the binary structure. The 2007 label refers to that binary revision, never to DOCX. For older files, the evidence includes [PRONOM's Word 6/95 record](https://www.nationalarchives.gov.uk/pronom/fmt/39) and secondary notes on [DOS](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-dos-format/), [early Windows](https://old-file-viewer.bobpritchett.com/docs/microsoft-word-windows2-format/) and [Macintosh](https://old-file-viewer.bobpritchett.com/docs/word-mac-format/). The earliest Macintosh candidate begins with `fe320000` and differs from the [registered signature](https://pronom.nationalarchives.gov.uk/fmt/346). Its page layout supports a tentative identification only.

## International evidence and gaps

The publishers identify 18 non-English files. A separate check for common words and the expected script corroborated each label without using AcWrd2Tx. There are four Arabic, four Chinese, four Russian, three Spanish and three French files. Accounting for parallel translations leaves 15 distinct works across two institutional collections. The shared templates are another reason to avoid treating every download as independent evidence of accuracy.

Eleven additional files have provisional non-English labels based on vocabulary or encoding evidence. They include German, Italian, French, Russian and two Japanese candidates. Such labels may reflect only part of a document, including old content in the underlying bytes. They do not count toward the 15 published works. The Japanese candidates combine Japanese font information with character values consistent with Windows code page 932 despite an English language identifier. The manifest leaves 86 language labels unknown. Script labels identify the principal writing system where there is evidence. The creating product and its locale remain unverified for all 144 documents.

The collectors favored identifiable historical layouts and multilingual primary sources over bulk downloads. [Govdocs1](https://digitalcorpora.org/corpora/file-corpora/files/) reported its metadata service unavailable and distributes mixed collections. The team did not download those archives or obtain proprietary historical software. No Xenix or OS/2 specimen was confirmed. This is a targeted sample. Its size, language distribution and selection method do not support a population-wide accuracy estimate.
