---
name: cinema
description: "Cria direção cinematográfica, prompt 8 blocos, storyboard 10 painéis ou JSON Seedance/Kling"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

Crie um plano de direção cinematográfica para IA sobre: $ARGUMENTS

Consulte `${CLAUDE_PLUGIN_ROOT}/references/DIRECAO-CINEMA-IA.md` e `${CLAUDE_PLUGIN_ROOT}/references/CINEMA.md`.
Escolha o modo mais adequado (`cinema_shot`, `storyboard_10`, `seedance_json` ou `kling_sequencia`), rode `squad/squad.py cinema --params ...` salvando JSON + Markdown em `conteudo/AAAA-MM-DD/`.
Se o pedido envolver artes ou reels no motor local, escolha também o `.cube` adequado (`lut`) entre os presets disponíveis (`cinema_quente`, `filme_35mm`, `noturno_neon`, `editorial_luxo`, `fresh_natural`, `varejo_vibrante`, `golden_hour`, `pb_cinema`) e gere os frames-chave com `imagem` (incluindo fallback Cloudflare Flux e `lote` paralelo quando houver vários painéis).
