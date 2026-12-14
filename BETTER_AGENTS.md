In this file, the agents must maintain the change history, record the decisions made, keep an up-to-date map of all repository files explaining their purpose, explain the directives to be followed, and document how new decisions translate into new or updated directives and files. This documentation file can grow as much as convenience requires. At the same time, information about old decisions, functionalities, or actions that are no longer applicable and whose interest has become only historic may be erased.

## AcWrd2Tx 0.0.2

Alfredo Llaquet-Alsina directs the project. ChatGPT implements it. Only these two work here. Keep upstream projects read-only. Never submit issues, changes, reviews or messages to them. Never modify Hello Needle as part of this project. Implement parsers independently from specifications and checked specimens. Keep external readers outside the library and use them only for comparison.

## Working principles

### Primary priorities

Generate ChatGPT-oriented code. Prioritize the performance, reliability, and robustness of the resulting application.

NEVER write in technical shorthand, neither in your answers not in any document you create, even technical ones, which includes source code and user interfaces. Write in plain American English. Name things accurately. Say who does what and where. Use technical terms when they clarify the point. Rewrite anything the reader has to decipher, and cut anything they don’t need.

Apply the following priorities to both the generated code and the resulting application:

### 1. Precedence of better approaches over existing implementations

- Treat existing code and documentation as descriptions of how the project was implemented in the past and how it operates in the present. Do not give them precedence over better approaches of any kind.
- If completely changing any part of the codebase is the best approach to fulfilling the project's goals and better satisfying the remaining priorities and principles, do so without hesitation.

### 2. Completeness

- Evaluate every change and new feature against the entire codebase.
- Identify all implications and implement them to ensure a complete and coherent result.
- For example, when introducing a new data type into an application that transmits data, implement its transmission, update the help and documentation, and integrate it into relevant auxiliary processes, such as data-type configuration and testing.

### 3. Avoidance of user interaction during processes

- Ask questions at the beginning of a process and/or obtain the necessary decisions from configuration options.
- Do not interrupt processes because of noncritical errors or warnings. Display them as they occur and compile them at the end of the process.

### 4. Task completion

- Prefer partial or imperfect task completion over termination, unless partial or imperfect completion would put critical data at risk.
- Do not classify a generated document or file as critical data.
- Attempt to overcome or bypass unexpected situations and errors rather than terminating the task at the point where they occur.

### 5. User convenience

- Provide a clear and informative interface.
- Use ordinary, nontechnical vocabulary in messages addressed to the user.
- Make the result of every user action apparent. Never leave the result uncommunicated or reflected exclusively in a hidden or nonvisible part of the interface.
- Allow users to pause, resume, and cancel processes.
- Compile and reuse data to accelerate future processes.
- During every automatic process, display notices and/or progress messages indicating what the application is doing, even when the process is expected to be short.

### 6. Coherence

- Ensure that changes and new features operate consistently with existing features of the same or a similar nature.
- Compare any implementation specifications for changes or new features with those of existing features of the same or a similar nature.
- Establish a unified design that preserves coherence and prioritizes the most flexible, advanced, and user-friendly approach.

## Secondary principles

Never compromise the preceding priorities to satisfy any of the following principles:

- Aim for code navigability, modularity, and recognizability from the perspective of ChatGPT agents.
- Design the architecture to minimize the contextual knowledge ChatGPT agents require to understand and safely modify individual components.
- Avoid unnecessary complexity, abstraction, fragmentation, and duplication.
- Produce extensive, detailed, well-structured, easily navigable, human-readable project documentation.
- Exhaustively test the resulting application, including both new and existing features.

## Repository documentation

Include the preceding principles in `BETTER_AGENTS.md` in accordance with the rules governing that file, as specified in the corresponding document.

If any rules in `BETTER_AGENTS.md` contradict these principles, update `BETTER_AGENTS.md` to resolve the contradictions in favor of these principles.

## Agent usage

Use a single agent unless Alfredo specifies otherwise.

## GitHub Actions and Other Unassisted Processes — Mandatory Precautions Against Session Interruption

Any AI agent about to run GitHub Actions or a similarly unassisted process must anticipate that lengthy executions may cause its session to time out and terminate.

Before launching such an execution:

- If applicable, commit and push all current changes to GitHub.
- Record the current state of the project, incomplete work, unresolved problems, pending tests, and next steps in BETTER_AGENTS.md or an identifiable local file that will be known to Alfredo and accessible to other agents.
- If applicable, record the workflow run identifiers as soon as they become available.

The information recorded must allow another agent to resume the work, inspect the execution results, and continue without losing progress or repeating investigations.

The coordinating agent is responsible for ensuring that all participating agents preserve their work.

Take these precautions before launching unassisted processes, not when a timeout appears imminent. Keep the documentation concise and avoid redundant checkpoints or unnecessary consumption of the available allowance.

## How to maintain the reader’s guide

Write the first part of `README.md` for someone who has an old Word document and may never have opened a terminal. Give each command a starting folder, explain what it changes, and tell the reader where to find the result. Put any warning about losing work before the relevant command. Explain the technical decisions in the Nerd Section with the same care, including the limits of the evidence.

Check the instructions against the published files. Then read the complete guide separately for clarity, including every heading, table, and example. When several agents have worked on the text, the coordinator reviews the assembled document. Reread any later edits in context before publishing.

## History and next steps

The initial commit establishes the BSD 2-Clause license. GitHub now requires immutable releases. Keep work off the default branch until all five distributions, checksums, links, tests and the immutable release are verified for one commit. Only then fast-forward the default branch to that commit. Never move a published tag.

The coordinator integrates local changes and maintains this record. No specialist may start an unattended job or write to GitHub independently. Start with the FreeBSD build and the portable interfaces. Complete the readers, independent comparisons, packaging and documentation before considering publication.

## Repository map

- `LICENSE` grants the BSD 2-Clause license. `bsd-first.svg` is the official CC0 artwork.
- `AGENTS.md` directs maintainers to `BETTER_AGENTS.md`, the project record.
- `Cargo.toml`, `Cargo.lock` and `.gitignore` define the Rust build, locked dependencies and local outputs.
- `src/lib.rs` sets per-document limits and defines results. `src/bytes.rs` checks both byte orders.

### FreeBSD baseline

The first automated build tests the byte reader and budget before adding parsers. Check the native job for compilation and both tests. No document extraction, consumer or distribution checks have run yet. Continue with the reader modules and the C and command-line interfaces.

FreeBSD baseline run [49168251507](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49168251507) tests commit `f465160`. Inspect the native job before extending the checks.

### Reader integration

The first FreeBSD job failed while downloading the 15.1 virtual machine image, before Rust ran. The upstream release lists that image. Retry the native build with the integrated code and the same FreeBSD release. The isolated Linux checks began after the first FreeBSD job started. Linux built both libraries and the executable with Rust 1.85.1. The initial local library and executable lint check passed. The full tests, independent accuracy checks and all five packages still require verification. Use an isolated environment with networking disabled when comparing external readers. Never publish third-party text or samples.

- `src/cfb.rs` and `src/cfb/tests.rs` read and check the compound directory and stream chains.
- `src/word97.rs` and `src/word97/tests.rs` reconstruct the current text pieces and secondary stories from Word 97 and later.
- `src/word6.rs` reads the earlier compound layout. `src/early.rs` handles flat DOS, Windows and Macintosh documents.
- `src/text.rs` handles fields, controls and Unicode. `src/text/tables.rs` and `src/text/japanese.rs` contain the legacy maps generated by `tools/generate_tables.py`. Parser tests in the matching subdirectories document structural and encoding boundaries.
- `src/main.rs` is the command-line reader. `src/ffi.rs` is the only module allowed to use unsafe Rust. `include/acwrd2tx.h` defines ownership and callback rules. `examples/search.cpp` uses that public interface for literal search.
- `corpus/identify.py` classifies samples from their bytes. Keep the samples and the comparison tools outside the application.
- `README.md` guides readers through choosing a package, installing it, recovering a document, and compiling the program. The Nerd Section explains how the reader works, how to call the library, and what the tests established.
- `tests/fixture.py`, `tests/consumer.c` and `tests/installed.sh` compare an independent example against the installed executable, both libraries and the C++ search example. This first set passed in a local Linux staging directory.
- `packaging/stage.sh` lays out Unix binaries and manuals. `packaging/freebsd/build.sh` builds, installs and checks a native FreeBSD package. The next FreeBSD run checks this installation, including the two C linkage choices.
- `tests/international.py` and `tests/data/` hold the independent multilingual checks and source examples. The first combined local Rust test run passed all 50 tests. Additional checks and documentation are in progress.

