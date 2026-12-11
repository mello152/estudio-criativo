"""Comando `cinema`: Direção Cinematográfica, Storyboard e Prompts Multi-Modelo.

Consolida a metodologia profissional de produção audiovisual com IA:
- Cinema Shot Builder (Câmera, Lente, Ângulo, Abertura, Iluminação, Movimento)
- Estrutura de Prompt de 8 Blocos (Sujeito, Contexto, Ação, Estilo, Câmera, Composição, Ambiência/Áudio, Diálogo)
- Storyboard de 10 Painéis com arco narrativo e alternância obrigatória de enquadramentos
- JSON Storyboard com timestamps (Seedance 2.0 / Veo 3)
- Plano-Sequência Start & End Frame (Kling O1 / 2.5 / Veo 3)

Entrada (--params):
  {
    "ideia": "Café artesanal sendo servido ao amanhecer",
    "modo": "cinema_shot" | "storyboard_10" | "seedance_json" | "kling_sequencia",
    "camera": "ARRI ALEXA 35",
    "lente": "35mm Cinema",
    "angulo": "Eye-level",
    "abertura": "f/2.0",
    "iluminacao": "Golden Hour",
    "movimento": "Dolly In",
    "estilo": "Cinematográfico",
    "proporcao": "9:16",
    "duracao": 10,
    "contexto": "",
    "acao": "",
    "audio_ambiente": "",
    "dialogo": "",
    "marca": "marca/marca.json",
    "nicho": "Gastronomia",
    "saida": "conteudo/2026-12-11/cinema-shot",
    "somente_local": false
  }
"""
from datetime import date
import json
import os
import re
import urllib.request

from sq_common import carregar_marca, config, garantir_pasta


CAMERAS = {
    "ARRI ALEXA 35": "Shot on ARRI ALEXA 35, natural filmic latitude, rich skin tones and highlights",
    "IMAX MK IV 65mm": "Shot on IMAX MK IV 65mm, monumental scale, ultra-sharp depth and detail",
    "Sony VENICE": "Shot on Sony VENICE full-frame cinema camera, clean shadows, smooth color roll-off",
    "RED V-RAPTOR": "Shot on RED V-RAPTOR VV 8K, crisp micro-contrast, high dynamic range",
    "Canon C500 Mark II": "Shot on Canon C500 Mark II, warm organic commercial look",
    "Smartphone POV": "Handheld smartphone POV, natural authentic mobile sensor texture, organic micro-shake",
}

LENTES = {
    "14mm FPV Ultra-Wide": "14mm ultra-wide FPV lens, dynamic edge perspective and speed",
    "24mm Wide": "24mm cinema wide-angle lens, immersive environment context",
    "35mm Cinema": "35mm prime cinema lens, natural storytelling field of view",
    "50mm Retrato": "50mm prime lens, natural human perspective, pleasing subject separation",
    "85mm Telefoto": "85mm telephoto lens, compressed background, creamy bokeh",
    "Anamórfica": "Anamorphic cinema lens, 2.39:1 horizontal oval bokeh and subtle organic lens flares",
    "Macro": "Macro 1:1 probe lens, extreme tactile texture detail",
}

ANGULOS = {
    "Eye-level": "eye-level framing, direct emotional connection",
    "Low angle": "low-angle shot looking slightly upward, heroic presence and scale",
    "High angle": "high-angle overhead framing, revealing spatial layout",
    "Close-up íntimo": "tight close-up framing focusing on micro-expressions and tactile detail",
    "Plano aberto": "wide establishing environmental shot showing full context",
    "Over-the-shoulder": "over-the-shoulder perspective drawing the viewer into the action",
    "POV": "first-person POV camera framing",
}

ABERTURAS = {
    "f/1.4": "f/1.4 very shallow depth of field, dreamy background bokeh",
    "f/2.0": "f/2.0 shallow depth of field, clean subject isolation",
    "f/2.8": "f/2.8 balanced cinematic focus across subject and foreground",
    "f/5.6": "f/5.6 crisp deep focus preserving environmental architecture",
}

