(() => {
    const CHAVES_STORAGE = {
temaFormatado: "emp_tema_formatado",
        modo: "emp_modo_atual",
        markdown: "emp_rascunho_markdown",
        html: "emp_rascunho_html",
    };

    const MODO_MD_PARA_FORMATADO = "markdown_para_formatado";
    const MODO_FORMATADO_PARA_MD = "formatado_para_markdown";

    const btnModoMd = document.getElementById("btn-modo-md");
    const btnModoHtml = document.getElementById("btn-modo-html");
    const btnTemaFormatado = document.getElementById("btn-tema-formatado");
const btnLimpar = document.getElementById("btn-limpar");
    const btnDocx = document.getElementById("btn-docx");
    const btnImprimir = document.getElementById("btn-imprimir");
    const btnCopiarResultado = document.getElementById("btn-copiar-resultado");
    const btnEncerrar = document.getElementById("btn-encerrar");

    const tituloOrigem = document.getElementById("titulo-origem");
    const subtituloOrigem = document.getElementById("subtitulo-origem");
    const tituloResultado = document.getElementById("titulo-resultado");
    const subtituloResultado = document.getElementById("subtitulo-resultado");

    const origemMarkdown = document.getElementById("origem-markdown");
    const origemFormatada = document.getElementById("origem-formatada");
    const resultadoFormatado = document.getElementById("resultado-formatado");
    const resultadoMarkdown = document.getElementById("resultado-markdown");

    const resizer = document.getElementById("resizer");
    const paneLeft = document.getElementById("pane-left");
    const workspace = document.getElementById("workspace");
    const toast = document.getElementById("toast");
    const telaEncerrada = document.getElementById("tela-encerrada");

    const TEMA_ESCURO = "escuro";
const TEMA_CLARO = "claro";
let temaFormatadoAtual = TEMA_ESCURO;
let modoAtual = MODO_MD_PARA_FORMATADO;
    let ultimoHtmlTransferencia = "";
    let ultimoTextoPlano = "";
    let timerDebounce = null;
    let estaArrastando = false;

    function mostrarToast(mensagem, ehErro = false) {
        toast.textContent = mensagem;
        toast.classList.toggle("erro", ehErro);
        toast.classList.add("show");
        setTimeout(() => {
            toast.classList.remove("show");
        }, 2500);
    }

    function salvarEstadoLocal() {
        localStorage.setItem(CHAVES_STORAGE.modo, modoAtual);
        localStorage.setItem(CHAVES_STORAGE.markdown, origemMarkdown.value);
        localStorage.setItem(CHAVES_STORAGE.html, origemFormatada.innerHTML);
    }

    async function converterMarkdownParaHtml() {
        const markdown = origemMarkdown.value;
        salvarEstadoLocal();

        if (!markdown.trim()) {
            resultadoFormatado.innerHTML = "";
            ultimoHtmlTransferencia = "";
            ultimoTextoPlano = "";
            return;
        }

        try {
            const resposta = await fetch("/api/converter/markdown-para-html", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown }),
            });
            if (!resposta.ok) {
                throw new Error("Falha ao converter Markdown.");
            }
            const dados = await resposta.json();
            resultadoFormatado.innerHTML = dados.html_preview;
            ultimoHtmlTransferencia = dados.html_area_transferencia;
            ultimoTextoPlano = dados.texto_plano;
        } catch (erro) {
            mostrarToast("Erro ao converter Markdown.", true);
        }
    }

    async function converterHtmlParaMarkdown(htmlExplicito = null, textoPlanoExplicito = "") {
        const html = htmlExplicito !== null ? htmlExplicito : origemFormatada.innerHTML;
        salvarEstadoLocal();

        if (!html.trim() && !textoPlanoExplicito.trim()) {
            resultadoMarkdown.value = "";
            return;
        }

        try {
            const resposta = await fetch("/api/converter/html-para-markdown", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    html,
                    texto_plano: textoPlanoExplicito,
                }),
            });
            if (!resposta.ok) {
                throw new Error("Falha ao converter texto formatado.");
            }
            const dados = await resposta.json();
            resultadoMarkdown.value = dados.markdown;
        } catch (erro) {
            mostrarToast("Erro ao converter texto formatado.", true);
        }
    }

    function aplicarTemaFormatado(tema) {
temaFormatadoAtual = tema === TEMA_CLARO ? TEMA_CLARO : TEMA_ESCURO;
const ehClaro = temaFormatadoAtual === TEMA_CLARO;
resultadoFormatado.classList.toggle("tema-claro", ehClaro);
resultadoFormatado.classList.toggle("tema-escuro", !ehClaro);
origemFormatada.classList.toggle("tema-claro", ehClaro);
origemFormatada.classList.toggle("tema-escuro", !ehClaro);
if (btnTemaFormatado) {
btnTemaFormatado.textContent = ehClaro ? "Fundo: Claro" : "Fundo: Escuro";
btnTemaFormatado.setAttribute("aria-pressed", String(ehClaro));
}
localStorage.setItem(CHAVES_STORAGE.temaFormatado, temaFormatadoAtual);
}

