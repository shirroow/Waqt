[Setup]
AppId=Shirroow.Waqt
AppName=Waqt
AppVersion=2.2.0
AppPublisher=shirroow
AppPublisherURL=https://github.com/shirroow/Waqt
AppUpdatesURL=https://github.com/shirroow/Waqt/releases
DefaultDirName={localappdata}\Programs\Waqt
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\outputs
OutputBaseFilename=Waqt-Setup
SetupIconFile=Waqt.ico
UninstallDisplayIcon={app}\Waqt.exe
VersionInfoVersion=2.2.0.0
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
AppMutex=Local\ShirroowWaqt2
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "dist\Waqt\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Waqt"; Filename: "{app}\Waqt.exe"; AppUserModelID: "Shirroow.Waqt"
Name: "{autodesktop}\Waqt"; Filename: "{app}\Waqt.exe"; Tasks: desktopicon; AppUserModelID: "Shirroow.Waqt"
[Run]
Filename: "{app}\Waqt.exe"; Description: "Launch Waqt"; Flags: nowait postinstall skipifsilent
[Code]
function StartedAtLogin(): Boolean;
var
  Command: String;
begin
  Result := RegQueryStringValue(HKCU,'Software\Microsoft\Windows\CurrentVersion\Run','Waqt',Command) and (Pos('Waqt.exe"',Command)>0);
end;
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep=ssPostInstall) and StartedAtLogin() then
    RegWriteStringValue(HKCU,'Software\Microsoft\Windows\CurrentVersion\Run','Waqt',ExpandConstant('"{app}\Waqt.exe" --tray'));
end;
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Command: String;
begin
  if (CurUninstallStep=usUninstall) and RegQueryStringValue(HKCU,'Software\Microsoft\Windows\CurrentVersion\Run','Waqt',Command) and (Command=ExpandConstant('"{app}\Waqt.exe" --tray')) then
    RegDeleteValue(HKCU,'Software\Microsoft\Windows\CurrentVersion\Run','Waqt');
end;


