from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


CONTEUDO_GITIGNORE = """# Ambientes virtuais
.venv/
.venv_win/
.venv_linux/
venv/
env/

# Artefatos de build e executaveis PyInstaller
build/
dist/
*.manifest

# Cache Python e testes
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.coverage
htmlcov/

# Backups locais gerados pelos scripts de configuracao
.backup_identidade/
.backup_tema_formatado/
.backup_fonte_markdown/
.backup_github/

# Arquivos temporarios de sistema e IDEs
.DS_Store
Thumbs.db
.vscode/
.idea/
*.log
"""

CONTEUDO_README = """![robsonmaia-dev](frontend/assets/logo-robsonmaia-dev.svg)

# Editor Markdown Pro

[![Python](https://img.shields.io/badge/Python-3.10%2B-FF6B00?style=for-the-badge&logo=python&logoColor=FFFFFF)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-1E1E24?style=for-the-badge&logo=fastapi&logoColor=FF6B00)](https://fastapi.tiangolo.com/)
[![Arquitetura](https://img.shields.io/badge/Clean%20Architecture-4%20Camadas-1E1E24?style=for-the-badge)](#arquitetura-do-projeto)
[![Identidade](https://img.shields.io/badge/UI-robsonmaia--dev-FF6B00?style=for-the-badge)](#identidade-visual)

> Editor e conversor bidirecional de **Markdown** para **Texto Formatado** (Word, Google Docs e Web) e de **HTML/Rich Text** de volta para **Markdown**, com exportação nativa em `.docx`, interface *dark-first* e empacotamento autônomo para **Windows** e **Linux**.

---

## Sumário

- [Recursos Principais](#recursos-principais)
- [Arquitetura do Projeto](#arquitetura-do-projeto)
- [Identidade Visual](#identidade-visual)
- [Como Executar Localmente](#como-executar-localmente)
- [Testes Automatizados](#testes-automatizados)
- [Compilação de Executáveis](#compilação-de-executáveis)
- [Autor](#autor)

---

## Recursos Principais

- [x] **Conversão Bidirecional em Tempo Real:** Alterne instantaneamente entre `Markdown ➔ Formatado` e `Formatado ➔ Markdown`.
- [x] **Colagem Inteligente (Word, Google Docs e Web):** Higieniza HTML externo, preserva negrito, itálico, tachado, títulos ATX, tabelas e blocos de código com linguagem.
- [x] **Área de Transferência Rica (`ClipboardItem`):** Copia simultaneamente `text/html` com estilos inline e `text/plain` limpo.
- [x] **Exportação para Word (`.docx`):** Geração estruturada de documentos Word com suporte a cabeçalhos, listas, checklists (`☑` / `☐`), citações, tabelas e código.
- [x] **Checklists Interativos:** Marcar ou desmarcar caixas de seleção no painel formatado sincroniza diretamente o código Markdown.
- [x] **Alternância Claro/Escuro no Painel Formatado:** Visualize o conteúdo formatado em fundo escuro (`#1E1E24`) ou claro (`#FFFFFF`) mantendo o editor Markdown em fonte console moderna.
- [x] **Execução Desktop Local:** Abre automaticamente em porta livre de `127.0.0.1` e permite encerramento seguro do servidor pela própria interface.

---

## Arquitetura do Projeto

O backend segue os princípios de **Clean Architecture** com inversão de dependência entre regras de negócio, serviços de aplicação e adaptadores de infraestrutura:

```mermaid
flowchart LR
    UI["Frontend (HTML / CSS / JS)"] --> API["Apresentacao (FastAPI Rotas e Esquemas)"]
    API --> APP["Aplicacao (Servicos)"]
    APP --> DOM["Dominio (Contratos e Modelos)"]
    INFRA["Infraestrutura (Conversores e Exportador DOCX)"] -.->|implementa| DOM
    API -.->|injeta| INFRA
```

### Estrutura de Diretórios

```text
├── backend/
│   ├── dominio/            # Contratos (Protocol) e modelos imutaveis
│   ├── aplicacao/          # Servicos de orquestracao
│   ├── infraestrutura/     # Conversores Markdown/HTML e gerador .docx
│   └── apresentacao/       # Rotas FastAPI e esquemas Pydantic
├── frontend/
│   ├── assets/             # Icones SVG, PNG, ICO e lockup horizontal
│   ├── css/                # Folha de estilos dark-first (regra das 3 cores)
│   ├── js/                 # Logica interativa, clipboard e persistencia
│   └── index.html
├── scripts/                # Scripts originais de build (.sh e .ps1)
├── tests/                  # Suites de testes unitarios e de integracao
├── compilar.py             # Orquestrador multiplataforma PyInstaller
├── EditorMarkdownPro.spec  # Especificacao de empacotamento
├── main.py                 # Ponto de entrada local com servidor Uvicorn
├── requirements.txt        # Dependencias de execucao
└── requirements-dev.txt    # Dependencias de desenvolvimento e build
```

---

## Identidade Visual

Este projeto aplica integralmente o **Manual de Identidade Visual — robsonmaia-dev**, operando sob a regra estrita de 3 cores e modulação por canal alfa:

| Token | Cor | Hexadecimal | Aplicação |
| --- | --- | --- | --- |
| **Destaque / Ação** | Laranja Primário | `#FF6B00` | Botões primários, aba ativa, bordas de ação e ícone `[R}]` |
| **Superfície / Base** | Grafite Escuro | `#1E1E24` | Fundo global *dark-first*, contêineres e editor Markdown |
| **Contraste / Leitura** | Branco Puro | `#FFFFFF` | Tipografia (`100%` / `90%` / `70%`), bordas sutis e modo claro formatado |

---

## Como Executar Localmente

### 1. Criar e ativar o ambiente virtual

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

### 2. Instalar dependências e iniciar

```bash
pip install -r requirements.txt
python main.py
```

A aplicação iniciará automaticamente o servidor local em uma porta livre de `127.0.0.1` e abrirá o editor no navegador padrão.

---

## Testes Automatizados

Instale as dependências de desenvolvimento e execute o `pytest`:

```bash
pip install -r requirements-dev.txt
pytest -v
```

---

## Compilação de Executáveis

O projeto disponibiliza o orquestrador unificado `compilar.py` na raiz (compatível com Windows e Linux), embutindo o ícone oficial `[R}]` no executável:

```bash
# Compila para o sistema operacional atual
python compilar.py --limpar

# Compila pulando testes antes do empacotamento
python compilar.py --pular-testes

# Tenta compilar para Windows e Linux (via WSL no Windows ou Wine no Linux)
python compilar.py --alvo ambos
```

Os artefatos gerados ficam em:

- **Windows:** `dist/windows/EditorMarkdownPro.exe`
- **Linux:** `dist/linux/EditorMarkdownPro` (acompanhado de `EditorMarkdownPro.png` e `EditorMarkdownPro.desktop`)

---

## Autor

Desenvolvido por **robsonmaia-dev**.
"""


