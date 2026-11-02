"""Motor de reels por codigo, seguindo o GUIA-MOTION-GRAPHICS.md.

Fluxo: spec (receita + conteudo, ou lista de cenas) -> roteiro em batidas -> draw(f) deterministico
-> render em paralelo -> ffmpeg -> portoes automaticos -> folha de contato.
"""
import hashlib
import json
import math
import os
import random
import re
import subprocess
import tempfile
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

from sq_common import (FORMATOS, SEGURO, ErroSquad, abrir, ajustar, bin_ffmpeg, bin_ffprobe, caber,
                       carregar_marca, circulo, cobrir, colar, config, contraste, cor_media, folha_contato,
                       fonte, mascara_arredondada, misturar, paleta, ret_arredondado, sombra, texto_sobre,
                       tokens)

# ---------------------------------------------------------------- easings e molas (secao 5.3 do guia)


def clamp(x, a=0.0, c=1.0):
    return max(a, min(c, x))


def prog(t, a, c):
    return clamp((t - a) / (c - a)) if c > a else (1.0 if t >= c else 0.0)


def e_out(p):
    return 1 - (1 - p) ** 3


def e_io(p):
    return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2


def spring(t, freq=2.2, damping=0.45):
    if t <= 0:
        return 0.0
    w = 2 * math.pi * freq
    wd = w * math.sqrt(1 - damping ** 2)
    return 1 - math.exp(-damping * w * t) * (math.cos(wd * t) + damping * w / wd * math.sin(wd * t))


MOLA = {"quique": (2.6, 0.35), "firme": (2.4, 0.5), "seca": (2.2, 0.7)}

# ---------------------------------------------------------------- receitas (secao 4 do guia)

BATIDAS_PADRAO = {"gancho": 6, "digitando": 8, "celular": 10, "navegador": 8, "cartoes": 9, "contador": 8,
                  "passos": 10, "imagem": 7, "grade": 8, "destaque": 8, "frases": 7, "logo": 6, "cta": 8}

TRANSICOES = ["inundacao", "empurrao", "linha"]


def _req(conteudo, *campos):
    faltam = [c for c in campos if not conteudo.get(c)]
    if faltam:
        raise ErroSquad(f"conteudo sem: {', '.join(faltam)}")


def receita_cenas(nome, ct):
    cap = ct.get("capturas") or {}
    cta = dict(ct.get("cta") or {})
    cena_cta = {"tipo": "cta", **cta}
    if nome == "vitrine_site":
        if not cap.get("celular") and not cap.get("desktop"):
            raise ErroSquad("vitrine_site precisa de conteudo.capturas.celular ou .desktop (use o comando capturar)")
        cenas = [{"tipo": "gancho", "texto": ct.get("gancho") or ct.get("titulo") or ct.get("nome", "")}]
        if cap.get("celular"):
            cenas.append({"tipo": "celular", "imagem": cap["celular"], "titulo": ct.get("titulo_celular", "")})
        if cap.get("desktop"):
            cenas.append({"tipo": "navegador", "imagem": cap["desktop"], "url": ct.get("url", ""),
                          "titulo": ct.get("titulo_desktop", "")})
        if ct.get("destaques"):
            cenas.append({"tipo": "cartoes", "itens": ct["destaques"], "titulo": ct.get("titulo_destaques", ""),
                          "drop": True})
        else:
            cenas[-1]["drop"] = True
        return cenas + [cena_cta]
    if nome == "lancamento_app":
        _req(ct, "problema", "destaques")
        cenas = [{"tipo": "digitando", "texto": ct["problema"], "botao": ct.get("botao", "Resolver"),
                  "rotulo": ct.get("rotulo", "")},
                 {"tipo": "cartoes", "itens": ct["destaques"], "titulo": ct.get("titulo_destaques", ""),
                  "drop": True}]
        if ct.get("frases"):
            cenas.append({"tipo": "frases", "frases": ct["frases"]})
        return cenas + [cena_cta]
    if nome == "catalogo":
        _req(ct, "imagens")
        cenas = [{"tipo": "logo"}, {"tipo": "grade", "imagens": ct["imagens"], "titulo": ct.get("titulo", "")}]
        if ct.get("destaque"):
            cenas.append({"tipo": "destaque", **ct["destaque"], "drop": True})
        else:
            cenas[-1]["drop"] = True
        return cenas + [cena_cta]
    if nome == "numeros":
        _req(ct, "numeros")
        cenas = [{"tipo": "gancho", "texto": ct.get("gancho", "")}] if ct.get("gancho") else [{"tipo": "logo"}]
        cenas.append({"tipo": "contador", "numeros": ct["numeros"], "titulo": ct.get("titulo", ""), "drop": True})
        if ct.get("frases"):
            cenas.append({"tipo": "frases", "frases": ct["frases"]})
        return cenas + [cena_cta]
    if nome == "passo_a_passo":
        _req(ct, "passos")
        return [{"tipo": "gancho", "texto": ct.get("gancho") or ct.get("titulo", "")},
                {"tipo": "passos", "passos": ct["passos"], "titulo": ct.get("titulo", ""), "drop": True},
                cena_cta]
    if nome == "produto":
        _req(ct, "destaque")
        cenas = [{"tipo": "gancho", "texto": ct.get("gancho", "")}]
        if ct.get("imagens"):
            cenas.append({"tipo": "imagem", "imagem": ct["imagens"][0], "titulo": ct.get("titulo", ""),
                          "texto": ct.get("texto", "")})
        cenas.append({"tipo": "destaque", **ct["destaque"], "drop": True})
        return cenas + [cena_cta]
    if nome == "fotos":
        # so com as fotos do cliente: gancho -> fotos com Ken Burns e legenda -> CTA
        _req(ct, "fotos")
        fotos = [f if isinstance(f, dict) else {"imagem": f} for f in ct["fotos"]][:6]
        if not fotos or not all(f.get("imagem") for f in fotos):
            raise ErroSquad("receita fotos: cada item de conteudo.fotos precisa de 'imagem'")
        cenas = [{"tipo": "gancho", "texto": ct.get("gancho") or ct.get("titulo", "")}] if (
            ct.get("gancho") or ct.get("titulo")) else []
        for f in fotos:
            cenas.append({"tipo": "imagem", "imagem": f["imagem"], "titulo": f.get("titulo", ""),
                          "texto": f.get("texto", ""), "batidas": f.get("batidas", 5)})
        alvo = ct.get("drop_foto")
        idx = len(cenas) - 1 if alvo is None else min(len(cenas) - 1, int(alvo) + (len(cenas) - len(fotos)))
        cenas[idx]["drop"] = True
        return cenas + [cena_cta]
    if nome == "frase_impacto":
        # so texto (sem foto nem captura): ideal para Status do WhatsApp, opiniao, mito x verdade
        _req(ct, "gancho", "frases")
        return [{"tipo": "gancho", "texto": ct["gancho"], "etiqueta": ct.get("etiqueta", "")},
                {"tipo": "frases", "frases": ct["frases"][:3], "drop": True,
                 "batidas": 4 * len(ct["frases"][:3]) + 2},  # tempo de leitura para cada frase
                cena_cta]
    if nome == "intro_logo":
        return [{"tipo": "logo", "batidas": 10, "drop": True}]
    raise ErroSquad(f"receita desconhecida: {nome}. Use: {', '.join(RECEITAS)}")


RECEITAS = ["vitrine_site", "lancamento_app", "catalogo", "numeros", "passo_a_passo", "produto", "fotos",
            "frase_impacto", "intro_logo"]


def receitas_possiveis(ct):
    ok = []
    cap = ct.get("capturas") or {}
    if cap.get("celular") or cap.get("desktop"):
        ok.append("vitrine_site")
    if ct.get("problema") and ct.get("destaques"):
        ok.append("lancamento_app")
    if ct.get("imagens") and len(ct["imagens"]) >= 3:
        ok.append("catalogo")
    if ct.get("numeros"):
        ok.append("numeros")
    if ct.get("passos"):
        ok.append("passo_a_passo")
    if ct.get("destaque"):
        ok.append("produto")
    if ct.get("fotos"):
        ok.append("fotos")
    if ct.get("gancho") and ct.get("frases"):
        ok.append("frase_impacto")
    return ok


def escolher_receita(ct, base_dir, rng):
    possiveis = receitas_possiveis(ct)
    if not possiveis:
        raise ErroSquad("conteudo insuficiente para qualquer receita (veja REFERENCIA.md)")
    usadas = []
    hist = os.path.join(base_dir, "conteudo", "historico.jsonl")
    if os.path.exists(hist):
        with open(hist, encoding="utf-8") as f:
            for linha in f:
                try:
                    usadas.append(json.loads(linha).get("receita"))
                except Exception:
                    pass
    # prefere a receita usada ha mais tempo (ou nunca usada)
    def idade(r):
        return len(usadas) - max([i for i, u in enumerate(usadas) if u == r], default=-10 ** 6)
    melhor = max(idade(r) for r in possiveis)
    candidatas = [r for r in possiveis if idade(r) == melhor]
    return rng.choice(candidatas)


