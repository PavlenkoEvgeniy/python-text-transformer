; Inno Setup script for the Text Transformer Pro Windows installer.
; Build with:
;   ISCC.exe /DMyAppVersion=1.1.0 /DRepoRoot=<repo> \
;       /DSourceExe=<repo>\dist\TextTransformer-windows.exe \
;       /DOutputDir=<repo>\dist\installers packaging\windows\text-transformer.iss

#define MyAppName "Text Transformer Pro"
#define MyAppExeName "TextTransformer.exe"
#define MyAppPublisher "Pavlenko Evgeniy"
#define MyAppURL "https://github.com/PavlenkoEvgeniy/python-text-transformer"

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif
#ifndef RepoRoot
  #define RepoRoot "."
#endif
#ifndef SourceExe
  #define SourceExe "dist\TextTransformer-windows.exe"
#endif
#ifndef OutputDir
  #define OutputDir "dist\installers"
#endif

[Setup]
AppId={{C41F6D2A-8E7B-4B6D-9A52-1D3E0F7C9B24}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\Text Transformer Pro
DefaultGroupName=Text Transformer Pro
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir={#OutputDir}
OutputBaseFilename=TextTransformer-{#MyAppVersion}-windows-setup
SetupIconFile={#RepoRoot}\assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
VersionInfoVersion={#MyAppVersion}.0

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "{#SourceExe}"; DestDir: "{app}"; DestName: "{#MyAppExeName}"; Flags: ignoreversion
Source: "{#RepoRoot}\LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#RepoRoot}\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Text Transformer Pro"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Text Transformer Pro"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