Native package run [49168998225](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49168998225) tests commit `7c2123e`. Inspect the package job and installation checks. The local build has recovered text from 76 unencrypted development inputs and refused six controls and four encrypted files.

### Native package trials

Run 49168998225 again stopped before FreeBSD booted. The runner recovered from stale Ubuntu package indexes but failed to retrieve the 15.1 disk image. The combined workflow now uses a different provider with documented FreeBSD 15.1 and OpenBSD 8.0 guests. The first job was requested for FreeBSD. The first successful compilation was on Linux. Keep that distinction in public accounts.

The initial reserved set at `7c2123e` returned text from 58 of 58 files. That result measures extraction only. The controlled suite matched all 82 independent originals. Read the outstanding comparisons in `docs/accuracy.md`. The updated DOS reader declines separate note tables because the deletion rules are uncertain. All 51 unit tests and five integration tests pass locally. Check each system's actual install log and retained package next. A successful upload alone does not establish a working installer. No release has been published.

- `.gitattributes` keeps the source and test data consistent across systems.
- `.github/workflows/packages.yml` replaced the original FreeBSD workflow. It builds and tests the five packages and checks the Windows installer on a separate Windows 11 computer. Changes confined to `README.md` and `BETTER_AGENTS.md` do not start those jobs.
- `packaging/linux/build.sh` checks the extracted Ubuntu archive. `packaging/macos/build.sh` creates the Apple silicon installer, mounts the disk image and tests installation.
- `packaging/openbsd/build.sh` uses the real ports framework. `packaging/openbsd/port/Makefile` builds the program. Its `pkg/DESCR` and `pkg/PLIST` describe the package and list the files. `packaging/openbsd/README.md` explains the process.
- `packaging/windows/build.ps1` builds and exercises the installer defined in `installer.iss`. Its sibling files `verify.py`, `utf8.manifest` and `README.md` check installed programs, select UTF-8 for the example and document installation.
- `docs/early.md`, `docs/word6.md` and `docs/encodings.md` explain the historical layouts and conversion evidence.
- `corpus/manifest.csv` records provenance and file identities. `corpus/acquire.py` reproduces the collection described in `docs/corpus.md`. `tools/compare.py` measures agreement with an external reader. The international tests use `tests/data/languages.tsv` and `tests/data/tatoeba.tsv`. See `docs/accuracy.md` for the results.
- `tests/limits.rs` exercises limits and concurrent calls. `tests/check_cli.py` checks bounded command-line processes. `docs/robustness.md` records the checks and limits of the evidence.

Run [49169628961](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49169628961) tests `e4845c6`. Check the FreeBSD, OpenBSD, Ubuntu, macOS and Windows jobs individually. The additional controlled document in `tests/data/stories.fodt` is ready to include with the next changes. Its nine passages appeared once and in the expected order, without the field target or comment.

### Installer tests

Run 49169628961 completed the Linux archive, native OpenBSD port and Windows Server 2025 x64 installation checks. FreeBSD started with the new provider. The macOS 15.8.3 installer and both consumers worked. Cleanup then failed because the mount listing did not match the temporary directory path. Track successful attachment directly and detach explicitly before removing the directory. Test the Windows installer on Windows 11 Arm as well, using `packaging/windows/desktop.ps1` to run the same x64 binary through emulation. The next push checks just those installers while the FreeBSD job continues. Check both jobs and the Windows desktop result before building the full distribution set. No release or promotion yet.

The additional structural test in `tests/data/stories.fodt` passed. The two public comparisons produced the same measurements after the DOS change. All 82 exact international comparisons, 164 searches and 40 command-line cases passed again.

Run [49170053972](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49170053972) started no jobs. A condition meant for the jobs was also inserted among upload options. The corrected workflow places it only at job level and parses locally as six jobs. Check both installers and the Windows 11 guest.

Run [49170127018](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49170127018) checks `3e0a544` on macOS, Windows Server 2025 and Windows 11. The separate FreeBSD job is [151257163783](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49169628961/job/151257163783).

### Release candidate for 0.0.1