function alternarTemaFormatado() {
const proximoTema = temaFormatadoAtual === TEMA_CLARO ? TEMA_ESCURO : TEMA_CLARO;
aplicarTemaFormatado(proximoTema);
mostrarToast(proximoTema === TEMA_CLARO ? "Painel formatado no modo claro." : "Painel formatado no modo escuro.");
}

function aplicarVisibilidadeModo() {
        const ehMdParaFormatado = modoAtual === MODO_MD_PARA_FORMATADO;

        btnModoMd.classList.toggle("ativo", ehMdParaFormatado);
        btnModoHtml.classList.toggle("ativo", !ehMdParaFormatado);

        origemMarkdown.classList.toggle("oculto", !ehMdParaFormatado);
        origemFormatada.classList.toggle("oculto", ehMdParaFormatado);

        resultadoFormatado.classList.toggle("oculto", !ehMdParaFormatado);
        resultadoMarkdown.classList.toggle("oculto", ehMdParaFormatado);

        btnDocx.classList.toggle("oculto", !ehMdParaFormatado);
        btnImprimir.classList.toggle("oculto", !ehMdParaFormatado);

        if (ehMdParaFormatado) {
            tituloOrigem.textContent = "Origem: Markdown";
            subtituloOrigem.textContent = "Digite ou cole Markdown";
            tituloResultado.textContent = "Resultado: Texto Formatado";
            subtituloResultado.textContent = "Pronto para copiar ou exportar";
        } else {
            tituloOrigem.textContent = "Origem: Texto Formatado";
            subtituloOrigem.textContent = "Cole com Ctrl + V (Word, Docs, Web)";
            tituloResultado.textContent = "Resultado: Markdown";
            subtituloResultado.textContent = "Código Markdown convertido";
        }
    }

    async function alternarModo(novoModo) {
        if (novoModo === modoAtual) {
            return;
        }

        if (novoModo === MODO_FORMATADO_PARA_MD) {
            // Reaproveita o resultado formatado da direita como nova origem na esquerda
            const htmlAtual = ultimoHtmlTransferencia || resultadoFormatado.innerHTML;
            const markdownAtual = origemMarkdown.value;
            modoAtual = novoModo;
            aplicarVisibilidadeModo();
            origemFormatada.innerHTML = htmlAtual;
            resultadoMarkdown.value = markdownAtual;
            if (htmlAtual.trim() && !markdownAtual.trim()) {
                await converterHtmlParaMarkdown(htmlAtual, "");
            }
        } else {
            // Reaproveita o resultado Markdown da direita como nova origem na esquerda
            const markdownGerado = resultadoMarkdown.value;
            modoAtual = novoModo;
            aplicarVisibilidadeModo();
            origemMarkdown.value = markdownGerado;
            await converterMarkdownParaHtml();
        }

        salvarEstadoLocal();
    }

    async function copiarResultado() {
        if (modoAtual === MODO_FORMATADO_PARA_MD) {
            const texto = resultadoMarkdown.value;
            if (!texto.trim()) {
                mostrarToast("Não há resultado Markdown para copiar.", true);
                return;
            }
            await navigator.clipboard.writeText(texto);
            mostrarToast("Resultado Markdown copiado!");
            return;
        }

        if (!ultimoHtmlTransferencia.trim() && !ultimoTextoPlano.trim()) {
            mostrarToast("Não há resultado formatado para copiar.", true);
            return;
        }

        try {
            if (window.ClipboardItem) {
                const item = new ClipboardItem({
                    "text/html": new Blob([ultimoHtmlTransferencia], { type: "text/html" }),
                    "text/plain": new Blob([ultimoTextoPlano], { type: "text/plain" }),
                });
                await navigator.clipboard.write([item]);
            } else {
                await navigator.clipboard.writeText(ultimoTextoPlano);
            }
            mostrarToast("Resultado formatado copiado!");
        } catch (erro) {
            await navigator.clipboard.writeText(ultimoTextoPlano);
            mostrarToast("Resultado copiado como texto simples.");
        }
    }

    async function baixarDocx() {
        const markdown = origemMarkdown.value;
        if (!markdown.trim()) {
            mostrarToast("Digite algum Markdown antes de exportar.", true);
            return;
        }

        try {
            const resposta = await fetch("/api/exportar/docx", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown }),
            });
            if (!resposta.ok) {
                throw new Error("Falha ao gerar arquivo .docx.");
            }
            const blob = await resposta.blob();
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.href = url;
            link.download = "documento-markdown.docx";
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
            mostrarToast("Arquivo .docx baixado com sucesso!");
        } catch (erro) {
            mostrarToast("Erro ao gerar documento Word (.docx).", true);
        }
    }

    function limparAtual() {
        if (modoAtual === MODO_MD_PARA_FORMATADO) {
            origemMarkdown.value = "";
            resultadoFormatado.innerHTML = "";
            ultimoHtmlTransferencia = "";
            ultimoTextoPlano = "";
        } else {
            origemFormatada.innerHTML = "";
            resultadoMarkdown.value = "";
        }
        salvarEstadoLocal();
        mostrarToast("Painel limpo.");
    }

    async function encerrarAplicacao() {
        try {
            await fetch("/api/sistema/encerrar", { method: "POST" });
        } catch (_) {
            // Servidor pode encerrar antes de completar
        }
        telaEncerrada.classList.remove("oculto");
        window.close();
    }

    // Eventos de alternância e botões principais
    btnModoMd.addEventListener("click", () => alternarModo(MODO_MD_PARA_FORMATADO));
    btnModoHtml.addEventListener("click", () => alternarModo(MODO_FORMATADO_PARA_MD));
    if (btnTemaFormatado) {
btnTemaFormatado.addEventListener("click", alternarTemaFormatado);
}
btnLimpar.addEventListener("click", limparAtual);
    btnDocx.addEventListener("click", baixarDocx);
    btnImprimir.addEventListener("click", () => window.print());
    btnCopiarResultado.addEventListener("click", copiarResultado);
    btnEncerrar.addEventListener("click", encerrarAplicacao);

    // Entrada Markdown com debounce e suporte a TAB
    origemMarkdown.addEventListener("input", () => {
        clearTimeout(timerDebounce);
        timerDebounce = setTimeout(converterMarkdownParaHtml, 180);
    });

    origemMarkdown.addEventListener("keydown", (e) => {
        if (e.key === "Tab") {
            e.preventDefault();
            const inicio = origemMarkdown.selectionStart;
            const fim = origemMarkdown.selectionEnd;
            origemMarkdown.value =
                origemMarkdown.value.substring(0, inicio) +
                "    " +
                origemMarkdown.value.substring(fim);
            origemMarkdown.selectionStart = origemMarkdown.selectionEnd = inicio + 4;
            clearTimeout(timerDebounce);
            timerDebounce = setTimeout(converterMarkdownParaHtml, 100);
        }
    });

    // Entrada Formatada: captura Ctrl + V preservando text/html da área de transferência
    origemFormatada.addEventListener("paste", (e) => {
        const html = e.clipboardData?.getData("text/html") || "";
        const texto = e.clipboardData?.getData("text/plain") || "";

        if (html) {
            e.preventDefault();
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, "text/html");
            doc.querySelectorAll("style, meta, script, link, title").forEach((el) => el.remove());
            origemFormatada.innerHTML = doc.body.innerHTML;
            converterHtmlParaMarkdown(html, texto);
        } else {
            setTimeout(() => {
                converterHtmlParaMarkdown(origemFormatada.innerHTML, texto);
            }, 0);
        }
    });

    origemFormatada.addEventListener("input", () => {
        clearTimeout(timerDebounce);
        timerDebounce = setTimeout(() => {
            converterHtmlParaMarkdown(origemFormatada.innerHTML, origemFormatada.innerText);
        }, 180);
    });

    // Cópia individual de bloco de código e checkboxes interativos no preview
    resultadoFormatado.addEventListener("click", async (e) => {
        const botao = e.target.closest("[data-copiar-bloco]");
        if (!botao) {
            return;
        }
        const blocoId = botao.getAttribute("data-copiar-bloco");
        const container = document.getElementById(blocoId);
        const codigo = container?.querySelector("code")?.innerText || "";
        if (!codigo) {
            return;
        }
        await navigator.clipboard.writeText(codigo);
        const span = botao.querySelector("span");
        const textoOriginal = span.textContent;
        span.textContent = "Copiado!";
        botao.style.backgroundColor = "#FF6B00";
        setTimeout(() => {
            span.textContent = textoOriginal;
            botao.style.backgroundColor = "";
        }, 1800);
    });

    resultadoFormatado.addEventListener("change", (e) => {
        if (e.target && e.target.type === "checkbox") {
            const checkboxes = Array.from(
                resultadoFormatado.querySelectorAll('input[type="checkbox"]')
            );
            const indice = checkboxes.indexOf(e.target);
            if (indice === -1) {
                return;
            }
            const marcado = e.target.checked;
            let contador = 0;
            origemMarkdown.value = origemMarkdown.value.replace(/\[([ xX])\]/g, (trecho) => {
                if (contador === indice) {
                    contador++;
                    return marcado ? "[x]" : "[ ]";
                }
                contador++;
                return trecho;
            });
            converterMarkdownParaHtml();
        }
    });

    // Divisor arrastável entre painéis
    resizer.addEventListener("mousedown", () => {
        estaArrastando = true;
        resizer.classList.add("dragging");
        document.body.style.cursor = "col-resize";
    });

    document.addEventListener("mousemove", (e) => {
        if (!estaArrastando) {
            return;
        }
        const novaLargura = e.clientX - workspace.offsetLeft;
        if (novaLargura > 250 && novaLargura < window.innerWidth - 250) {
            paneLeft.style.width = `${novaLargura}px`;
        }
    });

    document.addEventListener("mouseup", () => {
        if (estaArrastando) {
            estaArrastando = false;
            resizer.classList.remove("dragging");
            document.body.style.cursor = "default";
        }
    });

    // Restauração de rascunho ao abrir a página
    function inicializar() {
const temaSalvo = localStorage.getItem(CHAVES_STORAGE.temaFormatado);
aplicarTemaFormatado(temaSalvo === TEMA_CLARO ? TEMA_CLARO : TEMA_ESCURO);
        const modoSalvo = localStorage.getItem(CHAVES_STORAGE.modo);
        const mdSalvo = localStorage.getItem(CHAVES_STORAGE.markdown) || "";
        const htmlSalvo = localStorage.getItem(CHAVES_STORAGE.html) || "";

        if (modoSalvo === MODO_FORMATADO_PARA_MD) {
            modoAtual = MODO_FORMATADO_PARA_MD;
            origemFormatada.innerHTML = htmlSalvo;
            origemMarkdown.value = mdSalvo;
            aplicarVisibilidadeModo();
            if (htmlSalvo.trim()) {
                converterHtmlParaMarkdown(htmlSalvo, "");
            }
        } else {
            modoAtual = MODO_MD_PARA_FORMATADO;
            origemMarkdown.value = mdSalvo;
            origemFormatada.innerHTML = htmlSalvo;
            aplicarVisibilidadeModo();
            if (mdSalvo.trim()) {
                converterMarkdownParaHtml();
            }
        }
    }

    inicializar();
})();
