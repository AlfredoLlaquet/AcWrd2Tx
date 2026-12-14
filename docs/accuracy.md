# How closely does AcWrd2Tx recover the text?

> This report records version 0.0.1. See the [findings for 0.0.2](comparison.md) for the additional evidence and current limits.

We used two different kinds of evidence. For documents we made, we knew the original text before writing any Word files. We could count every difference. For existing public documents, an independent reader gave us a second interpretation. A disagreement between readers often takes more work to explain than a mismatch with a known original.

## Documents with known text

**All 82 controlled documents matched the original UTF-8 bytes**, including paragraph endings. Across 155,558 Unicode code points, the tests found zero missing, extra, substituted or reordered characters. AcWrd2Tx issued no warnings. The C++ search example found the expected first byte position in each document and correctly reported 82 absent terms.

| Source | Word files | Code points | Exact Writer readbacks | Exact AcWrd2Tx outputs |
| --- | ---: | ---: | ---: | ---: |
| Project sentences, a four-paragraph mixed case and a 4,096-paragraph case | 77 | 149,646 | 77 | 77 |
| 69 independent CC0 sentences from Tatoeba, grouped by language | 5 | 5,912 | 5 | 5 |

The [project sentences](../tests/data/languages.tsv) represent 72 named languages in 75 language and script combinations. We tested Serbian in Cyrillic and Latin, Punjabi in Gurmukhi and Shahmukhi, and Chinese with simplified and traditional characters. Each row gives the exact input and search term. The examples test character handling. A short sentence cannot establish compatibility across every historical edition or locale of Word.

| Principal writing systems in the 75 short cases | Exact results |
| --- | ---: |
| Latin, including Catalan, Spanish, Vietnamese and Yoruba | 37/37 |
| Cyrillic | 8/8 |
| Arabic script and Hebrew script | 4/4 and 2/2 |
| Greek, Armenian and Georgian | 1/1 each |
| Simplified Chinese, traditional Chinese, Japanese and Korean | 1/1 each |
| Devanagari | 3/3 |
| Bengali, Gurmukhi, Gujarati, Tamil, Telugu, Kannada, Malayalam and Sinhala | 1/1 each |
| Thai, Lao, Khmer, Myanmar, Ethiopic and Tibetan | 1/1 each |

The two mixed cases tested text that crossed paragraph and script boundaries. They included Arabic and Hebrew alongside Latin letters, digits and punctuation, a search string spanning a tab, a nonbreaking space, direction marks and a zero-width non-joiner. The tests distinguish a precomposed accented letter from a letter followed by a combining mark. They also cover characters represented by UTF-16 surrogate pairs. The reader preserved the stored logical order. We did not test page composition, vertical layout or conversion from legacy visual order.

The [test program](../tests/international.py) prepared flat OpenDocument XML and a separate UTF-8 text file before opening Writer. Each paragraph contributed one line feed, including the last paragraph. A tab contributed one tab character. We did not trim, case-fold, normalize or substitute characters. We compared the entire result both with Writer's own readback and with the original. The original, independent of both programs, determined the expected bytes. Writer's readback checked for changes during export and import.

We used LibreOfficeDev 26.8.0.0.alpha0, build `2c87e51eeaa2b413ff4ae097b2705eea1995d8e5`, on Debian 13 for x86-64 with the C.UTF-8 locale and default fonts. Writer calls the export filter “MS Word 97”. The [header probe](../corpus/identify.py) identified **the Word 2002 binary revision in all 82 exports**. These are modern Unicode exports. We did not have historical localized Word installations. Evidence about older encodings comes from [mapping checks](encodings.md), [earlier compound files](word6.md) and [flat formats](early.md).

### A separate test of secondary text

Writer exported one more [project document](../tests/data/stories.fodt) with two table cells, a hyperlink, a comment, two kinds of note, a header, a footer and a text box. We reopened the binary in Writer and checked the corresponding XML elements to establish which features survived export. AcWrd2Tx returned all nine expected passages once, in the specified order. Tabs separated the table cells and a line feed preserved a manual break. The hyperlink label appeared, while its destination and the comment did not. We made no exact claim about padding between these regions. This structural test is separate from the 82 byte comparisons.

