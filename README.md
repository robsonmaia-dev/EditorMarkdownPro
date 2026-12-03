![robsonmaia-dev](frontend/assets/logo-robsonmaia-dev.svg)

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
.venv\Scripts\Activate.ps1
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
