"""Gemini no estudio: musica (Lyria), locucao (TTS), video de fundo (Veo) e analise/critica (Gemini 4 Argon).

Tudo usa o SDK oficial `google-genai` (pip install google-genai) e a chave GEMINI_API_KEY (.env do estudio).
Modelos padrao (cookbook oficial, out/2026) podem ser trocados no spec ("modelo") ou no .env:
  GEMINI_MODELO_MUSICA=lyria-3-clip-preview   (30 s; "lyria-3.5" faz musica longa)
  GEMINI_MODELO_VOZ=gemini-3.8-flash-tts
  GEMINI_MODELO_VIDEO=veo-3.1-lite-generate-preview
  GEMINI_MODELO_TEXTO=gemini-4-argon

Regras do estudio que este modulo respeita:
  - produto real = foto real. Veo so gera FUNDO/ambiente (sem o produto, sem marca, sem texto).
  - musica gerada e sempre instrumental (sem voz), para nao competir com o texto de tela.
  - nada do Gemini vai ao ar sem a critica do Claude (a analise aqui e 2a opiniao, nao aprovacao).
"""
import base64
import datetime
import hashlib
import json
import mimetypes
import os
import re
import time

from sq_common import ErroSquad, config

PADRAO = {
    "musica": "lyria-3-clip-preview",
    "voz": "gemini-3.8-flash-tts",
    "video": "veo-3.1-lite-generate-preview",
    "texto": "gemini-3.5-flash-lite",
}

DESCRICAO_ESTILO = {  # como pedir cada estilo ao Lyria (em ingles, como recomenda o guia de prompt)
    "house": "deep house groove, four-on-the-floor kick, offbeat open hi-hats, warm chord stabs, rolling bassline",
    "trap": "modern trap beat, half-time snare, rolling hi-hat triplets, deep gliding 808 bass, dark bell melody",
    "phonk": "drift phonk, distorted 808, cowbell melody, aggressive and cinematic, car-culture energy",
    "funk": "Brazilian funk inspired beat (3-3-2 kick pattern), punchy percussion, sub bass, short synth stabs",
    "lofi": "lo-fi hip hop, dusty swung drums, mellow Rhodes 7th chords, vinyl crackle, warm and relaxed",
    "pop": "upbeat modern pop instrumental, bright piano, plucky synth hook, claps, feel-good",
    "acustico": "acoustic guitar strumming, shaker, hand claps, warm and friendly, small-business feel",
    "cinematico": "cinematic trailer score, low drones, staccato string ostinato, big taiko hits, braam impact",
}


def _cliente():
    try:
        from google import genai
    except ImportError as e:
        raise ErroSquad("falta o SDK do Gemini: pip install google-genai (ou rode o instalador de novo)") from e
    cfg = config()
    chave = cfg.get("gemini_key")
    if not chave:
        raise ErroSquad("falta GEMINI_API_KEY no .env da pasta do estudio (crie em https://aistudio.google.com/apikey)")
    return genai.Client(api_key=chave)


def _modelo(tipo, p):
    return p.get("modelo") or os.environ.get(f"GEMINI_MODELO_{tipo.upper()}") or PADRAO[tipo]


def _caminho(base_dir, rel):
    return rel if os.path.isabs(rel) else os.path.join(base_dir, rel)


def _bytes_audio(saida_audio):
    """output_audio pode vir com .data em base64 (str) ou bytes."""
    if saida_audio is None:
        return None
    dados = getattr(saida_audio, "data", saida_audio)
    if isinstance(dados, str):
        return base64.b64decode(dados)
    return bytes(dados)


def _img_parte(caminho):
    tipo = mimetypes.guess_type(caminho)[0] or "image/jpeg"
    with open(caminho, "rb") as f:
        return {"type": "image", "data": base64.b64encode(f.read()).decode(), "mime_type": tipo}


# ---------------------------------------------------------------- musica (Lyria)

def prompt_musica(estilo, bpm, duracao, tom=None, cenas=None, drop_t=None, humor=None, extra=None):
    """Prompt com estrutura por timestamps alinhada ao roteiro do reel."""
    def mmss(s):
        s = max(0, int(round(s)))
        return f"{s // 60}:{s % 60:02d}"

    desc = DESCRICAO_ESTILO.get(estilo, estilo or "modern upbeat instrumental")
    linhas = [f"Instrumental only, no vocals. {desc}. {int(bpm)} BPM" + (f", key of {tom}" if tom else "") + "."]
    if humor:
        linhas.append(f"Mood: {humor}.")
    linhas.append("Clean mix for a vertical social media ad; leave space for on-screen text; no long fade-in.")
    if drop_t and drop_t > 2:
        linhas += [f"[0:00 - {mmss(drop_t - 2)}] Intro and build: filtered, sparse, rising tension.",
                   f"[{mmss(drop_t - 2)} - {mmss(drop_t)}] Riser and short silence right before the drop.",
                   f"[{mmss(drop_t)} - {mmss(duracao)}] Drop: full beat and main hook, strongest energy, clean ending."]
    elif cenas:
        for c in cenas:
            linhas.append(f"[{mmss(c['inicio_s'])} - {mmss(c['fim_s'])}] {c.get('energia', 'steady groove')}.")
    else:
        linhas.append(f"Strong groove from the first second, clear ending at {mmss(duracao)}.")
    if extra:
        linhas.append(extra)
    return "\n".join(linhas)


def musica(p, base_dir="."):
    """Gera musica instrumental com o Lyria e guarda na biblioteca do cliente (reaproveitavel)."""
    estilo = p.get("estilo", "pop")
    bpm = float(p.get("bpm", 120))
    duracao = float(p.get("duracao", 30))
    prompt = p.get("prompt") or prompt_musica(estilo, bpm, duracao, p.get("tom"), p.get("cenas"), p.get("drop_s"),
                                              p.get("humor"), p.get("extra"))
    if "no vocals" not in prompt.lower() and not p.get("permitir_voz"):
        prompt = "Instrumental only, no vocals. " + prompt
    modelo = _modelo("musica", p)
    pasta = _caminho(base_dir, p.get("pasta", "marca/musicas"))
    os.makedirs(pasta, exist_ok=True)
    chave = hashlib.sha1(f"{modelo}|{prompt}|{p.get('variacao', 0)}".encode()).hexdigest()[:10]
    saida = os.path.join(pasta, f"{estilo}-{int(bpm)}bpm-{chave}.mp3")
    meta = saida[:-4] + ".json"
    if os.path.exists(saida) and not p.get("regerar"):
        return {"ok": True, "arquivo": saida, "cache": True, "prompt": prompt, "modelo": modelo}
    cliente = _cliente()
    entrada = [{"type": "text", "text": prompt}] + [_img_parte(_caminho(base_dir, i)) for i in p.get("imagens", [])[:10]]
    inter = cliente.interactions.create(model=modelo, input=entrada if len(entrada) > 1 else prompt)
    dados = _bytes_audio(getattr(inter, "output_audio", None))
    if not dados:
        raise ErroSquad(f"o Lyria nao devolveu audio. Texto da resposta: {getattr(inter, 'output_text', '')[:300]}")
    with open(saida, "wb") as f:
        f.write(dados)
    with open(meta, "w", encoding="utf-8") as f:
        json.dump({"modelo": modelo, "prompt": prompt, "estilo": estilo, "bpm": bpm, "data": str(datetime.date.today()),
                   "texto_modelo": getattr(inter, "output_text", None), "usos": 0,
                   "aviso": "Audio com marca d'agua SynthID. Conferir os termos do Gemini API antes de uso comercial."},
                  f, ensure_ascii=False, indent=2)
    return {"ok": True, "arquivo": saida, "cache": False, "prompt": prompt, "modelo": modelo}


def biblioteca(p, base_dir="."):
    """Lista as musicas ja geradas do cliente, das menos usadas para as mais usadas."""
    pasta = _caminho(base_dir, p.get("pasta", "marca/musicas"))
    itens = []
    for a in sorted(os.listdir(pasta)) if os.path.isdir(pasta) else []:
        if a.endswith(".json"):
            with open(os.path.join(pasta, a), encoding="utf-8") as f:
                m = json.load(f)
            m["arquivo"] = os.path.join(pasta, a[:-5] + ".mp3")
            itens.append(m)
    itens.sort(key=lambda m: m.get("usos", 0))
    return {"ok": True, "musicas": itens}


def marcar_uso(arquivo):
    meta = os.path.splitext(arquivo)[0] + ".json"
    if os.path.exists(meta):
        with open(meta, encoding="utf-8") as f:
            m = json.load(f)
        m["usos"] = int(m.get("usos", 0)) + 1
        with open(meta, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- locucao (TTS)

def voz(p, base_dir="."):
    """Locucao em portugues do Brasil. p: texto, estilo (ex.: 'animado, ritmo de anuncio'), voz (Kore, Puck...)."""
    texto = p.get("texto")
    if not texto:
        raise ErroSquad("informe 'texto' da locucao")
    saida = _caminho(base_dir, p.get("saida", "conteudo/locucao.wav"))
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    cliente = _cliente()
    item = {"type": "text", "text": texto}
    estilo = p.get("estilo", "portugues do Brasil, natural, ritmo de anuncio curto, sem exagero")
    item["annotations"] = [{"type": "speech_metadata", "style": estilo}]
    inter = cliente.interactions.create(model=_modelo("voz", p), input=[item], response_format={"type": "audio"},
                                        generation_config={"speech_config": [{"voice": p.get("voz", "Kore")}]})
    dados = _bytes_audio(getattr(inter, "output_audio", None))
    if not dados:
        raise ErroSquad("o TTS nao devolveu audio")
    if dados[:4] == b"RIFF":
        with open(saida, "wb") as f:
            f.write(dados)
    else:  # PCM cru 24 kHz mono 16 bits
        import wave
        with wave.open(saida, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(dados)
    return {"ok": True, "arquivo": saida, "voz": p.get("voz", "Kore"), "modelo": _modelo("voz", p),
            "aviso": "Locucao gerada por IA: em anuncio, nao simule a voz de pessoa real."}


# ---------------------------------------------------------------- video de fundo (Veo)

PROIBIDO_VEO = re.compile(r"\b(logo|marca|placa|texto|letreiro|fiat|renault|toyota|honda|vw|volkswagen|chevrolet|byd)\b", re.I)


def video(p, base_dir="."):
    """B-roll de AMBIENTE para fundo de reel (estrada ao entardecer, cozinha com vapor, vitrine desfocada).

    Nunca o produto do cliente: o produto entra como foto real por cima, no motor.
    """
    prompt = p.get("prompt")
    if not prompt:
        raise ErroSquad("informe 'prompt' (cena de ambiente, sem o produto)")
    if PROIBIDO_VEO.search(prompt) and not p.get("confirmo_sem_produto"):
        raise ErroSquad("o prompt cita marca, placa, texto ou modelo de produto. O Veo e so para fundo/ambiente. "
                        "Reescreva sem o produto (ou passe confirmo_sem_produto=true se for so contexto).")
    from google.genai import types
    cliente = _cliente()
    neg = p.get("negativo", "text, captions, subtitles, logos, watermark, license plates, people faces close-up")
    img_ref = None
    if p.get("start_frame") or p.get("imagem"):
        cam_img = _caminho(base_dir, p.get("start_frame") or p.get("imagem"))
        if os.path.exists(cam_img):
            img_ref = types.Image.from_file(location=cam_img)
    kwargs = {"model": _modelo("video", p), "prompt": prompt,
              "config": types.GenerateVideosConfig(aspect_ratio=p.get("proporcao", "9:16"),
                                                   resolution=p.get("resolucao", "720p"),
                                                   negative_prompt=neg)}
    if img_ref is not None:
        kwargs["image"] = img_ref
    op = cliente.models.generate_videos(**kwargs)
    limite = time.time() + float(p.get("timeout_s", 600))
    while not op.done:
        if time.time() > limite:
            raise ErroSquad("o Veo demorou demais; tente de novo mais tarde")
        time.sleep(15)
        op = cliente.operations.get(op)
    gerados = op.result.generated_videos if op.result else []
    if not gerados:
        raise ErroSquad("o Veo nao devolveu video (pode ter sido barrado pelo filtro de seguranca)")
    saida = _caminho(base_dir, p.get("saida", "entrada/fundos/veo.mp4"))
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    cliente.files.download(file=gerados[0].video)
    gerados[0].video.save(saida)
    return {"ok": True, "arquivo": saida, "modelo": _modelo("video", p),
            "aviso": "Video com marca d'agua SynthID; usar so como fundo. Veo e pago por segundo gerado."}


# ---------------------------------------------------------------- analise e 2a opiniao (Gemini 4 Argon)

RUBRICA = """Voce e um critico de anuncios para redes sociais no Brasil. Avalie com nota 0-10 e uma frase de motivo:
gancho (o que e + por que vale olhar, nos 2 primeiros segundos ou na capa), especificidade (sem adjetivo vazio),
beneficio (recurso virou ganho para o comprador), CTA (uma acao so), legibilidade (texto grande, contraste, area segura),
ritmo (cortes, quando video), originalidade, risco (dado inventado, promessa enganosa, placa ou dado pessoal visivel).
Aponte frases que passam no "teste da troca" (serviriam para qualquer concorrente) e padroes de texto de IA.
Nao reescreva tudo: diga o que mudar, por tela/cena. Responda em portugues do Brasil, em JSON com as chaves
notas (objeto), por_tela (lista), riscos (lista), sugestoes (lista de no maximo 5)."""

DECUPAGEM = """Decupe este video de referencia (um reel que performou bem) para um estudio que vai se INSPIRAR, nao copiar.
Responda em portugues do Brasil, em JSON com: gancho_0_3s (o que aparece e o que e dito/escrito), estrutura (lista de
cenas com tempo, plano, movimento de camera, texto na tela, funcao), cortes_por_10s, uso_de_musica (energia, onde cai o
drop, se os cortes seguem a batida), recursos_visuais (legenda, zoom, transicoes, marcadores), cta, por_que_funciona
(3 hipoteses), como_adaptar (3 ideias para outro negocio sem copiar)."""


def _arquivo_parte(cliente, caminho):
    tipo = mimetypes.guess_type(caminho)[0] or "application/octet-stream"
    if tipo.startswith("image/"):
        return _img_parte(caminho)
    f = cliente.files.upload(file=caminho)
    while getattr(f, "state", None) in ("PROCESSING", "STATE_PROCESSING") or str(getattr(f, "state", "")).endswith("PROCESSING"):
        time.sleep(5)
        f = cliente.files.get(name=f.name)
    return {"type": "video" if tipo.startswith("video/") else "document", "uri": f.uri, "mime_type": f.mime_type}


def analisar(p, base_dir="."):
    """modo 'critica' (pecas prontas + copy aprovada) ou 'decupar' (reel de referencia)."""
    arquivos = [_caminho(base_dir, a) for a in p.get("arquivos", [])]
    if not arquivos and not p.get("texto"):
        raise ErroSquad("informe 'arquivos' (PNG/MP4) e/ou 'texto'")
    cliente = _cliente()
    instr = DECUPAGEM if p.get("modo") == "decupar" else RUBRICA
    partes = [_arquivo_parte(cliente, a) for a in arquivos]
    texto = instr + ("\n\nCopy aprovada / contexto:\n" + p["texto"] if p.get("texto") else "")
    inter = cliente.interactions.create(model=_modelo("texto", p), input=partes + [{"type": "text", "text": texto}])
    bruto = getattr(inter, "output_text", "") or ""
    m = re.search(r"\{.*\}", bruto, re.S)
    try:
        dados = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        dados = None
    saida = p.get("saida")
    if saida:
        saida = _caminho(base_dir, saida)
        os.makedirs(os.path.dirname(saida), exist_ok=True)
        with open(saida, "w", encoding="utf-8") as f:
            f.write(json.dumps(dados, ensure_ascii=False, indent=2) if dados else bruto)
    return {"ok": True, "modelo": _modelo("texto", p), "resultado": dados or bruto, "arquivo": saida,
            "lembrete": "2a opiniao. A nota final e a aprovacao continuam com o critico do Claude."}


def gemini(p, base_dir="."):
    """Roteador do comando `gemini`: acao = musica | biblioteca | voz | video | analisar."""
    acao = p.get("acao")
    funcs = {"musica": musica, "biblioteca": biblioteca, "voz": voz, "video": video, "analisar": analisar}
    if acao not in funcs:
        raise ErroSquad(f"acao invalida: {acao}. Use: {', '.join(funcs)}")
    return funcs[acao](p, base_dir)
