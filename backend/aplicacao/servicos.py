from backend.dominio.contratos import (
    IConversorHtmlParaMarkdown,
    IConversorMarkdownParaHtml,
    IExportadorDocx,
)
from backend.dominio.modelos import (
    ResultadoHtmlParaMarkdown,
    ResultadoMarkdownParaHtml,
)


class ServicoConversaoBidirecional:
    """Orquestra as conversões entre Markdown e texto formatado."""

    def __init__(
        self,
        conversor_md_para_html: IConversorMarkdownParaHtml,
        conversor_html_para_md: IConversorHtmlParaMarkdown,
    ) -> None:
        self._conversor_md_para_html = conversor_md_para_html
        self._conversor_html_para_md = conversor_html_para_md

    def converter_markdown_para_html(self, markdown: str) -> ResultadoMarkdownParaHtml:
        """Executa a conversão de Markdown para HTML."""
        if not markdown:
            return ResultadoMarkdownParaHtml(
                html_preview="",
                html_area_transferencia="",
                texto_plano="",
            )
        return self._conversor_md_para_html.converter(markdown)

    def converter_html_para_markdown(
        self, html: str, texto_plano: str = ""
    ) -> ResultadoHtmlParaMarkdown:
        """Executa a conversão de HTML formatado para Markdown."""
        if not (html or "").strip() and not (texto_plano or "").strip():
            return ResultadoHtmlParaMarkdown(markdown="")
        return self._conversor_html_para_md.converter(html=html, texto_plano=texto_plano)


class ServicoExportacaoDocumento:
    """Orquestra a exportação de documentos formatados."""

    def __init__(self, exportador_docx: IExportadorDocx) -> None:
        self._exportador_docx = exportador_docx

    def exportar_para_docx(self, markdown: str) -> bytes:
        """Valida e gera o documento Word (.docx) a partir de Markdown."""
        if not markdown or not markdown.strip():
            raise ValueError("O conteúdo Markdown não pode estar vazio para exportação.")
        return self._exportador_docx.gerar_docx(markdown)