ILUMINACOES = {
    "Golden Hour": "warm late-afternoon golden hour directional sunlight, long soft shadows, warm rim glow",
    "Blue Hour": "cool azure blue hour twilight, tranquil poetic atmosphere, soft ambient reflections",
    "Chiaroscuro": "dramatic diagonal beam of hard window light, high-contrast chiaroscuro shadows",
    "Split Cool/Warm": "split cool cyan ambient light and warm tungsten key light, modern commercial depth",
    "Volumetric": "volumetric light rays cutting through atmospheric haze and floating dust particles",
    "Estúdio Softbox": "soft diffused overhead commercial key light, clean specular highlights on surfaces",
}

MOVIMENTOS = {
    "Dolly In": "slow smooth dolly-in push toward the subject building focus and tension",
    "Dolly Out": "steady dolly-out pull back gradually revealing scale and surrounding world",
    "Orbit": "continuous smooth orbital arc movement around the central subject with parallax",
    "Tracking": "fluid tracking shot following the subject motion seamlessly",
    "Plano Sequência": "continuous single-take sequence shot gliding smoothly between spaces without cuts",
    "Estático": "locked-off tripod frame with subtle natural atmospheric motion inside the scene",
    "Handheld": "organic handheld movement with subtle natural breathing and immediacy",
}

ESTILOS = {
    "Cinematográfico": "photorealistic cinematic feature-film aesthetic, natural color grading, high dynamic range",
    "Comercial Premium": "high-end commercial advertising look, crisp product materiality, premium glow",
    "UGC Orgânico": "authentic creator UGC style, natural indoor daylight, relatable spontaneous energy",
    "Editorial Moda": "luxury magazine editorial style, intentional minimalism, sculptural posture",
    "Documentário": "naturalistic documentary realism, candid light and unscripted texture",
    "Animação 3D": "stylized high-craft 3D CGI render, expressive lighting and tactile materials",
}

MODOS_DIRECAO = {
    "cinema_shot": "Prompt único cinematográfico (8 blocos) para Veo 3, Kling, Higgsfield e imagem",
    "storyboard_10": "Storyboard de 10 painéis com arco narrativo e alternância obrigatória de planos",
    "seedance_json": "JSON Storyboard por segundos (timestamps) para Seedance 2.0 e Veo 3 multi-shot",
    "kling_sequencia": "Plano-Sequência Start Frame + End Frame com trajetória contínua de câmera",
}


def opcoes_cinema():
    return {
        "cameras": list(CAMERAS.keys()),
        "lentes": list(LENTES.keys()),
        "angulos": list(ANGULOS.keys()),
        "aberturas": list(ABERTURAS.keys()),
        "iluminacoes": list(ILUMINACOES.keys()),
        "movimentos": list(MOVIMENTOS.keys()),
        "estilos": list(ESTILOS.keys()),
        "modos": MODOS_DIRECAO,
        "proporcoes": ["9:16", "16:9", "4:5", "1:1"],
    }


