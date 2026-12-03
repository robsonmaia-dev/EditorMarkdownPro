from __future__ import annotations

import argparse
import importlib.util
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Protocol


class SistemaAlvo(str, Enum):
    """Sistemas operacionais suportados para geração de executável."""

    LINUX = "linux"
    WINDOWS = "windows"


class ModoAlvo(str, Enum):
    """Modos de seleção de compilação disponíveis via linha de comando."""

    AUTO = "auto"
    LINUX = "linux"
    WINDOWS = "windows"
    AMBOS = "ambos"


@dataclass(frozen=True)
class ConfiguracaoCompilacao:
    """Parâmetros imutáveis que governam o processo de compilação."""

    raiz_projeto: Path
    arquivo_spec: Path
    arquivo_requisitos: Path
    pular_testes: bool = False
    limpar_antes: bool = False


@dataclass(frozen=True)
class ResultadoCompilacao:
    """Resultado consolidado da tentativa de compilação para um alvo."""

    alvo: SistemaAlvo
    sucesso: bool
    caminho_executavel: Path | None
    mensagem: str


class IExecutorComandos(Protocol):
    """Contrato para abstração da execução de processos externos."""

    def executar(self, comando: list[str], diretorio_trabalho: Path) -> None:
        """Executa um comando externo e lança exceção em caso de falha."""
        ...

    def verificar_disponivel(self, comando: list[str], diretorio_trabalho: Path) -> bool:
        """Verifica silenciosamente se um comando externo responde com código zero."""
        ...