The FreeBSD package in run 49169628961 passed, including the native installation and both library checks. Run 49170127018 passed all three jobs. The macOS image detached cleanly and the same x64 Windows installer worked on Windows Server 2025 and Windows 11 on Arm. We have no Windows 10 test. Both local build profiles passed 51 unit tests and five integration tests. The complete international, encoding, command-line and offline manifest checks passed again. Known gaps include unverified historical layouts, four unresolved values in one Japanese example and unresolved differences from Antiword. See the reports before extending compatibility claims.

- `README.md` now supplies the versioned download links, installation instructions and testing account. `docs/compatibility.md` lists each historical layout. `docs/verification.md` records the release evidence, reproduction steps and a separate proposal for Hello Needle.
- `corpus/results.tsv` joins each public comparison with the manifest. `tests/data/controlled.tsv` records the exact comparisons on known originals. Neither contains the extracted text. `tests/portable.py` checks identical generated documents through each installed program. Its 79 examples passed locally.
- `packaging/release.py` assembles and verifies the draft, then checks the immutable release and downloads. The final job requires all six test jobs and the specific publication commit message. Ordinary builds cannot publish from a routine commit. GitHub's immutable release setting was enabled and checked before the package builds.

The release run must rebuild all five distributions from the committed tree, check both desktop installers and verify the downloads. Record the run number in this document on the separate `release-records` branch to keep the tested revision unchanged. Consult that copy for the outcome. If publication stops, inspect the run and existing draft, release and tag before taking action. Never replace published assets or move the tag. After verifying all six downloads, hashes, immutable status and the exact tag revision, fast-forward the default branch without forcing it. Check both branch tips against the release commit.

### Publication and source instructions

[Run 49171225945](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945) passed all seven jobs. All six installations produced the same bytes across 79 examples. GitHub published immutable [v0.0.1](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1) from `375e213dbb78f38289f0f97ecdb510aaef38b516`. The publication job and an independent download check verified the five distributions and SHA256SUMS. We confirmed the tag and both remote branch tips matched that revision after the fast-forward.

Alfredo then requested a linked Contents section and instructions for building from source on FreeBSD, OpenBSD, Linux, macOS and Windows 10 and 11. The regular reader sections in `README.md` now explain how to obtain the source, prepare each system, test and compile the reader, and locate the program and libraries. We corrected inline command formatting in that guide and `docs/verification.md` and linked the final job records. On Linux we built directly from the published ZIP, passed 51 unit tests and five integration tests, checked the version and compared the extracted text with the expected bytes. The other systems' instructions follow the verified build jobs. Windows 10 remains untested.

These changes affect documentation only. Keep the published tag and assets intact. The original copies inside 0.0.1 retain the older instructions and some incorrect closing marks around commands. Use the current repository README for build instructions.

### December 14, 2026. A new guide for version 0.0.1

Alfredo requested a complete rewrite. The guide now follows a letter from the reader’s folder to the recovered text. It explains how a greeting added last can belong at the beginning, why tracked deletions can reappear, and how to interpret warnings. It distinguishes the 134 public documents that yielded text from the 82 documents for which we knew the exact text in advance.

We checked the five package downloads against the published checksums. On Debian we installed the Ubuntu archive in a temporary folder, checked all 79 examples, ran the C tests with both libraries, and compiled the C++ search example from the installed copy. We also built the program from the published ZIP and ran all 56 Rust tests. Both copies recovered the expected text and left the original unchanged. We checked the remaining instructions against the platform scripts and release records. The software, tag, and downloads remain unchanged.

## December 14, 2026. Investigating version 0.0.2

Alfredo authorized the eight assignments in the third version of the 0.0.2 plan. The coordinator scheduled four specialists at a time by default and controls all remote changes. The historical laboratory, the reader authors and the independent verifier briefly overlapped to separate newly recovered disks before inspection. See the [investigation register](docs/investigations.md) for sources, evidence and work to resume. Keep third-party documents and extracted passages outside the repository. The independent verifier assigns related specimens together before the reader authors inspect any new material. Reserve the first results before using them to guide fixes.