def build_cinema_shot_prompt(params):
    """Constrói deterministicamente um prompt de 8 blocos a partir das escolhas técnicas."""
    sujeito = (params.get("sujeito") or params.get("ideia") or "Subject in commercial showcase").strip()
    contexto = (params.get("contexto") or "").strip()
    acao = (params.get("acao") or "").strip()
    camera = CAMERAS.get(params.get("camera"), CAMERAS["ARRI ALEXA 35"])
    lente = LENTES.get(params.get("lente"), LENTES["35mm Cinema"])
    angulo = ANGULOS.get(params.get("angulo"), ANGULOS["Eye-level"])
    abertura = ABERTURAS.get(params.get("abertura"), ABERTURAS["f/2.0"])
    luz = ILUMINACOES.get(params.get("iluminacao"), ILUMINACOES["Golden Hour"])
    mov = MOVIMENTOS.get(params.get("movimento"), MOVIMENTOS["Dolly In"])
    estilo = ESTILOS.get(params.get("estilo"), ESTILOS["Cinematográfico"])
    audio_amb = (params.get("audio_ambiente") or "").strip()
    dialogo = (params.get("dialogo") or "").strip()
    idioma = (params.get("idioma") or "Brazilian Portuguese").strip()
    proporcao = (params.get("proporcao") or "9:16").strip()

    partes = [f"{sujeito}." if not sujeito.endswith(".") else sujeito]
    if contexto:
        partes.append(f"Setting: {contexto}.")
    if acao:
        partes.append(f"Action: {acao}.")
    partes.append(f"Framing & motion: {angulo}, {mov}.")
    partes.append(f"Optics & lighting: {camera}, {lente}, {abertura}, {luz}.")
    partes.append(f"Visual style: {estilo}, aspect ratio {proporcao}.")

    if dialogo:
        partes.append(
            f'Dialogue: character speaks clearly in {idioma}: "{dialogo}". '
            "Natural lip sync and facial acting, no subtitles, no text overlays, no watermark."
        )
    else:
        partes.append("No dialogue, no subtitles, no text overlays, no glitch effects.")

    if audio_amb:
        partes.append(f"Ambient audio: {audio_amb}.")
    else:
        partes.append("Ambient audio: subtle naturalistic room tone and realistic foley, no background music.")

    prompt_en = " ".join(partes)
    prompt_img = (
        f"{sujeito}. "
        + (f"{contexto}. " if contexto else "")
        + f"{angulo}, {camera}, {lente}, {abertura}, {luz}, {estilo}, high detail still frame, no text, no logos."
    )
    return {
        "prompt_video_en": prompt_en,
        "prompt_imagem_en": prompt_img,
        "resumo_tecnico": (
            f"{params.get('camera', 'ARRI ALEXA 35')} · {params.get('lente', '35mm Cinema')} · "
            f"{params.get('abertura', 'f/2.0')} · {params.get('iluminacao', 'Golden Hour')}"
        ),
    }


def _extrair_json(texto):
    texto = (texto or "").strip()
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", texto)
    if m:
        texto = m.group(1).strip()
    return json.loads(texto)