# ---------------------------------------------------------------- texto animado

@lru_cache(maxsize=4096)
def sprite_palavra(palavra, nome_fonte, tam, cor, alt):
    f = fonte(nome_fonte, tam)
    w = int(math.ceil(f.getlength(palavra))) + 6
    im = Image.new("RGBA", (w, int(math.ceil(alt + tam * 0.45))), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, (alt - tam) / 2), palavra, font=f, fill=cor)
    return im


@lru_cache(maxsize=512)
def layout(texto, nome_fonte, x, y, w, h, tam_max, tam_min=28, entrelinha=1.1, alinhar="esquerda",
           valinhar="topo"):
    tam, linhas, espaco, alt = ajustar(texto, nome_fonte, w, h, tam_max, tam_min, entrelinha)
    total = len(linhas) * alt
    yy = y + ((h - total) / 2 if valinhar == "centro" else (h - total if valinhar == "base" else 0))
    palavras = []
    x0s, x1s = [], []
    for li, linha in enumerate(linhas):
        lw = sum(pw for _, _, pw in linha) + espaco * (len(linha) - 1)
        lx = x if alinhar == "esquerda" else (x + (w - lw) / 2 if alinhar == "centro" else x + w - lw)
        x0s.append(lx)
        x1s.append(lx + lw)
        cx = lx
        for palavra, dest, pw in linha:
            palavras.append((palavra, dest, cx, yy + li * alt, li))
            cx += pw + espaco
    caixa = (min(x0s, default=x), yy, max(x1s, default=x), yy + total)
    return tuple(palavras), tam, alt, caixa


def texto_anim(img, c, texto, caixa, nome_fonte, tam_max, t, inicio=0.15, atraso=0.06, modo="mascara",
               cor=None, cor_dest=None, alinhar="esquerda", valinhar="topo", tam_min=28, entrelinha=1.1,
               dur=0.45, rid=None):
    if not texto:
        return None
    cor = cor or c.p["texto"]
    cor_dest = cor_dest or c.p["destaque"]
    x, y, w, h = [int(v) for v in caixa]
    palavras, tam, alt, bb = layout(str(texto), nome_fonte, x, y, w, h, int(tam_max), tam_min, entrelinha,
                                    alinhar, valinhar)
    todas = True
    for k, (palavra, dest, px, py, li) in enumerate(palavras):
        a = inicio + k * atraso
        p = prog(t, a, a + dur)
        if p < 1:
            todas = False
        if p <= 0:
            continue
        sp = sprite_palavra(palavra, nome_fonte, tam, cor_dest if dest else cor, alt)
        if modo == "mascara":
            e = e_out(p)
            dy = int((1 - e) * alt)
            if dy >= alt:
                continue
            colar(img, sp.crop((0, 0, sp.width, sp.height - dy)), px, py + dy)
        elif modo == "pop":
            s = spring(t - a, *MOLA["quique"])
            if s <= 0.02:
                continue
            nw, nh = max(1, int(sp.width * s)), max(1, int(sp.height * s))
            colar(img, sp.resize((nw, nh), Image.BILINEAR), px + (sp.width - nw) / 2, py + (sp.height - nh) / 2,
                  min(1, p * 2))
        elif modo == "maquina":
            colar(img, sp, px, py)
        else:  # surge
            e = e_out(p)
            colar(img, sp, px, py + (1 - e) * 40, e)
    if todas and rid:
        c.registrar(bb, rid)
    return bb


def texto_fixo(img, c, texto, caixa, nome_fonte, tam_max, cor=None, alinhar="esquerda", valinhar="topo",
               tam_min=24, opac=1.0, rid=None, entrelinha=1.12):
    x, y, w, h = [int(v) for v in caixa]
    palavras, tam, alt, bb = layout(str(texto), nome_fonte, x, y, w, h, int(tam_max), tam_min, entrelinha,
                                    alinhar, valinhar)
    for palavra, dest, px, py, li in palavras:
        colar(img, sprite_palavra(palavra, nome_fonte, tam, (c.p["destaque"] if dest else (cor or c.p["texto"])),
                                  alt), px, py, opac)
    if rid and opac > 0.9:
        c.registrar(bb, rid)
    return bb


# ---------------------------------------------------------------- contexto de cena

class Cena:
    def __init__(self, reel, idx, d):
        self.r, self.idx, self.d = reel, idx, d
        self.tipo = d["tipo"]
        self.W, self.H = reel.W, reel.H
        self.rng_seed = reel.seed * 7919 + idx * 104729
        self.estilo = d.get("estilo") or reel.estilos[idx]
        self.p = paleta(reel.marca, self.estilo)
        l, t, r, b = SEGURO[(self.W, self.H)]
        self.L, self.T, self.R, self.B = l, t, self.W - r, self.H - b
        # escala pelo menor lado: no 16:9 (paisagem) a largura inflava todos os textos
        self.u = min(self.W, self.H) / 1080
        rng = random.Random(self.rng_seed)
        self.decor = d.get("decor") or rng.choice(["bolha", "pontos", "anel", "faixas"])
        self.lado = rng.choice([-1, 1])
        self.zoom = d.get("camera") or rng.choice([(1.0, 1.04), (1.035, 1.0), (1.0, 1.0), (1.0, 1.025)])
        self.caixas = None

    @property
    def ft(self):
        return self.r.marca["fonte_titulo"]

    @property
    def fx(self):
        return self.r.marca["fonte_texto"]

    @property
    def fm(self):
        return self.r.marca.get("fonte_media") or self.r.marca["fonte_texto"]

    def registrar(self, caixa, rid):
        if self.caixas is not None:
            self.caixas.append((tuple(int(v) for v in caixa), f"{self.idx}:{rid}"))

    def img(self, caminho):
        if not caminho:
            return None
        if not os.path.isabs(caminho):
            caminho = os.path.join(self.r.base_dir, caminho)
        return abrir(caminho)


def fundo_animado(c, img, t):
    img.paste(c.p["fundo"] + (255,), (0, 0, c.W, c.H))
    tom = misturar(c.p["fundo"], c.p["destaque"], 0.12)
    tom2 = misturar(c.p["fundo"], c.p["texto"], 0.07)
    if c.decor == "bolha":
        d = c.W * 1.1
        x = c.W * (0.55 if c.lado > 0 else -0.65) + math.sin(t * 0.6) * 40
        y = c.H * 0.08 + math.cos(t * 0.5) * 60
        colar(img, _circ(int(d), tom), x, y)
    elif c.decor == "pontos":
        dd = ImageDraw.Draw(img)
        passo = int(60 * c.u)
        off = (t * 18) % passo
        for i in range(-1, c.H // passo + 1):
            for j in range(0, c.W // passo + 1):
                if (i + j) % 2:
                    continue
                cx, cy = j * passo + passo / 2, i * passo + off
                r = 3 * c.u
                dd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tom2)
    elif c.decor == "anel":
        dd = ImageDraw.Draw(img)
        r = c.W * (0.7 + 0.03 * math.sin(t))
        cx, cy = (c.W if c.lado > 0 else 0), c.H * 0.85
        dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=tom, width=int(80 * c.u))
    elif c.decor == "faixas":
        dd = ImageDraw.Draw(img)
        for k in range(3):
            y = (c.H * (0.2 + 0.3 * k) + t * 40) % (c.H + 200) - 100
            dd.polygon([(0, y), (c.W, y - 220 * c.u), (c.W, y - 170 * c.u), (0, y + 50 * c.u)], fill=tom2)


@lru_cache(maxsize=64)
def _circ(d, cor):
    return circulo(d, cor + (255,))


@lru_cache(maxsize=256)
def _ret(w, h, raio, cor):
    return ret_arredondado((w, h), raio, cor)


@lru_cache(maxsize=64)
def _sombra(w, h, raio):
    return sombra((w, h), raio, deslocamento=26, desfoque=36, opacidade=120)


def escala_sprite(sp, s):
    if abs(s - 1) < 0.003:
        return sp
    return sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)


def logo_sprite(c, altura):
    lg = c.r.logo
    if lg is None:
        return None
    sp = caber(lg, int(altura * 4), int(altura))
    if contraste(cor_media(sp), c.p["fundo"]) < 1.8:
        pad = int(altura * 0.28)
        base = ret_arredondado((sp.width + 2 * pad, sp.height + 2 * pad), altura * 0.3,
                               texto_sobre(cor_media(sp), (c.p["texto"], c.p["fundo"], (255, 255, 255),
                                                            (17, 17, 17))) + (255,))
        base.alpha_composite(sp, (pad, pad))
        return base
    return sp


