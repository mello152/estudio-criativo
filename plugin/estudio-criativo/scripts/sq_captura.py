"""Capturas de tela reais do site do cliente (celular e computador) com Playwright + dados basicos da pagina."""
import json
import os
import re
from urllib.parse import urlparse

from sq_common import ErroSquad

JS_DADOS = r"""
() => {
  const txt = (el) => (el && el.textContent || '').replace(/\s+/g, ' ').trim();
  const meta = (n) => { const m = document.querySelector(`meta[name="${n}"],meta[property="${n}"]`); return m ? m.content : ''; };
  const cor = (el, p) => el ? getComputedStyle(el)[p] : '';
  const botao = document.querySelector('button, a.btn, .btn, [class*="button"], [class*="btn"]');
  const h = [...document.querySelectorAll('h1,h2,h3')].map(txt).filter(Boolean).slice(0, 15);
  const fontes = [...new Set([...document.querySelectorAll('h1,h2,body,p,button')].map(e => getComputedStyle(e).fontFamily))].slice(0, 5);
  const logo = document.querySelector('img[alt*="logo" i], img[src*="logo" i], header img, .logo img');
  return {
    titulo: document.title, descricao: meta('description') || meta('og:description'),
    og_imagem: meta('og:image'), cor_tema: meta('theme-color'),
    cor_fundo: cor(document.body, 'backgroundColor'), cor_texto: cor(document.body, 'color'),
    cor_botao: cor(botao, 'backgroundColor'), cor_texto_botao: cor(botao, 'color'), texto_botao: txt(botao).slice(0, 60),
    titulos: h, fontes: fontes, logo_url: logo ? logo.src : '',
    links: [...document.querySelectorAll('a[href^="https://wa.me"], a[href^="tel:"], a[href^="mailto:"], a[href*="instagram.com"]')].map(a => a.href).slice(0, 8)
  };
}
"""


def _rgb_hex(s):
    m = re.match(r"rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)", s or "")
    if not m:
        return None
    if m.group(4) is not None and float(m.group(4)) == 0:
        return None
    return "#%02X%02X%02X" % tuple(int(m.group(i)) for i in (1, 2, 3))


def _rolar_tudo(pagina):
    # rola ate o fim para carregar imagens com lazy-load, depois volta ao topo
    pagina.evaluate("""async () => {
        const passo = window.innerHeight * 0.8;
        for (let y = 0; y < document.body.scrollHeight && y < 30000; y += passo) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
        }
        window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 400));
    }""")


def capturar(p, base_dir="."):
    url = p.get("url")
    if not url:
        raise ErroSquad("informe 'url'")
    if not re.match(r"^https?://", url) and not url.startswith("file:"):
        url = "https://" + url
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise ErroSquad("Playwright nao instalado. Rode o instalador da squad de novo.")
    host = urlparse(url).netloc or "local"
    saida = p.get("saida") or os.path.join("fontes", "capturas", re.sub(r"[^a-z0-9.-]", "-", host.lower()))
    if not os.path.isabs(saida):
        saida = os.path.join(base_dir, saida)
    os.makedirs(saida, exist_ok=True)
    altura_max = int(p.get("altura_max", 9000))
    arquivos, dados, avisos = {}, {}, []
    with sync_playwright() as pw:
        from sq_common import config
        exe = config().get("chromium")  # navegador ja instalado (opcional), ex.: Chrome do sistema
        nav = pw.chromium.launch(args=["--no-sandbox"], **({"executable_path": exe} if exe else {}))
        perfis = [("celular", {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 3,
                               "is_mobile": True, "has_touch": True,
                               "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
                                             "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"}),
                  ("desktop", {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 1.5})]
        for nome, opts in perfis:
            ctx = nav.new_context(locale="pt-BR", **opts)
            pagina = ctx.new_page()
            try:
                pagina.goto(url, wait_until="networkidle", timeout=45000)
            except Exception:
                try:
                    pagina.goto(url, wait_until="load", timeout=45000)
                    avisos.append(f"{nome}: a pagina nao ficou ociosa; captura feita apos o carregamento")
                except Exception as e:
                    ctx.close()
                    raise ErroSquad(f"nao consegui abrir {url}: {e}")
            pagina.wait_for_timeout(int(p.get("espera_ms", 1200)))
            _rolar_tudo(pagina)
            tela = os.path.join(saida, f"{nome}.png")
            pagina.screenshot(path=tela)
            completo = os.path.join(saida, f"{nome}-completo.png")
            alt = min(altura_max, pagina.evaluate("document.documentElement.scrollHeight"))
            pagina.screenshot(path=completo, full_page=True,
                              clip={"x": 0, "y": 0, "width": opts["viewport"]["width"], "height": alt})
            arquivos[nome] = tela
            arquivos[f"{nome}_completo"] = completo
            if nome == "desktop":
                dados = pagina.evaluate(JS_DADOS)
            ctx.close()
        nav.close()
    sugestao_cores = {k: v for k, v in {
        "fundo": _rgb_hex(dados.get("cor_fundo")),
        "texto": _rgb_hex(dados.get("cor_texto")),
        "destaque": _rgb_hex(dados.get("cor_botao")) or (dados.get("cor_tema") or None),
        "destaque_texto": _rgb_hex(dados.get("cor_texto_botao")),
    }.items() if v}
    info = {"ok": True, "url": url, "arquivos": arquivos, "pagina": dados, "sugestao_cores_marca": sugestao_cores,
            "avisos": avisos,
            "uso": "Use celular_completo/desktop_completo nas cenas 'celular'/'navegador' do reel (rolam a pagina) "
                   "e celular/desktop nos slides 'celular'/'navegador' das artes."}
    with open(os.path.join(saida, "site.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    return info
