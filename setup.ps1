# Setup do ambiente Python para o Finance Bot (Windows)
# Uso: .\setup.ps1   (no PowerShell, na raiz do projeto)

$ErrorActionPreference = "Stop"
$projectRoot = $PSScriptRoot
Set-Location $projectRoot

# 1. Verificar Python
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Error "Python nao encontrado. Instale Python 3.10+ em https://www.python.org/downloads/"
    exit 1
}
$version = & python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
Write-Host "Python encontrado: $version"

# 2. Criar venv se nao existir
$venvPath = Join-Path $projectRoot ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Criando ambiente virtual em .venv ..."
    python -m venv .venv
}

# 3. Instalar dependencias (core primeiro, para evitar erro de build do matplotlib)
$reqCore = Join-Path $projectRoot "requirements-core.txt"
$reqFull = Join-Path $projectRoot "requirements.txt"
if (Test-Path $reqCore) {
    Write-Host "Instalando dependencias (requirements-core.txt) ..."
    & $venvPython -m pip install --upgrade pip -q
    & $venvPython -m pip install -r $reqCore
} else {
    Write-Host "Instalando dependencias (requirements.txt) ..."
    & $venvPython -m pip install --upgrade pip -q
    & $venvPython -m pip install -r $reqFull
}

Write-Host ""
Write-Host "Setup concluido." -ForegroundColor Green
Write-Host ""
Write-Host "Para ativar o ambiente e rodar o bot:"
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  python execution/bot/main.py"
Write-Host ""
Write-Host "Antes, configure o .env com TELEGRAM_BOT_TOKEN (copie de .env.example)."
