"""Artes estaticas: carrossel, post unico, story e status. Renderiza a partir de um spec JSON."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from sq_common import (FORMATOS, ajustar, contraste, cor_media, medir, texto_sobre, SEGURO, ErroSquad, abrir, caber, carregar_marca, circulo, cobrir, colar,
                       desenhar_texto, folha_contato, fonte, hex_rgb, misturar, mockup_celular,
                       mockup_navegador, paleta, ret_arredondado, sombra)
from sq_luts import apply_lut_pil

TIPOS = ("capa", "texto", "lista", "imagem", "celular", "navegador", "numero", "citacao", "cta", "tweet", "manchete",
         "comparativo", "checklist", "grade", "foto_texto", "pergunta")
DECORACOES = ("auto", "nenhuma", "editorial", "caderno", "continua")
VERTICAIS = ("story", "status", "reels")


class Ctx:
    def __init__(self, W, H, marca, p, rng, idx, total, formato, base_dir, decoracao="auto", faixa=None,
                 progresso=False):
        self.W, self.H, self.marca, self.p, self.rng = W, H, marca, p, rng
        self.idx, self.total, self.formato, self.base_dir = idx, total, formato, base_dir
        self.decoracao, self.faixa, self.progresso = decoracao, faixa, progresso
        self.dicas = []  # observacoes para o agente (ex.: onde colocar o sticker)
        l, t, r, b = SEGURO[(W, H)]
        self.L, self.T, self.R, self.B = l, t, W - r, H - b
        self.u = W / 1080  # unidade de escala

    def img(self, caminho):
        if not caminho:
            return None
        if not os.path.isabs(caminho):
            caminho = os.path.join(self.base_dir, caminho)
        return abrir(caminho)

    @property
    def ft(self):
        return self.marca["fonte_titulo"]

    @property
    def fx(self):
        return self.marca["fonte_texto"]

    @property
    def fm(self):
        return self.marca.get("fonte_media") or self.marca["fonte_texto"]


# ---------------------------------------------------------------- decoracao e moldura

def faixa_continua(W, H, total, p, seed):
    """Fundo largo (total x W) com formas que atravessam a divisa entre slides: no feed, o carrossel
    parece uma pagina so e a forma cortada na borda convida a arrastar."""
    rng = random.Random(seed)
    larga = Image.new("RGBA", (W * total, H), p["fundo"] + (255,))
    tom = misturar(p["fundo"], p["destaque"], 0.16)
    tom2 = misturar(p["fundo"], p["destaque"], 0.30)
    # fita ondulada que passa por todos os slides
    lay = Image.new("RGBA", larga.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    amp, base_y = H * rng.uniform(0.06, 0.12), H * rng.uniform(0.70, 0.84)
    fase, per = rng.uniform(0, 6.28), W * rng.uniform(1.3, 1.9)
    pts = [(x, base_y + amp * math.sin(fase + x / per * 6.283)) for x in range(0, W * total + 20, 20)]
    esp = 70 * W / 1080
    dd.polygon(pts + [(x, y + esp) for x, y in reversed(pts)], fill=tom + (255,))
    larga.alpha_composite(lay)
    # circulos centrados na divisa entre slides (metade em cada um)
    for i in range(1, total):
        if rng.random() < 0.55:
            d = W * rng.uniform(0.28, 0.42)
            y = rng.uniform(0.04, 0.30) * H
            colar(larga, circulo(d, (tom2 if i % 2 else tom) + (255,)), W * i - d / 2, y)
    return larga


def fundo(c, img):
    p, W, H, rng = c.p, c.W, c.H, c.rng
    img.paste(p["fundo"] + (255,), (0, 0, W, H))
    if c.faixa is not None:
        img.alpha_composite(c.faixa.crop((W * c.idx, 0, W * (c.idx + 1), H)))
        return
    if c.decoracao == "nenhuma":
        return
    if c.decoracao == "caderno":
        dd = ImageDraw.Draw(img)
        passo = int(54 * c.u)
        cor = misturar(p["fundo"], p["texto"], 0.07)
        for x in range(0, W, passo):
            dd.line((x, 0, x, H), fill=cor, width=1)
        for y in range(0, H, passo):
            dd.line((0, y, W, y), fill=cor, width=1)
        return
    if c.decoracao == "editorial":
        dd = ImageDraw.Draw(img)
        cor = misturar(p["fundo"], p["texto"], 0.35)
        y = c.T - 34 * c.u
        dd.line((c.L, y, c.R, y), fill=cor, width=max(1, int(2 * c.u)))
        f = fonte(c.fm, 22 * c.u)
        rot = (c.marca.get("nome") or c.marca.get("handle") or "").upper()
        if rot:
            dd.text((c.L, y - 34 * c.u), rot, font=f, fill=cor)
        if c.total > 1:
            t = f"N\u00ba {c.idx + 1:02d}"
            dd.text((c.R - f.getlength(t), y - 34 * c.u), t, font=f, fill=cor)
        return
    variante = rng.choice(["circulo", "faixa", "pontos", "arco", "nada"])
    tom = misturar(p["fundo"], p["destaque"], 0.10)
    if variante == "circulo":
        d = int(W * rng.uniform(0.7, 1.1))
        colar(img, circulo(d, tom + (255,)), W - d * rng.uniform(0.45, 0.7), rng.uniform(-0.3, 0.6) * H)
    elif variante == "faixa":
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        y = rng.uniform(0.55, 0.8) * H
        dd.polygon([(0, y), (W, y - 0.22 * H), (W, y - 0.12 * H), (0, y + 0.10 * H)], fill=tom + (255,))
        img.alpha_composite(lay)
    elif variante == "pontos":
        dd = ImageDraw.Draw(img)
        passo = int(46 * c.u)
        x0 = int(W * rng.uniform(0.55, 0.7))
        y0 = int(H * rng.uniform(0.05, 0.15))
        cor = misturar(p["fundo"], p["texto"], 0.16)
        for i in range(7):
            for j in range(5):
                x, y = x0 + j * passo, y0 + i * passo
                r = 4 * c.u
                dd.ellipse((x - r, y - r, x + r, y + r), fill=cor)
    elif variante == "arco":
        dd = ImageDraw.Draw(img)
        r = W * 0.55
        cx, cy = rng.choice([(0, H), (W, H), (0, 0)])
        dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=tom, width=int(70 * c.u))


def rodape(c, img, mostrar_pagina=True):
    if c.formato in VERTICAIS:
        return
    d = ImageDraw.Draw(img)
    if c.progresso and c.total > 1:
        # barra de progresso no lugar do "n/total": mostra quanto falta e incentiva ir ate o fim
        y = c.H - 24 * c.u
        h = max(4, int(7 * c.u))
        d.rounded_rectangle((c.L, y, c.R, y + h), radius=h / 2, fill=misturar(c.p["fundo"], c.p["texto"], 0.15))
        x1 = c.L + (c.R - c.L) * (c.idx + 1) / c.total
        d.rounded_rectangle((c.L, y, x1, y + h), radius=h / 2, fill=c.p["destaque"])
        mostrar_pagina = False
    f = fonte(c.fm, 26 * c.u)
    y = c.H - c.u * 62
    alvo = c.marca.get("handle") or c.marca.get("site") or c.marca.get("nome")
    if alvo:
        d.text((c.L, y), alvo, font=f, fill=c.p["suave"])
    if mostrar_pagina and c.total > 1:
        t = f"{c.idx + 1}/{c.total}"
        d.text((c.R - f.getlength(t), y), t, font=f, fill=c.p["suave"])


def logo(c, img, x, y, altura):
    if c.marca.get("logo"):
        lg = caber(abrir(c.marca["logo"]), int(altura * 4), int(altura))
        if contraste(cor_media(lg), c.p["fundo"]) < 1.8:
            # logo some no fundo: coloca uma pastilha atras
            pad = altura * 0.28
            base = ret_arredondado((lg.width + 2 * pad, lg.height + 2 * pad), altura * 0.3,
                                   texto_sobre(cor_media(lg), (c.p["texto"], c.p["fundo"], (255, 255, 255),
                                                                (17, 17, 17))) + (255,))
            colar(img, base, x, y - pad)
            colar(img, lg, x + pad, y)
            return lg.width + 2 * pad
        colar(img, lg, x, y)
        return lg.width
    if c.marca.get("nome"):
        f = fonte(c.ft, altura * 0.62)
        ImageDraw.Draw(img).text((x, y + altura * 0.12), c.marca["nome"], font=f, fill=c.p["texto"])
        return f.getlength(c.marca["nome"])
    return 0


def etiqueta(c, img, x, y, texto, cor_fundo=None, cor_texto=None):
    f = fonte(c.fm, 28 * c.u)
    w = f.getlength(texto) + 44 * c.u
    h = 56 * c.u
    colar(img, ret_arredondado((w, h), h / 2, (cor_fundo or c.p["destaque"]) + (255,)), x, y)
    ImageDraw.Draw(img).text((x + 22 * c.u, y + 9 * c.u), texto, font=f,
                             fill=cor_texto or c.p["destaque_texto"])
    return h


def seta_arraste(c, img):
    if c.total <= 1 or c.formato in VERTICAIS:
        return
    f = fonte(c.fm, 28 * c.u)
    t = "arraste"
    d = ImageDraw.Draw(img)
    seta_w = 46 * c.u
    x = c.R - f.getlength(t) - seta_w - 16 * c.u
    y = c.H - c.u * 62
    cor = c.p["texto"] if contraste(c.p["destaque"], c.p["fundo"]) < 1.8 else c.p["destaque"]
    d.text((x, y), t, font=f, fill=cor)
    ym = y + 21 * c.u
    x0 = c.R - seta_w
    d.line((x0, ym, c.R, ym), fill=cor, width=int(4 * c.u))
    d.line((c.R - 16 * c.u, ym - 14 * c.u, c.R, ym), fill=cor, width=int(4 * c.u))
    d.line((c.R - 16 * c.u, ym + 14 * c.u, c.R, ym), fill=cor, width=int(4 * c.u))


# ---------------------------------------------------------------- tipos de slide

def s_capa(c, img, s):
    foto = c.img(s.get("imagem"))
    cor_t, cor_d = c.p["texto"], c.p["destaque"]
    if foto is not None:
        img.alpha_composite(cobrir(foto, c.W, c.H, (0.5, s.get("foco_y", 0.4))))
        grad = Image.new("L", (1, 256))
        for i in range(256):
            grad.putpixel((0, i), int(235 * max(0, (i - 70) / 186) ** 1.4))
        g = grad.resize((c.W, c.H))
        escuro = Image.new("RGBA", (c.W, c.H), (8, 8, 10, 255))
        escuro.putalpha(g)
        img.alpha_composite(escuro)
        cor_t = (255, 255, 255)
    else:
        fundo(c, img)
    logo(c, img, c.L, c.T, 64 * c.u)
    caixa_h = (c.B - c.T) * (0.46 if foto is not None else 0.62)
    y_base = c.B - 80 * c.u
    sub = s.get("subtitulo")
    if sub:
        b = desenhar_texto(img, (c.L, y_base - 150 * c.u), sub, c.fx, c.R - c.L, 150 * c.u, 40 * c.u,
                           misturar(cor_t, (128, 128, 128), 0.2), cor_d, valinhar="base", tam_min=26)
        y_base = b[1] - 30 * c.u
    b = desenhar_texto(img, (c.L, y_base - caixa_h), s.get("titulo", ""), c.ft, c.R - c.L, caixa_h,
                       112 * c.u, cor_t, cor_d, valinhar="base", entrelinha=1.05, tam_min=48)
    if s.get("etiqueta"):
        etiqueta(c, img, c.L, b[1] - 90 * c.u, s["etiqueta"])
    seta_arraste(c, img)


def s_texto(c, img, s):
    fundo(c, img)
    y = c.T + 20 * c.u
    tem_texto = bool(s.get("texto"))
    alt_t = (c.B - y) * (0.42 if tem_texto else 0.8)
    h_tit = medir(s.get("titulo", ""), c.ft, c.R - c.L, alt_t, 86 * c.u, 40, 1.08)
    h_txt = medir(s.get("texto", ""), c.fx, c.R - c.L, (c.B - y) * 0.5, 46 * c.u, 28, 1.35)
    bloco = h_tit + (50 * c.u + h_txt if tem_texto else 0) + (92 * c.u if s.get("etiqueta") else 0)
    livre = (c.B - 110 * c.u) - y - bloco
    if livre > 0:
        y += livre * 0.38
    if s.get("etiqueta"):
        y += etiqueta(c, img, c.L, y, s["etiqueta"]) + 36 * c.u
    b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, c.R - c.L, alt_t, 86 * c.u,
                       c.p["texto"], c.p["destaque"], entrelinha=1.08, tam_min=40)
    if tem_texto:
        y2 = b[3] + 50 * c.u
        desenhar_texto(img, (c.L, y2), s["texto"], c.fx, c.R - c.L, c.B - 110 * c.u - y2, 46 * c.u,
                       c.p["suave"], c.p["destaque"], entrelinha=1.35, tam_min=28)
    rodape(c, img)


def s_lista(c, img, s):
    fundo(c, img)
    y = c.T + 20 * c.u
    b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, c.R - c.L, (c.B - c.T) * 0.26, 76 * c.u,
                       c.p["texto"], c.p["destaque"], entrelinha=1.08, tam_min=40)
    itens = s.get("itens", [])[:6]
    y = b[3] + 60 * c.u
    disp = c.B - 110 * c.u - y
    passo = min(disp / max(1, len(itens)), 190 * c.u)
    d = ImageDraw.Draw(img)
    for i, it in enumerate(itens):
        diam = min(76 * c.u, passo * 0.7)
        colar(img, circulo(diam, c.p["destaque"] + (255,)), c.L, y + i * passo)
        fnum = fonte(c.ft, diam * 0.48)
        n = str(i + 1)
        d.text((c.L + (diam - fnum.getlength(n)) / 2, y + i * passo + diam * 0.18), n, font=fnum,
               fill=c.p["destaque_texto"])
        desenhar_texto(img, (c.L + diam + 32 * c.u, y + i * passo), it, c.fm, c.R - c.L - diam - 32 * c.u,
                       passo * 0.92, 44 * c.u, c.p["texto"], c.p["destaque"], entrelinha=1.25, tam_min=26)
    rodape(c, img)


def s_imagem(c, img, s):
    fundo(c, img)
    foto = c.img(s.get("imagem"))
    if foto is None:
        raise ErroSquad("slide 'imagem' precisa de 'imagem'")
    if s.get("cheia"):
        img.alpha_composite(cobrir(foto, c.W, c.H, (0.5, s.get("foco_y", 0.5))))
        faixa_h = (c.B - c.T) * 0.34
        faixa = ret_arredondado((c.R - c.L, faixa_h), 36 * c.u, c.p["fundo"] + (235,))
        y = c.B - faixa_h - 70 * c.u
        colar(img, faixa, c.L, y)
        pad = 40 * c.u
        b = desenhar_texto(img, (c.L + pad, y + pad), s.get("titulo", ""), c.ft, c.R - c.L - 2 * pad,
                           faixa_h * 0.5, 64 * c.u, c.p["texto"], c.p["destaque"], tam_min=32)
        if s.get("texto"):
            desenhar_texto(img, (c.L + pad, b[3] + 16 * c.u), s["texto"], c.fx, c.R - c.L - 2 * pad,
                           y + faixa_h - pad - b[3] - 16 * c.u, 38 * c.u, c.p["suave"], c.p["destaque"], tam_min=24)
    else:
        alt_img = (c.B - c.T) * 0.56
        w = c.R - c.L
        recorte = cobrir(foto, int(w), int(alt_img), (0.5, s.get("foco_y", 0.5)))
        sp = ret_arredondado((w, alt_img), 36 * c.u, (0, 0, 0, 255))
        sp.paste(recorte, (0, 0), sp.getchannel("A"))
        sh, pad = sombra((w, alt_img), int(36 * c.u))
        colar(img, sh, c.L - pad, c.T - pad)
        colar(img, sp, c.L, c.T)
        y = c.T + alt_img + 50 * c.u
        b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, w, (c.B - y) * 0.45, 66 * c.u,
                           c.p["texto"], c.p["destaque"], tam_min=34)
        if s.get("texto"):
            desenhar_texto(img, (c.L, b[3] + 20 * c.u), s["texto"], c.fx, w, c.B - 110 * c.u - b[3] - 20 * c.u,
                           40 * c.u, c.p["suave"], c.p["destaque"], entrelinha=1.3, tam_min=24)
    rodape(c, img)


def s_celular(c, img, s):
    fundo(c, img)
    tela = c.img(s.get("imagem"))
    if tela is None:
        raise ErroSquad("slide 'celular' precisa de 'imagem' (captura de tela do celular)")
    vertical = c.H / c.W > 1.5
    if vertical:
        b = desenhar_texto(img, (c.L, c.T), s.get("titulo", ""), c.ft, c.R - c.L, (c.B - c.T) * 0.2,
                           80 * c.u, c.p["texto"], c.p["destaque"], tam_min=40)
        fone = mockup_celular(tela, largura=(c.B - b[3] - 80 * c.u) / 2.05)
        x = (c.W - fone.width) / 2
        y = b[3] + 50 * c.u
    else:
        fone = mockup_celular(tela, largura=min(470 * c.u, (c.B - c.T) / 2.05 * 0.98))
        x = c.R - fone.width + 30 * c.u
        y = c.T + ((c.B - c.T) - fone.height) / 2
        larg = x - c.L - 40 * c.u
        b = desenhar_texto(img, (c.L, c.T + 40 * c.u), s.get("titulo", ""), c.ft, larg, (c.B - c.T) * 0.45,
                           70 * c.u, c.p["texto"], c.p["destaque"], tam_min=34)
        if s.get("texto"):
            desenhar_texto(img, (c.L, b[3] + 36 * c.u), s["texto"], c.fx, larg, c.B - 120 * c.u - b[3],
                           40 * c.u, c.p["suave"], c.p["destaque"], entrelinha=1.3, tam_min=24)
    sh, pad = sombra(fone.size, int(fone.width * 0.13), deslocamento=30, desfoque=45, opacidade=140)
    colar(img, sh, x - pad, y - pad)
    colar(img, fone, x, y)
    if vertical and s.get("texto"):
        pass
    rodape(c, img)


def s_navegador(c, img, s):
    fundo(c, img)
    tela = c.img(s.get("imagem"))
    if tela is None:
        raise ErroSquad("slide 'navegador' precisa de 'imagem' (captura de tela do computador)")
    y = c.T + 20 * c.u
    b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, c.R - c.L, (c.B - c.T) * 0.24, 76 * c.u,
                       c.p["texto"], c.p["destaque"], tam_min=36)
    y = b[3] + 60 * c.u
    # a janela tem altura ~0.685 x largura: em formatos baixos (paisagem), encolhe para nao sair da tela
    livre = c.B - 60 * c.u - y - (150 * c.u if s.get("texto") else 0)
    larg = max(300 * c.u, min(c.R - c.L, livre / 0.685))
    jan = mockup_navegador(tela, largura=larg, url=s.get("url", ""))
    x = c.L + (c.R - c.L - larg) / 2
    if s.get("texto"):
        desenhar_texto(img, (c.L, y), s["texto"], c.fx, c.R - c.L, 130 * c.u, 40 * c.u, c.p["suave"],
                       c.p["destaque"], tam_min=24)
        y += 150 * c.u
    sh, pad = sombra(jan.size, 22)
    colar(img, sh, x - pad, y - pad)
    colar(img, jan, x, y)
    rodape(c, img)


def s_numero(c, img, s):
    fundo(c, img)
    meio = (c.T + c.B) / 2
    b = desenhar_texto(img, (c.L, c.T), str(s.get("numero", "")), c.ft, c.R - c.L, (meio - c.T) * 1.1,
                       300 * c.u, c.p["destaque"], c.p["destaque"], valinhar="base", entrelinha=1.0, tam_min=80)
    b2 = desenhar_texto(img, (c.L, b[3] + 30 * c.u), s.get("rotulo", ""), c.ft, c.R - c.L, 220 * c.u, 64 * c.u,
                        c.p["texto"], c.p["destaque"], tam_min=32)
    if s.get("texto"):
        desenhar_texto(img, (c.L, b2[3] + 30 * c.u), s["texto"], c.fx, c.R - c.L, c.B - 110 * c.u - b2[3],
                       40 * c.u, c.p["suave"], c.p["destaque"], entrelinha=1.3, tam_min=24)
    if s.get("fonte_dado"):
        f = fonte(c.fx, 22 * c.u)
        ImageDraw.Draw(img).text((c.L, c.B - 110 * c.u), "Fonte: " + s["fonte_dado"], font=f, fill=c.p["suave"])
    rodape(c, img)


def s_citacao(c, img, s):
    fundo(c, img)
    f = fonte(c.ft, 260 * c.u)
    ImageDraw.Draw(img).text((c.L - 10 * c.u, c.T - 60 * c.u), "“", font=f, fill=c.p["destaque"])
    b = desenhar_texto(img, (c.L, c.T + 200 * c.u), s.get("texto", ""), c.fm, c.R - c.L,
                       (c.B - c.T) * 0.55, 62 * c.u, c.p["texto"], c.p["destaque"], entrelinha=1.25, tam_min=30)
    if s.get("autor"):
        desenhar_texto(img, (c.L, b[3] + 40 * c.u), "— " + s["autor"], c.fx, c.R - c.L, 120 * c.u, 36 * c.u,
                       c.p["suave"], c.p["destaque"], tam_min=22)
    rodape(c, img)


def s_cta(c, img, s):
    fundo(c, img)
    logo(c, img, c.L, c.T, 70 * c.u)
    meio = c.T + (c.B - c.T) * 0.30
    b = desenhar_texto(img, (c.L, meio), s.get("titulo", ""), c.ft, c.R - c.L, (c.B - c.T) * 0.32, 92 * c.u,
                       c.p["texto"], c.p["destaque"], entrelinha=1.06, tam_min=44)
    y = b[3] + 36 * c.u
    if s.get("texto"):
        b2 = desenhar_texto(img, (c.L, y), s["texto"], c.fx, c.R - c.L, 180 * c.u, 42 * c.u, c.p["suave"],
                            c.p["destaque"], entrelinha=1.3, tam_min=26)
        y = b2[3] + 50 * c.u
    if s.get("botao"):
        f = fonte(c.ft, 40 * c.u)
        w = f.getlength(s["botao"]) + 100 * c.u
        h = 104 * c.u
        sh, pad = sombra((w, h), int(h / 2), deslocamento=14, desfoque=24, opacidade=90)
        colar(img, sh, c.L - pad, y - pad)
        colar(img, ret_arredondado((w, h), h / 2, c.p["destaque"] + (255,)), c.L, y)
        ImageDraw.Draw(img).text((c.L + 50 * c.u, y + (h - 40 * c.u) / 2 - 6 * c.u), s["botao"], font=f,
                                 fill=c.p["destaque_texto"])
        y += h + 40 * c.u
    contato = s.get("contato") or c.marca.get("contato") or c.marca.get("site")
    if contato:
        desenhar_texto(img, (c.L, y), contato, c.fm, c.R - c.L, 120 * c.u, 36 * c.u, c.p["texto"],
                       c.p["destaque"], tam_min=22)
    rodape(c, img, mostrar_pagina=True)


# ---------------------------------------------------------------- tipos novos (formatos que estao funcionando)

def _avatar(c, diam):
    """Logo da marca recortado em circulo; sem logo, circulo na cor de destaque com a inicial."""
    m = circulo(diam, (255, 255, 255, 255)).getchannel("A")
    sp = Image.new("RGBA", (int(diam), int(diam)), c.p["destaque"] + (255,))
    if c.marca.get("logo"):
        lg = abrir(c.marca["logo"])
        fundo_lg = texto_sobre(cor_media(lg), ((255, 255, 255), (17, 17, 17)))
        sp = Image.new("RGBA", sp.size, fundo_lg + (255,))
        lg = caber(lg, int(diam * 0.72), int(diam * 0.72))
        colar(sp, lg, (diam - lg.width) / 2, (diam - lg.height) / 2)
    elif c.marca.get("nome"):
        f = fonte(c.ft, diam * 0.48)
        ini = c.marca["nome"].strip()[:1].upper()
        ImageDraw.Draw(sp).text(((diam - f.getlength(ini)) / 2, diam * 0.2), ini, font=f, fill=c.p["destaque_texto"])
    sp.putalpha(m)
    return sp


def _selo_verificado(img, x, y, diam, cor):
    colar(img, circulo(diam, cor + (255,)), x, y)
    d = ImageDraw.Draw(img)
    w = max(2, int(diam * 0.13))
    d.line((x + diam * 0.28, y + diam * 0.52, x + diam * 0.44, y + diam * 0.68, x + diam * 0.73, y + diam * 0.34),
           fill=(255, 255, 255), width=w, joint="curve")


def s_tweet(c, img, s):
    """'Print de post' (X/Threads): texto puro, cara de opiniao pessoal. Formato muito usado em carrossel
    porque parece conversa, nao anuncio. Nunca invente curtidas ou compartilhamentos."""
    fundo(c, img)
    nome = s.get("nome") or c.marca.get("nome") or "Sua marca"
    handle = s.get("handle") or c.marca.get("handle") or ""
    diam = 118 * c.u
    w = c.R - c.L
    foto = c.img(s.get("imagem"))
    prop_img = 0.30 if c.H < c.W else (0.38 if c.H / c.W < 1.5 else 0.32)
    alt_img = (c.B - c.T) * prop_img if foto is not None else 0
    h_txt_max = max(140 * c.u, (c.B - c.T) - diam - 60 * c.u - (alt_img + 40 * c.u if foto is not None else 0)
                    - 80 * c.u)
    tam_max = 58 * c.u if len(s.get("texto", "")) < 220 else 46 * c.u
    h_txt = medir(s.get("texto", ""), c.fx, w, h_txt_max, tam_max, 28, 1.32)
    bloco = diam + 50 * c.u + h_txt + (alt_img + 40 * c.u if foto is not None else 0)
    y = c.T + max(0, ((c.B - 60 * c.u) - c.T - bloco) / 2)
    colar(img, _avatar(c, diam), c.L, y)
    d = ImageDraw.Draw(img)
    fn, fh = fonte(c.ft, 44 * c.u), fonte(c.fx, 38 * c.u)
    xn = c.L + diam + 28 * c.u
    d.text((xn, y + 10 * c.u), nome, font=fn, fill=c.p["texto"])
    if s.get("verificado", False):
        _selo_verificado(img, xn + fn.getlength(nome) + 12 * c.u, y + 22 * c.u, 40 * c.u, (29, 155, 240))
    if handle:
        d.text((xn, y + 64 * c.u), handle, font=fh, fill=c.p["suave"])
    y += diam + 50 * c.u
    b = desenhar_texto(img, (c.L, y), s.get("texto", ""), c.fx, w, h_txt_max, tam_max, c.p["texto"],
                       c.p["destaque"], entrelinha=1.32, tam_min=28)
    if foto is not None:
        y = b[3] + 40 * c.u
        rec = cobrir(foto, int(w), int(alt_img), (0.5, s.get("foco_y", 0.5)))
        sp = ret_arredondado((w, alt_img), 32 * c.u, (0, 0, 0, 255))
        sp.paste(rec, (0, 0), sp.getchannel("A"))
        colar(img, sp, c.L, y)
    rodape(c, img)


def s_manchete(c, img, s):
    """Editorial de revista: chamada pequena, titulo enorme, texto curto. Bom para opiniao e autoridade."""
    fundo(c, img)
    d = ImageDraw.Draw(img)
    y = c.T + 10 * c.u
    if s.get("numero"):
        f = fonte(c.ft, 150 * c.u)
        d.text((c.L, y - 30 * c.u), str(s["numero"]), font=f, fill=c.p["destaque"])
        y += 170 * c.u
    if s.get("chamada"):
        f = fonte(c.fm, 30 * c.u)
        t = s["chamada"].upper()
        d.line((c.L, y + 20 * c.u, c.L + 60 * c.u, y + 20 * c.u), fill=c.p["destaque"], width=int(5 * c.u))
        d.text((c.L + 80 * c.u, y), t, font=f, fill=c.p["destaque"])
        y += 80 * c.u
    tem_txt = bool(s.get("texto"))
    alt = (c.B - 110 * c.u - y) * (0.68 if tem_txt else 0.95)
    b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, c.R - c.L, alt, 150 * c.u, c.p["texto"],
                       c.p["destaque"], entrelinha=1.0, tam_min=48)
    if tem_txt:
        y2 = b[3] + 44 * c.u
        d.line((c.L, y2, c.R, y2), fill=misturar(c.p["fundo"], c.p["texto"], 0.3), width=max(1, int(2 * c.u)))
        desenhar_texto(img, (c.L, y2 + 36 * c.u), s["texto"], c.fx, c.R - c.L, c.B - 110 * c.u - y2 - 36 * c.u,
                       42 * c.u, c.p["suave"], c.p["destaque"], entrelinha=1.32, tam_min=26)
    rodape(c, img)


def _marca_ok(img, x, y, diam, cor_fundo, cor):
    colar(img, circulo(diam, cor_fundo + (255,)), x, y)
    w = max(3, int(diam * 0.12))
    ImageDraw.Draw(img).line((x + diam * 0.27, y + diam * 0.52, x + diam * 0.44, y + diam * 0.69,
                              x + diam * 0.74, y + diam * 0.34), fill=cor, width=w, joint="curve")


def _marca_x(img, x, y, diam, cor_fundo, cor):
    colar(img, circulo(diam, cor_fundo + (255,)), x, y)
    w = max(3, int(diam * 0.12))
    d = ImageDraw.Draw(img)
    a, b = diam * 0.32, diam * 0.68
    d.line((x + a, y + a, x + b, y + b), fill=cor, width=w)
    d.line((x + b, y + a, x + a, y + b), fill=cor, width=w)


def _coluna(c, img, x, y, w, h, lado, positivo):
    sup = c.p["destaque"] if positivo else c.p["superficie"]
    txt = c.p["destaque_texto"] if positivo else c.p["texto"]
    colar(img, ret_arredondado((w, h), 34 * c.u, sup + (255,)), x, y)
    pad = 36 * c.u
    yy = y + pad
    if lado.get("rotulo"):
        b = desenhar_texto(img, (x + pad, yy), lado["rotulo"], c.ft, w - 2 * pad, 120 * c.u, 46 * c.u, txt, txt,
                           tam_min=26)
        yy = b[3] + 30 * c.u
    itens = lado.get("itens") or ([lado["texto"]] if lado.get("texto") else [])
    itens = itens[:5]
    if not itens:
        return
    passo = min((y + h - pad - yy) / len(itens), 170 * c.u)
    diam = min(52 * c.u, passo * 0.5)
    for i, it in enumerate(itens):
        yi = yy + i * passo
        if positivo:
            _marca_ok(img, x + pad, yi, diam, c.p["destaque_texto"], c.p["destaque"])
        else:
            _marca_x(img, x + pad, yi, diam, misturar(c.p["superficie"], c.p["texto"], 0.2), c.p["texto"])
        desenhar_texto(img, (x + pad + diam + 20 * c.u, yi), it, c.fm, w - 2 * pad - diam - 20 * c.u,
                       passo * 0.92, 38 * c.u, txt, txt, entrelinha=1.2, tam_min=22)


def s_comparativo(c, img, s):
    """Antes x depois, errado x certo, mito x verdade. A coluna 'direita' e sempre a recomendada."""
    fundo(c, img)
    y = c.T + 10 * c.u
    if s.get("titulo"):
        b = desenhar_texto(img, (c.L, y), s["titulo"], c.ft, c.R - c.L, (c.B - c.T) * 0.2, 72 * c.u,
                           c.p["texto"], c.p["destaque"], entrelinha=1.06, tam_min=36)
        y = b[3] + 50 * c.u
    esq = s.get("esquerda") or {"rotulo": "Antes"}
    dir_ = s.get("direita") or {"rotulo": "Depois"}
    fim = c.B - 100 * c.u
    if c.H / c.W > 1.5:  # 9:16: empilha
        gap = 30 * c.u
        h = (fim - y - gap) / 2
        _coluna(c, img, c.L, y, c.R - c.L, h, esq, False)
        _coluna(c, img, c.L, y + h + gap, c.R - c.L, h, dir_, True)
    else:
        gap = 24 * c.u
        w = (c.R - c.L - gap) / 2
        _coluna(c, img, c.L, y, w, fim - y, esq, False)
        _coluna(c, img, c.L + w + gap, y, w, fim - y, dir_, True)
    rodape(c, img)


def s_checklist(c, img, s):
    """Lista para salvar: caixas marcadas. O formato que mais pede 'salva pra depois'."""
    fundo(c, img)
    y = c.T + 10 * c.u
    b = desenhar_texto(img, (c.L, y), s.get("titulo", ""), c.ft, c.R - c.L, (c.B - c.T) * 0.24, 76 * c.u,
                       c.p["texto"], c.p["destaque"], entrelinha=1.06, tam_min=38)
    itens = (s.get("itens") or [])[:7]
    y = b[3] + 54 * c.u
    passo = min((c.B - 110 * c.u - y) / max(1, len(itens)), 190 * c.u)
    lado = min(70 * c.u, passo * 0.56)
    marcados = s.get("marcados", True)
    for i, it in enumerate(itens):
        yi = y + i * passo
        if marcados:
            colar(img, ret_arredondado((lado, lado), lado * 0.24, c.p["destaque"] + (255,)), c.L, yi)
            ImageDraw.Draw(img).line((c.L + lado * 0.24, yi + lado * 0.52, c.L + lado * 0.43, yi + lado * 0.72,
                                      c.L + lado * 0.78, yi + lado * 0.3), fill=c.p["destaque_texto"],
                                     width=max(3, int(lado * 0.11)), joint="curve")
        else:
            ImageDraw.Draw(img).rounded_rectangle((c.L, yi, c.L + lado, yi + lado), radius=lado * 0.24,
                                                  outline=c.p["destaque"], width=max(3, int(lado * 0.08)))
        desenhar_texto(img, (c.L + lado + 30 * c.u, yi + 2 * c.u), it, c.fm, c.R - c.L - lado - 30 * c.u,
                       passo * 0.9, 50 * c.u, c.p["texto"], c.p["destaque"], entrelinha=1.2, tam_min=24)
    rodape(c, img)


def s_grade(c, img, s):
    """Colagem de 2 a 4 fotos reais (bastidor, antes e depois real, variedade do produto)."""
    fundo(c, img)
    fotos = [c.img(f) for f in (s.get("imagens") or [])[:4]]
    if len(fotos) < 2:
        raise ErroSquad("slide 'grade' precisa de 'imagens' com 2 a 4 fotos")
    y0 = c.T
    if s.get("titulo"):
        b = desenhar_texto(img, (c.L, y0), s["titulo"], c.ft, c.R - c.L, (c.B - c.T) * 0.18, 70 * c.u,
                           c.p["texto"], c.p["destaque"], tam_min=34)
        y0 = b[3] + 40 * c.u
    y1 = c.B - (80 * c.u if c.formato not in VERTICAIS else 0)
    gap = 18 * c.u
    W, H = c.R - c.L, y1 - y0
    n = len(fotos)
    if n == 2:
        caixas = [(0, 0, W, (H - gap) / 2), (0, (H + gap) / 2, W, (H - gap) / 2)] if c.H / c.W > 1.2 else \
            [(0, 0, (W - gap) / 2, H), ((W + gap) / 2, 0, (W - gap) / 2, H)]
    elif n == 3:
        caixas = [(0, 0, W, H * 0.56 - gap / 2), (0, H * 0.56 + gap / 2, (W - gap) / 2, H * 0.44 - gap / 2),
                  ((W + gap) / 2, H * 0.56 + gap / 2, (W - gap) / 2, H * 0.44 - gap / 2)]
    else:
        hw, hh = (W - gap) / 2, (H - gap) / 2
        caixas = [(0, 0, hw, hh), (hw + gap, 0, hw, hh), (0, hh + gap, hw, hh), (hw + gap, hh + gap, hw, hh)]
    for foto, (x, y, w, h) in zip(fotos, caixas):
        rec = cobrir(foto, int(w), int(h))
        sp = ret_arredondado((w, h), 26 * c.u, (0, 0, 0, 255))
        sp.paste(rec, (0, 0), sp.getchannel("A"))
        colar(img, sp, c.L + x, y0 + y)
    rodape(c, img)


def _texto_estilizado(c, img, texto, caixa, tam_max, estilo, alinhar="centro"):
    """Texto sobre foto no estilo dos apps (TikTok/Instagram): caixa, contorno ou sombra."""
    x, y, w, h = caixa
    tam, linhas, espaco, alt_linha = ajustar(texto, c.ft, w - 60 * c.u, h, tam_max, 30, 1.18)
    f = fonte(c.ft, tam)
    d = ImageDraw.Draw(img)
    total = len(linhas) * alt_linha
    yy = y + (h - total) / 2
    cor_caixa = (255, 255, 255)

    def x_linha(linha):
        lw = sum(ww for _, _, ww in linha) + espaco * (len(linha) - 1)
        return (x + (w - lw) / 2 if alinhar == "centro" else x + 30 * c.u), lw

    if estilo == "caixa":
        # todas as caixas antes do texto: a caixa da linha de baixo nao pode cobrir o "g" ou "p" de cima
        y_cx = yy
        _, topo, _, base = f.getbbox("Hgpj")  # caixa justa nas letras, com folga para acento e descendente
        for linha in linhas:
            lx, lw = x_linha(linha)
            pad_x, pad_y = 0.32 * tam, 0.16 * tam
            ty = y_cx + (alt_linha - tam) / 2
            colar(img, ret_arredondado((lw + 2 * pad_x, base - topo + 2 * pad_y), tam * 0.22, cor_caixa + (255,)),
                  lx - pad_x, ty + topo - pad_y)
            y_cx += alt_linha
    for linha in linhas:
        lx, lw = x_linha(linha)
        cx = lx
        for palavra, dest, ww in linha:
            if estilo == "caixa":
                cor = c.p["destaque"] if dest and contraste(c.p["destaque"], cor_caixa) > 2.5 else (17, 17, 17)
                d.text((cx, yy + (alt_linha - tam) / 2), palavra, font=f, fill=cor)
            elif estilo == "contorno":
                cor = c.p["destaque"] if dest else (255, 255, 255)
                d.text((cx, yy + (alt_linha - tam) / 2), palavra, font=f, fill=cor,
                       stroke_width=max(3, int(tam * 0.09)), stroke_fill=(10, 10, 10))
            else:
                cor = c.p["destaque"] if dest else (255, 255, 255)
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).text((cx + 2, yy + 5 + (alt_linha - tam) / 2), palavra, font=f,
                                         fill=(0, 0, 0, 170))
                img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
                d.text((cx, yy + (alt_linha - tam) / 2), palavra, font=f, fill=cor)
            cx += ww + espaco
        yy += alt_linha


def s_foto_texto(c, img, s):
    """Foto real em tela cheia com texto por cima, no estilo nativo do TikTok/Reels/Stories.
    estilo_texto: caixa (padrao), contorno ou sombra. posicao: topo, centro ou base."""
    foto = c.img(s.get("imagem"))
    if foto is None:
        raise ErroSquad("slide 'foto_texto' precisa de 'imagem'")
    estilo = s.get("estilo_texto", "caixa")
    pos = s.get("posicao", "topo")
    # foto horizontal em tela vertical: por padrao vai inteira, sobre um fundo desfocado da propria foto
    encaixe = s.get("encaixe") or ("inteira" if foto.width / foto.height > c.W / c.H * 1.6 else "cheia")
    if encaixe == "inteira":
        fundo_f = cobrir(foto, c.W // 8, c.H // 8).filter(ImageFilter.GaussianBlur(6)).resize((c.W, c.H))
        img.alpha_composite(fundo_f)
        img.alpha_composite(Image.new("RGBA", (c.W, c.H), (0, 0, 0, 70)))
        # recorta no maximo em 5:4 (mais altura na tela; um carro ou produto inteiro ainda cabe)
        prop = min(foto.width / foto.height, float(s.get("proporcao", 1.25)))
        larg = c.W - 2 * (36 * c.u)
        alt_f = int(larg / prop)
        alt_f = min(alt_f, int((c.B - c.T) * 0.68))
        larg = int(alt_f * prop)
        rec = cobrir(foto, larg, alt_f, (s.get("foco_x", 0.5), s.get("foco_y", 0.5)))
        sp = ret_arredondado((larg, alt_f), 34 * c.u, (0, 0, 0, 255))
        sp.paste(rec, (0, 0), sp.getchannel("A"))
        livre = (c.B - c.T) - alt_f
        # texto acima (topo) ou abaixo (base/centro) da foto
        # com etiqueta ou subtitulo, o texto precisa de mais altura: a foto desce
        extra = s.get("etiqueta") or s.get("texto")
        y_foto = c.T + livre * ((0.85 if extra else 0.62) if pos == "topo" else 0.18)
        sh, pad = sombra((larg, alt_f), int(34 * c.u), deslocamento=18, desfoque=30, opacidade=120)
        colar(img, sh, (c.W - larg) / 2 - pad, y_foto - pad)
        colar(img, sp, (c.W - larg) / 2, y_foto)
        alt = livre * 0.62 - 30 * c.u
        y = c.T if pos == "topo" else y_foto + alt_f + 30 * c.u
        alt = (y_foto - c.T - 30 * c.u) if pos == "topo" else (c.B - y)
    else:
        img.alpha_composite(cobrir(foto, c.W, c.H, (s.get("foco_x", 0.5), s.get("foco_y", 0.5))))
        alt = (c.B - c.T) * 0.34
        y = {"topo": c.T, "centro": (c.T + c.B - alt) / 2, "base": c.B - alt}.get(pos, c.T)
    if estilo == "sombra" and encaixe != "inteira":
        # escurece levemente a faixa do texto para garantir leitura
        g = Image.new("RGBA", (c.W, int(alt + 160 * c.u)), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for i in range(g.height):
            a = int(110 * (1 - abs(i / g.height - 0.5) * 2) ** 0.8)
            gd.line((0, i, c.W, i), fill=(0, 0, 0, a))
        colar(img, g, 0, y - 80 * c.u)
    if s.get("etiqueta"):
        # etiqueta (ex.: OPORTUNIDADE) centralizada acima do titulo
        f_et = fonte(c.fm, 28 * c.u)
        w_et = f_et.getlength(s["etiqueta"]) + 44 * c.u
        etiqueta(c, img, (c.W - w_et) / 2, y, s["etiqueta"])
        y += 80 * c.u
        alt -= 80 * c.u
    if encaixe == "inteira" and s.get("texto"):
        alt_t = alt * 0.66
        _texto_estilizado(c, img, s.get("titulo", ""), (c.L, y, c.R - c.L, alt_t), s.get("tamanho", 78) * c.u, estilo)
        _texto_estilizado(c, img, s["texto"], (c.L, y + alt_t, c.R - c.L, alt - alt_t), 44 * c.u, estilo)
    else:
        _texto_estilizado(c, img, s.get("titulo", ""), (c.L, y, c.R - c.L, alt), s.get("tamanho", 78) * c.u, estilo)
        if s.get("texto"):
            _texto_estilizado(c, img, s["texto"], (c.L, y + alt, c.R - c.L, alt * 0.45), 44 * c.u,
                              "sombra" if estilo == "sombra" else estilo)
    seta_arraste(c, img) if c.idx == 0 else None


def s_pergunta(c, img, s):
    """Story/Status de interacao: pergunta grande e um espaco vazio reservado para o sticker do app
    (enquete, caixa de perguntas, quiz, link). O sticker e colocado na hora de postar."""
    fundo(c, img)
    if s.get("etiqueta"):
        etiqueta(c, img, c.L, c.T, s["etiqueta"])
    topo = c.T + (110 * c.u if s.get("etiqueta") else 0)
    alt = (c.B - c.T) * 0.36
    b = desenhar_texto(img, (c.L, topo), s.get("titulo", ""), c.ft, c.R - c.L, alt, 100 * c.u, c.p["texto"],
                       c.p["destaque"], entrelinha=1.05, tam_min=44)
    y = b[3] + 40 * c.u
    if s.get("texto"):
        b2 = desenhar_texto(img, (c.L, y), s["texto"], c.fx, c.R - c.L, 200 * c.u, 44 * c.u, c.p["suave"],
                            c.p["destaque"], entrelinha=1.3, tam_min=26)
        y = b2[3] + 40 * c.u
    area = (int(c.L), int(y + 20 * c.u), int(c.R), int(min(c.B, y + 20 * c.u + 420 * c.u)))
    # no Status do WhatsApp nao existe sticker: sem seta e sem area reservada, a menos que peçam
    if s.get("seta", c.formato != "status"):
        d = ImageDraw.Draw(img)
        cx = c.W / 2
        d.line((cx, y, cx, y + 70 * c.u), fill=c.p["destaque"], width=int(6 * c.u))
        d.line((cx - 24 * c.u, y + 46 * c.u, cx, y + 72 * c.u, cx + 24 * c.u, y + 46 * c.u), fill=c.p["destaque"],
               width=int(6 * c.u), joint="curve")
        area = (area[0], int(y + 100 * c.u), area[2], int(min(c.B, y + 100 * c.u + 420 * c.u)))
    if c.formato == "status":
        c.dicas.append(f"slide {c.idx + 1}: no Status do WhatsApp a resposta vem por mensagem (ex.: 'Responde SIM ou NAO')")
        return
    c.dicas.append(f"slide {c.idx + 1}: coloque o sticker ({s.get('sticker', 'enquete')}) na area x={area[0]}-{area[2]}, "
                   f"y={area[1]}-{area[3]}")


RENDER = {"capa": s_capa, "texto": s_texto, "lista": s_lista, "imagem": s_imagem, "celular": s_celular,
          "navegador": s_navegador, "numero": s_numero, "citacao": s_citacao, "cta": s_cta, "tweet": s_tweet,
          "manchete": s_manchete, "comparativo": s_comparativo, "checklist": s_checklist, "grade": s_grade,
          "foto_texto": s_foto_texto, "pergunta": s_pergunta}


def estilo_do_slide(spec, s, i, total, rng):
    if s.get("estilo"):
        return s["estilo"]
    base = spec.get("estilo", "escuro")
    if spec.get("alternar", True) and total > 2 and s.get("tipo") in ("capa", "cta"):
        return "marca" if base != "marca" else "escuro"
    return base


def renderizar(spec, base_dir=".", saida=None):
    formato = spec.get("formato", "feed")
    if formato not in FORMATOS:
        raise ErroSquad(f"formato invalido: {formato}. Use: {', '.join(FORMATOS)}")
    W, H = FORMATOS[formato]
    if formato == "paisagem":
        SEGURO.setdefault((W, H), (110, 80, 110, 80))
    marca = carregar_marca(spec.get("marca"), base_dir)
    slides = spec.get("slides") or []
    if not slides:
        raise ErroSquad("spec sem 'slides'")
    saida = saida or spec.get("saida") or os.path.join("conteudo", "arte")
    if not os.path.isabs(saida):
        saida = os.path.join(base_dir, saida)
    os.makedirs(saida, exist_ok=True)
    seed = int(spec.get("seed", random.randint(1, 99999)))
    decoracao = spec.get("decoracao", "auto")
    if decoracao not in DECORACOES:
        raise ErroSquad(f"decoracao invalida: {decoracao}. Use: {', '.join(DECORACOES)}")
    faixa = None
    if decoracao == "continua" and len(slides) > 1 and formato not in VERTICAIS:
        # carrossel continuo: mesma paleta em todos os slides, formas atravessando as bordas
        spec = {**spec, "alternar": False}
        faixa = faixa_continua(W, H, len(slides), paleta(marca, spec.get("estilo", "escuro")), seed)
    arquivos, avisos, dicas = [], [], []
    for i, s in enumerate(slides):
        tipo = s.get("tipo", "texto")
        if tipo not in RENDER:
            raise ErroSquad(f"tipo de slide invalido: {tipo}. Use: {', '.join(TIPOS)}")
        rng = random.Random(seed * 1000 + i)
        estilo = estilo_do_slide(spec, s, i, len(slides), rng)
        p = paleta(marca, estilo)
        fx = faixa if (faixa is not None and estilo == spec.get("estilo", "escuro")) else None
        c = Ctx(W, H, marca, p, rng, i, len(slides), formato, base_dir, decoracao=decoracao, faixa=fx,
                progresso=bool(spec.get("progresso")))
        img = Image.new("RGBA", (W, H), p["fundo"] + (255,))
        RENDER[tipo](c, img, s)
        dicas += c.dicas
        if spec.get("lut"):
            img = apply_lut_pil(img, spec["lut"], spec.get("lut_forca", 0.72))
        nome = os.path.join(saida, f"{spec.get('prefixo', 'slide')}-{i + 1:02d}.png")
        img.convert("RGB").save(nome, optimize=True)
        arquivos.append(nome)
        if "[PRECISA DE DADO" in str(s):
            avisos.append(f"slide {i + 1} contem [PRECISA DE DADO] - nao publicar assim")
    pdf = None
    if spec.get("pdf") and arquivos:
        # carrossel em PDF (documento) para LinkedIn
        pags = [Image.open(a).convert("RGB") for a in arquivos]
        pdf = os.path.join(saida, f"{spec.get('prefixo', 'slide')}s.pdf")
        pags[0].save(pdf, save_all=True, append_images=pags[1:], resolution=150)
    contato = None
    if len(arquivos) > 1:
        contato = folha_contato(arquivos, os.path.join(saida, "contato.png"),
                                colunas=min(5, len(arquivos)), rotulos=[f"{i + 1}" for i in range(len(arquivos))])
    textos = [str(x.get("titulo", "")) + " " + str(x.get("texto", "")) for x in slides]
    for i, t in enumerate(textos):
        n = len(t.replace("*", "").split())
        if n > 45 and slides[i].get("tipo") not in ("tweet", "citacao"):
            avisos.append(f"slide {i + 1} tem {n} palavras: texto de tela longo, considere dividir ou mover para a legenda")
    return {"ok": True, "formato": formato, "tamanho": f"{W}x{H}", "seed": seed, "arquivos": arquivos,
            "folha_contato": contato, "pdf": pdf, "avisos": avisos, "dicas": dicas}


def pacote(spec, base_dir="."):
    """Uma ideia, varias saidas: renderiza os mesmos slides em varios formatos de uma vez.
    Ex.: formatos ["feed", "story", "quadrado"] -> carrossel do feed, stories e posts quadrados."""
    formatos = spec.get("formatos") or ["feed", "story"]
    base = spec.get("saida") or os.path.join("conteudo", "pacote")
    seed = int(spec.get("seed", random.randint(1, 99999)))
    res, contatos, avisos, dicas = {}, [], [], []
    for fmt in formatos:
        sub = {k: v for k, v in spec.items() if k not in ("formatos", "saida", "por_formato")}
        sub.update((spec.get("por_formato") or {}).get(fmt, {}))
        sub.update({"formato": fmt, "seed": seed, "saida": os.path.join(base, fmt)})
        if fmt in VERTICAIS:
            sub["pdf"] = False
        r = renderizar(sub, base_dir)
        res[fmt] = r["arquivos"]
        avisos += [f"[{fmt}] {a}" for a in r["avisos"]]
        dicas += [f"[{fmt}] {d}" for d in r["dicas"]]
        if r.get("folha_contato"):
            contatos.append(r["folha_contato"])
        if r.get("pdf"):
            res[fmt + "_pdf"] = r["pdf"]
    return {"ok": True, "seed": seed, "arquivos": res, "folhas_contato": contatos, "avisos": avisos, "dicas": dicas,
            "onde_publicar": {"feed": "Instagram/Facebook (carrossel 4:5)", "retrato": "grade 3:4, modo foto do TikTok",
                              "quadrado": "post 1:1, LinkedIn", "story": "Stories Instagram/Facebook",
                              "status": "Status do WhatsApp", "paisagem": "YouTube/site/LinkedIn"}}