@dataclass(frozen=True)
class ConfiguracaoPublicacao:
    """Configurações para preparação e envio inicial ao GitHub."""

    raiz_projeto: Path
    mensagem_commit: str
    url_repositorio: str | None = None
    nome_repositorio_gh: str | None = None
    privado: bool = False
    tag_versao: str | None = None
    nome_git: str | None = None
    email_git: str | None = None
    apenas_preparar: bool = False
    simular: bool = False
    sobrescrever_readme: bool = True


@dataclass(frozen=True)
class ResultadoEtapa:
    """Resultado de uma etapa do processo de publicação."""

    etapa: str
    status: str
    detalhes: str


class IRepositorioArquivos(Protocol):
    """Contrato para manipulação de arquivos locais."""

    def existe(self, caminho: Path) -> bool:
        """Verifica se o arquivo existe."""
        ...

    def ler_texto(self, caminho: Path) -> str:
        """Lê conteúdo UTF-8."""
        ...

    def gravar_texto(self, caminho: Path, conteudo: str) -> None:
        """Grava conteúdo UTF-8."""
        ...


class RepositorioArquivosSistema:
    """Implementação concreta para leitura e gravação no disco."""

    def existe(self, caminho: Path) -> bool:
        """Retorna True caso o caminho seja um arquivo."""
        return caminho.is_file()

    def ler_texto(self, caminho: Path) -> str:
        """Lê conteúdo UTF-8."""
        return caminho.read_text(encoding="utf-8")

    def gravar_texto(self, caminho: Path, conteudo: str) -> None:
        """Cria pastas pais e grava conteúdo UTF-8."""
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")


