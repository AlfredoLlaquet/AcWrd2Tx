# The public documents added for version 0.0.2

We found **11,090 new files** in nine collections. The most useful find was a Word archive at Digital Corpora that we could read in small sections. It supplied 404 distinct candidates for Word 6 or 95 and 24 for earlier layouts. Four institutions supplied 482 new documents in six languages other than English.

These numbers describe what we acquired on December 14, 2026. A file can have a recognizable Word header even when its text is missing. The [independent evaluation](evaluation.md) explains how we separated documents for research from those for testing. The 200 Macintosh data forks in the [BinHex inventory](../corpus/binhex.tsv) and the original [144 files](corpus.md) are separate from the 11,090.

## What we counted

The [direct download table](../corpus/expanded.tsv) and seven Govdocs1 tables each record one row per source address. The `sha256` column identifies the bytes, so it can also identify the same file at two different addresses. We matched 141 rows to 134 of the original files. After removing those rows and 38 more duplicate copies, the 11,269 records yielded 11,090 distinct new inputs totaling 1,584,770,306 bytes.

| Collection | Source records | Already in 0.0.1 | Other duplicate copies | New files |
| --- | ---: | ---: | ---: | ---: |
| Apache POI | 184 | 39 | 4 | 141 |
| Open Preservation Foundation | 15 | 11 | 0 | 4 |
| LibreOffice Writer | 352 | 40 | 3 | 309 |
| Sembiance | 54 | 38 | 1 | 15 |
| World Intellectual Property Organization | 96 | 13 | 0 | 83 |
| International Telecommunication Union | 148 | 0 | 0 | 148 |
| Convention on Biological Diversity | 235 | 0 | 0 | 235 |
| Japan’s Ministry of Health, Labour and Welfare | 23 | 0 | 0 | 23 |
| Govdocs1 | 10,162 | 0 | 30 | 10,132 |
| **Total** | **11,269** | **141** | **38** | **11,090** |

Of the 10,621 new files from government archives and institutional publications, 10,481 have a header our [independent probe](../corpus/identify.py) associates with a known Word layout. They include 10,053 Word 97 or later files, 404 Word 6 or 95 files, 14 Macintosh files, nine possible DOS files and one early Windows file. In the remaining 140 the probe found 98 unfamiliar revision numbers, 36 compound files it could not inspect fully and six unidentified files. We kept all of them. A public archive establishes where the files came from. It cannot certify which program created each file, whether the text survived or how many files share a template.

We counted the other 469 inputs separately. The `kind` column distinguishes 384 regression specimens, 58 test files with names or paths indicating deliberate stress or previous failures, 19 preservation specimens and eight checks of unusual extensions. An ordinary regression test may also be synthetic or damaged. We did not add any of those 469 to the count of historical publications.

## Which smaller collections we checked

We checked the bytes of **every file** in the three directories named below. The [remaining 213 files](../corpus/expanded-exclusions.tsv) have a separate inventory with the original Git object identifiers and SHA-256 digests. They had no recognizable old Word header. We found 190 ZIP containers, 21 other files including pictures, text and XML, and two DOCX files with encryption information. We did not try to open encrypted material.

