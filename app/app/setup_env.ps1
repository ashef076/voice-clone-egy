$ErrorActionPreference = "Stop"
$app = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = Join-Path $app "python"
$log = Join-Path $app "setup.log"
Start-Transcript -Path $log -Force | Out-Null
try {
  if (-not (Test-Path (Join-Path $py "python.exe"))) {
    Write-Host "1/4 تحميل Python 3.11 ..."
    $exe = Join-Path $env:TEMP "python-3.11.9-amd64.exe"
    Invoke-WebRequest "https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe" -OutFile $exe
    Start-Process $exe -ArgumentList "/quiet","InstallAllUsers=0","TargetDir=$py","Include_tcltk=1","Include_launcher=0","Include_test=0","PrependPath=0","Shortcuts=0" -Wait
  }
  $p = Join-Path $py "python.exe"
  Write-Host "2/4 تسطيب PyTorch (كبير، استنى) ..."
  & $p -m pip install --upgrade pip
  & $p -m pip install torch==2.5.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121
  Write-Host "3/4 تسطيب المكتبات ..."
  & $p -m pip install -r (Join-Path $app "requirements.txt")
  Write-Host "4/4 تحميل موديل الصوت (حوالي 2 جيجا) ..."
  & $p (Join-Path $app "download_model.py")
  Write-Host "خلص التسطيب. تقدر تقفل الشاشة دي وتفتح البرنامج من الديسكتوب."
} catch {
  Write-Host "حصل خطأ: $_"
  Write-Host "الملف setup.log في فولدر البرنامج. صوّر الشاشة وابعتها."
}
Stop-Transcript | Out-Null
Read-Host "دوس Enter للإغلاق"