class IExecutorComandos(Protocol):
    """Contrato para execução de comandos Git e GitHub CLI."""

    def executar(self, comando: list[str], diretorio: Path) -> None:
        """Executa comando exibindo saída no terminal."""
        ...

    def capturar(self, comando: list[str], diretorio: Path) -> tuple[int, str]:
        """Executa comando retornando código de saída e stdout limpo."""
        ...


class ExecutorComandosSistema:
    """Implementação concreta via subprocess."""

    def executar(self, comando: list[str], diretorio: Path) -> None:
        """Executa processo externo validando retorno zero."""
        subprocess.run(comando, cwd=str(diretorio), check=True)

    def capturar(self, comando: list[str], diretorio: Path) -> tuple[int, str]:
        """Captura stdout e código de retorno sem lançar exceção."""
        try:
            resultado = subprocess.run(
                comando,
                cwd=str(diretorio),
                capture_output=True,
                text=True,
                check=False,
            )
            return resultado.returncode, resultado.stdout.strip()
        except OSError:
            return 1, ""


class OrquestradorPublicacaoGithub:
    """Prepara documentação, inicializa o Git do zero e envia para o GitHub."""

    def __init__(
        self,
        configuracao: ConfiguracaoPublicacao,
        repositorio: IRepositorioArquivos,
        executor: IExecutorComandos,
    ) -> None:
        self._cfg = configuracao
        self._repo = repositorio
        self._exec = executor

    def publicar(self) -> list[ResultadoEtapa]:
        """Executa todo o fluxo de preparação e publicação inicial."""
        resultados: list[ResultadoEtapa] = []
        resultados.append(self._garantir_gitignore())
        resultados.append(self._garantir_readme())

        if self._cfg.simular:
            resultados.append(
                ResultadoEtapa(
                    etapa="git",
                    status="SIMULADO",
                    detalhes="Fluxo git init -> commit -> push simulado sem alterações no repositório.",
                )
            )
            return resultados

        self._validar_git_instalado()
        resultados.append(self._inicializar_git())
        self._garantir_identidade_git()
        resultados.append(self._realizar_commit_inicial())

        if self._cfg.apenas_preparar:
            resultados.append(
                ResultadoEtapa(
                    etapa="push",
                    status="PENDENTE",
                    detalhes=(
                        "Preparação local concluída. Execute 'git remote add origin <URL>' "
                        "e 'git push -u origin main' quando desejar publicar."
                    ),
                )
            )
            return resultados

        resultados.append(self._configurar_remoto_e_enviar())
        if self._cfg.tag_versao:
            resultados.append(self._criar_e_enviar_tag(self._cfg.tag_versao))

        return resultados

    def _fazer_backup(self, caminho: Path) -> None:
        if self._cfg.simular or not self._repo.existe(caminho):
            return
        relativo = caminho.relative_to(self._cfg.raiz_projeto)
        destino = self._cfg.raiz_projeto / ".backup_github" / relativo
        if not self._repo.existe(destino):
            self._repo.gravar_texto(destino, self._repo.ler_texto(caminho))

    def _garantir_gitignore(self) -> ResultadoEtapa:
        caminho = self._cfg.raiz_projeto / ".gitignore"
        if self._repo.existe(caminho) and self._repo.ler_texto(caminho) == CONTEUDO_GITIGNORE:
            return ResultadoEtapa(".gitignore", "INALTERADO", "Arquivo .gitignore já atualizado.")

        acao = "SIMULADO" if self._cfg.simular else ("ATUALIZADO" if self._repo.existe(caminho) else "CRIADO")
        if not self._cfg.simular:
            self._fazer_backup(caminho)
            self._repo.gravar_texto(caminho, CONTEUDO_GITIGNORE)
        return ResultadoEtapa(
            ".gitignore",
            acao,
            "Protege .venv_*, dist/, build/ e backups locais contra envio acidental.",
        )

    def _garantir_readme(self) -> ResultadoEtapa:
        caminho = self._cfg.raiz_projeto / "README.md"
        existe = self._repo.existe(caminho)
        if existe and not self._cfg.sobrescrever_readme:
            return ResultadoEtapa("README.md", "INALTERADO", "README.md existente mantido.")
        if existe and self._repo.ler_texto(caminho) == CONTEUDO_README:
            return ResultadoEtapa("README.md", "INALTERADO", "README.md já está atualizado.")

        acao = "SIMULADO" if self._cfg.simular else ("ATUALIZADO" if existe else "CRIADO")
        if not self._cfg.simular:
            self._fazer_backup(caminho)
            self._repo.gravar_texto(caminho, CONTEUDO_README)
        return ResultadoEtapa(
            "README.md",
            acao,
            "Documentação principal gerada em Markdown com logo, diagramas e guias.",
        )

    def _validar_git_instalado(self) -> None:
        codigo, _ = self._exec.capturar(["git", "--version"], self._cfg.raiz_projeto)
        if codigo != 0:
            raise RuntimeError("Git não encontrado no PATH do sistema. Instale o Git antes de continuar.")

    def _inicializar_git(self) -> ResultadoEtapa:
        pasta_git = self._cfg.raiz_projeto / ".git"
        if pasta_git.exists():
            return ResultadoEtapa("git init", "INALTERADO", "Repositório Git já inicializado.")
        self._exec.executar(["git", "init"], self._cfg.raiz_projeto)
        return ResultadoEtapa("git init", "CRIADO", "Repositório Git inicializado do zero.")

    def _garantir_identidade_git(self) -> None:
        raiz = self._cfg.raiz_projeto
        _, nome_atual = self._exec.capturar(["git", "config", "user.name"], raiz)
        _, email_atual = self._exec.capturar(["git", "config", "user.email"], raiz)

        nome = self._cfg.nome_git or nome_atual
        email = self._cfg.email_git or email_atual

        if not nome:
            nome = input("Informe seu nome para o commit Git (ex: Robson Maia): ").strip()
            if not nome:
                raise RuntimeError("Nome de usuário Git é obrigatório para realizar o commit.")

        if not email:
            email = input("Informe seu e-mail do GitHub para o commit Git: ").strip()
            if not email:
                raise RuntimeError("E-mail Git é obrigatório para realizar o commit.")

        if self._cfg.nome_git or not nome_atual:
            self._exec.executar(["git", "config", "user.name", nome], raiz)
        if self._cfg.email_git or not email_atual:
            self._exec.executar(["git", "config", "user.email", email], raiz)

    def _realizar_commit_inicial(self) -> ResultadoEtapa:
        raiz = self._cfg.raiz_projeto
        self._exec.executar(["git", "add", "-A"], raiz)

        codigo_diff, _ = self._exec.capturar(["git", "diff", "--cached", "--quiet"], raiz)
        if codigo_diff == 0:
            self._exec.executar(["git", "branch", "-M", "main"], raiz)
            return ResultadoEtapa("git commit", "INALTERADO", "Nenhuma alteração pendente para commit.")

        self._exec.executar(["git", "commit", "-m", self._cfg.mensagem_commit], raiz)
        self._exec.executar(["git", "branch", "-M", "main"], raiz)
        return ResultadoEtapa("git commit", "OK", f"Commit realizado na branch main: '{self._cfg.mensagem_commit}'.")

    def _configurar_remoto_e_enviar(self) -> ResultadoEtapa:
        raiz = self._cfg.raiz_projeto
        codigo_remote, url_atual = self._exec.capturar(["git", "remote", "get-url", "origin"], raiz)

        if self._cfg.nome_repositorio_gh and codigo_remote != 0:
            if self._gh_autenticado():
                visibilidade = "--private" if self._cfg.privado else "--public"
                self._exec.executar(
                    [
                        "gh",
                        "repo",
                        "create",
                        self._cfg.nome_repositorio_gh,
                        visibilidade,
                        "--source=.",
                        "--remote=origin",
                        "--push",
                    ],
                    raiz,
                )
                return ResultadoEtapa(
                    "github push",
                    "OK",
                    f"Repositório '{self._cfg.nome_repositorio_gh}' criado e enviado via GitHub CLI.",
                )

        url_alvo = self._cfg.url_repositorio
        if not url_alvo and codigo_remote != 0:
            url_alvo = input(
                "Cole a URL do repositório criado no GitHub "
                "(ex: https://github.com/robsonmaia-dev/EditorMarkdownPro.git) "
                "ou deixe vazio para enviar depois: "
            ).strip()

        if url_alvo:
            if codigo_remote == 0 and url_atual != url_alvo:
                self._exec.executar(["git", "remote", "set-url", "origin", url_alvo], raiz)
            elif codigo_remote != 0:
                self._exec.executar(["git", "remote", "add", "origin", url_alvo], raiz)
        elif codigo_remote != 0:
            return ResultadoEtapa(
                "github push",
                "PENDENTE",
                "Repositório remoto não informado. Commit local pronto na branch 'main'.",
            )

        self._exec.executar(["git", "push", "-u", "origin", "main"], raiz)
        destino = url_alvo or url_atual
        return ResultadoEtapa("github push", "OK", f"Código enviado para 'origin/main' ({destino}).")

    def _criar_e_enviar_tag(self, tag: str) -> ResultadoEtapa:
        raiz = self._cfg.raiz_projeto
        codigo_tag, _ = self._exec.capturar(["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"], raiz)
        if codigo_tag != 0:
            self._exec.executar(["git", "tag", "-a", tag, "-m", f"Versao {tag}"], raiz)

        codigo_remote, _ = self._exec.capturar(["git", "remote", "get-url", "origin"], raiz)
        if codigo_remote == 0:
            self._exec.executar(["git", "push", "origin", tag], raiz)
            return ResultadoEtapa("git tag", "OK", f"Tag '{tag}' criada e enviada ao GitHub.")
        return ResultadoEtapa("git tag", "OK", f"Tag '{tag}' criada localmente.")

    def _gh_autenticado(self) -> bool:
        codigo, _ = self._exec.capturar(["gh", "auth", "status"], self._cfg.raiz_projeto)
        return codigo == 0