def _gemini_texto(prompt_sistema, prompt_usuario, base_dir="."):
    cfg = config(base_dir)
    chave = (cfg.get("gemini_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
    if not chave:
        raise RuntimeError("GEMINI_API_KEY não configurada.")
    modelo = os.environ.get("GEMINI_CINEMA_MODELO") or cfg.get("modelo_cinema") or "gemini-3.5-flash-lite"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    corpo = {
        "contents": [{"parts": [{"text": f"[SYSTEM]\n{prompt_sistema}\n\n[USER]\n{prompt_usuario}"}]}],
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(corpo).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": chave},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.loads(r.read().decode("utf-8"))
    partes = (((data.get("candidates") or [{}])[0]).get("content") or {}).get("parts") or []
    return _extrair_json("".join(p.get("text", "") for p in partes))


def _fallback_estruturado(ideia, modo, base, p, duracao, proporcao):
    if modo == "storyboard_10":
        fases = [
            ("Mundo", "Plano aberto", "Slow drone push-in", "Apresenta o ambiente e atmosfera da cena"),
            ("Mundo", "Plano médio", "Gentle lateral tracking", "Mostra textura e contexto ao redor do tema"),
            ("Personagem", "Low angle", "Subtle tilt up", "Introduz o sujeito/produto com presença"),
            ("Personagem", "Close-up íntimo", "Slow dolly in", "Destaca olhar, gesto ou detalhe material"),
            ("Tensão", "Over-the-shoulder", "Handheld smooth drift", "Aproxima a ação principal em movimento"),
            ("Tensão", "Detalhe macro", "Rack focus", "Foca na interação física e na luz"),
            ("Tensão", "Plano médio", "Orbital arc", "Cria dinamismo e ritmo crescente"),
            ("Clímax", "Close-up íntimo", "Dynamic push-in", "Momento de pico emocional ou revelação"),
            ("Clímax", "Plano aberto", "Pull-back reveal", "Revela a escala completa após o impacto"),
            ("Fecho", "Plano médio", "Static poised frame", "Fecho limpo e memorável com respiração final"),
        ]
        return {
            "titulo": ideia[:60] or "Storyboard Cinematográfico",
            "conceito_direcao": base["resumo_tecnico"],
            "paineis": [
                {
                    "numero": i + 1,
                    "fase": f,
                    "plano": pl,
                    "camera_movimento": mov,
                    "acao": f"{ac}: {ideia}",
                    "dialogo_ou_vo": p.get("dialogo", "") if i == 7 else "",
                    "sfx": p.get("audio_ambiente") or "Natural ambient foley",
                    "mood": "Cinemático",
                    "prompt_imagem_en": f"{pl}, {base['prompt_imagem_en']}",
                    "prompt_video_en": f"{pl}, {mov}. {base['prompt_video_en']}",
                }
                for i, (f, pl, mov, ac) in enumerate(fases)
            ],
        }
    if modo == "seedance_json":
        t1 = max(2, duracao // 3)
        t2 = max(t1 + 2, (duracao * 2) // 3)
        return {
            "titulo": ideia[:60] or "JSON Storyboard",
            "duracao_total_s": duracao,
            "aspect_ratio": proporcao,
            "estilo_geral": base["resumo_tecnico"],
            "shots": [
                {
                    "shot": 1,
                    "timestamp": f"0s-{t1}s",
                    "camera": f"Establishing {p.get('lente', '35mm')}, {p.get('movimento', 'Dolly In')}",
                    "lighting": p.get("iluminacao", "Golden Hour"),
                    "action": base["prompt_video_en"],
                    "dialogue_ptbr": "",
                    "sound_effects": p.get("audio_ambiente") or "Soft atmospheric ambience",
                },
                {
                    "shot": 2,
                    "timestamp": f"{t1}s-{t2}s",
                    "camera": "Tight close-up, smooth orbital drift",
                    "lighting": p.get("iluminacao", "Golden Hour"),
                    "action": f"Intimate detail and action of {ideia}",
                    "dialogue_ptbr": p.get("dialogo", ""),
                    "sound_effects": "Crisp close foley and breathing room",
                },
                {
                    "shot": 3,
                    "timestamp": f"{t2}s-{duracao}s",
                    "camera": "Pull-back reveal settling in balanced hero frame",
                    "lighting": p.get("iluminacao", "Golden Hour"),
                    "action": f"Final payoff revealing full context of {ideia}",
                    "dialogue_ptbr": "",
                    "sound_effects": "Resonant ambient tail, clean ending",
                },
            ],
            "prompt_unico_pronto": base["prompt_video_en"],
        }
    if modo == "kling_sequencia":
        return {
            "titulo": ideia[:60] or "Plano-Sequência",
            "conceito_direcao": f"Transição contínua em {p.get('movimento', 'Plano Sequência')} com {base['resumo_tecnico']}.",
            "start_frame_prompt_en": f"Opening establishing shot, wide framing: {base['prompt_imagem_en']}",
            "end_frame_prompt_en": f"Closing hero close-up frame, exact same subject, wardrobe, lighting and palette: {base['prompt_imagem_en']}",
            "transition_video_prompt_en": f"Single continuous seamless camera shot without cuts moving from the start frame into the end frame. {base['prompt_video_en']}",
            "dicas_producao": [
                "Gere o Start Frame primeiro e use-o como referência visual para gerar o End Frame mantendo a mesma luz.",
                "Suba ambos no Kling Start & End Frame ou Veo Ingredients com o prompt contínuo.",
            ],
        }
    return {
        "titulo": ideia[:60] or "Cinema Shot",
        "conceito_direcao": base["resumo_tecnico"],
        "prompt_veo3_en": base["prompt_video_en"],
        "prompt_imagem_en": base["prompt_imagem_en"],
        "prompt_kling_en": f"Fluid natural physics and motion. {base['prompt_video_en']}",
        "dicas_producao": [
            "Gere primeiro a imagem estática (Start Frame) e anime em Image-to-Video para maior controle.",
            "Para diálogo em PT-BR no Veo 3, mantenha a frase curta e explícita com 'no subtitles'.",
        ],
    }


def _para_markdown(dados):
    res = dados.get("resultado", {})
    linhas = [f"# {res.get('titulo', 'Direção Cinema & IA')}", ""]
    linhas.append(f"- **Modo**: `{dados.get('modo')}` ({dados.get('origem')})")
    if res.get("conceito_direcao"):
        linhas.append(f"- **Conceito**: {res['conceito_direcao']}")
    linhas.append(f"- **Base técnica**: {dados.get('base', {}).get('resumo_tecnico', '')}")
    linhas.append("")
    if res.get("prompt_veo3_en"):
        linhas += ["## Prompt Vídeo (Veo 3 / Seedance)", "```", res["prompt_veo3_en"], "```", ""]
    if res.get("prompt_imagem_en"):
        linhas += ["## Prompt Start Frame (Imagem)", "```", res["prompt_imagem_en"], "```", ""]
    if res.get("prompt_kling_en"):
        linhas += ["## Prompt Movimento (Kling / Image-to-Video)", "```", res["prompt_kling_en"], "```", ""]
    if res.get("start_frame_prompt_en"):
        linhas += [
            "## Start Frame Prompt", "```", res["start_frame_prompt_en"], "```", "",
            "## End Frame Prompt", "```", res.get("end_frame_prompt_en", ""), "```", "",
            "## Prompt Plano-Sequência (Transição Contínua)", "```", res.get("transition_video_prompt_en", ""), "```", "",
        ]
    if res.get("paineis"):
        linhas.append("## Storyboard (10 Painéis)")
        for pn in res["paineis"]:
            linhas += [
                f"### Painel {pn.get('numero')}: {pn.get('fase')} · {pn.get('plano')}",
                f"- **Câmera**: {pn.get('camera_movimento')}",
                f"- **Ação**: {pn.get('acao')}",
                f"- **SFX / Diálogo**: {pn.get('sfx')} {('/ ' + pn['dialogo_ou_vo']) if pn.get('dialogo_ou_vo') else ''}",
                f"- **Prompt Imagem**: `{pn.get('prompt_imagem_en')}`",
                f"- **Prompt Vídeo**: `{pn.get('prompt_video_en')}`",
                "",
            ]
    if res.get("shots"):
        linhas.append("## Shots por Timestamp")
        for s in res["shots"]:
            linhas += [
                f"### Shot {s.get('shot')} ({s.get('timestamp')})",
                f"- **Câmera**: {s.get('camera')} | **Luz**: {s.get('lighting')}",
                f"- **Ação**: {s.get('action')}",
                f"- **SFX**: {s.get('sound_effects')}",
                "",
            ]
    return "\n".join(linhas)


def cinema_cmd(p, base_dir="."):
    if p.get("opcoes") or p.get("modo") == "opcoes":
        return {"ok": True, "opcoes": opcoes_cinema()}

    ideia = (p.get("ideia") or p.get("sujeito") or "").strip()
    if not ideia:
        return {"ok": False, "erro": "Informe 'ideia' ou 'sujeito' para dirigir a cena."}

    modo = p.get("modo", "cinema_shot")
    if modo not in MODOS_DIRECAO:
        modo = "cinema_shot"

    params = dict(p)
    params.setdefault("sujeito", ideia)
    base = build_cinema_shot_prompt(params)
    proporcao = params.get("proporcao", "9:16")
    duracao = int(params.get("duracao") or 10)

    marca = carregar_marca(params.get("marca"), base_dir)
    marca_nome = marca.get("nome") or ""
    nicho = params.get("nicho") or "Comercial"

    spec_modo = {
        "cinema_shot": (
            'Retorne JSON com chaves: "titulo", "conceito_direcao", "prompt_veo3_en", '
            '"prompt_imagem_en", "prompt_kling_en", "dicas_producao" (lista).'
        ),
        "storyboard_10": (
            'Retorne JSON com "titulo", "conceito_direcao" e "paineis" (exatamente 10 itens seguindo arco '
            '1-2 Mundo -> 3-4 Personagem -> 5-7 Tensão -> 8-9 Clímax -> 10 Fecho, alternando planos e ângulos; '
            'cada item com numero, fase, plano, camera_movimento, acao, dialogo_ou_vo, sfx, mood, '
            'prompt_imagem_en, prompt_video_en).'
        ),
        "seedance_json": (
            f'Retorne JSON com "titulo", "duracao_total_s" ({duracao}), "aspect_ratio" ("{proporcao}"), '
            '"estilo_geral", "shots" (itens com shot, timestamp, camera, lighting, action, dialogue_ptbr, '
            'sound_effects) e "prompt_unico_pronto".'
        ),
        "kling_sequencia": (
            'Retorne JSON com "titulo", "conceito_direcao", "start_frame_prompt_en", '
            '"end_frame_prompt_en", "transition_video_prompt_en", "dicas_producao".'
        ),
    }[modo]

    sistema = (
        "Você é um Diretor de Fotografia e Diretor Criativo especialista em Veo 3, Seedance 2.0, Kling O1 e Flux. "
        "Conceitos em PT-BR; prompts visuais/vídeo em inglês cinematográfico (diálogo em PT-BR entre aspas com "
        "'no subtitles, no text overlays'). Responda EXCLUSIVAMENTE com JSON válido.\n" + spec_modo
    )
    usuario = (
        f"Ideia: {ideia}\nNicho: {nicho}\n"
        + (f"Marca: {marca_nome}\n" if marca_nome else "")
        + f"Base 8 blocos:\n{base['prompt_video_en']}"
    )

    if params.get("somente_local"):
        resultado = _fallback_estruturado(ideia, modo, base, params, duracao, proporcao)
        origem = "estruturado"
    else:
        try:
            resultado = _gemini_texto(sistema, usuario, base_dir=base_dir)
            origem = "ia"
        except Exception as exc:
            resultado = _fallback_estruturado(ideia, modo, base, params, duracao, proporcao)
            resultado["aviso_ia"] = f"Fallback estruturado local ({type(exc).__name__})."
            origem = "estruturado"

    dados = {
        "ok": True,
        "modo": modo,
        "origem": origem,
        "base": base,
        "resultado": resultado,
    }

    if params.get("salvar", True):
        hoje = date.today().isoformat()
        prefixo = params.get("saida") or os.path.join("conteudo", hoje, f"cinema-{modo.replace('_', '-')}")
        if prefixo.endswith(".json") or prefixo.endswith(".md"):
            prefixo = os.path.splitext(prefixo)[0]
        cam_prefixo = prefixo if os.path.isabs(prefixo) else os.path.join(base_dir, prefixo)
        garantir_pasta(cam_prefixo + ".json")
        cam_json = cam_prefixo + ".json"
        cam_md = cam_prefixo + ".md"
        with open(cam_json, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        with open(cam_md, "w", encoding="utf-8") as f:
            f.write(_para_markdown(dados))
        dados["arquivos"] = [cam_json, cam_md]

    return dados
