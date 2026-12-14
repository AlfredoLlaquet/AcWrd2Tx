# Run from a fresh Windows build account. This test installs and removes AcWrd2Tx.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$target = 'x86_64-pc-windows-msvc'
$installer = "$root\dist\acwrd2tx-0.0.2-Windows-10-11-x64.exe"
$env:CARGO_TARGET_DIR = "$root\target"
$env:RUSTFLAGS = '-C target-feature=+crt-static'
$env:CARGO_TERM_COLOR = 'never'
$work = Join-Path ([IO.Path]::GetTempPath()) "acwrd2tx-$([guid]::NewGuid())"
$installed = Join-Path $work 'Installed reader'
$compiler = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"

function Invoke-Setup([string]$program, [string]$arguments) {
    $process = Start-Process -FilePath $program -ArgumentList $arguments -PassThru -Wait
    if ($process.ExitCode -ne 0) {
        throw "$program failed with exit code $($process.ExitCode)."
    }
}

if (Test-Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AcWrd2Tx_is1') {
    throw 'The test requires a fresh account with no existing AcWrd2Tx installation.'
}
if (-not (Test-Path $compiler)) {
    $compiler = (Get-Command ISCC.exe).Source
}
if ($env:VSCMD_ARG_TGT_ARCH -ne 'x64') {
    $finder = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    $studio = & $finder -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    if (-not $studio) { throw 'Install Visual Studio with the x64 C++ tools first.' }
    & "$studio\Common7\Tools\Launch-VsDevShell.ps1" -Arch amd64 -HostArch amd64 -SkipAutomaticLocation
}

Push-Location $root
try {
    [System.Environment]::OSVersion.VersionString
    rustc -Vv
    cargo test --offline --locked --target $target
    cargo build --offline --locked --release --target $target
    # Ask this compiler which Windows libraries the static C consumer needs.
    $report = cargo rustc --offline --locked --release --target $target --lib -- --print native-static-libs 2>&1 | Out-String
    Write-Host $report
    if ($report -notmatch 'native-static-libs:\s+([^\r\n]+)') {
        throw 'Rust did not report the native libraries for the static build.'
    }
    $Matches[1].Trim() | Set-Content "$root\target\native-libraries.txt" -Encoding ascii
    & $compiler /Qp "$PSScriptRoot\installer.iss"
    New-Item -ItemType Directory -Path $work | Out-Null
    Write-Host 'Installing the package in an empty test directory.'
    Invoke-Setup $installer ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR="' + $installed + '"')
    $env:PATH = "$installed\bin;$env:PATH"
    Set-Location $work
    python "$root\tests\fixture.py" .
    python "$root\tests\portable.py" "$installed\bin\acwrd2tx.exe"
    python "$root\tests\historical.py" "$installed\bin\acwrd2tx.exe"
    $libraries = (Get-Content "$installed\lib\native-libraries.txt" -Raw).Trim() -split '\s+'
    $consumer = "$root\tests\consumer.c"
    cl.exe /nologo /std:c11 /MT "/I$installed\include" $consumer "$installed\lib\acwrd2tx.dll.lib" /Fe:shared.exe
    cl.exe /nologo /std:c11 /MT "/I$installed\include" $consumer "$installed\lib\acwrd2tx.lib" @libraries /Fe:static.exe
    cl.exe /nologo /std:c++17 /EHsc /MT /utf-8 "/I$installed\include" "$installed\examples\search.cpp" "$installed\lib\acwrd2tx.dll.lib" /Fe:search.exe /link /MANIFEST:EMBED "/MANIFESTINPUT:$installed\examples\utf8.manifest"
    python "$PSScriptRoot\verify.py" $installed
    Invoke-Setup "$installed\unins000.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
    if (Test-Path "$installed\bin\acwrd2tx.exe") { throw 'The program was not removed.' }
    Write-Host 'The installer and uninstaller both passed.'
} finally {
    Pop-Location
}