def analisar_argumentos(argv: list[str] | None = None) -> argparse.Namespace:
    """Analisa os argumentos de linha de comando para publicação no GitHub."""
    parser = argparse.ArgumentParser(
        description="Prepara README.md/.gitignore e publica a primeira versão no GitHub."
    )
    parser.add_argument(
        "--repositorio",
        help="URL do repositório no GitHub (ex: https://github.com/robsonmaia-dev/EditorMarkdownPro.git).",
    )
    parser.add_argument(
        "--criar-remoto",
        dest="nome_repositorio_gh",
        help="Nome do repositório para criar automaticamente via GitHub CLI (gh).",
    )
    parser.add_argument(
        "--privado",
        action="store_true",
        help="Quando usado com --criar-remoto, cria o repositório como privado.",
    )
    parser.add_argument(
        "--mensagem",
        default="feat: versao inicial do Editor Markdown Pro com identidade robsonmaia-dev",
        help="Mensagem do commit inicial.",
    )
    parser.add_argument(
        "--tag",
        default="v1.0.0",
        help="Tag de versão inicial (padrão: v1.0.0). Use '' para não criar tag.",
    )
    parser.add_argument("--nome-git", help="Define user.name local no Git.")
    parser.add_argument("--email-git", help="Define user.email local no Git.")
    parser.add_argument(
        "--apenas-preparar",
        action="store_true",
        help="Gera .gitignore, README.md e commit local sem fazer push.",
    )
    parser.add_argument(
        "--manter-readme",
        action="store_true",
        help="Não sobrescreve README.md caso já exista.",
    )
    parser.add_argument(
        "--simular",
        action="store_true",
        help="Pré-visualiza criação de .gitignore e README.md sem modificar o disco ou Git.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada do script de publicação inicial no GitHub."""
    args = analisar_argumentos(argv)
    raiz = Path(__file__).resolve().parent
    configuracao = ConfiguracaoPublicacao(
        raiz_projeto=raiz,
        mensagem_commit=args.mensagem,
        url_repositorio=args.repositorio,
        nome_repositorio_gh=args.nome_repositorio_gh,
        privado=args.privado,
        tag_versao=args.tag.strip() or None,
        nome_git=args.nome_git,
        email_git=args.email_git,
        apenas_preparar=args.apenas_preparar,
        simular=args.simular,
        sobrescrever_readme=not args.manter_readme,
    )
    orquestrador = OrquestradorPublicacaoGithub(
        configuracao=configuracao,
        repositorio=RepositorioArquivosSistema(),
        executor=ExecutorComandosSistema(),
    )

    try:
        resultados = orquestrador.publicar()
    except (RuntimeError, subprocess.CalledProcessError) as erro:
        print(f"[ERRO] {erro}")
        return 1

    print("\nResumo da Publicação:")
    for item in resultados:
        print(f"  [{item.status}] {item.etapa}: {item.detalhes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())