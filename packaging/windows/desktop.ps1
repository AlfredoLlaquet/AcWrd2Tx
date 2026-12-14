# Exercise the exact x64 setup file in Windows 11 on Arm using x64 emulation.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$os = Get-CimInstance Win32_OperatingSystem
Write-Host $os.Caption $os.Version $os.OSArchitecture
if ($os.Caption -notmatch 'Windows 11') {
    throw 'The desktop test requires a Windows 11 runner.'
}
$work = Join-Path ([IO.Path]::GetTempPath()) "acwrd2tx-$([guid]::NewGuid())"
$installed = Join-Path $work 'Installed reader'
$setup = (Resolve-Path 'dist/acwrd2tx-0.0.2-Windows-10-11-x64.exe').Path
if (Test-Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AcWrd2Tx_is1') {
    throw 'Use an empty Windows test account.'
}
New-Item -ItemType Directory -Path $work | Out-Null
python tests/fixture.py $work
$arguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR="' + $installed + '"'
$process = Start-Process -FilePath $setup -PassThru -Wait -ArgumentList $arguments
if ($process.ExitCode -ne 0) { throw 'The x64 installation failed on Windows 11.' }
$program = Join-Path $installed 'bin\acwrd2tx.exe'
python tests/portable.py $program
python tests/historical.py $program
python -c 'from pathlib import Path; import subprocess,sys; p=Path(sys.argv[2]); data=(p/"example.doc").read_bytes(); expected=(p/"expected.txt").read_bytes(); actual=subprocess.run([sys.argv[1],"-"],input=data,stdout=subprocess.PIPE,timeout=10,check=True).stdout; sys.exit(0 if actual==expected else 1)' $program $work
Write-Host 'The installed x64 command returned the expected UTF-8 bytes on Windows 11.'
$process = Start-Process -FilePath "$installed\unins000.exe" -PassThru -Wait -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if ($process.ExitCode -ne 0 -or (Test-Path $program)) { throw 'Removal failed on Windows 11.' }