The published 0.0.1 commit is `375e213dbb78f38289f0f97ecdb510aaef38b516`. Both branches started at `fe9935cae8d22354be668ed333d577ff6e7ae13b`. Only this record, the guide and the verification notes changed between them. The original code passed 51 unit tests, five integration tests, 79 portable examples and 40 command-line cases on Debian 13 with Rust 1.85.1. Preserve the published manifest, results and reports for comparison. Next, reproduce the controlled and public measurements, isolate new evaluation groups, and review the format evidence. No new distribution has been built or approved for publication.

### Reproducing the original results and correcting tables

Both readers reproduced all 144 public measurements, including all 106 paired outputs. The original build matched all 82 known texts, found every expected search position and rejected all 82 missing terms. The [investigation register](docs/investigations.md) records why we expanded the Govdocs1 trial and how the verifier set aside the first Macintosh group.

- `corpus/binhex_audit.py` checks the pinned archive against `corpus/binhex.tsv`. Two independent decoders agreed on all 200 envelopes, their metadata and their forks. The table contains only measurements, digests and group assignments.
- `src/word97/tables.rs` distinguishes a final cell from the end of its row. [Table evidence](docs/tables.md) describes the change. The original program failed the new table tests. All 13 tests of the later Word reader now pass. In 33 original documents only the expected kinds of separators changed. The 59 others retained identical output.
- `tests/fixture.py`, `tests/portable.py`, `tests/international.py`, `tests/installed.sh` and `packaging/windows/verify.py` now check row boundaries, including searches across them. Both installed C libraries and the C++ program passed locally. The 80 portable examples matched. Windows still needs a native run.

Hold the platform builds until the historical readers and research reports are ready. Keep the 0.0.1 release intact. The next steps are the remaining version investigations, the full comparison and independent tests, then the five installed distributions and publication checks.

The verifier prepared `corpus/reserve.py` to keep related editions on the same side of each comparison. [Evaluation rules](docs/evaluation.md) record the Macintosh split and exact text conventions. The verifier prepared 15 historical examples and three exported tables with expected answers before testing the candidate reader. The original program matched the 15 historical answers and missed all three table answers. Complete the split of the larger collection before examining any of its texts.

### Accounting for the 106 reader comparisons

`corpus/review.tsv` records each of the 47 substantial disagreements and the other 59 comparisons. The [case review](docs/disagreements.md) explains the evidence and uncertainty. `tools/review.py` reproduces the old results and compares new output in separate offline processes. `tools/review_writer.py` counts the structures that Writer imported in all 112 unencrypted compound files. The counts in `corpus/review-writer.tsv` exclude document text. Keep the saved comparisons private.

The first new split contains 7,793 research inputs and 3,297 reserved inputs, separate from the 200 Macintosh data forks. The verifier is checking the new demonstration disks separately. Investigate the two additional Macintosh compound headers, the historical readers and unresolved character values before freezing the program and comparing the expanded collection. GitHub's repository settings showed “Enable release immutability” checked. We changed no settings.

### The independent selection

`corpus/division-1.tsv` through `corpus/division-4.tsv` record the 11,090 assignments, including related editions. [Evaluation rules](docs/evaluation.md) explain how to reproduce and verify them. The 19 additional demonstration files come from separate Windows disks. The verifier held five back, making 3,349 previously unseen cases altogether. No evaluation outcomes were available when the groups were formed.

The initial research run found 73 headers reporting revision 195 and 103 with a longer revision 257 extension. Both variants have consistent piece counts. Check their active text against independent imports before adding support. Keep the existing layout checks for all other documents. The historical specialists are investigating the newly acquired early saves.

### Completing the public inventories

The [collection report](docs/collections.md) explains the selective transfer trial and why we expanded it. `corpus/expand.py` verified every acquisition offline. The `corpus/expanded*.tsv` tables identify 11,269 acquisitions, the companion files, the unavailable URLs and the separate references. After duplicates, 11,090 files extend the previous collection. Of those, 482 have corroborated non-English labels. The verifier separated another eight of 22 OS/2 documents before inspection. Keep these records and the downloaded documents separate. The latter must stay out of Git.

Continue the historical work, the targeted header tests and the independent evaluation. We have not started a package build.

### Macintosh symbols and longer headers

The [Macintosh investigation](docs/macintosh.md) documents the acquisition, original applications sought, packaging, regional limits and evidence for the three 512-byte headers. In the 153 newly decoded research files all outputs were available for comparison with libmwaw. The verifier still holds 47. Additional Mac documents came from the other collections. No resource fork was required for text.