# ---------------------------------------------------------------- cenas

def c_gancho(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    y = c.T + (c.B - c.T) * 0.18
    if d.get("etiqueta"):
        s = spring(t - 0.05, *MOLA["quique"])
        f = fonte(c.fm, 36 * c.u)
        w = f.getlength(d["etiqueta"]) + 56 * c.u
        pill = _ret(int(w), int(70 * c.u), int(35 * c.u), c.p["destaque"] + (255,))
        sp = pill.copy()
        ImageDraw.Draw(sp).text((28 * c.u, 12 * c.u), d["etiqueta"], font=f, fill=c.p["destaque_texto"])
        sp = escala_sprite(sp, max(0.01, s))
        colar(img, sp, c.L, y)
        y += 110 * c.u
    texto_anim(img, c, d.get("texto", ""), (c.L, y, c.R - c.L, (c.B - y) * 0.85), c.ft, 128 * c.u, t,
               inicio=-0.25, atraso=0.07, entrelinha=1.05, tam_min=56, valinhar="centro", rid="gancho")


def c_digitando(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    y = c.T + (c.B - c.T) * 0.22
    if d.get("rotulo"):
        texto_anim(img, c, d["rotulo"], (c.L, y - 140 * c.u, c.R - c.L, 120 * c.u), c.fm, 50 * c.u, t,
                   modo="surge", rid="rotulo")
    caixa_h = int(250 * c.u)
    w = int(c.R - c.L)
    entra = e_out(prog(t, 0.0, 0.5))
    yy = y + (1 - entra) * 120
    sh, pad = _sombra(w, caixa_h, int(40 * c.u))
    colar(img, sh, c.L - pad, yy - pad, entra)
    colar(img, _ret(w, caixa_h, int(40 * c.u), (255, 255, 255, 255)), c.L, yy, entra)
    texto = d.get("texto", "")
    fim_digit = dur * 0.55
    n = int(len(texto) * prog(t, 0.45, fim_digit))
    visivel = texto[:n]
    pad_in = 44 * c.u
    caixa_txt = (c.L + pad_in, yy + 30 * c.u, w - 2 * pad_in, caixa_h - 60 * c.u)
    if visivel:
        bb = texto_fixo(img, c, visivel, caixa_txt, c.fm, 52 * c.u, cor=(30, 30, 36), valinhar="centro",
                        tam_min=30, rid="digitado" if n == len(texto) else None)
        cur_x = bb[2] + 6
    else:
        cur_x = caixa_txt[0]
    if int(t * 2.4) % 2 == 0 and t < fim_digit + 0.6:
        ImageDraw.Draw(img).rectangle((cur_x, yy + caixa_h * 0.3, cur_x + 5 * c.u, yy + caixa_h * 0.7),
                                      fill=c.p["destaque"])
    if d.get("botao"):
        a = fim_digit + 0.1
        s = spring(t - a, *MOLA["firme"])
        aperta = 1 - 0.08 * math.sin(math.pi * prog(t, dur * 0.8, dur * 0.88))
        f = fonte(c.ft, 46 * c.u)
        bw = int(f.getlength(d["botao"]) + 110 * c.u)
        bh = int(110 * c.u)
        sp = _ret(bw, bh, bh // 2, c.p["destaque"] + (255,)).copy()
        ImageDraw.Draw(sp).text((55 * c.u, (bh - 46 * c.u) / 2 - 8 * c.u), d["botao"], font=f,
                                fill=c.p["destaque_texto"])
        sp = escala_sprite(sp, max(0.01, s * aperta))
        colar(img, sp, c.L + (bw - sp.width) / 2, yy + caixa_h + 70 * c.u + (bh - sp.height) / 2)
        if s > 0.95:
            c.registrar((c.L, yy + caixa_h + 70 * c.u, c.L + bw, yy + caixa_h + 70 * c.u + bh), "botao")


@lru_cache(maxsize=8)
def _fone_partes(caminho, largura):
    tela = abrir(caminho)
    W = int(largura)
    H = int(W * 2.05)
    raio = int(W * 0.13)
    borda = int(W * 0.035)
    tw, th = W - 2 * borda, H - 2 * borda
    esc = tw / tela.width
    faixa = tela.resize((tw, max(th, int(tela.height * esc))), Image.LANCZOS)
    if faixa.height > th * 6:
        faixa = faixa.crop((0, 0, tw, th * 6))
    corpo = ret_arredondado((W, H), raio, (16, 16, 20, 255))
    mascara = mascara_arredondada((tw, th), raio - borda)
    ilha_w, ilha_h = int(W * 0.30), int(W * 0.065)
    ilha = ret_arredondado((ilha_w, ilha_h), ilha_h / 2, (6, 6, 8, 255))
    return corpo, faixa, mascara, ilha, borda, (tw, th)


def fone_quadro(caminho, largura, rolagem):
    corpo, faixa, mascara, ilha, borda, (tw, th) = _fone_partes(caminho, int(largura))
    maxr = max(0, faixa.height - th)
    y = int(maxr * clamp(rolagem))
    sp = corpo.copy()
    sp.paste(faixa.crop((0, y, tw, y + th)), (borda, borda), mascara)
    sp.alpha_composite(ilha, ((sp.width - ilha.width) // 2, borda + int(sp.width * 0.025)))
    return sp


def c_celular(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    caminho = d.get("imagem")
    if caminho and not os.path.isabs(caminho):
        caminho = os.path.join(c.r.base_dir, caminho)
    topo = c.T
    if d.get("titulo"):
        bb = texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 260 * c.u), c.ft, 84 * c.u, t, inicio=0.1,
                        tam_min=40, rid="titulo")
        topo = c.T + 290 * c.u
    larg = min((c.B - topo + 260 * c.u) / 2.05, (c.R - c.L) * 0.78)
    s = spring(t - 0.05, *MOLA["seca"])
    rol = e_io(prog(t, 0.9, dur - 0.3))
    fone = fone_quadro(caminho, larg, rol)
    x = (c.W - fone.width) / 2
    y = topo + (1 - s) * c.H * 0.6
    sh, pad = _sombra(fone.width, fone.height, int(fone.width * 0.13))
    colar(img, sh, x - pad, y - pad)
    colar(img, fone, x, y)


@lru_cache(maxsize=8)
def _janela_partes(caminho, largura, alt_conteudo, url):
    from sq_common import mockup_navegador
    tela = abrir(caminho)
    W = int(largura)
    moldura = mockup_navegador(Image.new("RGBA", (W, 10), (255, 255, 255, 255)), largura=W, url=url)
    barra = int(W * 0.065)
    raio = 22
    H = barra + int(alt_conteudo)
    jan = ret_arredondado((W, H), raio, (255, 255, 255, 255))
    jan.alpha_composite(moldura.crop((0, 0, W, barra)), (0, 0))
    esc = W / tela.width
    faixa = tela.resize((W, max(int(alt_conteudo), int(tela.height * esc))), Image.LANCZOS)
    if faixa.height > alt_conteudo * 6:
        faixa = faixa.crop((0, 0, W, int(alt_conteudo) * 6))
    m = mascara_arredondada((W, int(alt_conteudo) + raio), raio).crop((0, raio, W, int(alt_conteudo) + raio))
    return jan, faixa, m, barra


def janela_quadro(caminho, largura, alt_conteudo, url, rolagem):
    jan, faixa, m, barra = _janela_partes(caminho, int(largura), int(alt_conteudo), url)
    maxr = max(0, faixa.height - int(alt_conteudo))
    y = int(maxr * clamp(rolagem))
    sp = jan.copy()
    sp.paste(faixa.crop((0, y, faixa.width, y + int(alt_conteudo))), (0, barra), m)
    return sp


def c_navegador(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    caminho = d.get("imagem")
    if caminho and not os.path.isabs(caminho):
        caminho = os.path.join(c.r.base_dir, caminho)
    y = c.T + 40 * c.u
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 260 * c.u), c.ft, 84 * c.u, t, tam_min=40,
                   rid="titulo")
        y = c.T + 300 * c.u
    larg = int(c.W - 2 * 50 * c.u)
    vertical = c.H / c.W > 1.4
    alt_txt = 190 * c.u if d.get("texto") else 0
    alt_cont = int(min((c.B - y - alt_txt) * 0.92 + (180 * c.u if vertical else 0), larg * 1.25)) if vertical \
        else int(larg * 0.55)
    rol = e_io(prog(t, 0.9, dur - 0.3))
    jan = janela_quadro(caminho, larg, alt_cont, d.get("url", ""), rol)
    s = 0.86 + 0.14 * spring(t - 0.1, *MOLA["firme"])
    a = clamp(prog(t, 0.05, 0.35))
    sp = escala_sprite(jan, s)
    x = (c.W - sp.width) / 2
    yy = y + (jan.height - sp.height) / 2
    sh, pad = _sombra(jan.width, jan.height, 22)
    colar(img, sh, (c.W - jan.width) / 2 - pad, y - pad, a)
    colar(img, sp, x, yy, a)
    if d.get("texto"):
        texto_anim(img, c, d["texto"], (c.L, y + jan.height + 40 * c.u, c.R - c.L, alt_txt), c.fx, 48 * c.u, t,
                   inicio=0.6, modo="surge", cor=c.p["suave"], tam_min=24, rid="texto")


def c_cartoes(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    itens = (d.get("itens") or [])[:4]
    y = c.T
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 220 * c.u), c.ft, 80 * c.u, t, tam_min=40,
                   rid="titulo")
        y = c.T + 250 * c.u
    n = max(1, len(itens))
    gap = 34 * c.u
    h = min(300 * c.u, ((c.B - y) - gap * (n - 1)) / n)
    w = c.R - c.L
    sobra = (c.B - y) - (n * h + (n - 1) * gap)
    y += max(0, sobra) * 0.35
    for k, it in enumerate(itens):
        a = 0.15 + k * 0.28
        s = spring(t - a, *MOLA["seca"])
        if s <= 0.001:
            continue
        lado = c.lado if k % 2 == 0 else -c.lado
        x = c.L + (1 - s) * lado * c.W
        yy = y + k * (h + gap)
        card = _ret(int(w), int(h), int(36 * c.u), c.p["superficie"] + (255,))
        colar(img, card, x, yy)
        diam = int(min(96 * c.u, h * 0.5))
        colar(img, _circ(diam, c.p["destaque"]), x + 36 * c.u, yy + (h - diam) / 2)
        fn = fonte(c.ft, diam * 0.46)
        num = str(k + 1)
        ImageDraw.Draw(img).text((x + 36 * c.u + (diam - fn.getlength(num)) / 2, yy + (h - diam) / 2 + diam * 0.2),
                                 num, font=fn, fill=c.p["destaque_texto"])
        tx = x + 36 * c.u + diam + 34 * c.u
        tw = w - (tx - x) - 36 * c.u
        tit = it.get("titulo", "") if isinstance(it, dict) else str(it)
        txt = it.get("texto", "") if isinstance(it, dict) else ""
        rid = f"card{k}" if s > 0.98 else None
        if txt:
            texto_fixo(img, c, tit, (tx, yy + h * 0.14, tw, h * 0.36), c.ft, 50 * c.u, tam_min=28, rid=rid and rid + "t",
                       valinhar="base")
            texto_fixo(img, c, txt, (tx, yy + h * 0.54, tw, h * 0.36), c.fx, 38 * c.u, cor=c.p["suave"],
                       tam_min=22, rid=rid and rid + "x")
        else:
            texto_fixo(img, c, tit, (tx, yy + h * 0.1, tw, h * 0.8), c.ft, 52 * c.u, tam_min=28, valinhar="centro",
                       rid=rid)


def _num(valor):
    try:
        return float(str(valor).replace(".", "").replace(",", ".")) if isinstance(valor, str) else float(valor)
    except ValueError:
        return None


def _fmt(v, casas):
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def c_contador(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    nums = (d.get("numeros") or [])[:3]
    y = c.T
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 200 * c.u), c.ft, 72 * c.u, t, tam_min=36,
                   rid="titulo")
        y = c.T + 240 * c.u
    n = max(1, len(nums))
    bloco = (c.B - y) / n
    for k, it in enumerate(nums):
        a = 0.2 + k * 0.45
        p = prog(t, a, a + 1.3)
        if p <= 0:
            continue
        alvo = _num(it.get("valor"))
        casas = 0 if alvo is None or float(alvo).is_integer() else 1
        txt = (it.get("prefixo", "") + (_fmt(alvo * e_out(p), casas) if alvo is not None else str(it.get("valor")))
               + it.get("sufixo", ""))
        s = 1 + 0.12 * (1 - spring(t - a - 1.3, *MOLA["quique"])) if p >= 1 else 1
        tam = min(210 * c.u, bloco * 0.55)
        yy = y + k * bloco
        f = fonte(c.ft, tam)
        sp = sprite_palavra(txt, c.ft, int(tam), c.p["destaque"], tam * 1.15)
        sp = escala_sprite(sp, s)
        colar(img, sp, c.L, yy, min(1, p * 3))
        _ = f
        if it.get("rotulo"):
            texto_fixo(img, c, it["rotulo"], (c.L, yy + tam * 1.15, c.R - c.L, bloco - tam * 1.2), c.fm, 50 * c.u,
                       tam_min=26, opac=clamp(p * 2), rid=f"rot{k}" if p >= 1 else None)
        if p >= 1:
            c.registrar((c.L, yy, c.L + sp.width / s, yy + tam * 1.15), f"num{k}")


def c_passos(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    passos = (d.get("passos") or [])[:5]
    n = max(1, len(passos))
    y = c.T
    # barra de progresso
    bw = c.R - c.L
    ImageDraw.Draw(img).rounded_rectangle((c.L, y, c.L + bw, y + 14 * c.u), radius=int(7 * c.u),
                                          fill=c.p["superficie"])
    cada = (dur - 0.6) / n
    ativo = clamp((t - 0.2) / cada, 0, n)
    pw = bw * e_io(clamp(ativo / n))
    if pw > 2:
        ImageDraw.Draw(img).rounded_rectangle((c.L, y, c.L + pw, y + 14 * c.u), radius=int(7 * c.u),
                                              fill=c.p["destaque"])
    y += 60 * c.u
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, y, c.R - c.L, 200 * c.u), c.ft, 70 * c.u, t, tam_min=36, rid="titulo")
        y += 230 * c.u
    passo_h = min(220 * c.u, (c.B - y) / n)
    for k, txt in enumerate(passos):
        a = 0.2 + k * cada
        p = prog(t, a, a + 0.5)
        if p <= 0:
            continue
        yy = y + k * passo_h
        diam = int(min(100 * c.u, passo_h * 0.6))
        feito = t > a + cada
        cor_c = c.p["destaque"] if not feito else misturar(c.p["destaque"], c.p["fundo"], 0.35)
        s = spring(t - a, *MOLA["firme"])
        circ = escala_sprite(_circ(diam, cor_c), max(0.01, s))
        colar(img, circ, c.L + (diam - circ.width) / 2, yy + (diam - circ.height) / 2)
        dd = ImageDraw.Draw(img)
        if feito:
            q = e_out(prog(t, a + cada, a + cada + 0.35))
            p1 = (c.L + diam * 0.28, yy + diam * 0.52)
            p2 = (c.L + diam * 0.44, yy + diam * 0.68)
            p3 = (c.L + diam * 0.74, yy + diam * 0.34)
            if q > 0:
                m = min(1, q * 2)
                dd.line((p1, (p1[0] + (p2[0] - p1[0]) * m, p1[1] + (p2[1] - p1[1]) * m)),
                        fill=c.p["destaque_texto"], width=int(9 * c.u))
                if q > 0.5:
                    m2 = (q - 0.5) * 2
                    dd.line((p2, (p2[0] + (p3[0] - p2[0]) * m2, p2[1] + (p3[1] - p2[1]) * m2)),
                            fill=c.p["destaque_texto"], width=int(9 * c.u))
        elif s > 0.5:
            fn = fonte(c.ft, diam * 0.45)
            dd.text((c.L + (diam - fn.getlength(str(k + 1))) / 2, yy + diam * 0.22), str(k + 1), font=fn,
                    fill=c.p["destaque_texto"])
        texto_anim(img, c, txt, (c.L + diam + 36 * c.u, yy, c.R - c.L - diam - 36 * c.u, passo_h * 0.9), c.fm,
                   52 * c.u, t, inicio=a + 0.1, atraso=0.04, tam_min=26, valinhar="topo", rid=f"passo{k}")