class ExecutorSubprocesso:
    """Implementação concreta de execução de comandos via subprocess."""

    def executar(self, comando: list[str], diretorio_trabalho: Path) -> None:
        """Executa um processo exibindo sua saída diretamente no console."""
        subprocess.run(comando, cwd=str(diretorio_trabalho), check=True)

    def verificar_disponivel(self, comando: list[str], diretorio_trabalho: Path) -> bool:
        """Testa se uma ferramenta externa está instalada e funcional."""
        try:
            resultado = subprocess.run(
                comando,
                cwd=str(diretorio_trabalho),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            return resultado.returncode == 0
        except OSError:
            return False


class OrquestradorCompilacao:
    """Orquestra a criação de executáveis para Linux e Windows com logotipo oficial."""

    def __init__(
        self,
        configuracao: ConfiguracaoCompilacao,
        executor: IExecutorComandos,
        sistema_hospedeiro: SistemaAlvo | None = None,
    ) -> None:
        self._configuracao = configuracao
        self._executor = executor
        self._hospedeiro = sistema_hospedeiro or self.detectar_sistema_hospedeiro()

    @staticmethod
    def detectar_sistema_hospedeiro() -> SistemaAlvo:
        """Identifica o sistema operacional atual em execução."""
        nome_sistema = platform.system().lower()
        if nome_sistema == "windows":
            return SistemaAlvo.WINDOWS
        if nome_sistema == "linux":
            return SistemaAlvo.LINUX
        raise RuntimeError(
            f"Sistema operacional não suportado para este compilador: {platform.system()}."
        )

    def validar_estrutura_projeto(self) -> None:
        """Garante que os arquivos obrigatórios do projeto existem na raiz."""
        if not self._configuracao.arquivo_spec.is_file():
            raise FileNotFoundError(
                f"Arquivo spec não encontrado: {self._configuracao.arquivo_spec}"
            )
        if not self._configuracao.arquivo_requisitos.is_file():
            raise FileNotFoundError(
                f"Arquivo de dependências não encontrado: {self._configuracao.arquivo_requisitos}"
            )

    def garantir_logotipos_executavel(self) -> None:
        """Assegura que os ícones [R}] (.ico, .png e .svg) existam antes de empacotar."""
        raiz = self._configuracao.raiz_projeto
        pasta_assets = raiz / "frontend" / "assets"
        icone_ico = pasta_assets / "icone-robsonmaia.ico"
        icone_png = pasta_assets / "icone-robsonmaia.png"
        icone_svg = pasta_assets / "icone-robsonmaia.svg"

        if icone_ico.is_file() and icone_png.is_file() and icone_svg.is_file():
            return

        caminho_script = raiz / "aplicar_identidade_visual.py"
        if not caminho_script.is_file():
            print(
                "[aviso] 'aplicar_identidade_visual.py' não encontrado na raiz. "
                "O executável será compilado sem ícone personalizado."
            )
            return

        spec = importlib.util.spec_from_file_location("aplicar_identidade_visual", caminho_script)
        if spec is None or spec.loader is None:
            return

        modulo = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modulo
        spec.loader.exec_module(modulo)

        aplicador = modulo.AplicadorIdentidadeVisual(
            raiz_projeto=raiz,
            repositorio=modulo.RepositorioArquivosSistema(),
            simular=False,
            criar_backup=False,
        )
        aplicador.garantir_icones()
        print("[identidade] Ícones [R}] gerados em frontend/assets/ para o executável.")

    def compilar(self, modo: ModoAlvo) -> list[ResultadoCompilacao]:
        """Executa o fluxo de compilação conforme o modo selecionado."""
        self.validar_estrutura_projeto()
        self.garantir_logotipos_executavel()
        alvos = self._resolver_alvos(modo)
        resultados: list[ResultadoCompilacao] = []

        for alvo in alvos:
            if alvo == self._hospedeiro:
                resultados.append(self._compilar_nativo(alvo))
            elif alvo == SistemaAlvo.LINUX and self._hospedeiro == SistemaAlvo.WINDOWS:
                resultados.append(self._compilar_linux_via_wsl())
            elif alvo == SistemaAlvo.WINDOWS and self._hospedeiro == SistemaAlvo.LINUX:
                resultados.append(self._compilar_windows_via_wine())

        return resultados

    def _resolver_alvos(self, modo: ModoAlvo) -> list[SistemaAlvo]:
        if modo == ModoAlvo.AUTO:
            return [self._hospedeiro]
        if modo == ModoAlvo.LINUX:
            return [SistemaAlvo.LINUX]
        if modo == ModoAlvo.WINDOWS:
            return [SistemaAlvo.WINDOWS]
        return [self._hospedeiro, self._obter_outro_sistema(self._hospedeiro)]

    @staticmethod
    def _obter_outro_sistema(sistema: SistemaAlvo) -> SistemaAlvo:
        return (
            SistemaAlvo.WINDOWS
            if sistema == SistemaAlvo.LINUX
            else SistemaAlvo.LINUX
        )

    def _obter_caminhos_alvo(self, alvo: SistemaAlvo) -> tuple[Path, Path, Path, Path]:
        raiz = self._configuracao.raiz_projeto
        if alvo == SistemaAlvo.WINDOWS:
            venv = raiz / ".venv_win"
            python_venv = venv / "Scripts" / "python.exe"
            dist_dir = raiz / "dist" / "windows"
            work_dir = raiz / "build" / "windows"
            return venv, python_venv, dist_dir, work_dir

        venv = raiz / ".venv_linux"
        python_venv = venv / "bin" / "python"
        dist_dir = raiz / "dist" / "linux"
        work_dir = raiz / "build" / "linux"
        return venv, python_venv, dist_dir, work_dir

    def _obter_executavel_esperado(self, alvo: SistemaAlvo, dist_dir: Path) -> Path:
        nome = "EditorMarkdownPro.exe" if alvo == SistemaAlvo.WINDOWS else "EditorMarkdownPro"
        return dist_dir / nome

    def _preparar_destino_windows(self, dist_dir: Path) -> None:
        """Remove executável Windows anterior e encerra instâncias em execução se bloqueado."""
        executavel = self._obter_executavel_esperado(SistemaAlvo.WINDOWS, dist_dir)
        if not executavel.exists():
            return

        try:
            executavel.unlink()
            return
        except PermissionError:
            pass

        print("[windows] Executável anterior em uso. Encerrando EditorMarkdownPro.exe...")
        self._executor.verificar_disponivel(
            ["taskkill", "/F", "/IM", "EditorMarkdownPro.exe"],
            self._configuracao.raiz_projeto,
        )

        for _ in range(5):
            time.sleep(0.4)
            try:
                if executavel.exists():
                    executavel.unlink()
                return
            except PermissionError:
                continue

        raise PermissionError(
            f"Acesso negado ao substituir '{executavel}'. "
            "Feche qualquer instância do EditorMarkdownPro.exe no Gerenciador de Tarefas "
            "ou verifique se o Windows Defender está bloqueando a gravação em dist\\windows."
        )

    def _limpar_diretorios(self, dist_dir: Path, work_dir: Path) -> None:
        if not self._configuracao.limpar_antes:
            return
        for diretorio in (dist_dir, work_dir):
            if diretorio.exists():
                shutil.rmtree(diretorio)

    def _publicar_recursos_desktop_linux(self, dist_dir: Path) -> None:
        """Gera arquivo .desktop e copia o ícone PNG para integração no menu Linux."""
        icone_origem = self._configuracao.raiz_projeto / "frontend" / "assets" / "icone-robsonmaia.png"
        if not icone_origem.is_file() or not dist_dir.exists():
            return

        icone_destino = dist_dir / "EditorMarkdownPro.png"
        shutil.copy2(icone_origem, icone_destino)

        executavel = dist_dir / "EditorMarkdownPro"
        conteudo_desktop = (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            "Name=Editor Markdown Pro\n"
            "Comment=Editor Markdown Bidirecional (robsonmaia-dev)\n"
            f"Exec={executavel}\n"
            f"Icon={icone_destino}\n"
            "Terminal=false\n"
            "Categories=Office;Development;Utility;\n"
        )
        (dist_dir / "EditorMarkdownPro.desktop").write_text(conteudo_desktop, encoding="utf-8")

    def _compilar_nativo(self, alvo: SistemaAlvo) -> ResultadoCompilacao:
        raiz = self._configuracao.raiz_projeto
        venv, python_venv, dist_dir, work_dir = self._obter_caminhos_alvo(alvo)

        try:
            if alvo == SistemaAlvo.WINDOWS:
                self._preparar_destino_windows(dist_dir)

            self._limpar_diretorios(dist_dir, work_dir)

            if not python_venv.exists():
                print(f"[{alvo.value}] Criando ambiente virtual em {venv}...")
                self._executor.executar([sys.executable, "-m", "venv", str(venv)], raiz)

            print(f"[{alvo.value}] Atualizando pip e instalando dependências...")
            self._executor.executar([str(python_venv), "-m", "pip", "install", "--upgrade", "pip"], raiz)
            self._executor.executar(
                [
                    str(python_venv),
                    "-m",
                    "pip",
                    "install",
                    "-r",
                    str(self._configuracao.arquivo_requisitos),
                ],
                raiz,
            )

            if not self._configuracao.pular_testes:
                print(f"[{alvo.value}] Executando testes automatizados...")
                self._executor.executar([str(python_venv), "-m", "pytest"], raiz)

            print(f"[{alvo.value}] Gerando executável com PyInstaller e logotipo [R}}]...")
            self._executor.executar(
                [
                    str(python_venv),
                    "-m",
                    "PyInstaller",
                    "--clean",
                    "-y",
                    str(self._configuracao.arquivo_spec),
                    "--distpath",
                    str(dist_dir),
                    "--workpath",
                    str(work_dir),
                ],
                raiz,
            )

            if alvo == SistemaAlvo.LINUX:
                self._publicar_recursos_desktop_linux(dist_dir)

            executavel = self._obter_executavel_esperado(alvo, dist_dir)
            return ResultadoCompilacao(
                alvo=alvo,
                sucesso=True,
                caminho_executavel=executavel,
                mensagem="Executável gerado nativamente com logotipo oficial.",
            )
        except PermissionError as erro:
            return ResultadoCompilacao(
                alvo=alvo,
                sucesso=False,
                caminho_executavel=None,
                mensagem=str(erro),
            )
        except subprocess.CalledProcessError as erro:
            return ResultadoCompilacao(
                alvo=alvo,
                sucesso=False,
                caminho_executavel=None,
                mensagem=f"Falha ao executar etapa de compilação nativa (código {erro.returncode}).",
            )

    def _compilar_linux_via_wsl(self) -> ResultadoCompilacao:
        raiz = self._configuracao.raiz_projeto
        if not self._executor.verificar_disponivel(["wsl", "python3", "--version"], raiz):
            return ResultadoCompilacao(
                alvo=SistemaAlvo.LINUX,
                sucesso=False,
                caminho_executavel=None,
                mensagem=(
                    "PyInstaller no Windows não gera binário Linux nativamente e o WSL com python3 "
                    "não está disponível. Instale uma distribuição WSL com python3-venv ou execute "
                    "'python3 compilar.py --alvo linux' em uma máquina Linux."
                ),
            )

        comando_wsl = ["wsl", "python3", "compilar.py", "--alvo", "linux"]
        if self._configuracao.pular_testes:
            comando_wsl.append("--pular-testes")
        if self._configuracao.limpar_antes:
            comando_wsl.append("--limpar")

        try:
            print("[linux] Compilando via WSL (Subsistema Windows para Linux)...")
            self._executor.executar(comando_wsl, raiz)
            dist_dir = raiz / "dist" / "linux"
            return ResultadoCompilacao(
                alvo=SistemaAlvo.LINUX,
                sucesso=True,
                caminho_executavel=self._obter_executavel_esperado(SistemaAlvo.LINUX, dist_dir),
                mensagem="Executável Linux e pacote .desktop gerados via WSL com sucesso.",
            )
        except subprocess.CalledProcessError as erro:
            return ResultadoCompilacao(
                alvo=SistemaAlvo.LINUX,
                sucesso=False,
                caminho_executavel=None,
                mensagem=f"Falha na compilação via WSL (código {erro.returncode}).",
            )

    def _compilar_windows_via_wine(self) -> ResultadoCompilacao:
        raiz = self._configuracao.raiz_projeto
        if not self._executor.verificar_disponivel(["wine", "python", "--version"], raiz):
            return ResultadoCompilacao(
                alvo=SistemaAlvo.WINDOWS,
                sucesso=False,
                caminho_executavel=None,
                mensagem=(
                    "PyInstaller no Linux não gera .exe nativamente e o ambiente Wine com Python "
                    "não foi detectado. Execute 'python compilar.py --alvo windows' no Windows "
                    "ou configure o Python para Windows dentro do Wine."
                ),
            )

        dist_dir = raiz / "dist" / "windows"
        work_dir = raiz / "build" / "windows"

        try:
            self._limpar_diretorios(dist_dir, work_dir)
            print("[windows] Instalando dependências no Python do Wine...")
            self._executor.executar(
                ["wine", "python", "-m", "pip", "install", "--upgrade", "pip"],
                raiz,
            )
            self._executor.executar(
                [
                    "wine",
                    "python",
                    "-m",
                    "pip",
                    "install",
                    "-r",
                    str(self._configuracao.arquivo_requisitos),
                ],
                raiz,
            )

            if not self._configuracao.pular_testes:
                print("[windows] Executando testes no Wine...")
                self._executor.executar(["wine", "python", "-m", "pytest"], raiz)

            print("[windows] Gerando executável .exe com logotipo via Wine...")
            self._executor.executar(
                [
                    "wine",
                    "python",
                    "-m",
                    "PyInstaller",
                    "--clean",
                    "-y",
                    str(self._configuracao.arquivo_spec),
                    "--distpath",
                    str(dist_dir),
                    "--workpath",
                    str(work_dir),
                ],
                raiz,
            )
            return ResultadoCompilacao(
                alvo=SistemaAlvo.WINDOWS,
                sucesso=True,
                caminho_executavel=self._obter_executavel_esperado(SistemaAlvo.WINDOWS, dist_dir),
                mensagem="Executável Windows (.exe) gerado com logotipo via Wine.",
            )
        except subprocess.CalledProcessError as erro:
            return ResultadoCompilacao(
                alvo=SistemaAlvo.WINDOWS,
                sucesso=False,
                caminho_executavel=None,
                mensagem=f"Falha na compilação via Wine (código {erro.returncode}).",
            )


def analisar_argumentos(argv: list[str] | None = None) -> argparse.Namespace:
    """Configura e analisa os argumentos de linha de comando do compilador."""
    parser = argparse.ArgumentParser(
        description="Compila o EditorMarkdownPro para Linux e/ou Windows com logotipo oficial."
    )
    parser.add_argument(
        "--alvo",
        choices=[m.value for m in ModoAlvo],
        default=ModoAlvo.AUTO.value,
        help="Sistema alvo: auto (atual), linux, windows ou ambos.",
    )
    parser.add_argument(
        "--pular-testes",
        action="store_true",
        help="Pula a execução do pytest antes de gerar o executável.",
    )
    parser.add_argument(
        "--limpar",
        action="store_true",
        help="Remove as pastas dist/<alvo> e build/<alvo> antes de compilar.",
    )
    return parser.parse_args(argv)


def imprimir_resumo(resultados: list[ResultadoCompilacao]) -> int:
    """Exibe o relatório final das compilações e retorna o código de saída."""
    print("\nResumo da Compilação:")
    houve_falha = False
    for res in resultados:
        status = "OK" if res.sucesso else "ERRO"
        destino = f" -> {res.caminho_executavel}" if res.caminho_executavel else ""
        print(f"  [{status}] {res.alvo.value}: {res.mensagem}{destino}")
        if not res.sucesso:
            houve_falha = True
    return 1 if houve_falha else 0


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada do script de compilação."""
    args = analisar_argumentos(argv)
    raiz = Path(__file__).resolve().parent
    configuracao = ConfiguracaoCompilacao(
        raiz_projeto=raiz,
        arquivo_spec=raiz / "EditorMarkdownPro.spec",
        arquivo_requisitos=raiz / "requirements-dev.txt",
        pular_testes=args.pular_testes,
        limpar_antes=args.limpar,
    )
    orquestrador = OrquestradorCompilacao(
        configuracao=configuracao,
        executor=ExecutorSubprocesso(),
    )
    resultados = orquestrador.compilar(ModoAlvo(args.alvo))
    return imprimir_resumo(resultados)


if __name__ == "__main__":
    sys.exit(main())