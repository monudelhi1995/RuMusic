; Inno Setup script. Compiled by scripts\release-installer.bat (passes /DAppVersion and /DSourceDir).
[Setup]
AppId={{6D1B7A52-4C1E-4F55-9A0B-5C7E0A1D2F31}
AppName=RuMusic
AppVersion={#AppVersion}
AppPublisher=RuMusic
DefaultDirName={autopf}\RuMusic
DefaultGroupName=RuMusic
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutDir}
OutputBaseFilename=RuMusic-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\RuMusic.exe
CloseApplications=force

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\RuMusic"; Filename: "{app}\RuMusic.exe"
Name: "{autodesktop}\RuMusic"; Filename: "{app}\RuMusic.exe"

[Run]
Filename: "{app}\RuMusic.exe"; Description: "Launch RuMusic"; Flags: nowait postinstall
