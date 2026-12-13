# AcWrd2Tx — Ancient Word 2 Text

Created and directed by **Alfredo Llaquet-Alsina**. Implemented by **ChatGPT**.

You find a letter you wrote thirty years ago in Microsoft Word. The computer you wrote it on is long gone, but you still have the document.

With one command, AcWrd2Tx can recover the words of the letter and save them in a separate plain text file. You can open that copy in a text editor, search it, or copy passages into a new document. AcWrd2Tx opens the original only to read it.

You don’t need Microsoft Word or any other office suite. Programmers can use the AcWrd2Tx library to read old Word files in their own applications.

<table>
  <tr>
    <td width="128" valign="middle">
      <a href="https://github.com/AlfredoLlaquet/bsd-first">
        <img src="./bsd-first.svg" alt="BSD first. Seven arrows point outward from a multicolored circle." width="128">
      </a>
    </td>
    <td valign="middle">FreeBSD is our starting point. We keep the code that reads a document separate from the tools each operating system uses to install the program. That lets us use the same reader on FreeBSD, OpenBSD, Linux, macOS, and Windows.</td>
  </tr>
</table>

## Contents

- [What you can recover](#what-you-can-recover)
- [Choose a download](#choose-a-download)
- [Check the download](#check-the-download)
- [Install the reader](#install-the-reader)
  - [Install on FreeBSD](#install-on-freebsd)
  - [Install on OpenBSD](#install-on-openbsd)
  - [Install on Ubuntu](#install-on-ubuntu)
  - [Install on macOS](#install-on-macos)
  - [Install on Windows](#install-on-windows)
- [Recover a document](#recover-a-document)
  - [When something goes wrong](#when-something-goes-wrong)
- [Build from source](#build-from-source)
  - [Prepare FreeBSD](#prepare-freebsd)
  - [Prepare OpenBSD](#prepare-openbsd)
  - [Prepare Linux](#prepare-linux)
  - [Prepare macOS](#prepare-macos)
  - [Compile on BSD, Linux, or macOS](#compile-on-bsd-linux-or-macos)
  - [Compile on Windows 10 or 11](#compile-on-windows-10-or-11)
- [About the Author](#about-the-author)
- [Nerd Section](#nerd-section)
  - [How Word can put the first sentence last](#how-word-can-put-the-first-sentence-last)
  - [How the reader finds the text](#how-the-reader-finds-the-text)
  - [How the reader recognizes a character](#how-the-reader-recognizes-a-character)
  - [Using the command in another program](#using-the-command-in-another-program)
  - [Where to find the libraries](#where-to-find-the-libraries)
  - [Calling the library](#calling-the-library)
  - [How we tested version 0.0.1](#how-we-tested-version-001)
    - [Which old documents we could read](#which-old-documents-we-could-read)
    - [How we checked every character](#how-we-checked-every-character)
    - [Where Antiword and AcWrd2Tx disagreed](#where-antiword-and-acwrd2tx-disagreed)
    - [How the reader handles damaged files](#how-the-reader-handles-damaged-files)
    - [How we tested the packages](#how-we-tested-the-packages)

## What you can recover

We’ve tested AcWrd2Tx most thoroughly with `.doc` files saved in the Word 97–2003 format. Later versions of Word could also save documents in that format. AcWrd2Tx looks inside the file to find out how Word stored the text, so a missing or misleading filename extension needn’t stop you from trying. A Word template or backup can work too, provided it contains a document in a format the reader recognizes.

We’ve also recovered text from some Word 6 and Word 95 documents and from earlier versions of Word for Windows, DOS, and Macintosh. **Support for those older formats is experimental.** Check names, accents, and the order of the paragraphs carefully. The [compatibility guide](docs/compatibility.md) lists the versions we’ve tried and the parts of each document we could read.

Expect paragraphs, line breaks, and tabs. In many documents you’ll also find notes, headers, footers, and the contents of text boxes after the main text. A table may look like a series of words separated by tabs. Pictures, fonts, and page layout won’t appear in a plain text file.

AcWrd2Tx can’t open encrypted documents or read `.docx`, Rich Text Format, PDF, Microsoft Write, Microsoft Works, or WordPerfect files. Renaming one of them to end in `.doc` won’t convert it. The reader never follows links, opens objects embedded in the document, or runs the little programs Word calls macros.

**Read the recovered text before sharing it.** Word can keep a sentence you deleted while tracking changes. It can also hide text from view. Both kinds of writing may turn up in your copy.

## Choose a download

Find your operating system in the table and check which processor you have. The names `amd64`, `x86_64`, and `x64` all refer to the same family of 64-bit processors made by Intel, AMD, and others.

On FreeBSD, OpenBSD, or Ubuntu, open **Terminal** from your applications menu. A terminal is a window where you can type commands. Type `uname -m` and press Enter. Compare the answer with the entry for your system.

| Operating system | How to check your computer | Download version 0.0.1 |
| --- | --- | --- |
| FreeBSD 15.1 | Look for `amd64`. | [FreeBSD package](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg) |
| OpenBSD 8.0 | Look for `amd64`. | [OpenBSD package](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz) |
| Ubuntu 24.04 | Look for `x86_64`. | [Ubuntu archive](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-Ubuntu-24.04-x86_64.tar.gz) |
| macOS 15 | Open **Apple menu → About This Mac**. Look for an Apple chip. | [Mac disk image](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-macOS-15-arm64.dmg) |
| Windows 10 or 11 | Open **Settings → System → About**. Look under **System type** for an x64-based processor and 64-bit Windows. | [Windows installer](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/acwrd2tx-0.0.1-Windows-10-11-x64.exe) |

Each package includes the program, instructions, the [license](LICENSE), and [the libraries and an example](#where-to-find-the-libraries) for programmers. If your system isn’t listed or you prefer to compile the program yourself, see [Build from source](#build-from-source).

We tested the Windows installer on Windows Server 2025 with an x64 processor and on Windows 11 with an Arm processor. On Arm, Windows translates the x64 instructions as the program runs. **We haven’t tested Windows 10 or the x64 edition of Windows 11.**

## Check the download

Download [SHA256SUMS](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/download/v0.0.1/SHA256SUMS) from the [release page](https://github.com/AlfredoLlaquet/AcWrd2Tx/releases/tag/v0.0.1) and open it in a text editor. Each line gives a number followed by a filename. That number, called a SHA-256 checksum, lets you check whether the file you received matches the one we published.

Open a command window in the folder where you saved the package. Press Enter after each command. Later, use these same steps to work in the folder containing your Word document.

- **FreeBSD, OpenBSD, Ubuntu, and macOS.** Open **Terminal** from your applications menu. On a Mac, you’ll find it under **Applications → Utilities**. If the download is in the Downloads folder in your home directory, type `cd "$HOME/Downloads"` and press Enter. Otherwise, type `cd` followed by a space and the full path to the folder in quotation marks. Type `ls` to see the filenames.
- **Windows.** In File Explorer, open the folder, click the address bar, type `cmd`, and press Enter. In the Command Prompt window that opens, type `dir /b` to see the complete filenames.

Run the command for your system. If your browser changed the name of the download, use the name you see in the folder here and in the installation commands. Put quotation marks around any filename that contains spaces.

| System | Command |
| --- | --- |
| FreeBSD | `sha256 -q acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg` |
| OpenBSD | `sha256 -q acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz` |
| Ubuntu | `sha256sum acwrd2tx-0.0.1-Ubuntu-24.04-x86_64.tar.gz` |
| macOS | `shasum -a 256 acwrd2tx-0.0.1-macOS-15-arm64.dmg` |
| Windows | `certutil -hashfile acwrd2tx-0.0.1-Windows-10-11-x64.exe SHA256` |

Compare all 64 characters of the result with the number beside your package in `SHA256SUMS`. Uppercase and lowercase letters count as the same letter. **If the numbers differ, leave the package unopened.** Check that you chose the right line, then download the package again.

## Install the reader

Start in the folder where you checked the download. Follow the instructions for your system, one command at a time. Stop if a command fails. When the version check prints `acwrd2tx 0.0.1`, you’re ready to [recover a document](#recover-a-document).

### Install on FreeBSD

To install the package, use the administrator account, called `root` on FreeBSD. If you normally use `su` to switch to that account, enter `su` in the terminal and supply the root password when prompted. As root, run the following command and confirm the installation.

```sh
pkg add ./acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg
```

If you used `su`, type `exit` to return to your account. Check that you can run the program.

```sh
/usr/local/bin/acwrd2tx --version
```

### Install on OpenBSD

We built the package with the [OpenBSD ports system](packaging/openbsd/README.md). OpenBSD did not sign the package. The option `-D unsigned` lets the package manager install this local copy. Use it only after checking the download.

The first command copies the package under the shorter name that the package manager expects. If you’re asked to overwrite an existing copy, answer `n` and move the download to an empty folder before trying again. The second command uses `doas` to install the copy with administrator privileges. If you don’t use `doas`, run the second command as root without the word `doas`. Return to your regular account for the version check.

```sh
cp -i acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz acwrd2tx-0.0.1.tgz
doas pkg_add -D unsigned ./acwrd2tx-0.0.1.tgz
/usr/local/bin/acwrd2tx --version
```

### Install on Ubuntu

These commands install the program for your account in a folder under your home directory. If the second command says the folder already exists, the archive will stay unopened. Check the version of the copy you have before deciding what to keep.

```sh
mkdir -p "$HOME/.local"
mkdir "$HOME/.local/acwrd2tx-0.0.1" && tar -xzf acwrd2tx-0.0.1-Ubuntu-24.04-x86_64.tar.gz --strip-components=1 -C "$HOME/.local/acwrd2tx-0.0.1"
```

Use the full path below. The same command will work the next time you open a terminal.

```sh
"$HOME/.local/acwrd2tx-0.0.1/bin/acwrd2tx" --version
```

### Install on macOS

The Mac installer has no publisher signature. Apple hasn’t checked it through its notarization service. If macOS prevents installation, you can [build the program from source](#build-from-source).

In Finder, open the downloaded `.dmg` file. Open the `.pkg` installer inside it and follow the instructions.

After installation, eject the AcWrd2Tx disk image in Finder. Open Terminal and check the installed program.

```sh
/usr/local/bin/acwrd2tx --version
```

### Install on Windows

The Windows installer has no publisher signature. If Windows prevents installation, you can [build the program from source](#build-from-source).

Run the downloaded `.exe` installer. It suggests `%LOCALAPPDATA%\Programs\AcWrd2Tx`, a folder in your Windows account. If you choose a different folder, use it in place of `%LOCALAPPDATA%\Programs\AcWrd2Tx` in every Windows example below.

The **AcWrd2Tx instructions** entry in the Start menu opens the Windows guide. To run the reader, open **Command Prompt**. The installer doesn’t add its folder to the list of places Windows looks for commands, so give Windows the full path to the program.

```bat
"%LOCALAPPDATA%\Programs\AcWrd2Tx\bin\acwrd2tx.exe" --version
```

## Recover a document

For your first attempt, make a new folder and put a copy of the Word document in it. [Open a command window in that folder](#check-the-download). On Windows, use **Command Prompt** for these examples.

Suppose the document is called `Letter.doc`. Replace that name in the command for your system with the actual filename, including its extension. Keep the quotation marks, especially if the name contains spaces.

**Choose a new name for the text.** In these examples, `>` sends the recovered words to a file named `Recovered letter.txt`. If a file by that name already exists, the program that runs your commands can erase its contents before AcWrd2Tx even opens the letter. Pick a different name on the right of `>` if necessary. Never put the Word document’s name on both sides.

**FreeBSD, OpenBSD, and macOS**

```sh
/usr/local/bin/acwrd2tx "Letter.doc" > "Recovered letter.txt"
```

**Ubuntu**

```sh
"$HOME/.local/acwrd2tx-0.0.1/bin/acwrd2tx" "Letter.doc" > "Recovered letter.txt"
```

**Windows**

```bat
"%LOCALAPPDATA%\Programs\AcWrd2Tx\bin\acwrd2tx.exe" "Letter.doc" > "Recovered letter.txt"
```

When the command finishes, check the window for warnings or errors. A successful run can return you to the prompt without printing a single word. Open `Recovered letter.txt` in a text editor. You’ll find it in the same folder as `Letter.doc`. Warnings stay in the command window. If the editor asks how to read the characters, choose **UTF-8**.

To read the letter on the screen without saving a file, leave out `> "Recovered letter.txt"`.

### When something goes wrong

| What you see | What to check |
| --- | --- |
| The computer can’t find the program. | Run the version check in the installation instructions for your system. Make sure the path matches the folder where you installed AcWrd2Tx. |
| AcWrd2Tx can’t open the document. | Check the folder and the complete filename with `ls` or `dir /b`. For a name that begins with a dash, put `--` before the filename, as in `-- "-Letter.doc"`. |
| The text file is empty. | Read the message in the command window. The program that runs your commands can create an empty file before the reader reports an error. Check that the document uses a supported format and that you can write to the folder. |
| You see a warning or a question mark inside a diamond. | A warning means the reader recovered text but you should check the result. The diamond can mark an unreadable character. Keep the original. Compare names, amounts, and other important passages with another copy if you have one. A missing accent alone can keep a search from finding a surname. |
| The reader reports a size limit. | This version reads up to 64 MiB (67,108,864 bytes) and produces up to 32 MiB (33,554,432 bytes) of text per document. If a word processor can open the original, save shorter sections as separate Word 97–2003 documents and try those. |

## Build from source

Compiling AcWrd2Tx turns the source code into a working program and two libraries on your computer. You need the Rust compiler, version 1.80 or later, and Cargo, the tool that comes with Rust and runs the build and tests. Each operating system also supplies tools that connect the compiled program to the system.

Download the [source ZIP for version 0.0.1](https://github.com/AlfredoLlaquet/AcWrd2Tx/archive/refs/tags/v0.0.1.zip). **Keep this page open.** The ZIP includes the older README that shipped with the release.

Choose an empty folder so you won’t overwrite any work from an earlier build. Extract the archive there.

- **FreeBSD, OpenBSD, and Linux.** In your file manager, select the ZIP file and choose the option to extract it. If you use the command line and have `unzip` installed, put the ZIP in the empty folder, [open a terminal there](#check-the-download), and run `unzip AcWrd2Tx-0.0.1.zip`. Substitute the actual filename if your browser renamed the ZIP.
- **macOS.** Move the ZIP into the empty folder and double-click it in Finder.
- **Windows.** Right-click the ZIP in File Explorer, select **Extract All**, and choose the empty folder as the destination.

Find the folder named `AcWrd2Tx-0.0.1` that contains `Cargo.toml`, `Cargo.lock`, and the `src` folder. This is the **source folder**. Follow the instructions for your system below. Install any missing tools first. Use your regular account to build the program. Once the tools are installed, you can build and run the tests without an Internet connection.

### Prepare FreeBSD

A standard FreeBSD 15.1 installation includes the system compiler. In a terminal, `cc --version` should print its version. Switch to the administrator account as described in [Install on FreeBSD](#install-on-freebsd) and install Rust.

```sh
pkg install rust
```

If you used `su`, type `exit`. Continue with [Compile on BSD, Linux, or macOS](#compile-on-bsd-linux-or-macos).

### Prepare OpenBSD

On OpenBSD 8.0, open a terminal and check that `cc --version` prints a compiler version. If the compiler is missing, use the [OpenBSD installation guide](https://www.openbsd.org/faq/faq4.html) to add the set of compiler tools called `comp80.tgz` before continuing. With the compiler in place, install Rust.

```sh
doas pkg_add rust
```

If you don’t use `doas`, run `pkg_add rust` as root. As your regular account, continue with [Compile on BSD, Linux, or macOS](#compile-on-bsd-linux-or-macos). You’ll need the extra instructions for the [OpenBSD ports system](packaging/openbsd/README.md) only if you want to make an installable package.

### Prepare Linux

On Ubuntu or Debian, open a terminal. The following commands use `sudo` to request administrator privileges, refresh the list of available packages, and install the compiler tools and the download program `curl`.

```sh
sudo apt update
sudo apt install build-essential curl
```

On other Linux distributions, use your package manager to install a C compiler such as GCC or Clang, the development files for the C library, and `curl`.

Run `rustc --version`. If Rust is missing or older than 1.80, use the [Rust installer](https://rust-lang.org/tools/install/). The following command downloads and starts the installer. Choose the standard installation and reopen the terminal.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Continue with [Compile on BSD, Linux, or macOS](#compile-on-bsd-linux-or-macos).

### Prepare macOS

Open **Applications → Utilities → Terminal** and run the following command. If macOS offers to install Apple’s Command Line Tools, accept the offer and wait for installation to finish.

```sh
xcode-select --install
```

Once Apple’s tools are installed, type `rustc --version`. If Rust is missing or older than 1.80, run the following command from the [Rust installation guide](https://rust-lang.org/tools/install/). Choose the standard installation, then quit and reopen Terminal.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### Compile on BSD, Linux, or macOS

The steps below work on FreeBSD, OpenBSD, Linux, and macOS. Open a terminal and use `cd` to go to the source folder. For instance, if you extracted the ZIP into an empty folder named `Word` in your home directory, type `cd "$HOME/Word/AcWrd2Tx-0.0.1"`. Adjust the path to match the folder you chose. Check that `ls` lists `Cargo.toml` before you continue.

Enter the commands one at a time. The first two show the versions of Rust and Cargo. If either command is missing, reopen the terminal after installation and return to the source folder. Check both versions again. Once Rust and Cargo are available, run the tests and look for `0 failed` in each group of results. Stop if a test fails. The last two commands build the program and ask it to identify itself.

```sh
rustc --version
cargo --version
cargo test --locked --offline
cargo build --release --locked --offline
./target/release/acwrd2tx --version
```

If you see `acwrd2tx 0.0.1`, you can run the program from the source folder without installing it. Type `echo "$HOME"` to see your home folder. Put a copy of `Letter.doc` there. The following command saves the text beside the letter. **Choose a different output name if `Recovered letter.txt` already exists.**

```sh
./target/release/acwrd2tx "$HOME/Letter.doc" > "$HOME/Recovered letter.txt"
```

Open `Recovered letter.txt` in your home folder with a text editor. Check the terminal for [warnings or errors](#when-something-goes-wrong).

### Compile on Windows 10 or 11

These steps build the x64 program. We used Microsoft’s x64 compiler tools on Windows Server 2025. The [installation tests](#how-we-tested-the-packages) explain which desktop versions we could check.

1. Install [Microsoft’s C++ Build Tools](https://learn.microsoft.com/en-us/windows/dev-environment/rust/setup). Choose **Desktop development with C++** and include the x64 compiler and the Windows Software Development Kit (SDK). Skip this step if you already have those tools.
2. Run the [Rust installer for Windows](https://rust-lang.org/tools/install/). Choose the x64 download and the default installation for Microsoft’s compiler tools.
3. In File Explorer, open the source folder containing `Cargo.toml`. Type `cmd` in the address bar and press Enter. Command Prompt will open in that folder.
4. Enter the commands below one at a time. Check that Rust is at least 1.80. The `set` command tells Rust to include the Microsoft libraries the program needs to run. This setting lasts only for this window. Look for `0 failed` in each group of test results. Stop if a command or test fails.

```bat
rustc --version
cargo --version
set "RUSTFLAGS=-C target-feature=+crt-static"
cargo test --locked --offline --target x86_64-pc-windows-msvc
cargo build --release --locked --offline --target x86_64-pc-windows-msvc
target\x86_64-pc-windows-msvc\release\acwrd2tx.exe --version
```

The last command should print `acwrd2tx 0.0.1`. In the same window, type `echo %USERPROFILE%` to see your Windows account folder. If you put a copy of `Letter.doc` there, the command below saves the text beside it. **Choose a different output name if `Recovered letter.txt` already exists.**

```bat
target\x86_64-pc-windows-msvc\release\acwrd2tx.exe "%USERPROFILE%\Letter.doc" > "%USERPROFILE%\Recovered letter.txt"
```

Open `Recovered letter.txt` in your Windows account folder with a text editor. Check the Command Prompt window for [warnings or errors](#when-something-goes-wrong). You can keep running `acwrd2tx.exe` from the source folder without installing it.

## About the Author

Alfredo Llaquet-Alsina is a BSD enthusiast and a writer. His literary work is freely available at [www.TheCrumbs.org](https://www.thecrumbs.org/).

## Nerd Section

### How Word can put the first sentence last

Suppose you write a letter, save it, and then add “Dear Mary” at the top. With a feature called *Fast Save*, Word could leave the letter where it was and write “Dear Mary” near the end of the file. It would also record that the new words belonged at the beginning. A sentence you cut from the letter might still be sitting among the other bytes.

A program that simply copied every stretch of printable text could put the greeting after the signature and resurrect the very sentence you’d had the good sense to delete.

AcWrd2Tx reads the instructions Word left for putting the letter back together. In formats that use a *piece table*, each entry identifies a stretch of text, tells us where to find it in the file, and gives it a place in the document. The reader visits the pieces in document order. It skips abandoned text that the table no longer mentions.

That explains the privacy warning. A deletion recorded with **Track Changes** may still have a place in the document. Word can use formatting to hide it. AcWrd2Tx doesn’t decide whether to accept the change, so the words can appear in the text you recover.

### How the reader finds the text

An old `.doc` can hold several named collections of bytes, called *streams*. Think of each as a file inside the document. The [code that opens these documents](src/cfb.rs) checks which blocks belong to each stream and whether their addresses and lengths fit inside the file. The [reader](src/lib.rs) looks for a stream named `WordDocument`. Its first few bytes tell us which set of rules to try.

- [Word 97 and later](src/word97.rs) can keep the piece table in a separate stream named `0Table` or `1Table`. The document tells the reader which one to use. We followed Microsoft’s [Word binary format specification](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-doc/) and [compound file specification](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/).
- [Word 6 and Word 95](docs/word6.md) can use the same kind of container while arranging the text and tables differently inside it. Applying the Word 97 rules would send the reader to the wrong addresses.
- [Early Windows, DOS, and Macintosh files](docs/early.md) have their own ways of recording where the text starts and ends. Even the order of the bytes matters. Some Macintosh files store the number 256 as `01 00` in hexadecimal. A Windows reader using the opposite byte order would read those same bytes as 1. One Word 3 document arrived in MacBinary, a format that bundles the document with other Mac resources. AcWrd2Tx recognizes that particular layout, reads the document, and ignores the other resources.

Word 97 and later divide the writing into parts called *stories*. AcWrd2Tx returns the main text first, followed by footnotes, headers and footers, endnotes, text boxes, and text boxes in headers. A footnote may therefore appear several pages’ worth of text after the sentence it explains. The reader skips the separate collection of comments.

The reader puts a line break at the end of each paragraph and preserves manual line breaks. A table cell boundary usually becomes a tab.

A Word *field* can hold both an instruction and the result Word last displayed. For a hyperlink, the reader keeps the displayed words and skips the instruction containing the address. It never recalculates a field, so the result can be out of date. The earliest DOS and Macintosh readers don’t interpret field instructions.

### How the reader recognizes a character

The same number can stand for three different characters. A byte with the hexadecimal value `80` means `Ç` in the DOS character table numbered 437, `Ä` in Mac Roman, and `€` in Windows-1252. These tables are called *code pages*. The language of the computer you use today tells us little about the computer that saved your document.

To choose a table for an older file, AcWrd2Tx looks for a code page number, a language setting, or even a change of font. One [document from the Word 6 era](docs/word6.md) identified its language as US English. The font specified a Cyrillic character set. Using the character table specified by the font gave us 1,952 Cyrillic characters. When the evidence is less clear, AcWrd2Tx may warn you about the choice it made or decline to read the document.

Word 97 and later can mix two ways of storing characters in a single sentence. One uses a byte per character and a set of rules specific to Word. The other uses UTF-16, in which a character can take one or two 16-bit values. The reader can even join the two halves of one character split between adjacent UTF-16 pieces.

AcWrd2Tx converts the text to UTF-8, a way to represent Unicode characters in one to four bytes each. The reader preserves case, accents, punctuation, and the order in which the document records the characters. For example, `é` can be stored as one character or as an `e` followed by a separate accent. They look alike. A program searching for the exact bytes of one spelling can miss the other. If you want searches to find both spellings, have the search program convert the query and a copy of the text to the same Unicode form before comparing them. The [character conversion guide](docs/encodings.md) explains the rules for each format, including warnings about older ways of storing Arabic and Hebrew.

### Using the command in another program

Antiword is another program that reads old Word files. We wrote AcWrd2Tx from scratch to take over one of its jobs, extracting plain text. AcWrd2Tx accepts different commands and leaves out Antiword’s printing and formatting options. We plan to use the AcWrd2Tx library so that [Hello Needle](https://github.com/AlfredoLlaquet/helloneedle) can search old Word documents. The [proposal for Hello Needle](docs/verification.md#separate-work-for-hello-needle) explains what remains to be done.

The [command](src/main.rs) reads one document at a time. It writes the recovered text to standard output, the channel that `>` sends to a file. It writes warnings and errors to a separate channel, standard error. Your program can keep the text and show a warning without inserting the warning into the document.

In the examples below, replace `acwrd2tx` with the path to the program from your [installation instructions](#install-the-reader). Open a terminal or Windows Command Prompt in the folder containing the document. The examples use `Letter.doc` except for the one that shows how to open a file named `-Letter.doc`.

| Command | What it does |
| --- | --- |
| `acwrd2tx --help` | Lists the options and the numbers the program returns to its caller. |
| `acwrd2tx --version` | Prints the installed version. |
| `acwrd2tx - < "Letter.doc"` | The dash tells AcWrd2Tx to read from a channel called standard input. The `<` sign sends the bytes of `Letter.doc` through that channel. Another program can supply the bytes directly. |
| `acwrd2tx -- "-Letter.doc"` | Treats `-Letter.doc` as a filename even though it begins with a dash. |
| `acwrd2tx --max-input 1048576 --max-output 524288 "Letter.doc"` | Allows up to 1,048,576 bytes of input and 524,288 bytes of UTF-8 output. These options can lower the built-in limits. |

When the command finishes, it returns a number called an *exit status*. The C library uses the same numbers to report the outcome of an extraction. **Use the text for a search only when the reader returns 0 or 1.** If the reader couldn’t open a letter, a search program has no way of knowing whether the letter mentions Mary.

| Number | Meaning |
| --- | --- |
| 0 | The reader returned text without warnings. |
| 1 | The reader returned text with warnings. Keep the text and show the warnings. |
| 2 | The command received an invalid argument, couldn’t read the document, or couldn’t write the text. In the C library, 2 means an invalid argument. |
| 3 | The reader couldn’t identify the format or doesn’t support it. |
| 4 | The document appears to be damaged. |
| 5 | The reader detected encryption. It cannot accept a password. |
| 6 | The document exceeded a limit on size, memory, or work. |
| 7 | The calling program canceled the operation through the library. The command has no cancellation option. |
| 8 | The reader encountered an internal error. |

### Where to find the libraries

A **static library** lets you include the reader in your own executable when you build it. A **shared library** lets your program load a separate copy when it runs. The [C header](include/acwrd2tx.h) tells a C or C++ compiler which functions are available and what information to pass to each one. We distribute the code under the [BSD 2-Clause license](LICENSE).

| System | Static library | Shared library |
| --- | --- | --- |
| FreeBSD and Linux | `libacwrd2tx.a` | `libacwrd2tx.so` |
| OpenBSD | `libacwrd2tx.a` | The package installs `libacwrd2tx.so.0.0`. Cargo produces `libacwrd2tx.so`. |
| macOS | `libacwrd2tx.a` | `libacwrd2tx.dylib` |
| Windows | `acwrd2tx.lib` | `acwrd2tx.dll` |

If you installed a package, use the following locations. On Windows the paths assume you accepted the installer’s choice of folder.

| System | Where the installer puts the libraries and `acwrd2tx.h` | Where to find the C++ search example |
| --- | --- | --- |
| FreeBSD, OpenBSD, and macOS | The libraries go in `/usr/local/lib` and the header in `/usr/local/include`. | `/usr/local/share/doc/acwrd2tx/examples/search.cpp` |
| Ubuntu | Look in the `lib` and `include` folders under `$HOME/.local/acwrd2tx-0.0.1`. | `$HOME/.local/acwrd2tx-0.0.1/share/doc/acwrd2tx/examples/search.cpp` |
| Windows | Under `%LOCALAPPDATA%\Programs\AcWrd2Tx`, look in `lib` for the static library, `bin` for the shared library, and `include` for the header. | `%LOCALAPPDATA%\Programs\AcWrd2Tx\examples\search.cpp` |

On Windows, the `lib` folder also contains `acwrd2tx.dll.lib`. Give that file to Microsoft’s linker when you want your program to load `acwrd2tx.dll` at run time. The [Windows guide](packaging/windows/README.md) explains which system libraries to include if you choose the static library instead.

If you built the program yourself, Cargo put the libraries beside the executable in `target/release` on FreeBSD, OpenBSD, Linux, and macOS or `target\x86_64-pc-windows-msvc\release` on Windows. The source folder contains `include/acwrd2tx.h` and `examples/search.cpp`.

### Calling the library

The [reader](src/lib.rs) uses only Rust’s standard library. That keeps the build independent of third-party packages. Rust can check that the reader stays within the bytes it has been given. It can’t check whether a C program supplied a valid address in the first place. We confined the code that must trust the caller to the [C interface](src/ffi.rs).

A Rust program can call `extract` with the bytes of a document. On success it receives a `Document` containing the format, the text, and any warnings. Use `extract_with` to set smaller limits or to supply a function that can interrupt the work. Start with `Limits::default()`. In Rust, a limit of zero allows zero units. In C, zero selects the default for that option. Neither interface lets a caller raise the built-in limits.

You can follow the steps below in the [C test program](tests/consumer.c) and the [C++ search example](examples/search.cpp).

1. Read the document into memory. For the default settings, pass `NULL` for the options. To change a setting, start with `acwrd2tx_options options = {0};` in C and fill in the fields you need.
2. Call `acwrd2tx_extract` with the address of the bytes, their length, the options pointer, and the address of a separate variable where the library can store a pointer to the result. Keep the input and options readable and unchanged until the call returns.
3. Check the [number the function returned](#using-the-command-in-another-program). For 0 or 1, `acwrd2tx_format` identifies the family of Word formats. Read the text with `acwrd2tx_text` and its length with `acwrd2tx_text_size`.
4. Check for warnings and errors with `acwrd2tx_message` and `acwrd2tx_message_size`. The library separates messages with line breaks. Both `acwrd2tx_text_size` and `acwrd2tx_message_size` count UTF-8 bytes. Neither the text nor the messages end with the extra zero byte that C string functions expect.
5. The library owns the text and messages. Copy anything you want to keep. Call `acwrd2tx_free` once on the result, even after an error, using the same library that supplied it. It accepts `NULL`. Afterward, the addresses you obtained from that result are no longer valid.

To let someone pause or cancel text recovery, put a function pointer in the `cancelled` field of `acwrd2tx_options`. The library periodically calls that function on the same thread that requested the text, passing it the `context` value you supplied. The function can wait for a signal to resume, return zero to continue, or return a nonzero value to cancel and discard the unfinished result. It must return normally. Catch any C++ exceptions inside the function. Other threads can keep reading documents while one call waits.

The C++ example looks for an exact sequence of UTF-8 bytes and reports where the first match begins, counting from zero. In `Café tomorrow`, the `t` begins at byte 6, even though only five characters precede it. The `é` takes two bytes. The search example has its own exit statuses. It returns 0 for a match, 1 if it found no match, and 2 if it couldn’t perform the search. A 1 from AcWrd2Tx itself means it recovered text with warnings.

For a working example on Ubuntu, use the [installed package](#install-on-ubuntu) and the C++ compiler included in [the Linux build tools](#prepare-linux). Put a copy of `Letter.doc` in a new folder and open a terminal there. The first line names the installation folder. The `c++` command continues onto the next line, so copy both lines, including the backslash. It creates a program named `search-letter` that knows where to find the installed shared library. The last line runs the search.

```sh
prefix="$HOME/.local/acwrd2tx-0.0.1"
c++ -std=c++17 -I"$prefix/include" "$prefix/share/doc/acwrd2tx/examples/search.cpp" \
    -L"$prefix/lib" -Wl,-rpath,"$prefix/lib" -lacwrd2tx -o search-letter
./search-letter "Letter.doc" "Café"
```

If the document begins with `Café`, you’ll see `Found at byte 0.` If the document contains only `café` with a lowercase `c`, you’ll see `No match.` Replace `Café` with any word or phrase you want to find.

### How we tested version 0.0.1

We wanted to answer three different questions. Can the reader make sense of files that people actually saved? When we know every character in advance, how much comes back? What does the program do when a document ends halfway through a word or a table?

#### Which old documents we could read

We collected 146 publicly available files. Two collections contained an identical file, so we kept one copy. We left out another document because parts of it closely resembled parts of two files in a different collection. The three may have shared a template.

We divided the remaining 144 files into two groups, keeping whole collections, related versions, and translations together. We set aside 58 files to find out how the reader would do on documents we had never used to improve it.

| When we used the files | Sources | Files |
| --- | --- | ---: |
| While writing the reader | Apache POI (38), Sembiance (34), Open Preservation Foundation (8), libmwaw (5), and the World Wide Web Consortium (1) | 86 |
| When we evaluated the reader | LibreOffice Writer (40), the World Intellectual Property Organization (13), and the International Telecommunication Union (5) | 58 |

Of the first 86 files, 39 yielded text without warnings and 37 with warnings. AcWrd2Tx recognized four encrypted documents. It declined to read the other six files. The collections identified four of those as IBM DisplayWrite or WordPerfect documents. We couldn’t establish the format of the other two.

We tried 57 of the files we had set aside, then repeated the test with a Word template added. The results for the first 57 stayed the same. All 58 yielded text without warnings. Only one used a Word 6 or Word 95 format. None came from the earliest DOS, Windows, or Macintosh families.

In all, **AcWrd2Tx returned text from 134 unencrypted Word documents**, 97 without warnings and 37 with warnings. That tells us the reader could open those documents. To find out whether a particular name or footnote survived, we’d need a copy of the original text to compare it with.

A [separate program](corpus/identify.py) examined the information Word recorded inside each file. The version numbers in the table identify the **file format**. A document can use the Word 97 format even if someone saved it years later. We couldn’t establish which program originally wrote each file.

| Format | Documents that yielded text | What we learned |
| --- | ---: | --- |
| Word for DOS | 5 | Three files used an identifier shared by several early releases. Two came from the 5.0–5.4 family. We couldn’t verify Word 1 for DOS. |
| Classic Macintosh | 14 | We found one possible Word 1.x document, three Word 3 documents, two Word 4 documents, and eight in a format shared by Word 5 and 5.1. |
| Early Windows | 3 | One used the Word 1.x format and two used Word 2.0. All three were ordinary saves. |
| Word 6 and 95 | 20 | The files included Macintosh and Japanese examples. Thirteen produced warnings. |
| Word 97, 2000, and 2002 | 31 | Seven used the Word 97 format, seven used Word 2000, and 17 used Word 2002. All yielded text without warnings. |
| Word 2003 | 28 | Two documents used unusual variations that produced warnings. |
| Later saves in the Word 2007 binary format | 33 | All returned text without warnings. These were old-style binary documents, distinct from `.docx` files. |

All 22 early DOS, Macintosh, and Windows files came with warnings. We couldn’t verify a genuine backup, a Word document from Xenix, or one from OS/2. Word 5.5 and 6 for DOS remain unsupported. The [compatibility guide](docs/compatibility.md) gives the evidence for each version. To repeat the tests, see the [collection notes](docs/corpus.md), [list of sources and file checksums](corpus/manifest.csv), and [individual results](corpus/results.tsv). We provide the information needed to identify each document and leave the documents with their publishers.

An unusual opportunity to check the order of the words came from the World Wide Web Consortium. It publishes the 1989 proposal for the World Wide Web both as a [Word 4 document for the Macintosh](https://www.w3.org/History/1989/proposal) and as a [human transcription](https://www.w3.org/History/1989/proposal.html). Word had scattered the text across 202 pieces. We compared words and punctuation in order, ignoring spacing. We found 5,649 matches among 5,834 items in the recovered text and 5,857 in the transcription. The transcription adds an introduction. The Word document includes footnotes and headings that repeat at the top of the page. Our [comparison of the two editions](docs/early.md#independent-comparison-with-the-web-proposal) accounts for those differences.

#### How we checked every character

For most public documents, we had no independent copy of the text. So we designed [a second test](tests/international.py). We wrote down the text first, then used LibreOffice Writer to save it in Word format. We asked both Writer and AcWrd2Tx to read the resulting documents. Comparing each program’s answer with the text we started with let us check whether Writer itself had changed anything in the process.

We made 75 short documents covering 72 languages. Serbian appears in both Latin and Cyrillic, Punjabi in Gurmukhi and Shahmukhi, and Chinese in simplified and traditional characters. Two more documents mixed languages and scripts. We made the last five from [69 sentences](tests/data/tatoeba.tsv) that contributors to Tatoeba had placed in the public domain through the CC0 dedication.

The [examples](tests/data/languages.tsv) include Catalan middle dots, Vietnamese accents, Japanese and Korean text, and Arabic and Hebrew alongside Latin letters, numbers, and punctuation. We checked the order in which the characters were stored. We didn’t try to reproduce vertical writing or rearrange older text saved in the order it appeared on the printed page.

We expected one line break at the end of each paragraph, including the last. A tab had to remain a tab. Spaces, capitalization, and the original way of writing each accent had to survive. **Both programs reproduced the text of all 82 documents byte for byte in UTF-8.** AcWrd2Tx issued no warnings. In each document the C++ example found the first occurrence of a phrase at the expected byte and correctly reported that a second phrase was absent.

Unicode assigns a number, called a *code point*, to each letter, mark, or other symbol it defines. We compared 155,558 code points in all. One long document accounted for 147,456 of them. Its 4,096 numbered paragraphs repeated the word for “book” in several languages. That document tested whether characters stayed in order over a long stretch of text. The short examples gave us most of the variety.

We used [one more document](tests/data/stories.fodt) to check where text from different parts of a page ended up. All nine passages appeared once and in the expected order. A tab separated two table cells. The words of a hyperlink survived. Its address and a comment stayed out. This test checked the placement of the passages without requiring an exact amount of space between them.

Writer calls its export option “MS Word 97,” but **all 82 documents used the Word 2002 binary format**. We had no historical editions of Word in those languages to test. In the public collection, the World Intellectual Property Organization and the International Telecommunication Union identified 18 non-English documents representing 15 distinct works. Four each were in Arabic, Chinese, and Russian, and three each in French and Spanish. We kept 11 tentative language identifications out of that count.

To check the older character tables separately, we compared 8,184 entries across 33 single-byte tables with Microsoft’s and Apple’s published mappings. All matched, including 128 positions with no assigned character. All 7,915 assigned values in Microsoft’s Japanese code page 932 also matched. Choosing the right table for a particular file is harder. In one Japanese document the same code, `0x20A5`, appeared four times. We still don’t know which character the author meant. AcWrd2Tx warned us and inserted a replacement character at each position. The reader can handle Chinese and Korean in Unicode, but it can’t yet decode the older character sets for those languages.

The [accuracy report](docs/accuracy.md) explains how to repeat the comparisons. The [results for each document](tests/data/controlled.tsv) include the language, writing system, length, and outcome of each search.

#### Where Antiword and AcWrd2Tx disagreed

We used [a comparison program](tools/compare.py) to run AcWrd2Tx and a separate copy of Antiword 0.37-17 on the public collection. Both programs returned text for 106 files. None of those pairs matched byte for byte.

- In six pairs the only difference was an extra line break at the beginning of Antiword’s output.
- In another 25 pairs the characters matched in order after we removed ordinary spaces, tabs, and line endings from both copies.
- In the remaining 75 pairs the content or order differed. Antiword produced more vertical bars in 40 of those cases, often to draw tables. In one file, Word recorded 34 positions for the main text. AcWrd2Tx returned 34 characters. Antiword returned 1,462, including 40 vertical bars.

We also compared just the letters and digits in those 75 pairs. In 15 pairs they matched. In 11, AcWrd2Tx’s output contained Antiword’s entire sequence of letters and digits. In two, Antiword’s output contained AcWrd2Tx’s entire sequence. In the remaining 47, neither sequence contained the other. That last comparison throws away punctuation and some accents. It helped us locate differences, but it can’t tell us which reader was right. The [examples in the report](docs/accuracy.md#public-documents-and-an-independent-reader) show how we investigated differences involving headers, Cyrillic letters, and Japanese text.

#### How the reader handles damaged files

We ran 51 tests of individual parts of the Rust code and five tests of how those parts work together. We repeated them with the build used for debugging and with the optimized build intended for distribution. All passed.

One [test](tests/limits.rs) generated 4,096 Word 2 for Windows examples from a known set of characters. We removed the end of each document to make 4,096 damaged copies. We also generated 4,096 sequences of bytes that didn’t start like any recognized document. The reader recovered the expected text from every complete example, identified every shortened copy as damaged, and rejected every unrecognized sequence. We ran all 12,288 cases twice with each build and got the same answers both times.

The [command-line tests](tests/check_cli.py) included encrypted files, incomplete characters, and damaged links between blocks of data. We ran 40 cases twice per build, allowing each process five seconds to finish. No process timed out. We marked two input files as read-only and checked their contents and modification times after the tests. Both remained unchanged. We also checked that a paused reader could wait while a second reader finished and that cancellation discarded the unfinished result.

A small file can still make a reader do a great deal of work. Besides limiting the input to 64 MiB and the text to 32 MiB, AcWrd2Tx keeps two counts for each document.

- It adds up requests for space to hold data as it works. The limit is 384 MiB. Freeing a buffer doesn’t erase the earlier request from the count. You can’t use this number to predict how much memory the program will need at any one time.
- It counts work such as reading bytes from streams and processing table entries. The limit is 536,870,912 units of work. How long that takes depends on the computer.

We also tested a field containing another field, which in turn contained another, and so on. The reader returned the expected text with 64 levels. At 65, it reported that it had reached a limit and returned no text.

We used AddressSanitizer and UndefinedBehaviorSanitizer to check the C program that called each library. These tools can catch errors such as reading past the end of a block of memory. They found no such errors in the C program. They didn’t check the Rust library itself. Our test environment prevented a third tool, LeakSanitizer, from checking whether the program left memory allocated after it had finished using it. The [robustness report](docs/robustness.md) gives the exact limits, commands, and results. Other forms of damage may still expose problems we haven’t seen.

#### How we tested the packages

FreeBSD was the first system we designed for and the first one we asked GitHub to build on. Twice, the download of the FreeBSD virtual machine failed before the system could start. In the meantime, we completed the first successful compilation on Linux. We switched to another provider of virtual machines and built the packages inside FreeBSD 15.1 and OpenBSD 8.0.

| System | What we installed and checked |
| --- | --- |
| [FreeBSD 15.1](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262252234) | We installed the native package in a fresh system. The package manager checked the installed files. The reader worked without Antiword or LibreOffice. |
| [OpenBSD 8.0](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262251947) | We verified the signed list of checksums for the OpenBSD ports archive. The ports system compiled and tested the reader, made a package, and installed it. |
| [Ubuntu 24.04](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262252336) | We unpacked the archive into an empty folder and ran the programs from that copy. |
| [macOS 15.8.3 on Apple silicon](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262252337) | We checked the disk image, opened it, installed the package, verified the installation record, and ejected the image. |
| [Windows Server 2025 on x64](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262252243) | We installed the reader in a folder whose name contained a space, ran the tests, and verified that the uninstaller removed the program. |
| [Windows 11 on Arm](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151262621796) | We used the same x64 installer, checked the text returned by the program under emulation, and uninstalled it. |

These were automated installations. For example, the Mac test didn’t tell us what Finder would display when someone opened the unsigned package after downloading it in a browser.

On the five systems where we built packages, we compiled and ran the C test program twice, once with each installed library. The [Unix installation tests](tests/installed.sh) and the [Windows build script](packaging/windows/build.ps1) show the commands. The C++ example searched for accented words, Arabic and Hebrew text, and Japanese characters. We also checked that searches missed a discarded passage and a hyperlink instruction.

All six installations produced exactly the same bytes for the same [79 examples](tests/portable.py). The [publication job](https://github.com/AlfredoLlaquet/AcWrd2Tx/actions/runs/49171225945/job/151263246189) checked the files attached to the draft release, published version 0.0.1, and downloaded the packages again to verify their checksums. The [build and test report](docs/verification.md) explains how to repeat the tests and make each package.
