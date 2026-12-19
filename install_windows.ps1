# Pippa's School Quest — Experimental Windows Installer
# Run in PowerShell:
#   irm https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_windows.ps1 | iex

$ErrorActionPreference = "Stop"

$ZipUrl = "https://github.com/johnmcculloch/pippa_educational_retro_game/archive/refs/heads/main.zip"
$InstallDir = Join-Path $env:USERPROFILE "PippaSchoolQuest"
$VenvDir = Join-Path $InstallDir ".venv"

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Pippa's School Quest - Windows Installer (Exp.)" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# [1/4] Locate Python 3
Write-Host "[1/4] Checking for Python 3..."
$PythonCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    try {
        & py -3 --version | Out-Null
        $PythonCmd = @("py", "-3")
    } catch {}
}
if (-not $PythonCmd -and (Get-Command python -ErrorAction SilentlyContinue)) {
    try {
        $ver = & python -c "import sys; print(sys.version_info.major)"
        if ($ver -eq "3") { $PythonCmd = @("python") }
    } catch {}
}
if (-not $PythonCmd) {
    Write-Host ""
    Write-Host "Python 3 was not found!" -ForegroundColor Yellow
    Write-Host "Please install 'Python 3.12' from the Microsoft Store (or python.org),"
    Write-Host "then re-run this command in PowerShell."
    exit 1
}
Write-Host "      Found Python: $($PythonCmd -join ' ')"

# [2/4] Download & extract the game
Write-Host "[2/4] Downloading Pippa's School Quest to $InstallDir..."
$TempZip = Join-Path $env:TEMP "pippa_school_quest.zip"
$TempExt = Join-Path $env:TEMP "pippa_school_quest_extract"
if (Test-Path $TempExt) { Remove-Item -Recurse -Force $TempExt }
Invoke-WebRequest -Uri $ZipUrl -OutFile $TempZip
Expand-Archive -Path $TempZip -DestinationPath $TempExt -Force

$ExtractedRoot = Get-ChildItem -Path $TempExt -Directory | Select-Object -First 1
if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir | Out-Null
}
Copy-Item -Path (Join-Path $ExtractedRoot.FullName "*") -Destination $InstallDir -Recurse -Force
Remove-Item -Force $TempZip
Remove-Item -Recurse -Force $TempExt

# [3/4] Create virtual environment & install dependencies
Write-Host "[3/4] Setting up game packages (this may take 1-2 minutes)..."
if (-not (Test-Path $VenvDir)) {
    if ($PythonCmd.Length -eq 2) {
        & $PythonCmd[0] $PythonCmd[1] -m venv $VenvDir
    } else {
        & $PythonCmd[0] -m venv $VenvDir
    }
}
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPythonW = Join-Path $VenvDir "Scripts\pythonw.exe"
& $VenvPython -m pip install --quiet --upgrade pip
& $VenvPython -m pip install --quiet pygame-ce gTTS pyttsx3

# [4/4] Create Desktop shortcut
Write-Host "[4/4] Creating Desktop shortcut..."
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $DesktopPath "Pippa's School Quest.lnk"
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $VenvPythonW
$Shortcut.Arguments = "pippa_educational_retrogame.py"
$Shortcut.WorkingDirectory = $InstallDir
$Shortcut.Description = "Pippa's School Quest - Bilingual Educational Game"
$Shortcut.Save()

Write-Host ""
Write-Host "======================================================" -ForegroundColor Green
Write-Host "  All done! Look on your Desktop for:" -ForegroundColor Green
Write-Host "     Pippa's School Quest" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Double-click it to play!" -ForegroundColor Green
Write-Host "  (Note: Windows support is experimental.)" -ForegroundColor DarkGray
Write-Host "======================================================" -ForegroundColor Green