def c_imagem(c, img, t, dur):
    d = c.d
    zmax = 1.13
    base = _cobrir_cache(c.r.base_dir, d.get("imagem"), int(c.W * zmax), int(c.H * zmax))
    z = 1.0 + (zmax - 1.0) * e_io(prog(t, 0, dur + 0.5))
    cw, ch = c.W * zmax / z, c.H * zmax / z
    livre_x, livre_y = base.width - cw, base.height - ch
    dx = livre_x * (0.5 + 0.4 * c.lado * (prog(t, 0, dur) - 0.5))
    dy = livre_y * 0.4
    img.alpha_composite(base.crop((int(dx), int(dy), int(dx + cw), int(dy + ch))).resize((c.W, c.H), Image.BILINEAR))
    if (d.get("titulo") or d.get("texto")) and d.get("legenda") == "lateral":
        # legenda em coluna a direita (bom no 16:9: a tela ocupa a esquerda inteira)
        s = spring(t - 0.3, *MOLA["seca"])
        w = int((c.R - c.L) * float(d.get("legenda_largura", 0.40)))
        h = int((c.B - c.T) * 0.72)
        x = c.R - w + (1 - s) * 700 * c.u
        y = c.T + (c.B - c.T - h) / 2
        colar(img, _ret(w, h, int(36 * c.u), c.p["fundo"] + (238,)), x, y)
        pad = 48 * c.u
        rid = "leg" if s > 0.98 else None
        texto_fixo(img, c, d.get("titulo", ""), (x + pad, y + pad, w - 2 * pad, h * 0.50 - pad - 18 * c.u), c.ft,
                   60 * c.u, tam_min=30, valinhar="base", rid=rid and rid + "t")
        if d.get("texto"):
            texto_fixo(img, c, d["texto"], (x + pad, y + h * 0.50 + 18 * c.u, w - 2 * pad, h * 0.50 - pad - 18 * c.u),
                       c.fx, 40 * c.u, cor=c.p["suave"], tam_min=22, rid=rid and rid + "x")
    elif d.get("titulo") or d.get("texto"):
        s = spring(t - 0.3, *MOLA["seca"])
        h = int(330 * c.u)
        w = int(c.R - c.L)
        y = c.B - h + (1 - s) * 500
        colar(img, _ret(w, h, int(36 * c.u), c.p["fundo"] + (238,)), c.L, y)
        pad = 40 * c.u
        rid = "leg" if s > 0.98 else None
        texto_fixo(img, c, d.get("titulo", ""), (c.L + pad, y + pad, w - 2 * pad, h * 0.42), c.ft, 60 * c.u,
                   tam_min=30, rid=rid and rid + "t")
        if d.get("texto"):
            texto_fixo(img, c, d["texto"], (c.L + pad, y + pad + h * 0.45, w - 2 * pad, h * 0.4), c.fx, 40 * c.u,
                       cor=c.p["suave"], tam_min=22, rid=rid and rid + "x")


