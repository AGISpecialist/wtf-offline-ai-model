# WTF v1.0.0 setup — Developer: Mohammad Abu Jafar (AGISpecialist)
# One-time internet needed (Ollama + model). After that: fully offline. No admin needed in normal cases.
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "=== WTF Setup ===" -ForegroundColor Cyan
Write-Host "Ekbar internet lagbe (Ollama + model download). Erpor puropuri offline cholbe."

# --- Checks ---
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
$free = [math]::Round((Get-PSDrive -Name $Root.Substring(0,1)).Free / 1GB, 1)
Write-Host "RAM: $ram GB | Free disk ($($Root.Substring(0,2))): $free GB"
if ($ram -lt 6) { Write-Warning "RAM kom. Fast model (wtf-fast) bebohar korun Settings theke." }
if ($free -lt 6) { Write-Warning "Disk e kompokkhe 6 GB free rakha valo (model 2.5 GB + Ollama)." }

function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
}
function Have($cmd) { Refresh-Path; return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

# --- Python (standard install; embeddable Python has no tkinter, so we do not bundle it) ---
if (-not (Have "py") -and -not (Have "python")) {
  Write-Host "Python nai. winget diye install hocche..." -ForegroundColor Yellow
  if (Have "winget") {
    winget install --id Python.Python.3.12 -e --scope user --silent --accept-package-agreements --accept-source-agreements
  }
  if (-not (Have "py") -and -not (Have "python")) {
    Write-Host "Python install hoyni. https://www.python.org/downloads/ theke install korun, 'Add python.exe to PATH' tick din, tarpor Setup.bat abar chalan." -ForegroundColor Red
    Start-Process "https://www.python.org/downloads/"; exit 1
  }
}
Write-Host "Python OK."

# --- Ollama ---
if (-not (Have "ollama")) {
  Write-Host "Ollama nai. Install hocche..." -ForegroundColor Yellow
  $done = $false
  if (Have "winget") {
    winget install --id Ollama.Ollama -e --silent --accept-package-agreements --accept-source-agreements
    if (Have "ollama") { $done = $true }
  }
  if (-not $done) {
    Write-Host "winget diye hoyni. Official installer download hocche..." -ForegroundColor Yellow
    $exe = Join-Path $env:TEMP "OllamaSetup.exe"
    try { Invoke-WebRequest "https://ollama.com/download/OllamaSetup.exe" -OutFile $exe; Start-Process $exe -Wait } catch {}
  }
  if (-not (Have "ollama")) {
    Write-Host "Ollama install hoyni. https://ollama.com/download theke Windows version install kore Setup.bat abar chalan." -ForegroundColor Red
    Start-Process "https://ollama.com/download"; exit 1
  }
}
Write-Host "Ollama OK."

# --- Start Ollama service ---
try { Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 3 | Out-Null }
catch { Start-Process "ollama" -ArgumentList "serve" -WindowStyle Hidden; Start-Sleep 4 }

# --- Model choice ---
Write-Host ""
Write-Host "Model bachun / Choose model:"
Write-Host "  1 = Sera man  : qwen3:4b   (2.5 GB download)  [default, 8 GB RAM er jonno]"
Write-Host "  2 = Druto     : qwen3:1.7b (1.4 GB download)"
Write-Host "  3 = Dutoi     : 2.5 + 1.4 GB"
$choice = Read-Host "1/2/3 likhun (Enter = 1)"
if ([string]::IsNullOrWhiteSpace($choice)) { $choice = "1" }

if ($choice -in @("1","3")) {
  Write-Host "qwen3:4b download hocche (2.5 GB, ekbar matro)..." -ForegroundColor Cyan
  ollama pull qwen3:4b
  ollama create wtf -f (Join-Path $Root "Modelfile")
}
if ($choice -in @("2","3")) {
  Write-Host "qwen3:1.7b download hocche (1.4 GB, ekbar matro)..." -ForegroundColor Cyan
  ollama pull qwen3:1.7b
  ollama create wtf-fast -f (Join-Path $Root "Modelfile.fast")
  if ($choice -eq "2") {
    # make fast the default in settings
    $dir = Join-Path $env:LOCALAPPDATA "WTF"; New-Item -ItemType Directory -Force $dir | Out-Null
    '{"model":"wtf-fast","temperature":0.4,"num_ctx":4096,"num_thread":0,"language":"bn"}' |
      Set-Content (Join-Path $dir "settings.json") -Encoding UTF8
  }
}

# --- Desktop shortcut ---
try {
  $ws = New-Object -ComObject WScript.Shell
  $lnk = $ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "WTF.lnk"))
  $lnk.TargetPath = Join-Path $Root "Start.bat"; $lnk.WorkingDirectory = $Root
  $lnk.Description = "WTF - Offline Bangla/English Coding Assistant"
  $lnk.Save(); Write-Host "Desktop shortcut toiri: 'WTF'"
} catch { Write-Warning "Shortcut toiri hoyni, Start.bat diyei cholbe." }

Write-Host ""
Write-Host "Setup sesh! Ekhon theke internet charai cholbe. App khulche..." -ForegroundColor Green
Start-Process (Join-Path $Root "Start.bat")
