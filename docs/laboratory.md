# Historical Word documents for AcWrd2Tx 0.0.2

We recovered 115 distinct documents and templates from period distributions. They include 11 fast saves and 22 samples supplied with Word for OS/2. The independent reviewer [divided the collection](evaluation.md) before the reader authors examined any of the documents. The numbers below count inputs. A disk label tells us where the sample came from. It cannot establish which program last saved the sample or which words the author intended to keep.

| Source | Ordinary saves | Fast saves | Available for development | Reserved for evaluation |
| --- | ---: | ---: | ---: | ---: |
| Word for Windows 1.x Working Model | 12 | 7 | 14 | 5 |
| Word for OS/2, Tutorial and Samples | 22 | 0 | 14 | 8 |
| Word for Windows 2.x course and other lessons | 50 | 1 | 30 | 21 |
| Word for Windows 2.x tutorials and other publications | 20 | 3 | 19 | 4 |
| Total | 104 | 11 | 77 | 38 |

## What survives on the disks

We inspected the directories of the [1990 Working Model](https://archive.org/details/microsoft-word-for-windows-working-model-1.2m). The Program and Help disks contain 11 documents and eight templates. The Setup disk offered no additional samples. All 19 begin with the four bytes `9B A5 21 00`. The [1992 OS/2 collection](https://archive.org/details/microsoft-word-for-os-2-setup) identifies a separate Tutorial and Samples disk. Its 21 `.DT$` files and one `.DC$` file use Microsoft’s KWAJ compression. After decompression, all 22 start with `9C A5 21 00`. The two products share format revision 33 and some sample text. Their first two bytes differ consistently.

The [disk inventory](../corpus/laboratory.tsv) identifies each sample by its original name, starting byte and size. We read the disk geometry, checked that the two copies of each FAT12 allocation table agreed and followed the entries for each sample. All the samples occupied consecutive 512-byte sectors. On these disk images, the root directory begins at byte 7,680 and the first data sector begins at byte 14,848. That let us request just the sample ranges after reading the disk structure. The columns `raw_bytes` and `raw_sha256` describe the stored range. The columns `bytes` and `sha256` identify the document passed to the reader.

## Word for Windows 2.x

The [lessons inventory](../corpus/laboratory-lessons.tsv) includes 37 files from the exercise disk for the 1993 Swedish textbook [*Word för Windows 2.0 Grundkurs*](https://archive.org/details/Word2ForWinGrundkursFloppy). The other 14 came from [HEAVEN2](https://archive.org/details/HEAVEN2_ZIP), [FONPRT10](https://archive.org/details/FONPRT10_ZIP), [OPTMIZ](https://archive.org/details/OPTMIZ_ZIP) and [UPC12BAW](https://archive.org/details/UPC12BAW_ZIP). The `inner` column names a second ZIP archive inside the first when one was present.

The [tutorials inventory](../corpus/laboratory-tutorials.tsv) adds a [Canadian newsletter](https://archive.org/details/TAXNEWS1_ZIP), the [instructor](https://archive.org/details/INSTRUCT_ZIP) and [self-study](https://archive.org/details/SELFSTUD_ZIP) editions of an Access course, four hardware information sheets ([HP IIP](https://archive.org/details/HP2P_ZIP), [HP tray](https://archive.org/details/HPTRAY_ZIP), [DEC](https://archive.org/details/DEC_ZIP) and [disk drive](https://archive.org/details/FXDISK_ZIP)) and a [business plan](https://archive.org/details/BPMWIN10_ZIP). Two other files in the business package, `INVOICE.DOC` and `VENDOR.DOC`, begin with spaces and lack a Word header. We excluded them. We examined the names and opening bytes of the remaining entries for unexpected Word files. We ran none of the programs or macros in the archives.

All 74 documents and templates start with `DB A5 2D 00`. The Swedish course files carry language code `041D` in hexadecimal. Some exercises include more than one language. That code by itself cannot establish a text’s language, the encoding of every font or the edition of Word used in the classroom. In all three families we initially classified a save as fast when byte 10 had bit `0x04` set. That flag alone cannot tell a reader which edits survived.

### What the Swedish bytes tell us

We counted the bytes in the body of each of the 18 Swedish development files. The four-byte fields at offsets 24 and 52 give the starting position and body length, respectively, with the least significant byte first. Every body contained hexadecimal `E5`. Across the 18 bodies we counted 545 occurrences. Windows-1252 reads that byte as `å`, DOS code page 850 as `Õ` and Mac Roman as `Â`. The six values for `äåöÄÅÖ` in Windows-1252 occurred 1,832 times in total.

ISO 8859-1 agrees on those six letters. One other byte helps distinguish the two readings. In `BOK.DOC`, byte 449 is hexadecimal `96`, immediately after a paragraph break and before a space. Windows-1252 gives an en dash in that position. ISO 8859-1 gives a control character. This supports the Western Windows interpretation for the passage. We have no independent image of the printed page.

### A second edition of the same business plan

The distributor supplied both `BPMWIN10.DOC` and the 44,029-byte plain-text `BIZPLN21.TXT`. The latter has a different edition label, repeated page headings and a different equipment list. We could use the plain text to check passage order. We could not use it to settle every spelling, number or paragraph break.

We kept only the letters A through Z in both cases, converted them to lowercase and divided the plain text into consecutive groups of 20 letters, dropping the last incomplete group. The development reader returned 34,790 bytes with warnings. Its output contained 1,251 of the 1,336 groups. All 1,099 groups that occurred exactly once in each version appeared in the same order. No percentage of characters recovered can be inferred from that test.

## Original applications and other writers

No original Microsoft Word installation was available with established permission to run it here. We created no new files in historical Word. We looked for a license or a usable demonstration before setting up a disposable DOSBox or QEMU system. Access to a download, an uploader’s description or a disk image alone did not establish permission to install an application.

| Environment sought | What we found and what remains missing |
| --- | --- |
| DOS Word 1 through 4 | The [1983 PC World preview](https://archive.org/details/microsoft-word-1_00-pc-world-demo) reportedly [cannot save](https://www.betaarchive.com/database/view_release.php?uuid=934958cc-ef18-4d57-b237-f03a3a81b68b). The [Word 4 demonstration](https://archive.org/details/ms-word40-demodisk) runs a presentation. Its disk directory contained no Word documents. |
| DOS Word 5.5 | The download server still answered for `Wd55_ben.exe`. [Microsoft’s archived offer](https://web.archive.org/web/20000817001221id_/http://officeupdate.microsoft.com/downloadDetails/Wd55ben.htm) describes an upgrade for existing Word 5.0 customers. We had no evidence of a qualifying license. Microsoft describes format compatibility with Word 5.0 but gives no way to identify a 5.5 save by its bytes. |
| DOS Word 6 and Xenix | Internet Archive searches for software titled Microsoft Word with MS-DOS and 6.0, or Word with Xenix, produced no suitable installation. [Microsoft’s conversion advice](https://www.betaarchive.com/wiki/index.php/Microsoft_KB_Archive/113485) distinguishes choosing a 5.x save from using Word 6. A comparison needs both files and a record of each save option. |
| Classic Macintosh | Appendix C of the [1985 manual](https://archive.org/details/MicrosoftWord1.00forMacintosh_1985_Manual) describes a sample folder. The 1.00, 1.05 and 3.01 media listed in the [Macintosh investigation](macintosh.md) offered no separate samples or verified installation grant. A [1995 guide, page 86](https://vintageapple.org/macbooks/pdf/Microsoft_Office_4.2_Macintosh_Survival_Guide_1995.pdf#page=86) distinguishes 5.0 and 5.1 choices. It gives no reliable test for the originating application. |
| Early Windows and OS/2 | The Working Model and OS/2 samples above were separable from the programs. The [German 2.0a](https://archive.org/details/microsoft-word-for-windows-20a-german) and [5¼-inch 2.0](https://archive.org/details/MicrosoftWord2.0forWindows_5.25-1.2mb) catalog entries supply bundled disk archives. We could neither verify installation rights nor request separate document ranges from those listings. |
| Word 6 and 95 | The [NT](https://archive.org/details/ms-word60-nt), [Hebrew](https://archive.org/details/word-6a-hebrew), [Italian](https://archive.org/details/msword6ita), [Windows 95](https://archive.org/details/MicrosoftWordForWIndows95), [Korean](https://archive.org/details/microsoft-word-95-korean) and [French](https://archive.org/details/word_w95_frn) listings did not establish permission to install those editions. We could not produce controlled pairs of regional saves. |

We traced Günter Born’s [*The File Formats Handbook*](https://books.google.com/books/about/The_file_formats_handbook.html?id=lj1RAAAAMAAJ) to a [University of Leeds survey, page 35](https://www.dpconline.org/docs/digital-preservation/member-projects/50-survey-and-assessment-of-sources-of-information-on-file-formats-and-software-documentation/file#page=35). The survey reproduces a Word 4.0 example from chapter 16, figure 16.3. We could not read the individual bytes reliably in that illustration. The [DOS investigation](dos.md) subsequently recovered [chapter 16](https://web.archive.org/web/20170206041048id_/http://msxnet.org:80/word2rtf/formats/ffh-dosword5) through the reference preserved by PRONOM.

We also tried the English Linux builds of [Apache OpenOffice 4.1.15](https://archive.apache.org/dist/openoffice/4.1.15/binaries/en-US/) and [LibreOffice 3.6.7.2](https://downloadarchive.documentfoundation.org/libreoffice/old/3.6.7.2/deb/x86_64/) offline on Debian 13. Both list export filters for Word 6 and 95. OpenOffice exited before its automation connection opened. LibreOffice exited with status 1 before writing a document. Separate profiles and English and UTF-8 locale settings did not resolve either failure. [LibreOffice 4.2.8.2](https://downloadarchive.documentfoundation.org/libreoffice/old/4.2.8.2/deb/x86_64/) lacked a required system library here and its filter registry lists only import for both formats. These trials produced no reference text. The [82 controlled comparisons](accuracy.md) cover modern exports.

A future test with licensed software should record the product build, operating system, locale, font and save options. Preserve the starting text independently. Save a short passage, change one sentence in the middle, then save the same visible text both with and without fast save. Reopen each copy in the original application and record substitutions before comparing bytes. Separate trials for a footnote, a table and a change of script can then isolate each feature. Keep some original texts and their saved documents with the independent reviewer.

## Repeat the checks

On Linux, use Python 3.9 or later, a C compiler, the development files for libmspack, Info-ZIP’s `unzip` and util-linux’s `unshare` with user and network namespaces enabled. Begin in the repository root. Check the source terms before downloading. Keep the samples private and outside the repository. Some ZIP archives include executable software. The tool verifies each archive before selecting members and never runs software from those archives.

The first command builds the OS/2 decompressor in the parent directory. Choose a different output path in both commands if `../laboratory-unpack` already exists. The second downloads missing development examples into `../lab`. It checks each selected range or archive and each unpacked document against the recorded SHA-256 digest. The third repeats the document check without downloading anything.

```sh
cc -std=c11 tools/laboratory_unpack.c -lmspack -o ../laboratory-unpack
python3 tools/laboratory.py ../lab --fetch --unpack ../laboratory-unpack
python3 tools/laboratory.py ../lab
```

The cache uses the document digest followed by `.doc`, even for templates. The folders are `demo`, `os2`, `lesson` and `tutorial` in table order. Only the independent reviewer should add `--set evaluation` to the two Python commands before the reader is frozen. The tool checks existing files, leaves a changed file untouched and reports all failures at the end. Repeat the download command to resume an interrupted transfer.

After building AcWrd2Tx with `cargo build`, the following command also retrieves the plain-text edition and compares the business plan offline. The plain text stays in the `tutorial` folder under its own digest with the extension `.txt`. Omit `--fetch` for later offline checks.

```sh
python3 tools/laboratory.py ../lab --fetch --compare-business-plan target/debug/acwrd2tx
```
