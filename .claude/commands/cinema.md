---
description: "Cria direção cinematográfica, prompt 8 blocos, storyboard 10 painéis ou JSON Seedance/Kling"
argument-hint: "[ideia da cena, campanha ou plano-sequência]"
---

Antes de tudo, siga o "Começo de todo trabalho" do estúdio (cliente → `estado` → o que veio na mensagem → pacote e peças, se ainda não estiverem claros).

Crie um plano de direção cinematográfica para IA sobre: $ARGUMENTS

Consulte `squad/DIRECAO-CINEMA-IA.md` e `squad/CINEMA.md`.
Escolha o modo mais adequado (`cinema_shot`, `storyboard_10`, `seedance_json` ou `kling_sequencia`), rode `squad/squad.py cinema --params ...` salvando JSON + Markdown em `conteudo/AAAA-MM-DD/`.
Se o pedido envolver artes ou reels no motor local, escolha também o `.cube` adequado (`lut`) entre os presets disponíveis (`cinema_quente`, `filme_35mm`, `noturno_neon`, `editorial_luxo`, `fresh_natural`, `varejo_vibrante`, `golden_hour`, `pb_cinema`) e gere os frames-chave com `imagem` (incluindo fallback Cloudflare Flux e `lote` paralelo quando houver vários painéis).
