# How AcWrd2Tx handles incomplete documents and limited resources

A damaged file can end in the middle of a character, a table or an entire stream. We tested the difference between recoverable text and a document the reader must refuse. In one example we removed half of a supplementary Unicode character. The program had to preserve the rest of the text, identify the problem and insert one visible replacement character. When we cut off the table stream, the program had to return a damaged-document error and produce no text at all.

## Additional checks in 0.0.2

The [layout generator](../tests/layouts.py) builds 40 cases per round, including ordinary and edited Windows and Macintosh saves, SCO Xenix, OS/2, DOS revisions, mixed-width pieces, Japanese and Traditional Chinese characters, a long Macintosh header, tables, two extended Word headers, German style sheets and annotated glossaries. Every case has a predetermined answer. We compare every UTF-8 byte, shorten the original enough to remove required data, then limit output to one byte less than the correct answer. The last two calls must give no text. On Linux the program has a five-second timeout, two seconds of processor time and at most 512 MiB of address space per call.

In each build, 32 rounds produced 1,280 intact, 1,280 shortened and 1,280 output-limited trials. All 7,680 calls across both builds matched the expected results. The fixed seed varies the text while keeping the experiment repeatable. This checks selected reader paths, including failure behavior. It cannot certify every input.

From the repository root, run these commands on Linux.

```sh
cargo build --locked --offline
cargo build --locked --offline --release
python3 tests/layouts.py target/debug/acwrd2tx
python3 tests/layouts.py target/release/acwrd2tx
```

## Measured results for 0.0.1

We ran these checks on Debian 13 for x86-64 with Rust 1.85.1, Python 3.12.16 and GCC 14.2.0. We tested the debug and optimized builds separately. The table gives results **for each build**.

| Check | Result per build |
| --- | --- |
| [Rust integration tests](../tests/limits.rs) | All five passed. |
| Generated Word 2.x for Windows examples | All 4,096 produced the expected text and reported experimental support. |
| Truncated versions of those examples | All 4,096 returned a damaged-document error. |
| Byte strings with an unrecognized signature | All 4,096 returned an unknown-format error. |
| [Command-line checks](../tests/check_cli.py) | All 40 cases passed twice. No process timed out. Both read-only input files retained their bytes and modification times. |
| [C consumer](../tests/consumer.c) | Both static and shared linkage passed with AddressSanitizer and UndefinedBehaviorSanitizer enabled for the C code. |

The three generated groups belong to one of the five Rust integration tests. A fixed sequence starting at `0x71a40123` selected up to 255 symbols per complete example, a cut position for its shortened copy and random bytes following an unknown signature. The input alphabet includes accented letters, quotation marks, tabs, line breaks, table markers and nonbreaking spaces. The test derived the expected characters directly from the selected symbols. It compared two reads of every case, including warnings and errors. That made 12,288 cases and 24,576 extraction calls per build. Some short inputs can repeat. These are generated test cases, separate from the public document collection.

The other four Rust tests checked that input and UTF-8 output fit their exact limits, that smaller budgets stop extraction, and that an error does not affect a subsequent call. They also checked field nesting at 64 and 65 levels, cancellation on the first and third polls, and a second reader finishing while the first waited for a resume signal.

The command-line tests used a [generated Word 97 document](../tests/fixture.py) with physically reordered text, an unused passage and a stored field result. They checked file and pipe input, filenames with spaces or a leading dash, incorrect arguments, misleading extensions, encryption, damaged lengths, truncated sectors and invalid Unicode. Each process had five seconds of elapsed time. On Linux the runner also limited each child to two seconds of processor time and 512 MiB of virtual address space. The tests compared output bytes, status and diagnostics on both runs. No extra files appeared in the working directory.

## What the limits mean

The defaults allow up to 64 MiB of input and 32 MiB of UTF-8 output per document. The reader budgets 384 MiB for cumulative buffer requests and 536,870,912 units of work. The budget counts operations such as reading stream bytes and processing table entries. It does not measure elapsed time. Buffer accounting includes successive output reservations, so a freed buffer does not replenish the budget. The input supplied by the caller, small fixed sets of diagnostics, stack space and allocator overhead are outside that accounting. The budget therefore cannot predict a process's peak memory use.

The Rust and C interfaces allow smaller budgets. In C, zero selects the default for that option. In Rust, a zero limit allows zero units. The reader walks compound-file directories iteratively and keeps at most 64 nested fields. A callback can cancel an extraction or wait for permission to continue. Polls occur during processing, so cancellation is cooperative. A caller that needs a deadline can run the command-line utility in a separate process.

The C tests covered valid and null arguments, ownership, byte counts, output limits, cancellation and result disposal. GCC instrumented the consumer. It did not instrument the Rust library. The test environment prevented LeakSanitizer from inspecting the process, so the four completed runs disabled leak detection. We collected no code-coverage percentage. These checks cover known expectations and a finite sequence of inputs. They cannot establish that every document is handled correctly.

## Reproduce the checks

Run the following commands from the repository root with Rust, a linker and Python 3 installed.

```sh
cargo build --offline --locked
cargo build --offline --locked --release
cargo test --offline --locked --test limits
cargo test --offline --locked --release --test limits
python3 tests/check_cli.py target/debug/acwrd2tx
python3 tests/check_cli.py target/release/acwrd2tx
```

On Windows, append `.exe` to each program path. The Linux address-space and processor limits apply only on Linux. With the Clippy component installed, `cargo clippy --locked --offline --test limits -- -D warnings` checks the Rust test code. This check passed.

The following Linux commands reproduce the additional C checks. They use the libraries in the Cargo build directories.

```sh
set -eu
mkdir -p target/reader-review
python3 tests/fixture.py target/reader-review
for profile in debug release; do
    for linkage in shared static; do
        if [ "$linkage" = shared ]; then
            set -- -L"target/$profile" -lacwrd2tx -Wl,-rpath,"$PWD/target/$profile"
        else
            set -- "target/$profile/libacwrd2tx.a" -lpthread -lm -ldl -lrt -lutil
        fi
        program="target/reader-review/$linkage-$profile"
        gcc -Iinclude -std=c11 -fsanitize=address,undefined -fno-omit-frame-pointer \
            -Wall -Wextra -Werror tests/consumer.c "$@" -o "$program"
        ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1 \
            "$program" target/reader-review/example.doc target/reader-review/expected.txt
    done
done
```
