from pydantic import BaseModel


class RequisicaoMarkdownParaHtml(BaseModel):
    """Payload de entrada para conversão de Markdown em HTML."""

    markdown: str = ""


class RespostaMarkdownParaHtml(BaseModel):
    """Payload de resposta da conversão de Markdown em HTML."""

    html_preview: str
    html_area_transferencia: str
    texto_plano: str


class RequisicaoHtmlParaMarkdown(BaseModel):
    """Payload de entrada para conversão de HTML formatado em Markdown."""

    html: str = ""
    texto_plano: str = ""


class RespostaHtmlParaMarkdown(BaseModel):
    """Payload de resposta da conversão de HTML em Markdown."""

    markdown: str


class RequisicaoExportarDocx(BaseModel):
    """Payload de entrada para exportação em formato Word (.docx)."""

    markdown: str = ""
