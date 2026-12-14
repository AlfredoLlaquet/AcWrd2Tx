# AcWrd2Tx for Windows 10 and 11 on x64

Run `acwrd2tx-0.0.2-Windows-10-11-x64.exe`. The installer places the reader under your account. The default folder is `%LOCALAPPDATA%\Programs\AcWrd2Tx`. The installer leaves your search path unchanged. The Start menu entry opens these instructions.

## Read a document

Open **Command Prompt** and change to the folder containing your Word document. Replace `Letter.doc` below with the name of that document. Choose a new name for the text. Command Prompt empties the destination before it starts the reader.

```bat
"%LOCALAPPDATA%\Programs\AcWrd2Tx\bin\acwrd2tx.exe" "Letter.doc" > "Recovered letter.txt"
```

Open `Recovered letter.txt` in a UTF-8 editor. Read any warnings in Command Prompt before relying on the result. If you chose a different installation directory, replace `%LOCALAPPDATA%\Programs\AcWrd2Tx` in the command with that directory.

You can remove AcWrd2Tx from the list of installed apps in Windows Settings.

## Call the library

The installer provides the following files relative to the installation directory.

| File | Purpose |
| --- | --- |
| `include\acwrd2tx.h` | Declares the C interface and its memory ownership rules. |
| `bin\acwrd2tx.dll` | Implements the shared library. Put a copy beside the executable that calls it. |
| `lib\acwrd2tx.dll.lib` | Link to this import library when using the shared library. |
| `lib\acwrd2tx.lib` | Link to this static library to include the reader in your executable. |
| `lib\native-libraries.txt` | Names the Windows libraries to include in a static link, in the order reported by the Rust compiler. |
| `examples\search.cpp` | Implements a literal UTF-8 search using the public interface and C++17. |

Use the x64 Microsoft C or C++ tools. The package uses the static Microsoft runtime (`/MT`). The search example accepts the document path and a UTF-8 search term. On Windows 10 version 1903 and later, applications can request the UTF-8 code page in their manifest. The test build embeds the supplied `utf8.manifest` from the examples directory for that purpose. This setting applies to the example program. The library always returns UTF-8, regardless of the account's language settings.

## Rebuild and test the installer

Use a fresh x64 Windows account without an existing AcWrd2Tx installation. Install PowerShell 7.4 or newer, Visual Studio with the x64 C++ tools and Windows SDK, Rust with Cargo and the `x86_64-pc-windows-msvc` target, Python 3 and Inno Setup 6.3 or newer. The packaging tools are separate from the portable BSD-first reader. Someone installing the finished package needs none of these build tools.

Open the repository root in PowerShell and run the following command.

```powershell
pwsh -NoProfile -File packaging/windows/build.ps1
```

The script selects the x64 compiler, runs the Rust tests and compiles the program and libraries offline. Inno Setup uses `installer.iss` to create the executable in `dist`. The script installs that executable into a temporary directory, builds independent C consumers with both installed libraries and links the C++ example to the shared library. The test program `verify.py` compares the command's output byte for byte with the expected UTF-8 text from `tests/fixture.py`. It also checks the two C programs, the exact positions of seven multilingual search terms and the absence of obsolete text and a field instruction. Finally the script runs the uninstaller and checks that Windows removed the application.

A test on a hosted Windows Server runner establishes the behavior of that Windows build. Record separate results for any desktop editions tested.