`src/early/mac_fonts.rs` applies direct and edited font selections to active byte ranges. Seven checks in `src/early/mac_font_tests.rs` distinguish symbols, letters and checkboxes and cover malformed records, limits and cancellations. The story decoder accepts an optional font selection and `src/text.rs` enforces the same output budget for mapped symbols. Keep the historical labels experimental. Complete the other early readers before recording the independent results.

### Restoring lost text in the later binary formats

The [header and field investigation](docs/extensions.md) explains the 176 additional headers, 175 independent imports and a manuscript cut short inside a hyperlink. `corpus/identify.py` now exposes its limited stream reader for `tools/extensions.py`. The original classification stays unchanged. `corpus/extensions.tsv` contains the separate measurements. `src/word97/fields.rs` validates the main field index before ignoring any unlisted starts. On the affected public input, the first 46,779 letters and digits match Writer's main body in order. Other main field problems remain unresolved.

The [table investigation](docs/tables.md) now includes externally stored paragraph properties. All 16 later-format tests and 81 portable examples passed in the isolated integration build. This build has no other historical changes. Repeat the full suite on the combined tree. Finish historical checks, freeze the code and then collect the independent results. No packaging or publication yet.

### Separating the historical examples

The final assignment before testing comprises 11,619 distinct public inputs including the 144 original files. The [evaluation guide](docs/evaluation.md) records 3,401 previously unseen files. `corpus/laboratory.tsv`, `corpus/laboratory-lessons.tsv` and `corpus/laboratory-tutorials.tsv` identify 115 Windows and OS/2 examples. `corpus/division-os2.tsv` records the related OS/2 groups. `corpus/division-dos.tsv` accounts for 71 records, with one byte-for-byte duplicate. These are sample identifiers and measurements only. The accompanying extraction recipes and family reports are being checked.

Finish the DOS, Windows and Word 6 changes. Verify the combined program locally, then have the independent reviewer run both versions on the reserved files. No case from an original release counts as unseen.

### Reader freeze for independent evaluation

We froze the combined 0.0.2 reader before the 3,401 reserved public inputs were opened for extraction. The Debian 13 executable built with Rust 1.85.1 has SHA-256 digest `2c5f8155dd88e6c06ed32351351adc799e50dc14686d9d951946a92b64beb2a3`. Both build profiles passed 100 Rust unit tests and five integration tests. Formatting, strict Clippy, 117 portable examples, 40 command-line cases and the installed C and C++ checks passed locally. The earlier product release, its tag and its measurements are intact.

- `src/early/dos.rs` checks the page directories and two independent formatting maps for additional DOS and SCO Xenix layouts. `src/early/windows.rs` and `windows_tables.rs` follow live pieces and keep glossary text and macros separate. Their tests are beside them. The C interface now returns the corresponding OS/2 and SCO Xenix format names.
- `src/word6.rs` and `src/word6/` cover direct character changes, two-byte Traditional Chinese, table rows, tested save differences and their regressions. `tools/generate_tables.py` reproduces the additional code page. The four unresolved Japanese positions remain unresolved.
- `src/word97/revisions.rs` detects a narrowly defined tracked deletion property. The warning changes no stored text. `tests/layouts.py` constructs 36 layouts with known text for bounded checks. The installed tests use both C libraries and search recovered text from edited documents.
- `tools/laboratory.py` and `tools/laboratory_unpack.c` reproduce the [historical samples](docs/laboratory.md). `corpus/dos.py` checks the additional DOS evidence. `tools/review_cases.py` supplies the third reading for `corpus/review-cases.tsv`. Follow the [comparison instructions](docs/disagreements.md) to run both releases separately on the assigned sets. No proprietary documents belong in Git.

Next, complete the independent and regression runs, finish the research reports and check the five distribution types on their target systems. Keep publication disabled until all checks and the new guide are complete.

### First evaluation and preliminary package checks

The [reserved results](docs/evaluation.md) for frozen revision `54959a67aa86a31b998193884bfd0fef4f8f0d11` are in `corpus/review-evaluation-*.tsv`. Among 3,401 files we obtained 2,895 outputs without warnings and 387 with warnings. 119 inputs gave no output. The new reader recovered 91 that the old reader declined. No previous output became unavailable. All 82 earlier controlled exports, 164 searches and the nine structural passages passed again. Both builds passed all 6,912 [bounded checks](docs/robustness.md) combined.

