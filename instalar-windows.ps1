# Prepara o estudio de conteudo no Windows para usar no Claude Code e no Gemini CLI.
# Instala (se faltar) Python, ffmpeg, Pillow, numpy, Playwright/Chromium e pillow-heif; grava squad/config.json,
# cria o .env e gera os agentes/comandos das duas plataformas.
# Rode dentro da pasta do estudio:  powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $raiz

function Passo($t) { Write-Host ''; Write-Host "==> $t" -ForegroundColor Cyan }

# ---------------------------------------------------------------- Python
Passo '1/6 Python'
function Achar-Python {
    try { $p = & py -3 -c "import sys;print(sys.executable)" 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { return $p.Trim() } } catch {}
    foreach ($v in '313','312','311','310') {
        $c = Join-Path $env:LOCALAPPDATA "Programs\Python\Python$v\python.exe"
        if (Test-Path $c) { return $c }
    }
    try {
        $p = & python -c "import sys;print(sys.executable)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $p -and ($p -notmatch 'WindowsApps')) { return $p.Trim() }
    } catch {}
    return $null
}
$py = Achar-Python
if (-not $py) {
    Write-Host 'Instalando Python 3.12 pelo winget...'
    winget install -e --id Python.Python.3.12 --silent --accept-source-agreements --accept-package-agreements | Out-Null
    $py = Achar-Python
}
if (-not $py) { Write-Host 'ERRO: nao consegui instalar/achar o Python. Instale em python.org (marque "Add to PATH") e rode de novo.' -ForegroundColor Red; exit 1 }
Write-Host "Python: $py"

# ---------------------------------------------------------------- ffmpeg (reels)
Passo '2/6 ffmpeg (para os reels)'
function Achar-Ffmpeg {
    $w = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($w) { return $w.Source }
    $link = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links\ffmpeg.exe'
    if (Test-Path $link) { return $link }
    $pk = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages'
    if (Test-Path $pk) {
        $f = Get-ChildItem $pk -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($f) { return $f.FullName }
    }
    return $null
}
$ff = Achar-Ffmpeg
if (-not $ff) {
    Write-Host 'Instalando ffmpeg pelo winget...'
    try { winget install -e --id Gyan.FFmpeg --silent --accept-source-agreements --accept-package-agreements | Out-Null } catch {}
    $ff = Achar-Ffmpeg
}
$ffprobe = 'ffprobe'
if ($ff) {
    $ffprobe = Join-Path (Split-Path $ff) 'ffprobe.exe'
    if (-not (Test-Path $ffprobe)) {
        $pk = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages'
        $f = Get-ChildItem $pk -Recurse -Filter ffprobe.exe -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($f) { $ffprobe = $f.FullName }
    }
    Write-Host "ffmpeg: $ff"
} else {
    $ff = 'ffmpeg'
    Write-Host 'AVISO: ffmpeg nao instalado. Artes, carrosseis e status funcionam; reels nao.' -ForegroundColor Yellow
}

# ---------------------------------------------------------------- bibliotecas
Passo '3/6 Bibliotecas Python e navegador para capturar sites'
& $py -m pip install --user -q --upgrade pip
& $py -m pip install --user -q pillow numpy playwright
try { & $py -m pip install --user -q pillow-heif } catch { Write-Host 'pillow-heif nao instalado (so afeta fotos .heic)' }
try { & $py -m pip install --user -q google-genai } catch { Write-Host 'google-genai nao instalado (so afeta Lyria, voz, Veo e analise pelo Gemini)' }
try { & $py -m playwright install chromium } catch { Write-Host 'AVISO: Chromium nao instalado (so afeta a captura de sites).' -ForegroundColor Yellow }

# ---------------------------------------------------------------- configuracao
Passo '4/6 Configuracao do motor'
$workers = [Math]::Max(1, [Math]::Min(4, [Environment]::ProcessorCount - 1))
$conf = [ordered]@{ python = $py; ffmpeg = $ff; ffprobe = $ffprobe; workers = $workers }
[IO.File]::WriteAllText((Join-Path $raiz 'squad\config.json'), ($conf | ConvertTo-Json -Depth 5), (New-Object System.Text.UTF8Encoding($false)))
if (-not (Test-Path (Join-Path $raiz '.env'))) {
    Copy-Item (Join-Path $raiz '.env.example') (Join-Path $raiz '.env')
    Write-Host 'Criei o arquivo .env. Para gerar imagens com IA, coloque sua GEMINI_API_KEY nele (opcional).'
}

# ---------------------------------------------------------------- agentes e comandos
Passo '5/6 Agentes e comandos do Claude Code e do Gemini CLI'
& $py (Join-Path $raiz 'construir.py')

Passo '6/6 Diagnostico'
& $py (Join-Path $raiz 'squad\squad.py') diagnostico

Write-Host ''
Write-Host 'Pronto. Abra esta pasta no Claude Code (claude) ou no Gemini CLI (gemini) e digite /estudio.' -ForegroundColor Green
