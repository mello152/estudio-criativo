"""Analise das fotos do cliente: so mandando as fotos, a squad sabe quais usar, onde cabe texto e ja
recebe rascunhos de carrossel, story/status e reel prontos para preencher.

Mede nitidez, exposicao, contraste, resolucao, orientacao, cores e fotos repetidas, escolhe a capa e
sugere onde colocar o texto (a faixa mais "calma" da foto). Opcionalmente faz um tratamento leve
(rotacao, niveis e exposicao) sem alterar a aparencia real do produto.
"""
import json
import os
import time

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from sq_common import ErroSquad, abrir, folha_contato, fonte

EXTENSOES = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif")


def _cinza(im, lado=640):
    g = im.convert("L")
    r = lado / max(g.size)
    if r < 1:
        g = g.resize((max(1, int(g.width * r)), max(1, int(g.height * r))), Image.BILINEAR)
    return np.asarray(g, dtype=np.float32)


def _nitidez(a):
    lap = -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    return float(lap.var())


def _detalhe_faixas(a):
    """Densidade de bordas no topo, centro e base: onde ha menos detalhe, o texto le melhor."""
    gx = np.abs(np.diff(a, axis=1))[:-1, :]
    gy = np.abs(np.diff(a, axis=0))[:, :-1]
    e = gx + gy
    h = e.shape[0]
    return {"topo": float(e[: h // 3].mean()), "centro": float(e[h // 3: 2 * h // 3].mean()),
            "base": float(e[2 * h // 3:].mean())}


def _dhash(a, n=8):
    im = Image.fromarray(a.astype(np.uint8)).resize((n + 1, n), Image.BILINEAR)
    v = np.asarray(im, dtype=np.int16)
    return (v[:, 1:] > v[:, :-1]).flatten()


def _cores(im, k=5):
    q = im.convert("RGB").resize((120, 120)).quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: k * 3]
    cont = sorted(q.getcolors(), reverse=True)
    return ["#%02X%02X%02X" % tuple(pal[i * 3: i * 3 + 3]) for _, i in cont[:k]]


def analisar_foto(caminho):
    im = abrir(caminho)
    a = _cinza(im)
    nit = _nitidez(a)
    lum = float(a.mean())
    estouro = float((a > 250).mean())
    sombra = float((a < 6).mean())
    contr = float(a.std())
    faixas = _detalhe_faixas(a)
    w, h = im.size
    prop = h / w
    problemas = []
    # notas de 0 a 10 (limiares calibrados para fotos de celular)
    n_nit = min(10.0, nit / 40.0)
    if nit < 60:
        problemas.append("tremida ou fora de foco")
    n_exp = 10.0 - min(10.0, abs(lum - 125) / 9.0) - estouro * 40 - sombra * 30
    if lum < 70:
        problemas.append("escura")
    elif lum > 200:
        problemas.append("clara demais")
    if estouro > 0.08:
        problemas.append(f"{estouro:.0%} estourado (branco sem detalhe)")
    n_con = min(10.0, contr / 6.0)
    if contr < 35:
        problemas.append("lavada (pouco contraste)")
    if max(w, h) < 1080:
        problemas.append(f"resolucao baixa ({w}x{h}): pode ficar borrada no feed")
    n_res = 10.0 if min(w, h) >= 1080 else 6.0 if min(w, h) >= 720 else 3.0
    nota = max(0.0, 0.40 * n_nit + 0.30 * max(0, n_exp) + 0.15 * n_con + 0.15 * n_res)
    # foto borrada ou muito escura nao salva com o resto: teto na nota
    if nit < 20 or lum < 45:
        nota = min(nota, 3.0)
    elif nit < 60:
        nota = min(nota, 6.0)
    nota = round(nota, 1)
    calma = min(faixas, key=faixas.get)
    return {
        "arquivo": caminho, "tamanho": f"{w}x{h}",
        "orientacao": "vertical" if prop > 1.1 else "horizontal" if prop < 0.9 else "quadrada",
        "nota": nota, "nitidez": round(nit, 1), "brilho": round(lum, 1), "contraste": round(contr, 1),
        "problemas": problemas, "texto_cabe_em": calma, "cores": _cores(im),
        "_hash": _dhash(a),
    }


def _tratar(caminho, saida):
    """Tratamento leve e honesto: corrige rotacao, niveis e exposicao. Nao muda cor nem forma do produto."""
    im = abrir(caminho).convert("RGB")
    im = ImageOps.autocontrast(im, cutoff=0.5, preserve_tone=True)
    lum = float(np.asarray(im.convert("L")).mean())
    if lum < 105:
        im = ImageEnhance.Brightness(im).enhance(min(1.35, 118 / max(lum, 1)))
    elif lum > 190:
        im = ImageEnhance.Brightness(im).enhance(max(0.85, 175 / lum))
    im = ImageEnhance.Sharpness(im).enhance(1.15)
    im.save(saida, quality=93)
    return saida


def _ficha(r, rotulo):
    # miniatura com a nota e os problemas (para a folha de contato)
    im = abrir(r["arquivo"]).convert("RGB")
    im.thumbnail((540, 720))
    W = 540
    H = int(im.height * W / im.width)
    im = im.resize((W, H))
    base = Image.new("RGB", (W, H + 110), (24, 24, 28))
    base.paste(im, (0, 0))
    d = ImageDraw.Draw(base)
    cor = (90, 210, 120) if r["nota"] >= 7 else (240, 190, 60) if r["nota"] >= 5 else (240, 90, 80)
    d.text((14, H + 10), f"{rotulo}  nota {r['nota']}", font=fonte("Poppins-Bold", 30), fill=cor)
    txt = ", ".join(r["problemas"]) or "ok"
    d.text((14, H + 56), txt[:48], font=fonte("Poppins-Regular", 22), fill=(210, 210, 210))
    return base


def analisar(p, base_dir="."):
    fontes = []
    if not p.get("pasta") and not p.get("arquivos"):
        p = {**p, "pasta": os.path.join("entrada", "referencias" if p.get("referencia") else "fotos")}
    if p.get("pasta"):
        pasta = p["pasta"] if os.path.isabs(p["pasta"]) else os.path.join(base_dir, p["pasta"])
        if not os.path.isdir(pasta):
            raise ErroSquad(f"pasta nao encontrada: {pasta}")
        fontes = sorted(os.path.join(pasta, a) for a in os.listdir(pasta) if a.lower().endswith(EXTENSOES))
    for a in p.get("arquivos") or []:
        fontes.append(a if os.path.isabs(a) else os.path.join(base_dir, a))
    if not fontes:
        raise ErroSquad("informe 'pasta' (com fotos) ou 'arquivos'")
    res, erros = [], []
    for f in fontes[:40]:
        try:
            res.append(analisar_foto(f))
        except Exception as e:
            erros.append(f"{os.path.basename(f)}: {e}")
    if not res:
        raise ErroSquad("nenhuma foto pode ser lida -> " + " | ".join(erros))
    # repetidas: dHash com poucas diferencas -> fica a de maior nota
    res.sort(key=lambda r: -r["nota"])
    for i, r in enumerate(res):
        for q in res[:i]:
            if not q.get("repetida_de") and int((r["_hash"] != q["_hash"]).sum()) <= 6:
                r["repetida_de"] = os.path.basename(q["arquivo"])
                r["problemas"].append(f"parecida com {r['repetida_de']}")
                break
    for r in res:
        r.pop("_hash", None)
        r["arquivo"] = os.path.relpath(r["arquivo"], base_dir)
    boas = [r for r in res if r["nota"] >= 5 and not r.get("repetida_de")]
    capa = max(boas or res, key=lambda r: r["nota"] + (1.0 if r["orientacao"] == "vertical" else 0))

    if p.get("referencia"):
        return _ficha_referencias(res, p, base_dir)

    dia = time.strftime("%Y-%m-%d")
    saida = p.get("saida") or os.path.join("conteudo", dia, "fotos")
    saida_abs = saida if os.path.isabs(saida) else os.path.join(base_dir, saida)
    os.makedirs(saida_abs, exist_ok=True)

    if p.get("tratar"):
        pasta_t = os.path.join(base_dir, "fontes", "fotos-tratadas")
        os.makedirs(pasta_t, exist_ok=True)
        for r in res:
            nome = os.path.splitext(os.path.basename(r["arquivo"]))[0] + ".jpg"
            r["tratada"] = os.path.relpath(_tratar(os.path.join(base_dir, r["arquivo"]),
                                                   os.path.join(pasta_t, nome)), base_dir)

    fichas = [_ficha({**r, "arquivo": os.path.join(base_dir, r["arquivo"])}, f"#{i + 1}") for i, r in enumerate(res)]
    contato = folha_contato(fichas, os.path.join(saida_abs, "fotos-contato.png"), colunas=min(4, len(fichas)),
                            largura_mini=320, rotulos=[os.path.basename(r["arquivo"])[:28] for r in res])

    uso = [r.get("tratada") or r["arquivo"] for r in (boas or res)]
    capa_img = capa.get("tratada") or capa["arquivo"]
    resto = [u for u in uso if u != capa_img][:7]
    esc = "[ESCREVER"
    rascunhos = {
        "carrossel": {
            "formato": "feed", "estilo": "escuro", "progresso": True, "saida": os.path.join("conteudo", dia, "carrossel"),
            "slides": [{"tipo": "capa", "imagem": capa_img, "titulo": f"{esc}: gancho com *destaque*]",
                        "etiqueta": ""}]
            + [{"tipo": "imagem", "imagem": u, "titulo": f"{esc}: o que esta foto prova]", "texto": ""} for u in resto[:5]]
            + ([{"tipo": "grade", "imagens": resto[5:7] + [capa_img], "titulo": f"{esc}]"}] if len(resto) > 5 else [])
            + [{"tipo": "cta", "titulo": f"{esc}: CTA unico]", "botao": f"{esc}]"}],
        },
        "story": {
            "formato": "story", "saida": os.path.join("conteudo", dia, "story"),
            "slides": [{"tipo": "foto_texto", "imagem": u, "titulo": f"{esc}]", "estilo_texto": "caixa",
                        "posicao": next((r["texto_cabe_em"] for r in res if (r.get("tratada") or r["arquivo"]) == u),
                                        "topo")} for u in [capa_img] + resto[:2]]
            + [{"tipo": "pergunta", "titulo": f"{esc}: pergunta para enquete]", "sticker": "enquete"}],
        },
        "reel": {
            "receita": "fotos", "duracao": 18, "saida": os.path.join("conteudo", dia, "reel.mp4"),
            "conteudo": {"gancho": f"{esc}: gancho de ate 8 palavras]",
                         "fotos": [{"imagem": u, "titulo": ""} for u in [capa_img] + resto[:4]],
                         "cta": {"titulo": f"{esc}]", "botao": f"{esc}]"}}},
    }
    arq_r = os.path.join(saida_abs, "rascunhos.json")
    with open(arq_r, "w", encoding="utf-8") as f:
        json.dump(rascunhos, f, ensure_ascii=False, indent=2)
    return {
        "ok": True, "total": len(res), "ranking": res, "capa_sugerida": capa_img,
        "descartar": [r["arquivo"] for r in res if r["nota"] < 5 or r.get("repetida_de")],
        "folha_contato": contato, "rascunhos": os.path.relpath(arq_r, base_dir), "erros": erros,
        "proximo_passo": "Abra a folha de contato e OLHE as fotos (a nota mede tecnica, nao conteudo). Depois troque "
                         "cada [ESCREVER] pelo texto aprovado e renderize com os comandos arte / pacote / reel.",
    }


def _ficha_referencias(res, p, base_dir):
    """Fotos de REFERENCIA (estilo que o usuario gosta, de qualquer marca): nunca entram na peca.
    Devolve a paleta combinada e a folha de contato para o diretor de arte analisar composicao e estilo."""
    cores = {}
    for r in res:
        for i, c in enumerate(r["cores"]):
            cores[c] = cores.get(c, 0) + (5 - i)
    paleta = [c for c, _ in sorted(cores.items(), key=lambda x: -x[1])][:8]
    saida = p.get("saida") or os.path.join("conteudo", time.strftime("%Y-%m-%d"), "referencias")
    saida_abs = saida if os.path.isabs(saida) else os.path.join(base_dir, saida)
    os.makedirs(saida_abs, exist_ok=True)
    contato = folha_contato([os.path.join(base_dir, r["arquivo"]) for r in res],
                            os.path.join(saida_abs, "referencias-contato.png"), colunas=min(4, len(res)),
                            largura_mini=320, rotulos=[os.path.basename(r["arquivo"])[:28] for r in res])
    return {"ok": True, "total": len(res), "paleta_das_referencias": paleta,
            "orientacoes": {r["arquivo"]: r["orientacao"] for r in res}, "folha_contato": contato,
            "proximo_passo": "OLHE cada referencia e escreva a ficha de estilo: composicao, hierarquia do texto, "
                             "tipografia, quantidade de texto, uso de foto x design, cores e o que torna a peca boa. "
                             "Traduza para opcoes do motor (tipo de slide, decoracao, estilo, estilo_texto). "
                             "Nunca copie texto, logo ou imagem da referencia; a paleta so substitui a da marca se o "
                             "usuario pedir."}
