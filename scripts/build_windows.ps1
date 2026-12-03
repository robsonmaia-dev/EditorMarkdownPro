$ErrorActionPreference = "Stop"
$Raiz = Split-Path -Parent $PSScriptRoot
Set-Location $Raiz

if (-not (Test-Path ".venv_win")) {
    Write-Host "Criando ambiente virtual Windows (.venv_win)..."
    python -m venv .venv_win
}

$Python = ".venv_win\Scripts\python.exe"
$PyInstaller = ".venv_win\Scripts\pyinstaller.exe"

& $Python -m pip install --upgrade pip
& $Python -m pip install -r requirements-dev.txt

Write-Host "Executando testes automatizados..."
& $Python -m pytest

Write-Host "Gerando executavel Windows..."
& $PyInstaller --clean -y EditorMarkdownPro.spec --distpath dist/windows --workpath build/windows

Write-Host "Concluido! Executavel gerado em: dist/windows/EditorMarkdownPro.exe"
