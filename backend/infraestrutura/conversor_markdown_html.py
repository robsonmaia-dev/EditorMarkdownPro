import html as html_stdlib
import uuid
from bs4 import BeautifulSoup, Tag
from markdown_it import MarkdownIt
from mdit_py_plugins.tasklists import tasklists_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

from backend.dominio.modelos import ResultadoMarkdownParaHtml


class ConversorMarkdownParaHtml:
    """Converte Markdown para HTML de preview e HTML com estilos inline para cópia."""

    def __init__(self) -> None:
        self._parser = (
            MarkdownIt("commonmark", {"breaks": True, "html": False})
            .enable(["table", "strikethrough"])
            .use(tasklists_plugin, enabled=True)
        )
        self._formatador_preview = HtmlFormatter(
            style="monokai",
            noclasses=True,
            nowrap=True,
        )
        self._formatador_transferencia = HtmlFormatter(
            style="default",
            noclasses=True,
            nowrap=True,
        )

    def converter(self, markdown: str) -> ResultadoMarkdownParaHtml:
        """Converte Markdown gerando saída para preview, área de transferência e texto puro."""
        html_bruto = self._parser.render(markdown)
        html_preview = self._construir_html_preview(html_bruto)
        html_transferencia = self._construir_html_transferencia(html_bruto)
        texto_plano = self._extrair_texto_plano(html_transferencia)

        return ResultadoMarkdownParaHtml(
            html_preview=html_preview,
            html_area_transferencia=html_transferencia,
            texto_plano=texto_plano,
        )

    def _obter_lexer(self, linguagem: str):
        try:
            if linguagem and linguagem != "text":
                return get_lexer_by_name(linguagem, stripall=False)
        except ClassNotFound:
            pass
        return TextLexer()

    def _extrair_linguagem_bloco(self, tag_code: Tag | None) -> str:
        if not tag_code:
            return "text"
        classes = tag_code.get("class", [])
        for classe in classes:
            if isinstance(classe, str) and classe.startswith("language-"):
                return classe.removeprefix("language-") or "text"
        return "text"

    def _construir_html_preview(self, html_bruto: str) -> str:
        sopa = BeautifulSoup(html_bruto, "html.parser")

        for cb in sopa.select('input[type="checkbox"]'):
            cb.attrs.pop("disabled", None)

        for pre in sopa.find_all("pre"):
            tag_code = pre.find("code")
            linguagem = self._extrair_linguagem_bloco(tag_code)
            codigo_texto = tag_code.get_text() if tag_code else pre.get_text()
            lexer = self._obter_lexer(linguagem)
            codigo_destacado = highlight(codigo_texto, lexer, self._formatador_preview)
            bloco_id = f"bloco-codigo-{uuid.uuid4().hex[:8]}"

            html_bloco = f"""
            <div class="code-container" id="{bloco_id}">
                <div class="code-header">
                    <span class="lang-badge">{html_stdlib.escape(linguagem)}</span>
                    <div class="code-actions">
                        <button type="button" class="code-btn" data-copiar-bloco="{bloco_id}">
                            <span>Copiar</span>
                        </button>
                    </div>
                </div>
                <div class="code-body">
                    <pre><code class="language-{html_stdlib.escape(linguagem)}">{codigo_destacado}</code></pre>
                </div>
            </div>
            """
            fragmento = BeautifulSoup(html_bloco, "html.parser")
            pre.replace_with(fragmento)

        return str(sopa)

    def _construir_html_transferencia(self, html_bruto: str) -> str:
        sopa = BeautifulSoup(html_bruto, "html.parser")

        for cb in sopa.select('input[type="checkbox"]'):
            marcado = cb.has_attr("checked")
            cb.replace_with("☑ " if marcado else "☐ ")

        estilos_tags = {
            "h1": "font-size: 20pt; border-bottom: 1px solid #d0d7de; padding-bottom: 4pt; margin: 14pt 0 8pt 0;",
            "h2": "font-size: 16pt; border-bottom: 1px solid #d0d7de; padding-bottom: 3pt; margin: 12pt 0 6pt 0;",
            "h3": "font-size: 13pt; margin: 10pt 0 4pt 0;",
            "p": "margin: 0 0 10pt 0; line-height: 1.5;",
            "blockquote": "border-left: 3pt solid #d0d7de; padding: 6pt 10pt; color: #57606a; background-color: #f6f8fa; margin: 0 0 10pt 0;",
            "table": "border-collapse: collapse; width: 100%; margin: 0 0 12pt 0;",
            "th": "border: 1px solid #d0d7de; padding: 6pt; background-color: #f6f8fa; font-weight: bold; text-align: left;",
            "td": "border: 1px solid #d0d7de; padding: 6pt; text-align: left;",
        }

        for nome_tag, estilo in estilos_tags.items():
            for tag in sopa.find_all(nome_tag):
                tag["style"] = estilo

        for tag_code in sopa.find_all("code"):
            if tag_code.parent and tag_code.parent.name != "pre":
                tag_code["style"] = (
                    "font-family: Consolas, monospace; background-color: #f0f2f4; "
                    "padding: 1pt 3pt; border-radius: 3pt; font-size: 9.5pt;"
                )

        for pre in sopa.find_all("pre"):
            tag_code = pre.find("code")
            linguagem = self._extrair_linguagem_bloco(tag_code)
            codigo_texto = tag_code.get_text() if tag_code else pre.get_text()
            lexer = self._obter_lexer(linguagem)
            codigo_destacado = highlight(
                codigo_texto, lexer, self._formatador_transferencia
            )

            pre["style"] = (
                "background-color: #f6f8fa; border: 1px solid #d0d7de; "
                "padding: 8pt; font-family: Consolas, monospace; font-size: 9.5pt; "
                "white-space: pre-wrap; margin: 0 0 10pt 0;"
            )
            pre.clear()
            nova_code = sopa.new_tag("code")
            nova_code["style"] = "font-family: Consolas, monospace; font-size: 9.5pt;"
            nova_code.append(BeautifulSoup(codigo_destacado, "html.parser"))
            pre.append(nova_code)

        return str(sopa)

    def _extrair_texto_plano(self, html_limpo: str) -> str:
        sopa = BeautifulSoup(html_limpo, "html.parser")
        return sopa.get_text("\n").strip()
