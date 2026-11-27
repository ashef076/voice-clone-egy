[Setup]
AppName=Nile Voice
AppVersion=1.0
DefaultDirName={localappdata}\NileVoice
DefaultGroupName=Nile Voice
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=NileVoice-Setup
Compression=lzma
DisableProgramGroupPage=yes
DisableDirPage=no

[Files]
Source: "..\app\app\app.py"; DestDir: "{app}"
Source: "..\app\app\tts_core.py"; DestDir: "{app}"
Source: "..\app\app\download_model.py"; DestDir: "{app}"
Source: "..\app\app\requirements.txt"; DestDir: "{app}"
Source: "..\app\app\setup_env.ps1"; DestDir: "{app}"

[Icons]
Name: "{autodesktop}\Nile Voice"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app.py"""; WorkingDir: "{app}"
Name: "{group}\Nile Voice"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app.py"""; WorkingDir: "{app}"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\setup_env.ps1"""; WorkingDir: "{app}"; Flags: waituntilterminated; StatusMsg: "Installing Python, PyTorch and the voice model (large download)..."