@lru_cache(maxsize=16)
def _img_cache(base_dir, caminho):
    if caminho and not os.path.isabs(caminho):
        caminho = os.path.join(base_dir, caminho)
    return abrir(caminho)


@lru_cache(maxsize=8)
def _cobrir_cache(base_dir, caminho, w, h):
    return cobrir(_img_cache(base_dir, caminho), w, h)


def c_grade(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    imgs = (d.get("imagens") or [])[:6]
    y = c.T
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 200 * c.u), c.ft, 76 * c.u, t, tam_min=36,
                   rid="titulo")
        y = c.T + 230 * c.u
    cols = 2
    rows = math.ceil(len(imgs) / cols)
    gap = 26 * c.u
    w = ((c.R - c.L) - gap) / cols
    h = min(w * 1.15, ((c.B - y) - gap * (rows - 1)) / max(1, rows))
    for k, cam in enumerate(imgs):
        a = 0.15 + k * 0.16
        s = spring(t - a, *MOLA["quique"])
        if s <= 0.01:
            continue
        sp = _tile(c.r.base_dir, cam, int(w), int(h), int(28 * c.u))
        sp = escala_sprite(sp, max(0.01, s))
        cx = c.L + (k % cols) * (w + gap) + w / 2
        cy = y + (k // cols) * (h + gap) + h / 2
        colar(img, sp, cx - sp.width / 2, cy - sp.height / 2)


@lru_cache(maxsize=16)
def _tile(base_dir, caminho, w, h, raio):
    foto = _img_cache(base_dir, caminho)
    sp = cobrir(foto, w, h)
    m = mascara_arredondada((w, h), raio)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(sp, (0, 0), m)
    return out


def c_destaque(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    y = c.T
    if d.get("titulo"):
        texto_anim(img, c, d["titulo"], (c.L, c.T, c.R - c.L, 220 * c.u), c.ft, 80 * c.u, t, tam_min=36,
                   rid="titulo")
        y = c.T + 250 * c.u
    w = int(c.R - c.L)
    h = int(min(w * 1.1, (c.B - y) * 0.72))
    if d.get("imagem"):
        s = 0.9 + 0.1 * spring(t - 0.1, *MOLA["firme"])
        sp = escala_sprite(_tile(c.r.base_dir, d["imagem"], w, h, int(40 * c.u)), s)
        sh, pad = _sombra(w, h, int(40 * c.u))
        colar(img, sh, c.L - pad, y - pad, clamp(prog(t, 0.1, 0.4)))
        colar(img, sp, c.L + (w - sp.width) / 2, y + (h - sp.height) / 2, clamp(prog(t, 0.1, 0.3)))
    if d.get("preco"):
        a = 0.7
        s = spring(t - a, *MOLA["quique"])
        if s > 0.01:
            f = fonte(c.ft, 64 * c.u)
            pw = int(f.getlength(d["preco"]) + 90 * c.u)
            ph = int(120 * c.u)
            sp = _ret(pw, ph, ph // 2, c.p["destaque"] + (255,)).copy()
            ImageDraw.Draw(sp).text((45 * c.u, (ph - 64 * c.u) / 2 - 10 * c.u), d["preco"], font=f,
                                    fill=c.p["destaque_texto"])
            sp = escala_sprite(sp, s)
            px, py = c.R - pw + 20 * c.u, y + h - ph / 2
            colar(img, sp, px + (pw - sp.width) / 2, py + (ph - sp.height) / 2)
            if s > 0.98:
                c.registrar((px, py, px + pw, py + ph), "preco")
    if d.get("selo"):
        texto_anim(img, c, d["selo"], (c.L, y + h + 90 * c.u, c.R - c.L, c.B - y - h - 90 * c.u), c.fm, 48 * c.u, t,
                   inicio=1.0, modo="surge", cor=c.p["suave"], tam_min=24, rid="selo")


def c_frases(c, img, t, dur):
    fundo_animado(c, img, t)
    frases = (c.d.get("frases") or [])[:3]
    n = max(1, len(frases))
    cada = (dur - 0.4) / n
    alt = (c.B - c.T) / n
    for k, fr in enumerate(frases):
        texto_anim(img, c, fr, (c.L, c.T + k * alt, c.R - c.L, alt * 0.9), c.ft, 92 * c.u, t, inicio=0.1 + k * cada,
                   atraso=0.09, modo="pop" if k % 2 else "mascara", tam_min=40, valinhar="centro", rid=f"frase{k}")


def c_logo(c, img, t, dur):
    fundo_animado(c, img, t)
    marca = c.r.marca
    cy = (c.T + c.B) / 2 - 80 * c.u
    sp = logo_sprite(c, 220 * c.u)
    if sp is not None:
        s = spring(t - 0.1, *MOLA["quique"])
        if s > 0.01:
            e = escala_sprite(sp, s)
            x, y = (c.W - e.width) / 2, cy - e.height / 2
            colar(img, e, x, y)
            # brilho passando por cima, recortado pelo alfa do logo
            q = prog(t, 0.9, 1.6)
            if 0 < q < 1 and s > 0.95:
                faixa = Image.new("L", sp.size, 0)
                fx = int(-sp.width * 0.3 + q * sp.width * 1.6)
                ImageDraw.Draw(faixa).polygon([(fx, 0), (fx + sp.width * 0.18, 0), (fx + sp.width * 0.08, sp.height),
                                               (fx - sp.width * 0.1, sp.height)], fill=150)
                from PIL import ImageChops
                m = ImageChops.multiply(faixa, sp.getchannel("A"))
                brilho = Image.new("RGBA", sp.size, (255, 255, 255, 0))
                brilho.putalpha(m)
                colar(img, brilho, x, y)
            if s > 0.98:
                c.registrar((x, y, x + sp.width, y + sp.height), "logo")
        nome_y = cy + sp.height / 2 + 60 * c.u
    else:
        nome_y = cy - 60 * c.u
    if marca.get("nome") and (sp is None or c.d.get("mostrar_nome", True)):
        texto_anim(img, c, marca["nome"], (c.L, nome_y, c.R - c.L, 160 * c.u), c.ft, 84 * c.u, t, inicio=0.5,
                   atraso=0.08, modo="pop", alinhar="centro", tam_min=40, rid="nome")


def c_cta(c, img, t, dur):
    fundo_animado(c, img, t)
    d = c.d
    marca = c.r.marca
    y = c.T + (c.B - c.T) * 0.12
    sp = logo_sprite(c, 110 * c.u)
    if sp is not None:
        s = spring(t - 0.05, *MOLA["quique"])
        colar(img, escala_sprite(sp, max(0.01, s)), c.L, y)
        y += sp.height + 80 * c.u
    titulo = d.get("titulo") or "Fale com a gente"
    bb = texto_anim(img, c, titulo, (c.L, y, c.R - c.L, 420 * c.u), c.ft, 96 * c.u, t, inicio=0.2, tam_min=44,
                    entrelinha=1.05, rid="titulo")
    y = (bb[3] if bb else y + 300 * c.u) + 70 * c.u
    if d.get("botao"):
        a = 0.2 + 0.07 * len(titulo.split()) + 0.3
        s = spring(t - a, *MOLA["firme"])
        pulso = 1 + 0.035 * math.sin(max(0, t - a - 0.8) * 2 * math.pi / c.r.beat) if t > a + 0.8 else 1
        f = fonte(c.ft, 50 * c.u)
        bw = int(f.getlength(d["botao"]) + 120 * c.u)
        bh = int(124 * c.u)
        bsp = _ret(bw, bh, bh // 2, c.p["destaque"] + (255,)).copy()
        ImageDraw.Draw(bsp).text((60 * c.u, (bh - 50 * c.u) / 2 - 9 * c.u), d["botao"], font=f,
                                 fill=c.p["destaque_texto"])
        e = escala_sprite(bsp, max(0.01, s * pulso))
        colar(img, e, c.L + (bw - e.width) / 2, y + (bh - e.height) / 2)
        if s > 0.98:
            c.registrar((c.L, y, c.L + bw, y + bh), "botao")
        y += bh + 60 * c.u
    # "contato": false esconde a linha de contato (sem o campo, usa o contato/site da marca)
    contato = None if d.get("contato") is False else \
        (d.get("contato") or marca.get("contato") or marca.get("site") or marca.get("handle"))
    if contato:
        texto_anim(img, c, contato, (c.L, y, c.R - c.L, 200 * c.u), c.fm, 50 * c.u, t, inicio=1.0, modo="surge",
                   tam_min=26, rid="contato")


CENAS = {"gancho": c_gancho, "digitando": c_digitando, "celular": c_celular, "navegador": c_navegador,
         "cartoes": c_cartoes, "contador": c_contador, "passos": c_passos, "imagem": c_imagem, "grade": c_grade,
         "destaque": c_destaque, "frases": c_frases, "logo": c_logo, "cta": c_cta}

# ---------------------------------------------------------------- roteiro


class Reel:
    def __init__(self, spec, base_dir):
        self.spec = spec
        self.base_dir = base_dir
        formato = spec.get("formato", "reels")
        if formato not in FORMATOS:
            raise ErroSquad(f"formato invalido: {formato}")
        self.W, self.H = FORMATOS[formato]
        self.fps = int(spec.get("fps", 30))
        self.seed = int(spec.get("seed", 1))
        rng = random.Random(self.seed)
        self.musica = dict(spec.get("musica") or {})
        bpm_antigo = float(rng.choice([100, 112, 120, 128]))  # mantem o sorteio visual de seeds antigos igual
        if spec.get("bpm"):
            self.bpm = float(spec["bpm"])
        elif self.musica.get("fonte") == "sem_estilo":
            self.bpm = bpm_antigo
        else:
            # sem BPM: escolhe o estilo da trilha primeiro (rodizio pelo seed, pulando os recentes) e usa o BPM dele
            from sq_audio import bpm_sugerido, resolver_estilo
            if self.musica.get("estilo") in (None, "", "auto"):
                evitar = list(self.musica.get("evitar") or []) + ["lofi"]  # lo-fi so quando pedido
                self.musica["estilo"] = resolver_estilo("auto", self.seed, evitar)
            self.bpm = bpm_sugerido(self.musica["estilo"], self.seed)
        self.beat = 60.0 / self.bpm
        self.marca = carregar_marca(spec.get("marca"), base_dir)
        self.logo = abrir(self.marca["logo"]) if self.marca.get("logo") else None
        ct = spec.get("conteudo") or {}
        if spec.get("cenas"):
            cenas = [dict(x) for x in spec["cenas"]]
            self.receita = spec.get("receita", "personalizada")
        else:
            receita = spec.get("receita") or "auto"
            if receita == "auto":
                receita = escolher_receita(ct, base_dir, rng)
            self.receita = receita
            cenas = receita_cenas(receita, ct)
        for x in cenas:
            if x.get("tipo") not in CENAS:
                raise ErroSquad(f"cena invalida: {x.get('tipo')}. Use: {', '.join(CENAS)}")
        # duracao em batidas, ajustada a duracao alvo
        alvo = float(spec.get("duracao", 0) or 0)
        bat = [int(x.get("batidas") or BATIDAS_PADRAO[x["tipo"]]) for x in cenas]
        if alvo > 0:
            fator = (alvo / self.beat) / sum(bat)
            bat = [max(4, int(round(b * fator))) for b in bat]
        # estilos alternados (evita duas cenas seguidas com o mesmo fundo)
        base = spec.get("estilo") or rng.choice(["escuro", "escuro", "claro"])
        self.estilos = []
        for x in cenas:
            e = "marca" if (x.get("drop") or x["tipo"] == "cta") else base
            if self.estilos and self.estilos[-1] == e:
                e = next(o for o in ["claro", "escuro", "marca"] if o != self.estilos[-1] and o != e) \
                    if e == base else base
            self.estilos.append(e)
        self.tr = min(0.5, self.beat)  # duracao da transicao
        self.cenas = []
        t = 0.0
        for i, (x, b) in enumerate(zip(cenas, bat)):
            dur = b * self.beat
            self.cenas.append({"d": x, "t0": t, "t1": t + dur, "batidas": b,
                               "transicao": x.get("transicao") or rng.choice(TRANSICOES)})
            t += dur
        self.dur = t
        self.objs = [Cena(self, i, c["d"]) for i, c in enumerate(self.cenas)]
        self.drop_t = next((c["t0"] for c in self.cenas if c["d"].get("drop")), None)
        self.n_quadros = int(round(self.dur * self.fps))

    # tempo local da cena: comeca meia transicao antes do corte (o fundo ja aparece na transicao)
    def local(self, i, t):
        c = self.cenas[i]
        ini = c["t0"] - (self.tr / 2 if i > 0 else 0)
        return t - ini, c["t1"] - ini

    def render_cena(self, i, t, caixas=None):
        obj = self.objs[i]
        img = Image.new("RGBA", (self.W, self.H), obj.p["fundo"] + (255,))
        obj.caixas = caixas
        tl, dur = self.local(i, t)
        CENAS[obj.tipo](obj, img, max(0.0, tl), dur)
        obj.caixas = None
        z0, z1 = obj.zoom
        z = z0 + (z1 - z0) * e_io(prog(tl, 0, dur))
        if abs(z - 1) > 0.002:
            w2, h2 = int(self.W * z), int(self.H * z)
            img = img.resize((w2, h2), Image.BILINEAR).crop(((w2 - self.W) // 2, (h2 - self.H) // 2,
                                                              (w2 - self.W) // 2 + self.W,
                                                              (h2 - self.H) // 2 + self.H))
            if caixas is not None:
                for k, (bb, rid) in enumerate(caixas):
                    if rid.startswith(f"{i}:"):
                        caixas[k] = (tuple(int((v - (self.W if j % 2 == 0 else self.H) / 2) * z +
                                               (self.W if j % 2 == 0 else self.H) / 2) for j, v in enumerate(bb)),
                                     rid)
        return img

    def quadro(self, f, caixas=None):
        t = f / self.fps
        idx = 0
        for i, c in enumerate(self.cenas):
            if c["t0"] <= t < c["t1"]:
                idx = i
                break
        else:
            idx = len(self.cenas) - 1
        c = self.cenas[idx]
        h = self.tr / 2
        # transicao entrando nesta cena
        if idx > 0 and t < c["t0"] + h:
            return self.transicao(idx - 1, idx, t, caixas)
        if idx < len(self.cenas) - 1 and t >= c["t1"] - h:
            return self.transicao(idx, idx + 1, t, caixas)
        return self.render_cena(idx, t, caixas)

    def transicao(self, a, b, t, caixas):
        corte = self.cenas[b]["t0"]
        p = e_io(prog(t, corte - self.tr / 2, corte + self.tr / 2))
        tipo = self.cenas[b]["transicao"]
        ca = [] if caixas is not None else None
        cb = [] if caixas is not None else None
        A = self.render_cena(a, min(t, self.cenas[a]["t1"] - 1e-3), ca)
        B = self.render_cena(b, t, cb)
        W, H = self.W, self.H
        if tipo == "empurrao":
            out = Image.new("RGBA", (W, H))
            dx = int(p * W)
            out.paste(A.crop((dx, 0, W, H)), (0, 0))
            out.paste(B.crop((0, 0, dx, H)), (W - dx, 0)) if dx > 0 else None
            vis_a, vis_b = p < 0.5, p >= 0.5
        elif tipo == "linha":
            y = int(p * H)
            out = A.copy()
            if y > 0:
                out.paste(B.crop((0, 0, W, y)), (0, 0))
            cor = self.objs[b].p["destaque"]
            ImageDraw.Draw(out).rectangle((0, max(0, y - int(10 * W / 1080)), W, y), fill=cor)
            vis_a, vis_b = p < 0.5, p >= 0.5
        else:  # inundacao: circulo cresce do centro levando a cena B
            r = p * math.hypot(W, H) / 2 * 1.05
            m = Image.new("L", (W, H), 0)
            cx, cy = W / 2, H * 0.55
            ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            out = A.copy()
            out.paste(B, (0, 0), m)
            vis_a, vis_b = p < 0.5, p >= 0.5
        if caixas is not None:
            # durante a transicao so conta o texto da cena dominante (evita falso positivo de sobreposicao)
            caixas.extend(ca if vis_a else [])
            caixas.extend(cb if vis_b else [])
        return out

    def eventos_audio(self):
        ev = []
        for i, c in enumerate(self.cenas):
            if i > 0:
                ev.append((c["t0"], "whoosh"))
            ev.append((c["t0"] + 0.15, "pop"))
        if self.drop_t is not None and self.drop_t > self.beat * 2:
            ev.append((self.drop_t, "riser_ate"))
            ev.append((self.drop_t + 0.05, "ding"))
        return ev


# ---------------------------------------------------------------- acabamento cinematografico

ACABAMENTOS = {
    # cor (contraste/saturacao leves + sombras frias e altas quentes), vinheta e grao de filme
    "cinema": "eq=contrast=1.07:saturation=1.06:gamma=0.98,colorbalance=rs=-0.03:bs=0.04:rh=0.04:bh=-0.03,"
              "vignette=angle=PI/5,noise=alls=6:allf=t:all_seed={seed}",
    "filme": "eq=contrast=1.04:saturation=0.92,colorbalance=rm=0.03:bm=-0.02,curves=preset=vintage,"
             "vignette=angle=PI/4.5,noise=alls=9:allf=t:all_seed={seed}",
    "noturno": "eq=contrast=1.1:saturation=1.1:brightness=-0.02,colorbalance=bs=0.06:bm=0.03:rh=0.03,"
               "vignette=angle=PI/4,noise=alls=5:allf=t:all_seed={seed}",
}


def _acabamento(saida, tipo, seed, crf, preset):
    """Pos-processo leve no MP4. Barras de cinema (2.39:1) so na abertura, fora da area de texto."""
    if isinstance(tipo, dict):
        nome, barras = tipo.get("estilo", "cinema"), float(tipo.get("barras_s", 0))
    else:
        nome, barras = tipo, 2.0
    if nome not in ACABAMENTOS:
        raise ErroSquad(f"acabamento invalido: {nome}. Use: {', '.join(ACABAMENTOS)}")
    vf = ACABAMENTOS[nome].format(seed=int(seed) % 9999 + 1)
    if barras > 0:  # barras entram fechando e somem: efeito de abertura de filme
        h = "ih*0.07"
        vf += (f",drawbox=x=0:y=0:w=iw:h={h}:color=black:t=fill:enable='lt(t,{barras})',"
               f"drawbox=x=0:y=ih-{h}:w=iw:h={h}:color=black:t=fill:enable='lt(t,{barras})'")
    tmp = saida.replace(".mp4", ".acab.mp4")
    subprocess.run([bin_ffmpeg(), "-y", "-loglevel", "error", "-i", saida, "-vf", vf, "-c:v", "libx264", "-crf", str(crf),
                    "-preset", preset, "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, saida)


# ---------------------------------------------------------------- trilha

def _trilha(reel, spec, base_dir, wav):
    """Escolhe a fonte da trilha. spec["musica"]:
      fonte: sintetizada (padrao) | lyria (Gemini) | arquivo (trilha licenciada do cliente)
      estilo: auto | house | trap | phonk | funk | lofi | pop | acustico | cinematico
      evitar: estilos usados nos ultimos reels (o 'auto' pula esses)
      arquivo: caminho da musica (fonte=arquivo); inicio_s: onde comecar (senao alinha ao grid)
      humor, extra, imagens, modelo: para o Lyria
    spec["locucao"]: {"arquivo": "...wav", "inicio_s": 0.4, "volume": 1.0} soma a voz e abaixa a musica embaixo dela.
    """
    from sq_audio import sintetizar, trilha_externa, resolver_estilo
    m = reel.musica
    fonte = m.get("fonte", "sintetizada")
    eventos = reel.eventos_audio()
    drop_b = int(round(reel.drop_t / reel.beat)) if reel.drop_t else None
    info = None
    if fonte == "lyria":
        try:
            from sq_gemini import musica as lyria, marcar_uso
            estilo = resolver_estilo(m.get("estilo"), reel.seed, m.get("evitar"))
            cenas = [{"inicio_s": c["t0"], "fim_s": c["t1"],
                      "energia": "peak energy, main hook" if c["d"].get("drop") else "steady groove"} for c in reel.cenas]
            r = lyria({"estilo": estilo, "bpm": reel.bpm, "duracao": reel.dur, "cenas": cenas,
                       "drop_s": reel.drop_t, "humor": m.get("humor"), "extra": m.get("extra"),
                       "imagens": m.get("imagens", []), "modelo": m.get("modelo"), "variacao": m.get("variacao", 0),
                       "pasta": m.get("pasta", "marca/musicas")}, base_dir)
            info = trilha_externa(wav, r["arquivo"], reel.dur, reel.bpm, eventos, ffmpeg=bin_ffmpeg(), seed=reel.seed)
            marcar_uso(r["arquivo"])
            info.update({"fonte": "lyria", "estilo": estilo, "modelo": r["modelo"], "cache": r["cache"]})
        except Exception as e:  # sem chave/SDK/rede: nao trava o reel, cai na sintetizada e avisa
            info = sintetizar(wav, reel.dur, reel.bpm, reel.seed, eventos, ffmpeg=bin_ffmpeg(), drop_batida=drop_b,
                              estilo=m.get("estilo"), evitar=m.get("evitar"))
            info["aviso"] = f"Lyria indisponivel ({type(e).__name__}: {str(e)[:160]}); usei a trilha sintetizada."
    elif fonte == "arquivo":
        arq = m.get("arquivo")
        if not arq:
            raise ErroSquad("musica.fonte=arquivo pede musica.arquivo")
        arq = arq if os.path.isabs(arq) else os.path.join(base_dir, arq)
        info = trilha_externa(wav, arq, reel.dur, reel.bpm, eventos, ffmpeg=bin_ffmpeg(), inicio=m.get("inicio_s"),
                              seed=reel.seed)
    else:
        info = sintetizar(wav, reel.dur, reel.bpm, reel.seed, eventos, ffmpeg=bin_ffmpeg(), drop_batida=drop_b,
                          tom=m.get("tom"), estilo=m.get("estilo"), evitar=m.get("evitar"))
    loc = spec.get("locucao")
    if loc and loc.get("arquivo"):
        from sq_audio import mixar_locucao
        arq = loc["arquivo"] if os.path.isabs(loc["arquivo"]) else os.path.join(base_dir, loc["arquivo"])
        mixar_locucao(wav, arq, float(loc.get("inicio_s", 0.3)), float(loc.get("volume", 1.0)), ffmpeg=bin_ffmpeg())
        info["locucao"] = os.path.basename(arq)
    return info


# ---------------------------------------------------------------- render paralelo

_R = None


def _init(spec, base_dir):
    global _R
    _R = Reel(spec, base_dir)


def _quadro_worker(f):
    caixas = []
    im = _R.quadro(f, caixas).convert("RGB")
    b = im.tobytes()
    arr = np.frombuffer(b, dtype=np.uint8)
    peq = arr[:: 997]
    return f, b, hashlib.md5(b).hexdigest(), float(peq.std()), caixas


def _sobrepoe(a, b, tol=6):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def ffprobe_info(caminho):
    out = subprocess.run([bin_ffprobe(), "-v", "error", "-show_entries",
                          "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size",
                          "-of", "json", caminho], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def loudness(caminho):
    out = subprocess.run([bin_ffmpeg(), "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128", "-f", "null",
                          "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out.stderr)
    return float(m[-1]) if m else None


def renderizar_reel(spec, base_dir="."):
    reel = Reel(spec, base_dir)
    saida = spec.get("saida") or os.path.join("conteudo", f"reel-{reel.receita}-{reel.seed}.mp4")
    if not os.path.isabs(saida):
        saida = os.path.join(base_dir, saida)
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    pasta = os.path.dirname(saida)
    nome = os.path.splitext(os.path.basename(saida))[0]
    roteiro = [{"cena": c["d"]["tipo"], "inicio_s": round(c["t0"], 2), "fim_s": round(c["t1"], 2),
                "batidas": c["batidas"], "estilo": reel.estilos[i], "transicao_entrada": c["transicao"] if i else None,
                "drop": bool(c["d"].get("drop"))} for i, c in enumerate(reel.cenas)]
    base_info = {"receita": reel.receita, "seed": reel.seed, "bpm": reel.bpm, "duracao_s": round(reel.dur, 2),
                 "formato": f"{reel.W}x{reel.H}", "roteiro": roteiro}

    # previa: so alguns quadros em PNG (rapido, para revisar antes do render completo)
    if spec.get("quadros"):
        arquivos = []
        for f in spec["quadros"]:
            f = int(f)
            p = os.path.join(pasta, f"{nome}-q{f:04d}.png")
            reel.quadro(f).convert("RGB").save(p)
            arquivos.append(p)
        folha = folha_contato(arquivos, os.path.join(pasta, f"{nome}-previa.png"), colunas=min(6, len(arquivos)),
                              rotulos=[f"{int(f) / reel.fps:.1f}s" for f in spec["quadros"]])
        return {"ok": True, "previa": True, **base_info, "quadros": arquivos, "folha_contato": folha}

    cfg = config()
    tmp = tempfile.mkdtemp(prefix="squad-reel-")
    wav = os.path.join(tmp, "audio.wav")
    tem_audio = spec.get("audio", True)
    trilha = None
    if tem_audio:
        trilha = _trilha(reel, spec, base_dir, wav)
        base_info["trilha"] = trilha
    crf = int(spec.get("crf", 20))
    cmd = [bin_ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
           f"{reel.W}x{reel.H}", "-r", str(reel.fps), "-i", "-"]
    if tem_audio:
        cmd += ["-i", wav]
    cmd += ["-c:v", "libx264", "-crf", str(crf), "-preset", spec.get("preset", "medium"), "-pix_fmt", "yuv420p"]
    if tem_audio:
        cmd += ["-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-movflags", "+faststart", saida]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    hashes, stds, caixas_por_q, thumbs = {}, {}, {}, []
    workers = max(1, int(spec.get("workers", cfg.get("workers", 2))))
    try:
        if workers > 1:
            pool = Pool(workers, initializer=_init, initargs=(spec, base_dir))
            it = pool.imap(_quadro_worker, range(reel.n_quadros), chunksize=4)
        else:
            _init(spec, base_dir)
            pool = None
            it = map(_quadro_worker, range(reel.n_quadros))
        for f, b, h, sd, cx in it:
            proc.stdin.write(b)
            hashes[f], stds[f], caixas_por_q[f] = h, sd, cx
            if f % reel.fps == 0:
                thumbs.append((f, Image.frombytes("RGB", (reel.W, reel.H), b).resize(
                    (270, int(270 * reel.H / reel.W)), Image.LANCZOS)))
        if pool:
            pool.close()
            pool.join()
    finally:
        proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        raise ErroSquad("ffmpeg falhou ao gerar o video")
    if spec.get("acabamento"):
        _acabamento(saida, spec["acabamento"], reel.seed, crf, spec.get("preset", "medium"))

    # ------------------------------------------------ portoes automaticos (secao 8 do guia)
    portoes = {}
    portoes["1_sem_erros"] = {"ok": True}
    rng = random.Random(reel.seed + 99)
    amostra = sorted(rng.sample(range(reel.n_quadros), min(5, reel.n_quadros)))
    difer = [f for f in amostra if hashlib.md5(reel.quadro(f).convert("RGB").tobytes()).hexdigest() != hashes[f]]
    portoes["2_determinismo"] = {"ok": not difer, "quadros_diferentes": difer}
    borda = int(0.3 * reel.fps)
    vazios = [f for f, s in stds.items() if s < 2.0 and borda < f < reel.n_quadros - borda]
    portoes["3_sem_quadro_vazio"] = {"ok": not vazios, "quadros": vazios[:10]}
    sobre = []
    for f, cx in caixas_por_q.items():
        for i in range(len(cx)):
            for j in range(i + 1, len(cx)):
                if cx[i][1] != cx[j][1] and _sobrepoe(cx[i][0], cx[j][0]):
                    sobre.append({"quadro": f, "a": cx[i][1], "b": cx[j][1]})
    portoes["4_sem_texto_sobre_texto"] = {"ok": not sobre, "casos": sobre[:8], "total": len(sobre)}
    l, tp, r, bt = SEGURO[(reel.W, reel.H)]
    fora = []
    for f, cx in caixas_por_q.items():
        for bb, rid in cx:
            if bb[0] < l - 25 or bb[1] < tp - 25 or bb[2] > reel.W - r + 25 or bb[3] > reel.H - bt + 25:
                fora.append({"quadro": f, "texto": rid, "caixa": bb})
    vistos = {}
    for x in fora:
        vistos.setdefault(x["texto"], x)
    portoes["5_area_segura"] = {"ok": not fora, "casos": list(vistos.values())[:8]}
    info = ffprobe_info(saida)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    tamanho_mb = int(info["format"]["size"]) / 1e6
    lufs = loudness(saida) if a else None
    # WhatsApp: idealmente < 16 MB; reencoda com crf maior se precisar
    tentativas = 0
    while tamanho_mb > 16 and tentativas < 3:
        tentativas += 1
        crf += 4
        menor = saida.replace(".mp4", f".crf{crf}.mp4")
        subprocess.run([bin_ffmpeg(), "-y", "-loglevel", "error", "-i", saida, "-c:v", "libx264", "-crf", str(crf),
                        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", menor],
                       check=True)
        os.replace(menor, saida)
        info = ffprobe_info(saida)
        tamanho_mb = int(info["format"]["size"]) / 1e6
    portoes["6_arquivo"] = {"ok": v["width"] == reel.W and v["height"] == reel.H and v["codec_name"] == "h264" and
                            (bool(a) or not tem_audio) and tamanho_mb <= 16 and
                            (lufs is None or -16.5 <= lufs <= -12),
                            "resolucao": f"{v['width']}x{v['height']}", "fps": v["r_frame_rate"],
                            "duracao_s": round(float(info["format"]["duration"]), 2), "audio": bool(a),
                            "lufs": lufs, "tamanho_mb": round(tamanho_mb, 2)}
    if spec.get("loop"):
        q0 = reel.quadro(0).convert("RGB").tobytes()
        qn = reel.quadro(reel.n_quadros - 1).convert("RGB").tobytes()
        portoes["7_loop"] = {"ok": q0 == qn}
    folha = os.path.join(pasta, f"{nome}-contato.png")
    folha_contato([im for _, im in thumbs], folha, colunas=min(8, len(thumbs)),
                  rotulos=[f"{f / reel.fps:.0f}s" for f, _ in thumbs])
    ok = all(p["ok"] for p in portoes.values())
    with open(os.path.join(pasta, f"{nome}-roteiro.json"), "w", encoding="utf-8") as fjs:
        json.dump({**base_info, "spec": spec}, fjs, ensure_ascii=False, indent=2)
    return {"ok": ok, "video": saida, "folha_contato": folha, **base_info, "portoes": portoes,
            "proximo_passo": ("Abra a folha de contato e revise transicoes e o drop antes de publicar." if ok else
                              "Algum portao falhou: corrija a cena indicada (remendar, nao reescrever) e renderize de novo.")}


def contato_cmd(p, base_dir="."):
    alvo = p.get("video") or p.get("pasta")
    if not alvo:
        raise ErroSquad("informe 'video' ou 'pasta'")
    if not os.path.isabs(alvo):
        alvo = os.path.join(base_dir, alvo)
    saida = p.get("saida") or (os.path.splitext(alvo)[0] + "-contato.png" if p.get("video") else
                               os.path.join(alvo, "contato.png"))
    if p.get("video"):
        passo = float(p.get("a_cada_s", 1.0))
        tmp = tempfile.mkdtemp(prefix="squad-ct-")
        subprocess.run([bin_ffmpeg(), "-loglevel", "error", "-i", alvo, "-vf", f"fps=1/{passo},scale=270:-1",
                        os.path.join(tmp, "q%03d.png")], check=True)
        imgs = sorted(os.path.join(tmp, x) for x in os.listdir(tmp))
        rot = [f"{i * passo:.0f}s" for i in range(len(imgs))]
    else:
        imgs = sorted(os.path.join(alvo, x) for x in os.listdir(alvo)
                      if x.lower().endswith((".png", ".jpg", ".jpeg")) and "contato" not in x)
        rot = [os.path.basename(x) for x in imgs]
    folha_contato(imgs, saida, colunas=int(p.get("colunas", 6)), rotulos=rot)
    return {"ok": True, "folha_contato": saida, "quadros": len(imgs)}
