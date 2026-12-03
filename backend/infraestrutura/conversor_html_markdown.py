import re
from bs4 import BeautifulSoup, Comment, Tag
from markdownify import MarkdownConverter

from backend.dominio.modelos import ResultadoHtmlParaMarkdown


class _ConversorMarkdownCustomizado(MarkdownConverter):
    """Extensão do MarkdownConverter com suporte a blocos de código e checkboxes."""

    def convert_pre(self, el: Tag, text: str, *args, **kwargs) -> str:
        if not text:
            return ""
        tag_code = el.find("code")
        linguagem = ""
        if tag_code and tag_code.get("class"):
            for classe in tag_code.get("class", []):
                if isinstance(classe, str) and classe.startswith("language-"):
                    linguagem = classe.removeprefix("language-")
                    break

        conteudo = tag_code.get_text() if tag_code else el.get_text()
        conteudo = conteudo.rstrip("\n")
        return f"\n```{linguagem}\n{conteudo}\n```\n\n"

    def convert_input(self, el: Tag, text: str, *args, **kwargs) -> str:
        if el.get("type") == "checkbox":
            return "[x] " if el.has_attr("checked") else "[ ] "
        return ""


class ConversorHtmlParaMarkdown:
    """Higieniza HTML vindo do Word, Google Docs ou Web e converte para Markdown."""

    def converter(self, html: str, texto_plano: str = "") -> ResultadoHtmlParaMarkdown:
        """Limpa o HTML de origem e o converte em Markdown."""
        if not (html or "").strip():
            return ResultadoHtmlParaMarkdown(markdown=(texto_plano or "").strip())

        html_limpo = self._higienizar_html(html)
        conversor = _ConversorMarkdownCustomizado(
            heading_style="ATX",
            bullets="-",
            strong_em_symbol="*",
        )
        markdown_bruto = conversor.convert(html_limpo)
        markdown_limpo = self._normalizar_espacos(markdown_bruto)
        return ResultadoHtmlParaMarkdown(markdown=markdown_limpo)

    def _higienizar_html(self, html: str) -> str:
        sopa = BeautifulSoup(html, "html.parser")

        for comentario in sopa.find_all(string=lambda texto: isinstance(texto, Comment)):
            comentario.extract()

        for tag_removivel in sopa.find_all(["style", "meta", "script", "link", "title"]):
            tag_removivel.decompose()

        # Remove cabeçalhos visuais caso o usuário cole do próprio preview
        for header_codigo in sopa.select(".code-header"):
            header_codigo.decompose()

        # Corrige tags <b> com font-weight normal inseridas pelo Google Docs
        for tag_b in list(sopa.find_all("b")):
            estilo = (tag_b.get("style") or "").lower()
            if "font-weight:normal" in estilo.replace(" ", "") or "font-weight:400" in estilo.replace(" ", ""):
                tag_b.unwrap()

        # Converte spans estilizados (Google Docs / Word) em tags semânticas
        for span in list(sopa.find_all("span")):
            estilo = (span.get("style") or "").lower().replace(" ", "")
            eh_negrito = "font-weight:bold" in estilo or any(
                f"font-weight:{peso}" in estilo for peso in ("600", "700", "800", "900")
            )
            eh_italico = "font-style:italic" in estilo
            eh_tachado = "text-decoration:line-through" in estilo

            if not (eh_negrito or eh_italico or eh_tachado):
                continue

            conteudo_atual = list(span.contents)
            alvo = span
            alvo.clear()

            for item in conteudo_atual:
                alvo.append(item)

            if eh_tachado:
                del_tag = sopa.new_tag("del")
                for filho in list(alvo.contents):
                    del_tag.append(filho.extract())
                alvo.append(del_tag)
                alvo = del_tag

            if eh_italico:
                em_tag = sopa.new_tag("em")
                for filho in list(alvo.contents):
                    em_tag.append(filho.extract())
                alvo.append(em_tag)
                alvo = em_tag

            if eh_negrito:
                strong_tag = sopa.new_tag("strong")
                for filho in list(alvo.contents):
                    strong_tag.append(filho.extract())
                alvo.append(strong_tag)

        # Normaliza listas de tarefas que usam símbolos Unicode ☑ / ☐
        for li in sopa.find_all("li"):
            if not li.find("input", attrs={"type": "checkbox"}):
                texto_inicio = li.get_text()
                if texto_inicio.startswith("☑ "):
                    li.contents[0].replace_with("[x] " + str(li.contents[0])[2:])
                elif texto_inicio.startswith("☐ "):
                    li.contents[0].replace_with("[ ] " + str(li.contents[0])[2:])

        corpo = sopa.body if sopa.body else sopa
        return str(corpo)

    def _normalizar_espacos(self, markdown: str) -> str:
        texto = re.sub(r"\n{3,}", "\n\n", markdown)
        linhas = [linha.rstrip() for linha in texto.splitlines()]
        return "\n".join(linhas).strip()