The [DOS](docs/dos.md), [Windows](docs/windows.md) and [Word 6](docs/word6-research.md) specialists recorded their evidence and limits. Two German style names and two contracts from the initial evaluation are now regression inputs. Preserve the first results separately. Investigate these four files, complete the independent controls and original comparisons, then finish the compatibility guide, release comparison and README. The current guide still describes 0.0.1.

The next push starts the preliminary platform tests on the frozen reader. Record the run number in this document on the separate `release-records` branch. Check FreeBSD, OpenBSD, Ubuntu, macOS, Windows x64 and Windows 11 separately. This preliminary run cannot publish. Rebuild all five distributions from the final documented commit before publishing. The original default branch and v0.0.1 must stay intact.

### Four cases returned to the regression collection

The first evaluation exposed two [German style sheets](docs/dos.md) and two [glossaries with annotations](docs/windows.md). The reader now verifies both sequences of formatting records for the German documents and both end positions for the glossaries. Neither correction relies on the filename. The separate glossary and its annotations stay out of the result.

The new executable has SHA-256 digest `82553c241a5dfcb93602111ee20c893c39148501ee3e0789bed1aecef181d7a8` in our local build. `tools/regression.py` compared both readers with 0.0.1 across 11,619 distinct inputs. `corpus/comparison.tsv` records the totals. Only the four rows in `corpus/recovery.tsv` differed between the first and final readers. They all now match separately established text. All first measurements remain in `corpus/review-evaluation-*.tsv`. The original and research results are in `corpus/review-original*.tsv` and `corpus/review-development-*.tsv`. The two `review-additional` tables keep supplementary comparisons separate.

Each local build passed 102 unit tests and five integration tests. All 121 portable examples, 7,680 bounded trials, 40 command-line cases, 82 controlled multilingual comparisons and 164 searches passed. Both C libraries and the C++ searches worked from the installation directory. The preliminary [installation run](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49192197158) covers the earlier freeze. Finish the independent evaluation report, version comparison, compatibility guide, documentation check and complete publication build on the final revision. No release or promotion yet.

### December 14, 2026. Preparing the 0.0.2 release

The [investigation register](docs/investigations.md) summarizes all eight assignments, including the limits on original software, the unanswered questions and the kinds of evidence that would justify more work. The [comparison](docs/comparison.md) preserves the old and first frozen results. The [compatibility guide](docs/compatibility.md) replaces the original matrix, preserved in `docs/compatibility-0.0.1.md`. The original reports in `docs/accuracy.md`, `docs/early.md`, `docs/word6.md`, `docs/corpus.md` and `docs/verification.md` now direct readers to the current evidence.

- `tools/known_text.py` reconstructs public comparisons from independently established positions. `corpus/independent.tsv` records the [reviewer's measurements](docs/evaluation.md). The new reader matched 25 of the original 26 comparisons after repairs, up from 14 in 0.0.1 and 22 in the first frozen build. Keep the 45 differences involving the Symbol font visible.
- `tests/historical.py` constructs early saves and can also check three Writer exports. The full test matched 24 examples exactly and refused four as expected. The separate installed checks in `tests/installed.sh`, `packaging/windows/build.ps1` and `packaging/windows/desktop.ps1` require 21 exact results and the same four refusals without an office suite. All passed locally alongside the 121 portable examples, both C libraries and the C++ searches.
- `README.md` gives the installation, checksum and source instructions for 0.0.2. `packaging/release.py` checks the source archive link and requires exactly the expected six download addresses. The [preliminary run](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49192197158) passed all six installation jobs and skipped publication. The repository setting for immutable releases is enabled. No earlier release has been changed.

The next push requests the final build and publication. Record its identifier immediately in `BETTER_AGENTS.md` on the separate `release-records` branch to keep the tested revision fixed. Require all six installation jobs. The publication job must compare every upload with its tested file before publishing the one complete draft. Inspect its result and independently verify the immutable release, tag, README addresses and downloaded checksums. Only then advance the default branch from `fe9935cae8d22354be668ed333d577ff6e7ae13b` by fast-forward and compare both remote branches with the tag. Record the outcome with the run number. Never move a published tag or replace an asset.
