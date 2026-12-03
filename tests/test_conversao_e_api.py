from io import BytesIO
from docx import Document
from fastapi.testclient import TestClient

from backend.apresentacao.rotas import criar_aplicacao
from backend.infraestrutura.conversor_html_markdown import ConversorHtmlParaMarkdown
from backend.infraestrutura.conversor_markdown_html import ConversorMarkdownParaHtml
from backend.infraestrutura.exportador_docx import ExportadorDocx


def test_converter_markdown_para_html_com_tabela_e_codigo():
    conversor = ConversorMarkdownParaHtml()
    md = "# Titulo\n\nTexto **forte**.\n\n```python\nprint(1)\n```\n\n| A | B |\n|---|---|\n| 1 | 2 |"
    resultado = conversor.converter(md)

    assert "<h1>Titulo</h1>" in resultado.html_preview
    assert "code-container" in resultado.html_preview
    assert "code-container" not in resultado.html_area_transferencia
    assert "style=" in resultado.html_area_transferencia
    assert "Titulo" in resultado.texto_plano


def test_converter_html_google_docs_para_markdown():
    conversor = ConversorHtmlParaMarkdown()
    html_gdocs = (
        '<b style="font-weight:normal;">'
        '<h1>Meu Titulo</h1>'
        '<p>Texto <span style="font-weight:700;">negrito</span> e '
        '<span style="font-style:italic;">italico</span>.</p>'
        "</b>"
    )
    resultado = conversor.converter(html_gdocs)

    assert "# Meu Titulo" in resultado.markdown
    assert "**negrito**" in resultado.markdown
    assert "*italico*" in resultado.markdown


def test_exportador_docx_gera_arquivo_valido():
    exportador = ExportadorDocx()
    conteudo_bytes = exportador.gerar_docx("# Relatorio\n\n- Item 1\n- [x] Concluido")

    doc = Document(BytesIO(conteudo_bytes))
    textos = [p.text for p in doc.paragraphs]
    assert "Relatorio" in textos
    assert any("Item 1" in t for t in textos)
    assert any("☑" in t for t in textos)


def test_rotas_api_funcionam_end_to_end():
    app = criar_aplicacao()
    cliente = TestClient(app)

    resp_md = cliente.post(
        "/api/converter/markdown-para-html",
        json={"markdown": "## Ola\n\n**Mundo**"},
    )
    assert resp_md.status_code == 200
    assert "<h2>Ola</h2>" in resp_md.json()["html_preview"]

    resp_html = cliente.post(
        "/api/converter/html-para-markdown",
        json={"html": "<h2>Ola</h2><p><strong>Mundo</strong></p>"},
    )
    assert resp_html.status_code == 200
    assert "## Ola" in resp_html.json()["markdown"]
    assert "**Mundo**" in resp_html.json()["markdown"]

    resp_docx = cliente.post(
        "/api/exportar/docx",
        json={"markdown": "# Teste"},
    )
    assert resp_docx.status_code == 200
    assert (
        resp_docx.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
