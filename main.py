import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
import uvicorn

from backend.apresentacao.rotas import criar_aplicacao


def garantir_streams_seguros() -> None:
    """Evita falhas no Windows com --noconsole quando stdout/stderr são None."""
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")


def obter_porta_livre() -> int:
    """Localiza uma porta TCP livre em 127.0.0.1."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def abrir_navegador_quando_pronto(url: str) -> None:
    """Aguarda o servidor responder e abre o navegador padrão."""
    for _ in range(40):
        try:
            with urllib.request.urlopen(url, timeout=0.3):
                webbrowser.open(url)
                return
        except Exception:
            time.sleep(0.15)
    webbrowser.open(url)


def iniciar() -> None:
    """Inicializa o servidor FastAPI/Uvicorn e abre a interface web."""
    garantir_streams_seguros()
    porta = obter_porta_livre()
    url = f"http://127.0.0.1:{porta}"

    app = criar_aplicacao()
    configuracao = uvicorn.Config(
        app=app,
        host="127.0.0.1",
        port=porta,
        log_config=None,
        access_log=False,
    )
    servidor = uvicorn.Server(configuracao)
    app.state.servidor_uvicorn = servidor

    threading.Thread(
        target=abrir_navegador_quando_pronto,
        args=(url,),
        daemon=True,
    ).start()

    servidor.run()


if __name__ == "__main__":
    iniciar()
