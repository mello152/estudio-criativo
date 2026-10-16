"""Comando `miniatura`: teste de leitura do carrossel como ele é visto de verdade.

Ideia do criador-de-carrosseis-simples (Felipe Borges); implementação própria.
  - grade do perfil: a capa recortada 1:1 a 128 px, no meio de 8 vizinhos (outras capas do cliente ou cinza)
  - feed: cada slide a 390 px de largura, como no celular
Pergunta do crítico: em qual o olho para? Se nenhum, a capa volta para o desenho.

Entrada: {"slides": ["conteudo/.../slide-01.png", ...], "vizinhos": ["conteudo/antigo/capa.png", ...], "saida": "conteudo/.../miniatura.png"}
"""
import os

from PIL import Image, ImageDraw

from sq_common import ErroSquad, fonte


def _cam(base, p):
    return p if os.path.isabs(p) else os.path.join(base, p)


def _quadrado(im, lado):
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((lado, lado), Image.LANCZOS)


def miniatura_cmd(p, base_dir="."):
    slides = [_cam(base_dir, s) for s in p.get("slides", [])]
    if not slides:
        raise ErroSquad("informe 'slides' (PNGs na ordem; o primeiro é a capa)")
    viz = [_cam(base_dir, v) for v in p.get("vizinhos", [])][:8]
    capa = Image.open(slides[0]).convert("RGB")
    L, G = 128, 6
    grade = Image.new("RGB", (3 * L + 4 * G, 3 * L + 4 * G), (250, 250, 250))
    ordem = viz[:4] + [None] + viz[4:8]
    for k in range(9):
        x, y = G + (k % 3) * (L + G), G + (k // 3) * (L + G)
        if k == 4:
            grade.paste(_quadrado(capa, L), (x, y))
        elif k < len(ordem) and ordem[k]:
            grade.paste(_quadrado(Image.open(ordem[k]).convert("RGB"), L), (x, y))
        else:
            grade.paste(Image.new("RGB", (L, L), (205, 205, 208)), (x, y))
    W = 390
    feed = [Image.open(s).convert("RGB") for s in slides]
    feed = [im.resize((W, int(im.height * W / im.width)), Image.LANCZOS) for im in feed]
    alt = max(im.height for im in feed)
    larg = grade.width + G * 3 + len(feed) * (W + G)
    folha = Image.new("RGB", (larg, max(alt, grade.height) + 60), (24, 24, 28))
    d = ImageDraw.Draw(folha)
    f = fonte("Medium", 20)
    d.text((G, 10), "grade do perfil (128 px)", fill=(220, 220, 220), font=f)
    folha.paste(grade, (G, 40))
    x0 = grade.width + G * 3
    d.text((x0, 10), "feed no celular (390 px)", fill=(220, 220, 220), font=f)
    for i, im in enumerate(feed):
        folha.paste(im, (x0 + i * (W + G), 40))
    saida = _cam(base_dir, p.get("saida", os.path.join(os.path.dirname(slides[0]), "miniatura.png")))
    folha.save(saida)
    return {"ok": True, "miniatura": saida,
            "pergunta": "Abra a imagem: na grade, o olho para na capa? No feed, cada slide se entende em 1 segundo?"}
