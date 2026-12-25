; SPDX-License-Identifier: AGPL-3.0-or-later
; Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
; Inno Setup script of the OGR InfraBlock installer (spec 016), as OGR Data's (its spec 044). Run it through
; packaging/build.py, which passes the version and the folders:
;   ISCC /DAppVersion=0.1.0 /DSourceDir=<staged program folder>
;        /DOutputDir=<build\release> /DOutputName=<file name without .exe>
;        /DIconFile=<ogr-infrablock.ico> /DWizardImages=<bmp,…> /DWizardSmallImages=<bmp,…>
;        ogr-infrablock.iss
; The staged folder holds the frozen program, LICENSE.txt, THIRD-PARTY-NOTICES.md and README.txt.

#ifndef AppVersion
  #error AppVersion is not defined: run packaging/build.py
#endif
#ifndef SourceDir
  #error SourceDir is not defined: run packaging/build.py
#endif
#ifndef OutputDir
  #error OutputDir is not defined: run packaging/build.py
#endif
#ifndef OutputName
  #error OutputName is not defined: run packaging/build.py
#endif
#ifndef IconFile
  #error IconFile is not defined: run packaging/build.py
#endif
#ifndef WizardImages
  #error WizardImages is not defined: run packaging/build.py
#endif
#ifndef WizardSmallImages
  #error WizardSmallImages is not defined: run packaging/build.py
#endif

#define AppName "OGR InfraBlock"
#define ExeName "OGR InfraBlock.exe"
; Never change it: it is how a new version finds the installed one (RF-11).
#define AppGuid "41AC819B-6DE1-4ED3-92BD-7123CD83E95C"
#define ProgId "OGRInfraBlock.Project"

[Setup]
AppId={{{#AppGuid}}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Samuel Sáez López (UPCT)
AppPublisherURL=https://opengeorock.org
AppSupportURL=https://github.com/samuelsl27/OGR-InfraBlock/issues
AppUpdatesURL=https://github.com/samuelsl27/OGR-InfraBlock/releases
AppCopyright=© 2026 Samuel Sáez López — AGPL-3.0-or-later
VersionInfoVersion={#AppVersion}
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\{#ExeName}
; RF-5: the wizard asks "all users" (asks for elevation) or "only me" (does not); a silent install is for all users
; unless /CURRENTUSER (RF-14).
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog commandline
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
; RF-4: Windows' interface language picks the wizard's, English by default
ShowLanguageDialog=no
LanguageDetectionMethod=uilanguage
; RF-17: the AGPL in the wizard
LicenseFile={#SourceDir}\LICENSE.txt
ChangesAssociations=yes
CloseApplications=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
WizardStyle=modern
; RF-3: open on the welcome page, with the large image of the program (Inno skips it by default)
DisableWelcomePage=no
SetupIconFile={#IconFile}
; RF-3: the program's icon in the wizard, one file per screen scale (Inno picks it)
WizardImageFile={#WizardImages}
WizardSmallImageFile={#WizardSmallImages}
OutputDir={#OutputDir}
OutputBaseFilename={#OutputName}
Compression=lzma2/max
SolidCompression=yes

; English first: it is the language when Windows' is neither of the two (RF-4)
[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[CustomMessages]
en.ProjectFileType=OGR InfraBlock project
es.ProjectFileType=Proyecto de OGR InfraBlock
en.NewerInstalled=OGR InfraBlock %1 is already installed, newer than this installer (%2). Uninstall it first to install an older version.
es.NewerInstalled=Ya está instalado OGR InfraBlock %1, más nuevo que este instalador (%2). Desinstálelo antes para instalar una versión anterior.

; RF-5: the desktop shortcut only when asked for
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; RF-5
[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#ExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#ExeName}"; Tasks: desktopicon

; RF-8: .ogrib opens with the program; HKA follows the install mode (HKLM for all users, HKCU for the current one),
; and uninstalling removes it (RF-13)
[Registry]
Root: HKA; Subkey: "Software\Classes\.ogrib"; ValueType: string; ValueName: ""; ValueData: "{#ProgId}"; Flags: uninsdeletevalue uninsdeletekeyifempty
Root: HKA; Subkey: "Software\Classes\.ogrib\OpenWithProgids"; ValueType: string; ValueName: "{#ProgId}"; ValueData: ""; Flags: uninsdeletevalue uninsdeletekeyifempty
Root: HKA; Subkey: "Software\Classes\{#ProgId}"; ValueType: string; ValueName: ""; ValueData: "{cm:ProjectFileType}"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\{#ProgId}\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#ExeName},0"
Root: HKA; Subkey: "Software\Classes\{#ProgId}\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#ExeName}"" ""%1"""
Root: HKA; Subkey: "Software\Classes\Applications\{#ExeName}\SupportedTypes"; ValueType: string; ValueName: ".ogrib"; ValueData: ""; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#ExeName}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// RF-12: never install over a newer version (of either install mode).
const
  UninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{{#AppGuid}}_is1';

function NewerVersionIn(RootKey: Integer; var Found: String): Boolean;
var
  Installed, Mine: Int64;
begin
  Result := False;
  if RegQueryStringValue(RootKey, UninstallKey, 'DisplayVersion', Found) then
    if StrToVersion(Found, Installed) and StrToVersion('{#AppVersion}', Mine) then
      Result := ComparePackedVersion(Installed, Mine) > 0;
end;

function InitializeSetup(): Boolean;
var
  Found: String;
begin
  Result := True;
  if NewerVersionIn(HKLM64, Found) or NewerVersionIn(HKCU, Found) then
  begin
    SuppressibleMsgBox(FmtMessage(CustomMessage('NewerInstalled'), [Found, '{#AppVersion}']),
      mbError, MB_OK, IDOK);
    Result := False;
  end;
end;
