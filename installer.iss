#define MyAppName "EMV TLV Parser"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "EMV TLV Tool"
#define MyAppURL "https://github.com/Emv-tlv-tool/emv-parser-serializer"
#define MyAppExeName "EMV-TLV-Parser.exe"

[Setup]
AppId={{B8A3C4D5-E6F7-8901-2345-6789ABCDEF01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=installer
OutputBaseFilename=EMV-TLV-Parser-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Dirs]
Name: "{app}\dictionaries"

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Code]
var
  CustomPage: TInputFileWizardPage;

procedure InitializeWizard;
begin
  { Create a custom page after the Select Destination Location page }
  CustomPage := CreateInputFilePage(wpSelectDir,
    'Custom Dictionary File',
    'Select a custom tags JSON file (optional)',
    'If you have a custom dictionary file with additional EMV tags, select it here. '
    + 'Leave empty to use the default dictionary only.');

  { Add a file input field }
  CustomPage.Add(
    'Location of custom_tags.json:',
    'JSON files|*.json|All files|*.*',
    '.json');
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then
  begin
    { If the user selected a file, copy it to the dictionaries folder }
    if CustomPage.Values[0] <> '' then
    begin
      { Ensure the dictionaries directory exists (create parent dirs if needed) }
      if not DirExists(ExpandConstant('{app}\dictionaries')) then
        ForceDirectories(ExpandConstant('{app}\dictionaries'));

      if FileCopy(CustomPage.Values[0],
                  ExpandConstant('{app}\dictionaries\custom_tags.json'),
                  False) then
        Log('Custom dictionary copied from ' + CustomPage.Values[0])
      else
        Log('Failed to copy custom dictionary from ' + CustomPage.Values[0]);
    end;
  end;
end;

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent