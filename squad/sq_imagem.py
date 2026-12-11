"""Geracao de imagem por IA (fundos, texturas, ilustracoes, conceitos).

Provedores:
  gemini  API do Google AI Studio (GEMINI_API_KEY) - modelo de imagem do Gemini ("nano banana")
  openai  qualquer endpoint compativel com /v1/images/generations (ex.: 9Router), com IMAGEM_BASE_URL/IMAGEM_API_KEY

Aceita imagens de referencia (estilo, composicao ou a base a editar). A saida e recortada no tamanho exato do formato.
"""
import base64
import io
import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request

from PIL import Image

from sq_common import FORMATOS, ErroSquad, cobrir, config

# tamanhos aceitos pelos endpoints compativeis com OpenAI; depois recortamos para o formato exato
TAMANHO_API = {"feed": "1024x1536", "retrato": "1024x1536", "story": "1024x1792", "status": "1024x1792",
               "reels": "1024x1792", "quadrado": "1024x1024", "paisagem": "1792x1024"}
# proporcoes aceitas pelo Gemini
PROPORCAO_GEMINI = {"feed": "4:5", "retrato": "3:4", "story": "9:16", "status": "9:16", "reels": "9:16",
                    "quadrado": "1:1", "paisagem": "16:9"}


def _post(url, cabecalhos, corpo, timeout=240):
    req = urllib.request.Request(url, data=json.dumps(corpo).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", **cabecalhos})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.headers.get("Content-Type", ""), r.read()


def _ler_imagem_b64(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    tipo = mimetypes.guess_type(caminho)[0] or "image/png"
    if tipo not in ("image/png", "image/jpeg", "image/webp"):
        im = Image.open(io.BytesIO(dados)).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=92)
        dados, tipo = buf.getvalue(), "image/jpeg"
    return tipo, base64.b64encode(dados).decode()


# ---------------------------------------------------------------- Gemini

def _gemini(prompt, formato, modelo, chave, refs):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    partes = [{"text": prompt}]
    for r in refs:
        tipo, b64 = _ler_imagem_b64(r)
        partes.append({"inline_data": {"mime_type": tipo, "data": b64}})
    corpo = {"contents": [{"parts": partes}],
             "generationConfig": {"responseModalities": ["IMAGE"],
                                  "imageConfig": {"aspectRatio": PROPORCAO_GEMINI[formato]}}}
    _, dados = _post(url, {"x-goog-api-key": chave}, corpo)
    j = json.loads(dados.decode("utf-8"))
    if j.get("error"):
        raise ErroSquad(f"Gemini: {j['error'].get('message', j['error'])}")
    textos = []
    for cand in j.get("candidates") or []:
        for parte in (cand.get("content") or {}).get("parts") or []:
            dado = parte.get("inlineData") or parte.get("inline_data")
            if dado and dado.get("data"):
                return base64.b64decode(dado["data"])
            if parte.get("text"):
                textos.append(parte["text"])
    motivo = (j.get("promptFeedback") or {}).get("blockReason") or " ".join(textos)[:300]
    raise ErroSquad(f"o Gemini nao devolveu imagem ({motivo or 'sem motivo informado'}). Reescreva o prompt.")


# ---------------------------------------------------------------- endpoint compativel com OpenAI

def _openai(prompt, formato, modelo, cfg, refs):
    url = cfg["base_url"].rstrip("/")
    if not url.endswith("/v1"):
        url += "/v1"
    url += "/images/generations?response_format=binary"
    corpo = {"prompt": prompt, "size": TAMANHO_API[formato], "n": 1, "model": modelo}
    if refs:
        tipo, b64 = _ler_imagem_b64(refs[0])
        corpo["image"] = f"data:{tipo};base64,{b64}"
    tipo, dados = _post(url, {"Authorization": f"Bearer {cfg['api_key']}"}, corpo)
    if tipo.startswith("image/"):
        return dados
    try:
        j = json.loads(dados.decode("utf-8"))
    except Exception:
        raise ErroSquad("resposta inesperada do gerador (nem imagem nem JSON)")
    if j.get("error"):
        e = j["error"]
        raise ErroSquad(f"gerador: {e.get('message', e) if isinstance(e, dict) else e}")
    for it in j.get("data") or []:
        if it.get("b64_json"):
            return base64.b64decode(it["b64_json"])
        if it.get("url"):
            with urllib.request.urlopen(it["url"], timeout=120) as r:
                return r.read()
    raise ErroSquad("o modelo nao devolveu imagem (talvez recusou o prompt). Reescreva o prompt e tente de novo.")


# ---------------------------------------------------------------- Cloudflare Workers AI (Flux)

def _cloudflare(prompt, formato, modelo, cfg):
    acc = cfg.get("cloudflare_account_id")
    tok = cfg.get("cloudflare_api_token")
    if not (acc and tok):
        raise ErroSquad("falta CLOUDFLARE_ACCOUNT_ID e CLOUDFLARE_API_TOKEN")
    url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{modelo}"
    w_s, h_s = TAMANHO_API[formato].split("x")
    corpo = {"prompt": prompt, "width": int(w_s), "height": int(h_s), "num_steps": 6}
    tipo, dados = _post(url, {"Authorization": f"Bearer {tok}"}, corpo)
    if tipo.startswith("image/"):
        return dados
    j = json.loads(dados.decode("utf-8"))
    if not j.get("success", True):
        raise ErroSquad(f"Cloudflare: {j.get('errors')}")
    res = j.get("result") or {}
    if res.get("image"):
        return base64.b64decode(res["image"])
    raise ErroSquad("Cloudflare Flux nao devolveu imagem.")


def _gerar_unico(p, base_dir="."):
    from sq_luts import apply_lut_pil
    prompt = (p.get("prompt") or "").strip()
    if not prompt:
        raise ErroSquad("informe 'prompt'")
    formato = p.get("formato", "feed")
    if formato not in FORMATOS:
        raise ErroSquad(f"formato invalido: {formato}")
    cfg = config()
    provedor = p.get("provedor") or cfg.get("provedor_imagem")
    if provedor == "gemini" and not cfg.get("gemini_key"):
        raise ErroSquad("falta GEMINI_API_KEY (crie em aistudio.google.com e coloque no arquivo .env do estudio)")
    if provedor == "openai" and not (cfg.get("base_url") and cfg.get("api_key")):
        raise ErroSquad("falta IMAGEM_BASE_URL e IMAGEM_API_KEY no .env do estudio")
    if provedor == "cloudflare" and not (cfg.get("cloudflare_account_id") and cfg.get("cloudflare_api_token")):
        raise ErroSquad("falta CLOUDFLARE_ACCOUNT_ID e CLOUDFLARE_API_TOKEN no .env do estudio")
    if not provedor:
        raise ErroSquad("nenhum gerador de imagem configurado. Coloque GEMINI_API_KEY ou CLOUDFLARE_* no .env do estudio.")

    refs = []
    for r in ([p["base"]] if p.get("base") else []) + list(p.get("referencias") or []):
        caminho = r if os.path.isabs(r) else os.path.join(base_dir, r)
        if not os.path.exists(caminho):
            raise ErroSquad(f"imagem de referencia nao encontrada: {r}")
        refs.append(caminho)

    saida = p.get("saida") or os.path.join("conteudo", "imagens",
                                            time.strftime("%Y%m%d-%H%M%S") + "-" +
                                            re.sub(r"[^a-z0-9]+", "-", prompt.lower())[:40].strip("-") + ".png")
    if not os.path.isabs(saida):
        saida = os.path.join(base_dir, saida)
    os.makedirs(os.path.dirname(saida), exist_ok=True)

    tentativas = []
    if p.get("modelo"):
        tentativas.append((provedor, p["modelo"]))
    elif provedor == "gemini":
        for m in cfg.get("modelos_imagem_gemini") or []:
            tentativas.append(("gemini", m))
        if cfg.get("cloudflare_account_id") and cfg.get("cloudflare_api_token") and not p.get("sem_fallback"):
            for m in cfg.get("modelos_imagem_cloudflare") or []:
                tentativas.append(("cloudflare", m))
    elif provedor == "cloudflare":
        for m in cfg.get("modelos_imagem_cloudflare") or []:
            tentativas.append(("cloudflare", m))
    else:
        for m in cfg.get("modelos_imagem") or []:
            tentativas.append(("openai", m))

    erros = []
    for prov_atual, modelo in tentativas:
        try:
            if prov_atual == "gemini":
                bruto = _gemini(prompt, formato, modelo, cfg["gemini_key"], refs)
            elif prov_atual == "cloudflare":
                bruto = _cloudflare(prompt, formato, modelo, cfg)
            else:
                bruto = _openai(prompt, formato, modelo, cfg, refs)
            im = Image.open(io.BytesIO(bruto)).convert("RGB")
            W, H = FORMATOS[formato]
            final = cobrir(im.convert("RGBA"), W, H).convert("RGB")
            if p.get("lut"):
                final = apply_lut_pil(final, p["lut"], p.get("lut_forca", 0.72)).convert("RGB")
            final.save(saida, optimize=True)
            return {"ok": True, "arquivo": saida, "provedor": prov_atual, "modelo": modelo, "formato": formato,
                    "tamanho": f"{W}x{H}",
                    "lembrete": "Imagem gerada serve para fundo, ilustracao ou conceito. Nao use para representar o "
                                "produto real do cliente."}
        except urllib.error.HTTPError as e:
            try:
                msg = e.read().decode("utf-8")[:400]
            except Exception:
                msg = str(e)
            erros.append(f"{prov_atual}/{modelo}: HTTP {e.code} {msg}")
        except ErroSquad as e:
            erros.append(f"{prov_atual}/{modelo}: {e}")
        except Exception as e:
            erros.append(f"{prov_atual}/{modelo}: {type(e).__name__}: {e}")
    raise ErroSquad("nenhum modelo de imagem funcionou -> " + " | ".join(erros))


def gerar(p, base_dir="."):
    lote = p.get("lote")
    if isinstance(lote, list) and lote:
        from concurrent.futures import ThreadPoolExecutor
        itens = []
        for idx, item in enumerate(lote, 1):
            spec_item = dict(item) if isinstance(item, dict) else {"prompt": str(item)}
            for k in ("formato", "provedor", "base", "referencias", "lut", "lut_forca", "sem_fallback"):
                if k in p and k not in spec_item:
                    spec_item[k] = p[k]
            if not spec_item.get("saida") and p.get("pasta_saida"):
                spec_item["saida"] = os.path.join(p["pasta_saida"], f"painel-{idx:02d}.png")
            itens.append(spec_item)
        workers = min(4, len(itens))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            resultados = list(ex.map(lambda sp: _gerar_unico(sp, base_dir), itens))
        return {"ok": True, "total": len(resultados), "arquivos": [r["arquivo"] for r in resultados],
                "itens": resultados}
    return _gerar_unico(p, base_dir)
