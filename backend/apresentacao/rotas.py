import asyncio
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.aplicacao.servicos import (
    ServicoConversaoBidirecional,
    ServicoExportacaoDocumento,
)
from backend.apresentacao.esquemas import (
    RequisicaoExportarDocx,
    RequisicaoHtmlParaMarkdown,
    RequisicaoMarkdownParaHtml,
    RespostaHtmlParaMarkdown,
    RespostaMarkdownParaHtml,
)
from backend.infraestrutura.conversor_html_markdown import ConversorHtmlParaMarkdown
from backend.infraestrutura.conversor_markdown_html import ConversorMarkdownParaHtml
from backend.infraestrutura.exportador_docx import ExportadorDocx
from backend.infraestrutura.recurso_caminho import obter_caminho_recurso


def criar_aplicacao() -> FastAPI:
    """Monta e configura a instância FastAPI com suas dependências."""
    app = FastAPI(title="Editor Markdown Pro", version="2.0.0")

    servico_conversao = ServicoConversaoBidirecional(
        conversor_md_para_html=ConversorMarkdownParaHtml(),
        conversor_html_para_md=ConversorHtmlParaMarkdown(),
    )
    servico_exportacao = ServicoExportacaoDocumento(
        exportador_docx=ExportadorDocx(),
    )

    diretorio_frontend = obter_caminho_recurso("frontend")
    app.mount("/static", StaticFiles(directory=str(diretorio_frontend)), name="static")

    @app.get("/", include_in_schema=False)
    async def pagina_inicial() -> FileResponse:
        return FileResponse(str(diretorio_frontend / "index.html"))

    @app.post(
        "/api/converter/markdown-para-html",
        response_model=RespostaMarkdownParaHtml,
    )
    async def converter_markdown_para_html(
        payload: RequisicaoMarkdownParaHtml,
    ) -> RespostaMarkdownParaHtml:
        resultado = servico_conversao.converter_markdown_para_html(payload.markdown)
        return RespostaMarkdownParaHtml(
            html_preview=resultado.html_preview,
            html_area_transferencia=resultado.html_area_transferencia,
            texto_plano=resultado.texto_plano,
        )

    @app.post(
        "/api/converter/html-para-markdown",
        response_model=RespostaHtmlParaMarkdown,
    )
    async def converter_html_para_markdown(
        payload: RequisicaoHtmlParaMarkdown,
    ) -> RespostaHtmlParaMarkdown:
        resultado = servico_conversao.converter_html_para_markdown(
            html=payload.html,
            texto_plano=payload.texto_plano,
        )
        return RespostaHtmlParaMarkdown(markdown=resultado.markdown)

    @app.post("/api/exportar/docx")
    async def exportar_docx(payload: RequisicaoExportarDocx) -> Response:
        try:
            conteudo_docx = servico_exportacao.exportar_para_docx(payload.markdown)
        except ValueError as erro:
            raise HTTPException(status_code=400, detail=str(erro)) from erro

        return Response(
            content=conteudo_docx,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": 'attachment; filename="documento-markdown.docx"'},
        )

    @app.post("/api/sistema/encerrar")
    async def encerrar_servidor(request: Request) -> dict[str, str]:
        servidor = getattr(request.app.state, "servidor_uvicorn", None)
        if servidor is not None:
            async def _parar_depois() -> None:
                await asyncio.sleep(0.15)
                servidor.should_exit = True

            asyncio.create_task(_parar_depois())
        return {"status": "encerrando"}

    return app
