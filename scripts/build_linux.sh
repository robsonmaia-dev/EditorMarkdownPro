#!/usr/bin/env bash
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"

if [ ! -d ".venv_linux" ]; then
    echo "Criando ambiente virtual Linux (.venv_linux)..."
    python3 -m venv .venv_linux
fi

PYTHON=".venv_linux/bin/python"
PYINSTALLER=".venv_linux/bin/pyinstaller"

"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install -r requirements-dev.txt

echo "Executando testes automatizados..."
"$PYTHON" -m pytest

echo "Gerando executavel Linux..."
"$PYINSTALLER" --clean -y EditorMarkdownPro.spec --distpath dist/linux --workpath build/linux

echo "Concluido! Executavel gerado em: dist/linux/EditorMarkdownPro"
