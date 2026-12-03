from typing import Protocol
from backend.dominio.modelos import (
    ResultadoHtmlParaMarkdown,
    ResultadoMarkdownParaHtml,
)


class IConversorMarkdownParaHtml(Protocol):
    """Contrato para conversão de texto Markdown em HTML."""

    def converter(self, markdown: str) -> ResultadoMarkdownParaHtml:
        """Converte Markdown em HTML de preview, área de transferência e texto plano."""
        ...


class IConversorHtmlParaMarkdown(Protocol):
    """Contrato para conversão de conteúdo HTML em Markdown."""

    def converter(self, html: str, texto_plano: str = "") -> ResultadoHtmlParaMarkdown:
        """Converte HTML formatado em Markdown limpo."""
        ...


class IExportadorDocx(Protocol):
    """Contrato para geração de arquivo Word (.docx)."""

    def gerar_docx(self, markdown: str) -> bytes:
        """Gera os bytes de um documento .docx a partir do conteúdo Markdown."""
        ...
