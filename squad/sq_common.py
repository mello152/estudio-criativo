"""Utilidades compartilhadas do motor da squad (configuracao, marca, fontes, texto, imagens)."""
import json
import math
import os
import re
import shutil
import sys
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

try:  # fotos de iPhone (.heic) - opcional: pip install pillow-heif
    from pillow_heif import register_heif_opener
    register_heif_opener()
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES_DIR = os.path.join(AQUI, "fontes")

FORMATOS = {
    "feed": (1080, 1350),
    "retrato": (1080, 1440),  # 3:4 - grade do perfil do Instagram e modo foto do TikTok
    "story": (1080, 1920),
    "status": (1080, 1920),
    "reels": (1080, 1920),
    "quadrado": (1080, 1080),
    "paisagem": (1920, 1080),
}

# Margens seguras (esq, topo, dir, base). Em 9:16 a interface dos apps cobre topo, base e lateral direita.
SEGURO = {
    (1080, 1350): (90, 90, 90, 90),
    (1080, 1440): (90, 100, 90, 110),
    (1080, 1080): (80, 80, 80, 80),
    (1920, 1080): (110, 80, 110, 80),
    (1080, 1920): (80, 230, 140, 420),
}


class ErroSquad(Exception):
    pass


def emitir(obj):
    """Imprime o resultado em JSON (lido pelo agente no Claude Code ou no Gemini CLI)."""
    print(json.dumps(obj, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------- configuracao

def _ler_env(caminho):
    """Le um arquivo .env simples (CHAVE=valor) sem sobrescrever variaveis ja definidas."""
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            k, v = linha.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


@lru_cache(maxsize=1)
def config():
    """Configuracao: squad/config.json (gerado pelo instalador) + chaves no .env da pasta do estudio
    ou nas variaveis de ambiente. Nunca grave chaves dentro do config.json versionado."""
    cfg = {
        "ffmpeg": "ffmpeg",
        "ffprobe": "ffprobe",
        "workers": 2,
        # gerador de imagem: "gemini", "openai" (endpoint compativel, ex.: 9Router) ou "cloudflare" (Flux)
        "provedor_imagem": None,
        "modelos_imagem_gemini": ["gemini-2.5-flash-image"],
        "modelos_imagem": ["gpt-image-1"],
        "modelos_imagem_cloudflare": ["@cf/black-forest-labs/flux-1-schnell"],
        "modelo_cinema": "gemini-3.5-flash-lite",
        "base_url": None,
        "api_key": None,
        "cloudflare_account_id": None,
        "cloudflare_api_token": None,
    }
    p = os.path.join(AQUI, "config.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            cfg.update(json.load(f))
    if os.environ.get("ESTUDIO_DIR"):
        _ler_env(os.path.join(os.environ["ESTUDIO_DIR"], ".env"))
    _ler_env(os.path.join(os.path.dirname(AQUI), ".env"))
    cfg["gemini_key"] = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or cfg.get("gemini_key")
    cfg["base_url"] = os.environ.get("IMAGEM_BASE_URL") or os.environ.get("NINEROUTER_URL") or cfg.get("base_url")
    cfg["api_key"] = os.environ.get("IMAGEM_API_KEY") or os.environ.get("NINEROUTER_KEY") or cfg.get("api_key")
    cfg["cloudflare_account_id"] = os.environ.get("CLOUDFLARE_ACCOUNT_ID") or cfg.get("cloudflare_account_id")
    cfg["cloudflare_api_token"] = os.environ.get("CLOUDFLARE_API_TOKEN") or cfg.get("cloudflare_api_token")
    if not cfg.get("provedor_imagem"):
        if cfg["gemini_key"]:
            cfg["provedor_imagem"] = "gemini"
        elif cfg["base_url"]:
            cfg["provedor_imagem"] = "openai"
        elif cfg["cloudflare_account_id"] and cfg["cloudflare_api_token"]:
            cfg["provedor_imagem"] = "cloudflare"
    return cfg


def bin_ffmpeg():
    exe = config()["ffmpeg"]
    if os.path.isabs(exe) and os.path.exists(exe):
        return exe
    found = shutil.which(exe)
    if not found:
        raise ErroSquad("ffmpeg nao encontrado. Instale o ffmpeg ou ajuste squad/config.json.")
    return found


def bin_ffprobe():
    exe = config()["ffprobe"]
    if os.path.isabs(exe) and os.path.exists(exe):
        return exe
    found = shutil.which(exe)
    if not found:
        # tenta ao lado do ffmpeg
        ff = bin_ffmpeg()
        cand = os.path.join(os.path.dirname(ff), "ffprobe" + (".exe" if ff.endswith(".exe") else ""))
        if os.path.exists(cand):
            return cand
        raise ErroSquad("ffprobe nao encontrado.")
    return found


def ler_params(args):
    """Le parametros de --params (JSON) ou --spec (arquivo JSON)."""
    if getattr(args, "params", None):
        return json.loads(args.params)
    if getattr(args, "spec", None):
        with open(args.spec, encoding="utf-8") as f:
            return json.load(f)
    return {}


# ---------------------------------------------------------------- marca

MARCA_PADRAO = {
    "nome": "",
    "handle": "",
    "site": "",
    "contato": "",
    "logo": None,
    "cores": {
        "fundo": "#0F1115",
        "superficie": "#1A1D24",
        "texto": "#F5F5F2",
        "texto_suave": "#A9ADB8",
        "destaque": "#FF6B35",
        "destaque_texto": "#FFFFFF",
        "claro": "#F6F3EE",
        "claro_texto": "#16181D",
    },
    "fonte_titulo": "Poppins-Bold",
    "fonte_texto": "Poppins-Regular",
    "fonte_media": "Poppins-Medium",
}


def carregar_marca(valor, base_dir="."):
    """valor pode ser um caminho para marca.json, um dict ou None (procura marca/marca.json)."""
    dados = {}
    if isinstance(valor, dict):
        dados = valor
    else:
        caminho = valor or os.path.join(base_dir, "marca", "marca.json")
        if caminho and os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                dados = json.load(f)
            base_dir = os.path.dirname(os.path.abspath(caminho))
            # caminhos dentro do marca.json sao relativos a pasta do projeto (pai de marca/)
            if os.path.basename(base_dir) == "marca":
                base_dir = os.path.dirname(base_dir)
    marca = json.loads(json.dumps(MARCA_PADRAO))
    for k, v in dados.items():
        if k == "cores" and isinstance(v, dict):
            marca["cores"].update({kk: vv for kk, vv in v.items() if vv})
        elif v not in (None, ""):
            marca[k] = v
    if marca.get("logo") and not os.path.isabs(marca["logo"]):
        marca["logo"] = os.path.join(base_dir, marca["logo"])
    if marca.get("logo") and not os.path.exists(marca["logo"]):
        marca["logo"] = None
    for k in ("fonte_titulo", "fonte_texto", "fonte_media"):
        f = marca.get(k)
        if f and not os.path.isabs(f) and os.path.exists(os.path.join(base_dir, f)):
            marca[k] = os.path.join(base_dir, f)
    return marca


# ---------------------------------------------------------------- cores

def hex_rgb(h, alpha=None):
    if isinstance(h, (tuple, list)):
        c = tuple(h)
    else:
        h = h.strip().lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    if alpha is not None:
        return c[:3] + (int(alpha),)
    return c


def luminancia(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contraste(a, b):
    la, lb = luminancia(a), luminancia(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def texto_sobre(fundo, opcoes=((255, 255, 255), (17, 17, 17))):
    return max(opcoes, key=lambda c: contraste(c, fundo))


def misturar(a, b, p):
    return tuple(int(round(a[i] + (b[i] - a[i]) * p)) for i in range(3))


def paleta(marca, estilo):
    """Retorna dict de cores RGB para um estilo: escuro, claro ou marca."""
    c = {k: hex_rgb(v) for k, v in marca["cores"].items()}
    if estilo == "claro":
        fundo = c["claro"]
        texto = c["claro_texto"]
        suave = misturar(texto, fundo, 0.35)
        superficie = misturar(fundo, texto, 0.06)
        destaque = c["destaque"]
        if contraste(destaque, fundo) < 2.2:
            destaque = misturar(destaque, texto, 0.4)
    elif estilo == "marca":
        fundo = c["destaque"]
        texto = texto_sobre(fundo, (c["destaque_texto"], c["texto"], c["claro_texto"]))
        suave = misturar(texto, fundo, 0.25)
        superficie = misturar(fundo, texto, 0.12)
        # destaque precisa se diferenciar do texto: usa a cor oposta (claro/escuro) com contraste suficiente
        candidatos = [c["claro"], c["destaque_texto"], (255, 255, 255), c["fundo"], c["claro_texto"]]
        candidatos = [x for x in candidatos if contraste(x, texto) > 3 and contraste(x, fundo) >= 1.9]
        destaque = max(candidatos, key=lambda x: contraste(x, fundo)) if candidatos else texto
    else:
        fundo = c["fundo"]
        texto = c["texto"]
        suave = c["texto_suave"]
        superficie = c["superficie"]
        destaque = c["destaque"]
    return {
        "fundo": fundo,
        "texto": texto,
        "suave": suave,
        "superficie": superficie,
        "destaque": destaque,
        "destaque_texto": texto_sobre(destaque, (c["destaque_texto"], (255, 255, 255), (17, 17, 17))),
    }


# ---------------------------------------------------------------- fontes

_SISTEMA = [
    "/usr/share/fonts", "/usr/local/share/fonts", os.path.expanduser("~/.fonts"),
    os.path.expanduser("~/.local/share/fonts"), "C:\\Windows\\Fonts",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
    "/Library/Fonts", "/System/Library/Fonts",
]


@lru_cache(maxsize=64)
def achar_fonte(nome):
    if not nome:
        nome = "Poppins-Regular"
    if os.path.exists(nome):
        return nome
    local = os.path.join(FONTES_DIR, nome if nome.lower().endswith((".ttf", ".otf")) else nome + ".ttf")
    if os.path.exists(local):
        return local
    alvo = re.sub(r"[^a-z0-9]", "", nome.lower())
    for raiz in _SISTEMA:
        if not os.path.isdir(raiz):
            continue
        for dp, _, arquivos in os.walk(raiz):
            for a in arquivos:
                if a.lower().endswith((".ttf", ".otf")) and re.sub(r"[^a-z0-9]", "", a.lower()[:-4]) == alvo:
                    return os.path.join(dp, a)
    peso = "Bold" if "bold" in nome.lower() or "black" in nome.lower() else (
        "Medium" if "medium" in nome.lower() or "semi" in nome.lower() else "Regular")
    return os.path.join(FONTES_DIR, f"Poppins-{peso}.ttf")


@lru_cache(maxsize=256)
def fonte(nome, tamanho):
    return ImageFont.truetype(achar_fonte(nome), int(tamanho))


# ---------------------------------------------------------------- texto rico (*destaque*)

_TOK = re.compile(r"^(\*)?(.*?)(\*)?([.,!?;:)\]\"'\u2026]*)$", re.S)


def tokens(texto):
    """Divide em palavras mantendo marcacao *destaque* (aceita pontuacao depois do asterisco: *loja*?)."""
    out = []
    destaque = False
    for linha_i, linha in enumerate(str(texto).split("\n")):
        if not linha.strip() and linha_i > 0:
            out.append(("", False, True))  # linha em branco = respiro entre paragrafos
            continue
        primeira = True
        for palavra in linha.split():
            m = _TOK.match(palavra)
            abre, miolo, fecha, pont = m.group(1), m.group(2), m.group(3), m.group(4)
            if abre:
                destaque = True
            limpa = (miolo + pont).replace("*", "")
            if limpa:
                out.append((limpa, destaque, linha_i > 0 and primeira))
                primeira = False
            if fecha:
                destaque = False
    return out


def quebrar(texto, nome_fonte, tamanho, largura):
    """Quebra texto em linhas que cabem na largura. Retorna linhas = [[(palavra, destacada, w)], ...]."""
    f = fonte(nome_fonte, tamanho)
    espaco = f.getlength(" ")
    linhas, atual, w_atual = [], [], 0.0
    for palavra, dest, quebra in tokens(texto):
        w = f.getlength(palavra)
        if atual and (quebra or w_atual + espaco + w > largura):
            linhas.append(atual)
            atual, w_atual = [], 0.0
        if atual:
            w_atual += espaco
        atual.append((palavra, dest, w))
        w_atual += w
    if atual:
        linhas.append(atual)
    return linhas, espaco


def ajustar(texto, nome_fonte, largura, altura, tam_max, tam_min=24, entrelinha=1.12):
    """Maior tamanho de fonte em que o texto cabe na caixa. Retorna (tamanho, linhas, espaco, alt_linha)."""
    tam = int(tam_max)
    while True:
        linhas, espaco = quebrar(texto, nome_fonte, tam, largura)
        alt_linha = tam * entrelinha
        largura_ok = all(sum(w for _, _, w in l) + espaco * (len(l) - 1) <= largura + 1 for l in linhas)
        if (len(linhas) * alt_linha <= altura and largura_ok) or tam <= tam_min:
            return tam, linhas, espaco, alt_linha
        tam = max(tam_min, int(tam * 0.92))


def medir(texto, nome_fonte, largura, altura, tam_max, tam_min=24, entrelinha=1.12):
    """Altura que o texto ocupara na caixa (sem desenhar)."""
    if not texto:
        return 0
    tam, linhas, espaco, alt_linha = ajustar(texto, nome_fonte, largura, altura, tam_max, tam_min, entrelinha)
    return len(linhas) * alt_linha


def desenhar_texto(img, xy, texto, nome_fonte, largura, altura, tam_max, cor, cor_destaque,
                   tam_min=24, alinhar="esquerda", valinhar="topo", entrelinha=1.12, sombra=None):
    """Desenha texto rico ajustado na caixa. Retorna (x0, y0, x1, y1) ocupado."""
    tam, linhas, espaco, alt_linha = ajustar(texto, nome_fonte, largura, altura, tam_max, tam_min, entrelinha)
    f = fonte(nome_fonte, tam)
    d = ImageDraw.Draw(img)
    x, y = xy
    total = len(linhas) * alt_linha
    if valinhar == "centro":
        y += (altura - total) / 2
    elif valinhar == "base":
        y += altura - total
    asc = f.getmetrics()[0]
    y_ini = y
    xs_min, xs_max = 1e9, -1e9
    for linha in linhas:
        lw = sum(w for _, _, w in linha) + espaco * (len(linha) - 1)
        lx = x if alinhar == "esquerda" else (x + (largura - lw) / 2 if alinhar == "centro" else x + largura - lw)
        xs_min, xs_max = min(xs_min, lx), max(xs_max, lx + lw)
        cx = lx
        for palavra, dest, w in linha:
            c = cor_destaque if dest else cor
            if sombra:
                d.text((cx + 3, y + 4 + (alt_linha - tam) / 2), palavra, font=f, fill=sombra)
            d.text((cx, y + (alt_linha - tam) / 2), palavra, font=f, fill=c)
            cx += w + espaco
        y += alt_linha
    _ = asc
    return (int(xs_min), int(y_ini), int(xs_max), int(y_ini + total))


# ---------------------------------------------------------------- imagens

def abrir(caminho):
    if not caminho or not os.path.exists(caminho):
        raise ErroSquad(f"Imagem nao encontrada: {caminho}")
    im = Image.open(caminho)
    im.load()
    try:  # foto de celular vem "deitada" com a rotacao no EXIF
        im = ImageOps.exif_transpose(im)
    except Exception:
        pass
    return im.convert("RGBA")


def cobrir(im, w, h, foco=(0.5, 0.5)):
    """Redimensiona e recorta para preencher w x h (como object-fit: cover)."""
    iw, ih = im.size
    esc = max(w / iw, h / ih)
    nw, nh = max(w, int(math.ceil(iw * esc))), max(h, int(math.ceil(ih * esc)))
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * foco[0])
    y = int((nh - h) * foco[1])
    return im.crop((x, y, x + w, y + h))


def caber(im, w, h):
    iw, ih = im.size
    esc = min(w / iw, h / ih)
    return im.resize((max(1, int(iw * esc)), max(1, int(ih * esc))), Image.LANCZOS)


def ret_arredondado(tam, raio, cor, ss=3):
    """Sprite RGBA de retangulo arredondado com antialias."""
    w, h = int(tam[0]), int(tam[1])
    big = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=int(raio * ss), fill=cor)
    return big.resize((w, h), Image.LANCZOS)


def mascara_arredondada(tam, raio, ss=3):
    w, h = int(tam[0]), int(tam[1])
    big = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=int(raio * ss), fill=255)
    return big.resize((w, h), Image.LANCZOS)


def circulo(diam, cor, ss=3):
    d = int(diam)
    big = Image.new("RGBA", (d * ss, d * ss), (0, 0, 0, 0))
    ImageDraw.Draw(big).ellipse((0, 0, d * ss - 1, d * ss - 1), fill=cor)
    return big.resize((d, d), Image.LANCZOS)


def sombra(tam, raio, deslocamento=24, desfoque=40, opacidade=110):
    w, h = int(tam[0]), int(tam[1])
    pad = desfoque * 2
    base = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(base).rounded_rectangle((pad, pad + deslocamento, pad + w, pad + h + deslocamento),
                                           radius=raio, fill=(0, 0, 0, opacidade))
    return base.filter(ImageFilter.GaussianBlur(desfoque)), pad


def colar(fundo, sprite, x, y, opacidade=1.0):
    """alpha_composite seguro (ignora sprite fora da tela e aceita coordenadas negativas)."""
    if sprite is None:
        return
    x, y = int(round(x)), int(round(y))
    sw, sh = sprite.size
    W, H = fundo.size
    if x >= W or y >= H or x + sw <= 0 or y + sh <= 0 or opacidade <= 0:
        return
    if opacidade < 1:
        a = sprite.getchannel("A").point(lambda v: int(v * opacidade))
        sprite = sprite.copy()
        sprite.putalpha(a)
    cx0, cy0 = max(0, -x), max(0, -y)
    cx1, cy1 = min(sw, W - x), min(sh, H - y)
    parte = sprite.crop((cx0, cy0, cx1, cy1))
    fundo.alpha_composite(parte, (x + cx0, y + cy0))


def mockup_celular(tela, largura=560, cor_corpo=(18, 18, 22), raio=None):
    """Monta um celular generico com a captura de tela dentro (recorte do topo)."""
    W = int(largura)
    H = int(W * 2.05)
    raio = raio or int(W * 0.13)
    borda = int(W * 0.035)
    corpo = ret_arredondado((W, H), raio, cor_corpo + (255,))
    tw, th = W - borda * 2, H - borda * 2
    tela_img = cobrir(tela, tw, th, foco=(0.5, 0.0))
    m = mascara_arredondada((tw, th), raio - borda)
    corpo.paste(tela_img, (borda, borda), m)
    # ilha/recorte da camera
    ilha_w, ilha_h = int(W * 0.30), int(W * 0.065)
    ilha = ret_arredondado((ilha_w, ilha_h), ilha_h / 2, (8, 8, 10, 255))
    colar(corpo, ilha, (W - ilha_w) / 2, borda + int(W * 0.025))
    return corpo


def mockup_navegador(tela, largura=960, url="", cor_barra=(236, 236, 240), raio=22):
    W = int(largura)
    barra = int(W * 0.065)
    th = int(W * 0.62)
    H = barra + th
    janela = ret_arredondado((W, H), raio, (255, 255, 255, 255))
    d = ImageDraw.Draw(janela)
    topo = ret_arredondado((W, barra + raio), raio, cor_barra + (255,))
    janela.alpha_composite(topo.crop((0, 0, W, barra)), (0, 0))
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        r = barra * 0.13
        cx, cy = barra * 0.55 + i * barra * 0.42, barra / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    if url:
        pw = int(W * 0.5)
        pill = ret_arredondado((pw, int(barra * 0.56)), barra * 0.28, (255, 255, 255, 255))
        colar(janela, pill, (W - pw) / 2, barra * 0.22)
        f = fonte("Poppins-Regular", barra * 0.30)
        tw = f.getlength(url)
        d.text(((W - tw) / 2, barra * 0.30), url, font=f, fill=(90, 90, 100))
    conteudo = cobrir(tela, W, th, foco=(0.5, 0.0))
    m = Image.new("L", (W, th), 255)
    mr = mascara_arredondada((W, th + raio), raio).crop((0, raio, W, th + raio))
    m = mr
    janela.paste(conteudo, (0, barra), m)
    return janela


def folha_contato(imagens, saida, colunas=4, largura_mini=270, rotulos=None, fundo=(24, 24, 28)):
    if not imagens:
        return None
    minis = []
    for im in imagens:
        if isinstance(im, str):
            im = Image.open(im).convert("RGB")
        r = largura_mini / im.width
        minis.append(im.convert("RGB").resize((largura_mini, int(im.height * r)), Image.LANCZOS))
    h_mini = max(m.height for m in minis)
    lin = math.ceil(len(minis) / colunas)
    gap, rot_h = 16, 30 if rotulos else 0
    W = colunas * largura_mini + (colunas + 1) * gap
    H = lin * (h_mini + rot_h) + (lin + 1) * gap
    folha = Image.new("RGB", (W, H), fundo)
    d = ImageDraw.Draw(folha)
    f = fonte("Poppins-Medium", 18)
    for i, m in enumerate(minis):
        cx, cy = i % colunas, i // colunas
        x = gap + cx * (largura_mini + gap)
        y = gap + cy * (h_mini + rot_h + gap)
        folha.paste(m, (x, y))
        if rotulos:
            d.text((x, y + m.height + 4), str(rotulos[i]), font=f, fill=(220, 220, 220))
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    folha.save(saida)
    return saida


def garantir_pasta(caminho):
    pasta = os.path.dirname(os.path.abspath(caminho)) if os.path.splitext(caminho)[1] else os.path.abspath(caminho)
    os.makedirs(pasta, exist_ok=True)
    return pasta


def erro_fatal(msg):
    emitir({"ok": False, "erro": str(msg)})
    sys.exit(1)


def cor_media(im):
    """Cor media dos pixels visiveis de um sprite RGBA."""
    pequeno = im.convert("RGBA").resize((32, max(1, int(32 * im.height / max(1, im.width)))))
    px = [p for p in pequeno.getdata() if p[3] > 128]
    if not px:
        return (128, 128, 128)
    n = len(px)
    return tuple(sum(p[i] for p in px) // n for i in range(3))
