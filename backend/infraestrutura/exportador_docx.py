from io import BytesIO
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from markdown_it import MarkdownIt
from mdit_py_plugins.tasklists import tasklists_plugin


class ExportadorDocx:
    """Gera um arquivo Word (.docx) nativo a partir de Markdown."""

    def __init__(self) -> None:
        self._parser = (
            MarkdownIt("commonmark", {"breaks": True, "html": False})
            .enable(["table", "strikethrough"])
            .use(tasklists_plugin, enabled=True)
        )

    def gerar_docx(self, markdown: str) -> bytes:
        """Converte o Markdown em um documento .docx válido em memória."""
        html = self._parser.render(markdown)
        sopa = BeautifulSoup(html, "html.parser")
        documento = Document()
        self._configurar_estilo_padrao(documento)

        elementos = sopa.body.contents if sopa.body else sopa.contents
        for elemento in elementos:
            if isinstance(elemento, Tag):
                self._processar_bloco(documento, elemento)

        buffer = BytesIO()
        documento.save(buffer)
        return buffer.getvalue()

    def _configurar_estilo_padrao(self, documento: Document) -> None:
        estilo = documento.styles["Normal"]
        estilo.font.name = "Calibri"
        estilo.font.size = Pt(11)
        estilo.font.color.rgb = RGBColor(0x1F, 0x23, 0x28)

    def _processar_bloco(self, documento: Document, tag: Tag, nivel_lista: int = 0) -> None:
        nome = tag.name.lower()

        if nome in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            nivel = int(nome[1])
            heading = documento.add_heading(level=min(nivel, 6))
            self._adicionar_inline(heading, tag)
            return

        if nome == "p":
            paragrafo = documento.add_paragraph()
            paragrafo.paragraph_format.space_after = Pt(8)
            self._adicionar_inline(paragrafo, tag)
            return

        if nome == "blockquote":
            for filho in tag.find_all(["p", "ul", "ol"], recursive=False) or [tag]:
                paragrafo = documento.add_paragraph()
                paragrafo.paragraph_format.left_indent = Inches(0.35)
                paragrafo.paragraph_format.space_after = Pt(6)
                self._aplicar_borda_esquerda(paragrafo, "D0D7DE")
                self._aplicar_sombreamento(paragrafo, "F6F8FA")
                self._adicionar_inline(paragrafo, filho, italico=True, cor=RGBColor(0x57, 0x60, 0x6A))
            return

        if nome == "pre":
            codigo = tag.get_text().rstrip("\n")
            paragrafo = documento.add_paragraph()
            paragrafo.paragraph_format.space_before = Pt(4)
            paragrafo.paragraph_format.space_after = Pt(8)
            paragrafo.paragraph_format.left_indent = Inches(0.15)
            paragrafo.paragraph_format.right_indent = Inches(0.15)
            self._aplicar_sombreamento(paragrafo, "F6F8FA")
            self._aplicar_borda_caixa(paragrafo, "D0D7DE")
            run = paragrafo.add_run(codigo)
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            return

        if nome in {"ul", "ol"}:
            eh_ordenada = nome == "ol"
            for item in tag.find_all("li", recursive=False):
                self._processar_item_lista(documento, item, eh_ordenada, nivel_lista)
            return

        if nome == "table":
            self._processar_tabela(documento, tag)
            return

        if nome == "hr":
            paragrafo = documento.add_paragraph()
            self._aplicar_borda_inferior(paragrafo, "D0D7DE")
            return

        for filho in tag.children:
            if isinstance(filho, Tag):
                self._processar_bloco(documento, filho, nivel_lista)

    def _processar_item_lista(
        self, documento: Document, item: Tag, eh_ordenada: bool, nivel_lista: int
    ) -> None:
        checkbox = item.find("input", attrs={"type": "checkbox"}, recursive=False)
        if not checkbox:
            primeiro_p = item.find("p", recursive=False)
            if primeiro_p:
                checkbox = primeiro_p.find("input", attrs={"type": "checkbox"}, recursive=False)

        if checkbox:
            paragrafo = documento.add_paragraph()
            paragrafo.paragraph_format.left_indent = Inches(0.25 * (nivel_lista + 1))
            simbolo = "☑ " if checkbox.has_attr("checked") else "☐ "
            paragrafo.add_run(simbolo)
        else:
            estilo = "List Number" if eh_ordenada else "List Bullet"
            paragrafo = documento.add_paragraph(style=estilo)
            if nivel_lista > 0:
                paragrafo.paragraph_format.left_indent = Inches(0.25 * (nivel_lista + 1))

        for filho in item.children:
            if isinstance(filho, Tag) and filho.name in {"ul", "ol"}:
                self._processar_bloco(documento, filho, nivel_lista + 1)
            elif isinstance(filho, Tag) and filho.name == "input":
                continue
            elif isinstance(filho, Tag) and filho.name == "p":
                self._adicionar_inline(paragrafo, filho)
            else:
                self._adicionar_inline_no(paragrafo, filho)

    def _processar_tabela(self, documento: Document, tag_tabela: Tag) -> None:
        linhas_html = tag_tabela.find_all("tr")
        if not linhas_html:
            return

        max_colunas = max(len(tr.find_all(["th", "td"])) for tr in linhas_html)
        if max_colunas == 0:
            return

        tabela = documento.add_table(rows=len(linhas_html), cols=max_colunas)
        tabela.style = "Table Grid"

        for idx_linha, tr in enumerate(linhas_html):
            celulas = tr.find_all(["th", "td"])
            for idx_col, celula_html in enumerate(celulas):
                celula_docx = tabela.cell(idx_linha, idx_col)
                paragrafo = celula_docx.paragraphs[0]
                eh_cabecalho = celula_html.name == "th"
                if eh_cabecalho:
                    self._aplicar_sombreamento_celula(celula_docx, "F6F8FA")
                self._adicionar_inline(paragrafo, celula_html, negrito=eh_cabecalho)

        documento.add_paragraph().paragraph_format.space_after = Pt(4)

    def _adicionar_inline(
        self,
        paragrafo,
        tag: Tag,
        negrito: bool = False,
        italico: bool = False,
        tachado: bool = False,
        codigo: bool = False,
        cor: RGBColor | None = None,
    ) -> None:
        for filho in tag.children:
            self._adicionar_inline_no(
                paragrafo,
                filho,
                negrito=negrito,
                italico=italico,
                tachado=tachado,
                codigo=codigo,
                cor=cor,
            )

    def _adicionar_inline_no(
        self,
        paragrafo,
        no,
        negrito: bool = False,
        italico: bool = False,
        tachado: bool = False,
        codigo: bool = False,
        cor: RGBColor | None = None,
    ) -> None:
        if isinstance(no, NavigableString):
            texto = str(no)
            if not texto:
                return
            run = paragrafo.add_run(texto)
            run.bold = negrito
            run.italic = italico
            run.font.strike = tachado
            if cor:
                run.font.color.rgb = cor
            if codigo:
                run.font.name = "Consolas"
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(0x09, 0x69, 0xDA)
            return

        if not isinstance(no, Tag):
            return

        nome = no.name.lower()
        if nome == "br":
            paragrafo.add_run("\n")
        elif nome == "input" and no.get("type") == "checkbox":
            return
        elif nome in {"strong", "b"}:
            self._adicionar_inline(paragrafo, no, True, italico, tachado, codigo, cor)
        elif nome in {"em", "i"}:
            self._adicionar_inline(paragrafo, no, negrito, True, tachado, codigo, cor)
        elif nome in {"s", "del"}:
            self._adicionar_inline(paragrafo, no, negrito, italico, True, codigo, cor)
        elif nome == "code":
            self._adicionar_inline(paragrafo, no, negrito, italico, tachado, True, cor)
        elif nome == "a":
            href = no.get("href", "")
            self._adicionar_inline(
                paragrafo, no, negrito, italico, tachado, codigo, RGBColor(0x09, 0x69, 0xDA)
            )
            if href and href != no.get_text():
                run_url = paragrafo.add_run(f" ({href})")
                run_url.font.size = Pt(9)
                run_url.font.color.rgb = RGBColor(0x57, 0x60, 0x6A)
        else:
            self._adicionar_inline(paragrafo, no, negrito, italico, tachado, codigo, cor)

    def _aplicar_sombreamento(self, paragrafo, hex_cor: str) -> None:
        p_pr = paragrafo._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_cor)
        p_pr.append(shd)

    def _aplicar_sombreamento_celula(self, celula, hex_cor: str) -> None:
        tc_pr = celula._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_cor)
        tc_pr.append(shd)

    def _aplicar_borda_esquerda(self, paragrafo, hex_cor: str) -> None:
        p_pr = paragrafo._p.get_or_add_pPr()
        p_bdr = OxmlElement("w:pBdr")
        borda = OxmlElement("w:left")
        borda.set(qn("w:val"), "single")
        borda.set(qn("w:sz"), "18")
        borda.set(qn("w:space"), "8")
        borda.set(qn("w:color"), hex_cor)
        p_bdr.append(borda)
        p_pr.append(p_bdr)

    def _aplicar_borda_inferior(self, paragrafo, hex_cor: str) -> None:
        p_pr = paragrafo._p.get_or_add_pPr()
        p_bdr = OxmlElement("w:pBdr")
        borda = OxmlElement("w:bottom")
        borda.set(qn("w:val"), "single")
        borda.set(qn("w:sz"), "12")
        borda.set(qn("w:space"), "4")
        borda.set(qn("w:color"), hex_cor)
        p_bdr.append(borda)
        p_pr.append(p_bdr)

    def _aplicar_borda_caixa(self, paragrafo, hex_cor: str) -> None:
        p_pr = paragrafo._p.get_or_add_pPr()
        p_bdr = OxmlElement("w:pBdr")
        for lado in ("top", "left", "bottom", "right"):
            borda = OxmlElement(f"w:{lado}")
            borda.set(qn("w:val"), "single")
            borda.set(qn("w:sz"), "4")
            borda.set(qn("w:space"), "6")
            borda.set(qn("w:color"), hex_cor)
            p_bdr.append(borda)
        p_pr.append(p_bdr)
