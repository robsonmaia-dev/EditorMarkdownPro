from dataclasses import dataclass


@dataclass(frozen=True)
class ResultadoMarkdownParaHtml:
    """Representa o resultado da conversão de Markdown para HTML."""

    html_preview: str
    html_area_transferencia: str
    texto_plano: str


@dataclass(frozen=True)
class ResultadoHtmlParaMarkdown:
    """Representa o resultado da conversão de HTML formatado para Markdown."""

    markdown: str
