; Run build.ps1 from the repository root to compile and test this installer.
[Setup]
AppId=AcWrd2Tx
AppName=AcWrd2Tx
AppVersion=0.0.2
VersionInfoVersion=0.0.2.0
AppPublisher=Alfredo Llaquet-Alsina
AppPublisherURL=https://github.com/AlfredoLlaquet/AcWrd2Tx
AppComments=Extract plain text from legacy Microsoft Word documents
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\AcWrd2Tx
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
WizardStyle=modern
OutputDir=..\..\dist
OutputBaseFilename=acwrd2tx-0.0.2-Windows-10-11-x64
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\bin\acwrd2tx.exe

[Files]
Source: "..\..\target\x86_64-pc-windows-msvc\release\acwrd2tx.exe"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\..\target\x86_64-pc-windows-msvc\release\acwrd2tx.dll"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\..\target\x86_64-pc-windows-msvc\release\acwrd2tx.dll.lib"; DestDir: "{app}\lib"; Flags: ignoreversion
Source: "..\..\target\x86_64-pc-windows-msvc\release\acwrd2tx.lib"; DestDir: "{app}\lib"; Flags: ignoreversion
Source: "..\..\target\native-libraries.txt"; DestDir: "{app}\lib"; Flags: ignoreversion
Source: "..\..\include\acwrd2tx.h"; DestDir: "{app}\include"; Flags: ignoreversion
Source: "..\..\examples\search.cpp"; DestDir: "{app}\examples"; Flags: ignoreversion
Source: "utf8.manifest"; DestDir: "{app}\examples"; Flags: ignoreversion
Source: "..\..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\bsd-first.svg"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\docs\*.md"; DestDir: "{app}\docs"; Flags: ignoreversion recursesubdirs
Source: "README.md"; DestDir: "{app}"; DestName: "Windows.md"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\AcWrd2Tx instructions"; Filename: "{sys}\notepad.exe"; Parameters: """{app}\Windows.md"""
