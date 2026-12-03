import sys
from pathlib import Path


def obter_caminho_base() -> Path:
    """Retorna o diretório base tanto em execução normal quanto empacotada via PyInstaller."""
    caminho_meipass = getattr(sys, "_MEIPASS", None)
    if caminho_meipass:
        return Path(caminho_meipass)
    return Path(__file__).resolve().parents[2]


def obter_caminho_recurso(caminho_relativo: str) -> Path:
    """Resolve o caminho absoluto de um recurso estático do projeto."""
    return obter_caminho_base() / caminho_relativo