| Directory at its original revision | All files | DOC or DOT names | Additional candidates | Remaining files |
| --- | ---: | ---: | ---: | ---: |
| [Apache POI document tests](https://github.com/apache/poi/tree/ce98c190cdaf7269c5eda20e466af237e3158b06/test-data/document) | 317 | 160 | 9 | 148 |
| [Writer binary import](https://github.com/LibreOffice/core/tree/16667fe67edeaf4a0390555d7bc12bb22953f07f/sw/qa/extras/ww8import/data) | 15 | 14 | 1 | 0 |
| [Writer binary export](https://github.com/LibreOffice/core/tree/16667fe67edeaf4a0390555d7bc12bb22953f07f/sw/qa/extras/ww8export/data) | 232 | 167 | 0 | 65 |

The nine extra Apache candidates comprised four DOCM files, four DOTX files and one WRI file. A DOCM named for a Perl example contained a Word 2002 binary header. The extensionless Writer file `tdf110987` did too. Conversely, one Writer DOC contained a ZIP signature. Apache’s `MSWriteOld.wri` passed the probe’s tentative DOS check. Microsoft Write and Word for DOS shared identifying bytes, so we kept the file as a test of that distinction.

We searched the full Apache POI tree and the [Writer test tree](https://github.com/LibreOffice/core/tree/16667fe67edeaf4a0390555d7bc12bb22953f07f/sw/qa) for further DOC and DOT names. All 15 other Apache candidates and 170 other Writer candidates are included. Writer’s tests include 10 in the `ww5` folder, 21 in `ww6` and 74 in `ww8`. A directory name can describe the import filter under test without proving the original product version.

The [Open Preservation Foundation tree](https://github.com/openpreserve/format-corpus/tree/366f068cec399d0cdfd61fa473de3ab6dc858098) supplied 14 DOC files and one Windows Write comparison file. Some DOC files belong to other word processors. We also checked all 23 [Word](https://sembiance.com/fileFormatSamples/document/wordDoc/), 18 [DOS](https://sembiance.com/fileFormatSamples/document/wordDocDOS/) and 13 [Macintosh](https://sembiance.com/fileFormatSamples/document/wordMac/) entries at Sembiance, regardless of extension. Each downloaded Git file matched the object identifier in its source tree.

### Where to look for independent evidence

The [reference index](../corpus/expanded-references.tsv) points to 467 lines naming specimens in upstream tests, 105 paths associated with Writer’s import tests, 15 collection notes and two possible text comparisons. We checked 71 Apache test files and 114 Writer test files for references. The 589 links cover 491 candidate paths. A test may check page layout, metadata or merely whether a document opens. Its existence says nothing by itself about the accuracy of the recovered words.

One example has unusually good evidence. [Apache’s test for issue 47742](https://github.com/apache/poi/blob/ce98c190cdaf7269c5eda20e466af237e3158b06/poi-scratchpad/src/test/java/org/apache/poi/hwpf/usermodel/TestBugs.java#L398-L410) identifies the companion text as a separate UTF-8 save of the Word document. We verified the 1,871-byte text file against its Git object and recorded its digest in the inventory of exclusions. We found no comparable evidence for `SampleDoc.txt` in the tests we checked. Matching base names alone do not establish an independent answer.

## How we acquired Govdocs1 selectively

[Digital Corpora](https://digitalcorpora.org/corpora/file-corpora/files/) reports that its metadata service is down. Its public storage listed no objects under the suggested `000/` directory. It did list 1,000 mixed ZIP archives, ten smaller mixed collections and a [catalog by file type](https://digitalcorpora.s3.amazonaws.com/?list-type=2&prefix=corpora%2Ffiles%2Fgovdocs1%2Fby_type%2F). The published checksums for the mixed ZIPs identify whole archives. We also found a [NIST catalog](https://cfreds.nist.gov/) listing the collection. The catalog by file type made it possible to skip the mixed archives.

The Word archive occupies 17,657,215,491 bytes. We requested the final 8,388,608 bytes to read its directory, which lists 76,616 DOC entries. The directory supplies the individual six-digit file identifiers, locations, lengths and checksums needed to request particular sections. We checked the server’s version identifier, the exact byte ranges and the ZIP checksum of every extracted member. The seven tables identify the archive version and member path after the `#` in each address. Their SHA-256 digests identify the uncompressed documents.

| Download | Additional bytes received | Elapsed transfer time | Members retrieved |
| --- | ---: | ---: | ---: |
| ZIP directory and first ten files | 8,786,225 | 11.302 seconds | 10 |
| First expansion | 121,096,161 | 32.6 seconds | 1,624 |
| Second expansion | 316,404,601 | 201.8 seconds | 8,528 |

The first ten distinct files had two Word 2000, three Word 2002 and five Word 2003 headers. Including the directory request, the trial yielded 0.88 candidates per second. The first 1,634 members included 64 candidates predating Word 97. That justified a wider search. For the first expansion we chose 29 groups of 56 consecutive entries near evenly spaced points in the directory. For the second expansion we divided the directory into 208 intervals and chose the smallest compressed run of 41 consecutive entries in each interval that did not overlap an earlier selection. This favors smaller documents and limits the usefulness of the sample for estimating how often a format occurs.

We received 446,286,987 bytes of the Word archive in all, about 41 members per second during transfers. These figures exclude catalog queries, a 105,000-byte test of the range service on mixed archive 000, separate verification downloads and processing time. Of the 10,132 distinct files, the later Word headers divide into 1,303 for 97, 2,643 for 2000, 2,147 for 2002, 3,261 for 2003 and 210 for the 2007 binary layout. The 404 Word 6 or 95 headers divide into 70 with revision 101 and 334 with revision 104.

The seven source tables are [part 1](../corpus/expanded-govdocs-1.tsv), [part 2](../corpus/expanded-govdocs-2.tsv), [part 3](../corpus/expanded-govdocs-3.tsv), [part 4](../corpus/expanded-govdocs-4.tsv), [part 5](../corpus/expanded-govdocs-5.tsv), [part 6](../corpus/expanded-govdocs-6.tsv) and [part 7](../corpus/expanded-govdocs-7.tsv).

## Which languages we could corroborate

| New documents | Arabic | Chinese | French | Japanese | Russian | Spanish | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WIPO | 10 | 17 | 18 | 0 | 16 | 19 | 80 |
| ITU | 26 | 30 | 30 | 0 | 29 | 29 | 144 |
| CBD | 47 | 47 | 47 | 0 | 47 | 47 | 235 |
| MHLW | 0 | 0 | 0 | 23 | 0 | 0 | 23 |
| **Total** | **83** | **94** | **95** | **23** | **92** | **95** | **482** |

We required the publisher’s language label or a listing in that language, plus at least 15 occurrences of at least five distinct terms from the [published word lists](../corpus/expand.py). The check looks for whole words in Arabic, French, Russian and Spanish and for character sequences in Japanese and Chinese. It examines the original bytes independently of either reader. It tries UTF-16 little-endian at both alignments and a regional encoding. A match can include text left by a previous save. It corroborates language, without establishing the active text or its encoding. Six Arabic labels and one Chinese label failed the check and remain outside the table.

The 482 new files bring the total with corroborated non-English labels to 500 including the original 18. Five languages have evidence from three separate institutions. The 489 new institutional files all have later binary layouts, 135 from the 2000 revision, 144 from 2003 and 210 from the 2007 binary revision. Translations and forms often share content. Collecting 3,000 such files would require further sources with useful differences in layout, language or structure. We found no efficient way to establish their expected text automatically.

We used the [WIPO 2006 assemblies](https://www.wipo.int/meetings/es/details.jsp?meeting_id=10264), the ITU’s preparatory meetings [one](https://www.itu.int/net/wsis/documents/listing.asp?c_event=pc2%7C1&c_type=o%7C&lang=en), [two](https://www.itu.int/net/wsis/documents/listing.asp?c_event=pc2%7C2&c_type=o%7C&lang=en) and [three](https://www.itu.int/net/wsis/documents/listing.asp?c_event=pc2%7C3&c_type=o%7C&lang=en), the first 47 [COP 10 decisions](https://www.cbd.int/decisions/cop?m=cop-10), and Japan’s [employment forms](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/koyou_roudou/roudoukijun/roudoukijunkankei.html) and [research forms](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000051100.html). The direct download table links to the publisher’s corresponding PDF where the listing provided a matching address. These are comparison leads. A PDF may have different pagination, typography or wording.

[Twenty-seven ITU downloads](../corpus/expanded-unavailable.tsv) returned HTTP 503. We recorded the addresses and moved on. The United Nations Economic Commission for Europe’s [2008 archive](https://unece.org/2008-23) and two 2005 pages at the European Parliament ([resolution](https://www.europarl.europa.eu/doceo/document/TA-6-2005-0150_EN.html) and [report](https://www.europarl.europa.eu/doceo/document/A-6-2005-0150_EN.html)) returned HTTP 403. No files from those sites enter our counts.

## How to verify the collection

Keep the original documents and any recovered text private. The source documents retain their own terms. See the [earlier rights notes](corpus.md#sources-and-rights), [Digital Corpora](https://digitalcorpora.org/corpora/file-corpora/files/), [WIPO](https://www.wipo.int/en/web/terms-of-use/index), the [Executive Secretariat of the World Summit on the Information Society](https://www.itu.int/net/wsis/legal_notice.html), the [Secretariat of the Convention on Biological Diversity](https://www.cbd.int/terms) and [Japan’s Ministry of Health, Labour and Welfare](https://www.mhlw.go.jp/chosakuken/index.html). The CBD terms limit downloads to personal, noncommercial use and restrict redistribution and derivative works. These reports publish measurements and references only. The project’s license covers no third-party documents.

Use Python 3.9 or later and allow at least 2 GB of free space for the document cache alone. Review the terms of each source before downloading. In a terminal, change to the repository’s top folder. The first command below downloads one collection into a private folder beside the repository. The second checks those files offline.

```sh
python3 corpus/expand.py ../expanded --source "Apache POI" --fetch
python3 corpus/expand.py ../expanded --source "Apache POI"
```

For another collection, replace `"Apache POI"` with `LibreOffice`, `OPF`, `Sembiance`, `WIPO`, `ITU`, `CBD`, `MHLW` or `Govdocs1`. To check the entire selection, including the archive ranges, use the following commands.

```sh
python3 corpus/expand.py ../expanded --fetch
python3 corpus/expand.py ../expanded
```

Press Ctrl+C to stop. Repeating the command checks and reuses the saved documents. The program writes each verified download under `../expanded/files` using its digest followed by `.doc`, even when the original had a different extension. It never replaces an existing document. If an address now returns different bytes, keep the old copy and investigate the change separately. To repeat a failed download without overwriting a damaged copy, move that copy out of the cache first. The program refuses a whole-archive response to a range request.

The offline check verified 11,224 distinct files from 11,269 records. We replayed all 238 selected ranges locally and repeated the first ten Govdocs1 downloads and one download each from Apache, LibreOffice, the Open Preservation Foundation, Sembiance and the Japanese ministry. All matched. The program does not run document readers. Before testing, follow the [assignment instructions](evaluation.md#how-to-check-the-assignment) and keep reference readers isolated from the network. Never run embedded programs or follow document links.
