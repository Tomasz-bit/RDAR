[Setup]
AppName=RADAR
AppVersion=1.0
DefaultDirName={autopf}\RADAR
DefaultGroupName=RADAR
OutputDir=dist_installer
OutputBaseFilename=RADAR-Setup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest

[Files]
Source: "target\release\radar-chat.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "static\*"; DestDir: "{app}\static"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "iniciar_radar.vbs"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\RADAR"; Filename: "{app}\iniciar_radar.vbs"
Name: "{autodesktop}\RADAR"; Filename: "{app}\iniciar_radar.vbs"

[Run]
Filename: "{app}\iniciar_radar.vbs"; Description: "Abrir RADAR ahora"; Flags: postinstall nowait skipifsilent shellexec
