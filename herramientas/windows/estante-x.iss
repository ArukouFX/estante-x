; Instalador de Estante X para Windows (Inno Setup 6). Se compila después de PyInstaller:
;   iscc /DVERSION=0.8.0 herramientas\windows\estante-x.iss
; Resultado: dist\EstanteX-<versión>-Windows.exe

#ifndef VERSION
  #define VERSION "0.0.0"
#endif

[Setup]
AppId={{C3473343-4986-40E4-AB33-2ACDE8E28D03}
AppName=Estante X
AppVersion={#VERSION}
AppPublisher=Luis Felipe Carballo Lovato
AppPublisherURL=https://github.com/ArukouFX/estante-x
DefaultDirName={autopf}\Estante X
DefaultGroupName=Estante X
UninstallDisplayIcon={app}\EstanteX.exe
SetupIconFile=icono.ico
OutputDir=..\..\dist
OutputBaseFilename=EstanteX-{#VERSION}-Windows
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\..\LICENSE

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "ja"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"

[CustomMessages]
es.Remoto=Estante X Remoto
en.Remoto=Estante X Remote
fr.Remoto=Estante X Télécommande
pt.Remoto=Estante X Remoto
ja.Remoto=Estante X リモコン
ru.Remoto=Estante X Пульт
es.Inicio=Abrir Estante X al iniciar sesión
en.Inicio=Open Estante X when signing in
fr.Inicio=Ouvrir Estante X à l'ouverture de session
pt.Inicio=Abrir o Estante X ao entrar na sessão
ja.Inicio=サインイン時に Estante X を開く
ru.Inicio=Открывать Estante X при входе в систему

[Tasks]
Name: "escritorio"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "inicio"; Description: "{cm:Inicio}"; Flags: unchecked

[Files]
Source: "..\..\dist\EstanteX\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Estante X"; Filename: "{app}\EstanteX.exe"
Name: "{group}\{cm:Remoto}"; Filename: "{app}\EstanteX.exe"; Parameters: "--remoto"
Name: "{autodesktop}\Estante X"; Filename: "{app}\EstanteX.exe"; Tasks: escritorio

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; \
  ValueName: "Estante X"; ValueData: """{app}\EstanteX.exe"""; Tasks: inicio; Flags: uninsdeletevalue

[Run]
Filename: "{app}\EstanteX.exe"; Description: "{cm:LaunchProgram,Estante X}"; Flags: nowait postinstall skipifsilent
