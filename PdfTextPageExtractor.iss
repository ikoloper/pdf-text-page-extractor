#define AppName "Extract PDF Pages by Text"
#define AppExeName "PdfTextPageExtractor.exe"
[Setup]
AppId={{F8A44617-D58F-4C22-A2E5-239F5B44BCCF}
AppName={#AppName}
AppVersion=1.0.0
DefaultDirName={localappdata}\PdfTextPageExtractor
PrivilegesRequired=lowest
OutputDir={#SourcePath}\release
OutputBaseFilename=PdfTextPageExtractorSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Files]
Source: "{#SourcePath}\dist\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion
[Registry]
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.pdf\shell\ExtractPagesByText"; ValueType: string; ValueName: ""; ValueData: "Extract pages by text"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.pdf\shell\ExtractPagesByText\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#AppExeName}"" ""%1"""
