In this file, the agents must maintain the change history, record the decisions made, keep an up-to-date map of all repository files explaining their purpose, explain the directives to be followed, and document how new decisions translate into new or updated directives and files. This documentation file can grow as much as convenience requires. At the same time, information about old decisions, functionalities, or actions that are no longer applicable and whose interest has become only historic may be erased.

## AcWrd2Tx 0.0.1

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

## History and next steps

The initial commit establishes the BSD 2-Clause license. GitHub now requires immutable releases. Keep work off the default branch until all five distributions, checksums, links, tests and the immutable release are verified for one commit. Only then fast-forward the default branch to that commit. Never move a published tag.

The coordinator integrates local changes and maintains this record. No specialist may start an unattended job or write to GitHub independently. Start with the FreeBSD build and the portable interfaces. Complete the readers, independent comparisons, packaging and documentation before considering publication.

## Repository map

- `LICENSE` grants the BSD 2-Clause license. `bsd-first.svg` is the official CC0 artwork.
- `AGENTS.md` directs maintainers to `BETTER_AGENTS.md`, the project record.
- `Cargo.toml`, `Cargo.lock` and `.gitignore` define the Rust build, locked dependencies and local outputs.
- `src/lib.rs` sets per-document limits and defines results. `src/bytes.rs` checks both byte orders.
- `.github/workflows/freebsd.yml` builds the first portable components and exercises boundaries on FreeBSD 15.1 when this workflow changes.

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
- `README.md` introduces the project and will receive measured results and release links before publication.
- `tests/fixture.py`, `tests/consumer.c` and `tests/installed.sh` compare an independent example against the installed executable, both libraries and the C++ search example. This first set passed in a local Linux staging directory.
- `packaging/stage.sh` lays out Unix binaries and manuals. `packaging/freebsd/build.sh` builds, installs and checks a native FreeBSD package. The next FreeBSD run checks this installation, including the two C linkage choices.
- `tests/international.py` and `tests/data/` hold the independent multilingual checks and source examples. The first combined local Rust test run passed all 50 tests. Additional checks and documentation are in progress.

Native package run [49168998225](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49168998225) tests commit `7c2123e`. Inspect the package job and installation checks. The local build has recovered text from 76 unencrypted development inputs and refused six controls and four encrypted files.

### Native package trials

Run 49168998225 again stopped before FreeBSD booted. The runner recovered from stale Ubuntu package indexes but failed to retrieve the 15.1 disk image. The combined workflow now uses a different provider with documented FreeBSD 15.1 and OpenBSD 8.0 guests. The first job was requested for FreeBSD. The first successful compilation was on Linux. Keep that distinction in public accounts.

The initial reserved set at `7c2123e` returned text from 58 of 58 files. That result measures extraction only. The controlled suite matched all 82 independent originals. Read the outstanding comparisons in `docs/accuracy.md`. The updated DOS reader declines separate note tables because the deletion rules are uncertain. All 51 unit tests and five integration tests pass locally. Check each system's actual install log and retained package next. A successful upload alone does not establish a working installer. No release has been published.

- `.gitattributes` keeps the source and test data consistent across systems.
- `.github/workflows/packages.yml` replaces the initial FreeBSD workflow. It runs the five builders on relevant changes. Documentation by itself does not trigger a build.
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

### Release verification

Run [49171225945](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945) tests commit `375e213dbb78f38289f0f97ecdb510aaef38b516` on the working branch. Check all six build and desktop jobs and the publication job. If the run has stopped, inspect GitHub's existing draft or published release before proceeding. After publication check the six public downloads, immutable flag and tag against that commit. Fast-forward the default branch only after those checks pass. Record the final outcome here.

All seven jobs in run [49171225945](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945) passed. Each of the six installed programs returned the same output for all 79 portable examples. The [publication job](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151263246189) uploaded the five packages and SHA256SUMS, verified the draft and published [v0.0.1](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1). We independently checked GitHub’s immutable flag, source tree, tag, release page and all six public downloads. Each SHA-256 digest matched. Only then did we fast-forward the default branch. Both remote branch tips and the tag resolved to `375e213dbb78f38289f0f97ecdb510aaef38b516` at promotion. The release work is complete. Alfredo subsequently requested additional build instructions and a Contents section. Keep those changes separate from the published version.

### December 14, 2026. AcWrd2Tx 0.0.2 installation tests

[Run 49192197158](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49192197158) builds `9a7af179c3c49079fa46ad36b26b43f18c6e0741`. Check the FreeBSD, OpenBSD, Ubuntu, macOS, Windows x64 and Windows 11 jobs. The publication job must be skipped. This is a preliminary run. Finish the follow-up research, reports, and download guide before building the release.

Run 49192197158 passed all six installation jobs for `9a7af179c3c49079fa46ad36b26b43f18c6e0741`. The publication job was skipped as intended. A subsequent regression check verified the four newly supported German documents and annotated glossaries. Rebuild and verify from the documented final commit before publishing.

### December 14, 2026. AcWrd2Tx 0.0.2 publication

[Run 49193802047](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49193802047) builds `03b783b78f7e54725a306cde1a0c074f327fd8c1`. Check all six installations, then inspect the publication job. Verify the draft, immutable release, tag, six downloads and checksums before advancing the default branch. Never move or replace a published tag or asset.

### December 14, 2026. Verified publication and promotion of 0.0.2

[Run 49193802047](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49193802047) passed all seven jobs. FreeBSD 15.1, OpenBSD 8.0, Ubuntu 24.04, macOS 15, Windows Server 2025 x64 and Windows 11 on Arm agreed on 121 portable cases and 25 historical cases, including four expected refusals. The five build systems passed their installed C and C++ checks. The publication job compared the complete draft with the tested packages, published [v0.0.2](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.2) and verified that GitHub marked the release immutable.

We downloaded all five packages and [SHA256SUMS](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.2/SHA256SUMS) independently through the guide. All six matched GitHub’s digests. The SHA-256 digest of the checksum list was `159ae3df1e8651c4b27ea8df75b58e4370986821d63b727fd15e401b62a8a0a2`. The tagged source matched all 158 files in the tested tree. We checked the files inside the FreeBSD, OpenBSD and Ubuntu packages and tested the Ubuntu download on the [11,619 distinct inputs](https://github.com/AlfredoLlaquet/AcWrd2Tx/blob/v0.0.2/docs/comparison.md). Every output digest, status, length and diagnostic message matched the reviewed build.

Only then did we fast-forward the default branch. The two remote branch tips and the new tag all resolved to `03b783b78f7e54725a306cde1a0c074f327fd8c1`. The published guide matched the reviewed copy. Version 0.0.1 remained immutable at `375e213dbb78f38289f0f97ecdb510aaef38b516` with its original downloads. Publication is complete. The [research register](https://github.com/AlfredoLlaquet/AcWrd2Tx/blob/v0.0.2/docs/investigations.md) identifies the remaining limitations.