### Reproduce the controlled checks

These optional tests use Python 3.9 or later, Linux user and network namespaces, LibreOffice Writer and a C++17 compiler. The library itself requires none of those programs at runtime. Run the following in the repository root, using fresh directories for the generated documents.

```sh
cargo build --release --locked --offline
c++ -std=c++17 -Iinclude examples/search.cpp -Ltarget/release -lacwrd2tx \
    -Wl,-rpath,"$PWD/target/release" -o target/release/search
python3 tests/international.py ../controlled/writer
python3 tests/international.py ../controlled/regions --stories
```

For the independent texts we used the December 12, 2026 [Tatoeba CC0 exports](https://downloads.tatoeba.org/exports/per_language/). The [selection table](../tests/data/tatoeba.tsv) records the original compressed hashes, sentence identifiers in order and the SHA-256 digest of each expected UTF-8 passage. The selection includes two Arabic, five Catalan, 23 Hebrew, two Japanese and 37 Spanish sentences. Each sentence occupies one paragraph. The source archives change over time, so the script verifies the selected text separately and stops if a sentence disappears or changes.

```sh
mkdir -p ../controlled/external
for code in ara cat heb jpn spa
do
    name="${code}_sentences_CC0.tsv.bz2"
    curl -fsSL --max-time 30 --max-filesize 500000 \
        "https://downloads.tatoeba.org/exports/per_language/$code/$name" \
        -o "../controlled/external/$name"
done
python3 tests/international.py ../controlled/tatoeba-writer --tatoeba ../controlled/external
```

Each byte comparison leaves the originals, binary files, reference output, Writer version and `results.tsv` in the selected directory. The table gives per-document hashes, lengths, language, script, exit code and comparison results. To test a different library build against the same exports, repeat the corresponding Python command with `--reuse`. The program checks the earlier binary hashes before testing. Regenerating a document can change metadata even if the text is identical.

## Public documents and an independent reader

We tested the [public collection](corpus.md) with AcWrd2Tx and Debian's separate Antiword 0.37-17 executable. We did not use Antiword to write the parsers. Its defaults favor a readable rendering, whereas AcWrd2Tx preserves structural separators. No original Word installation was available to settle all disagreements.

The first independent evaluation used reader commit `7c2123e`. We tested 57 held-out documents and then included one binary template, with the same results for the first 57. We kept both runs separate from the 86 inputs used during implementation. Every input had the same SHA-256 digest after testing as before.

| Result | Development inputs | Held-out inputs |
| --- | ---: | ---: |
| Inputs | 86 | 58 |
| AcWrd2Tx returned text without warnings | 39 | 58 |
| AcWrd2Tx returned text with warnings | 37 | 0 |
| AcWrd2Tx reported encrypted data | 4 | 0 |
| AcWrd2Tx declined comparison files | 6 | 0 |
| Both readers returned text | 53 | 53 |
| Byte-for-byte identical | 0 | 0 |
| Only Antiword's initial line feed differed | 4 | 2 |
| Other differences confined to spacing | 15 | 10 |
| Other differences in content or order | 34 | 41 |
| No paired output | 33 | 5 |

The last five rows partition the inputs by agreement. The spacing category compares the remaining characters in order after removing ASCII spaces, tabs, carriage returns and line feeds. We retained the original differences and counted no spacing exception as an exact match.

We examined the 75 content discrepancies further. In 40 cases Antiword emitted more vertical bars, often outlining tables. In 15 cases the ordered sequence of letters and digits was identical. Another 11 contained Antiword's nonempty sequence within the sequence returned by AcWrd2Tx. In two cases the converse was true. In 47 cases neither sequence contained the other. The bar count overlaps these groups. These diagnostics ignore punctuation and combining marks, so they cannot measure accuracy.

The following examples use the first ten digits of the SHA-256 values in the [manifest](../corpus/manifest.csv).

- `5b085e66ba` declares 34 main-text positions. AcWrd2Tx returned 34 characters. Antiword returned 1,462, including 40 vertical bars. Measuring the longer output as more complete would reward table decoration.
- `98b991a18d` declares 22 main-text positions and 101 positions for headers and footers. AcWrd2Tx returned 80 characters, including the shorter reader's sequence of letters and digits. Antiword returned 25 characters. Header text explains why body-only comparisons need care.
- `9c2ffbdbbd` contains runs marked with a Cyrillic font despite an English document language. We observed Cyrillic letters in AcWrd2Tx where Antiword returned accented Latin characters. The [font checks](word6.md) support the Cyrillic interpretation.
- `d0784b9313` yielded four reported replacement characters. The stored values have no verified interpretation. In the two Japanese specimens, many characters Antiword emitted as Unicode numbers instead correspond to Japanese code-page values. We retain the warnings about this inference.
- In `f7345cb4a1`, letter counts differ substantially in capitalization. AcWrd2Tx preserved 368 more nonbreaking hyphens while Antiword returned 368 more ordinary hyphens. We did not erase either difference.

We did not establish a correct transcription for every public file. A successful exit confirms that the reader completed extraction under its stated rules. It cannot certify completeness, the intended visual reading order, every code-page choice or how Word would display a tracked deletion.

### Results by format and language

Each row counts returned text, not an independently proven transcript. A zero in the evaluation column means that collection lacked the format. The [corpus report](corpus.md) identifies source collections, confidence and missing product information.

| Binary layout | Development, clean | Development, with warnings | Evaluation, clean |
| --- | ---: | ---: | ---: |
| DOS | 0 | 5 | 0 |
| Classic Macintosh | 0 | 14 | 0 |
| Windows 1.x or 2.x | 0 | 3 | 0 |
| Word 6/95 | 6 | 13 | 1 |
| Word 97 | 5 | 0 | 2 |
| Word 2000 | 6 | 0 | 1 |
| Word 2002 | 10 | 0 | 7 |
| Word 2003 | 3 | 2 | 23 |
| Word 2007 binary | 9 | 0 | 24 |

All 18 publisher-identified non-English documents in the evaluation set returned text without warnings. Four each used Arabic, Chinese and Russian, and three each used Spanish and French. The 18 files represent 15 works because the collection includes translations. Three English and 37 unclassified evaluation files also returned text without warnings.

The development set had 11 provisional non-English identifications. Three Russian and one French file returned text without warnings. Three more French files, two Japanese files, one German and one Italian file returned text with warnings. Six English files returned text without warnings and 20 with warnings. Of 49 unclassified files, 29 returned text without warnings, ten with warnings, four were encrypted and six were comparison files. The original product and locale remain unknown for all 144 public inputs.

### Reproduce the public comparison

Prepare and verify the [sample cache](corpus.md) first. Use Linux with Bubblewrap, `unshare`, a UTF-8 locale and Antiword installed separately. We used the [Debian x86-64 package](https://deb.debian.org/debian/pool/main/a/antiword/antiword_0.37-17_amd64.deb) with SHA-256 digest `35118eebdbeca5484603785133cf6975a64a1c83b30d15e1466324b198458d18`. Its binary and mapping files can also be supplied with `--antiword` and `--maps`. The [comparison program](../tools/compare.py) does not install or download a reader.

```sh
python3 tools/compare.py ../samples/development ../controlled/development.tsv
python3 tools/compare.py ../samples/evaluation ../controlled/evaluation.tsv
```

Each reader sees a single read-only document, its executable and runtime files in an isolated filesystem without network access. The program limits each process to five CPU seconds, eight elapsed seconds, 768 MiB of virtual memory and 32 MiB of output. Antiword runs with `-w 0 -m UTF-8.txt` to avoid width-based wrapping and request UTF-8. Output tables contain hashes, status codes, agreement categories, character counts and diagnostics. Join them to the manifest on `sha256` for the format and source breakdown. No source text is logged or distributed.
