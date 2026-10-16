---
name: vivo
description: "Cria um carrossel vivo (cada slide um MP4 4:5 em loop, mesma música continuando) sobre um tema"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`) com o carrossel vivo já marcado: onde vai ser postado, objetivo, música, efeitos e como montar (revelação no drop, linha de montagem, lista que se monta, antes e depois), com a opção recomendada primeiro. Pule só o que este pedido já respondeu.

Crie um carrossel vivo sobre: $ARGUMENTS

1. Leia `${CLAUDE_PLUGIN_ROOT}/references/CARROSSEL-VIVO.md` e, se for peça de destaque, `${CLAUDE_PLUGIN_ROOT}/references/LOOP-DE-QUALIDADE.md`.
2. Copy pelo fluxo da squad (estrutura do `REPERTORIO-CRIATIVO.md` §2b) e `copy` no texto. Se vier o estático junto, aprove os PNGs primeiro.
3. Escreva `BRIEF.md` e `STORYBOARD.md` em `conteudo/AAAA-MM-DD/vivo/`: por slide, compassos (120 BPM) e uma linha por batida com tempo, o que se mexe e o som. **Mostre e espere o OK.**
4. Um `slideN.html` por slide com `window.VIVO` e `window.seek(t)`, usando `vivo-base.js` (copie `${CLAUDE_PLUGIN_ROOT}/scripts/modelos/vivo-base.js` para a pasta dos slides).
5. `vivo` com `"somente_previa": true`; abra as folhas por batida e as capas; corrija até os portões passarem.
6. `vivo` completo; ouça os `audio/slideN-loop3x.wav`; `miniatura` com as capas.
7. Nota 1–10 por slide (gancho no quadro 0, leitura no celular, suavidade, peso, sincronia do som, loop) e o @critico; corrija os 3 piores até tudo ≥ 8.
8. Entregue os MP4 na ordem, o `preview.html`, a folha por batida, a tabela de notas e a legenda. Lembre: subir os vídeos na ordem, sem música do Instagram por cima.
