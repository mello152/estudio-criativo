---
name: criar
description: "Cria qualquer peca a partir de poucas palavras (carrossel, post, story, status, reel, TikTok) - a squad escolhe o formato e entrega pronto"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

Pedido (pode ser só umas palavras): $ARGUMENTS

1. Faça o **briefing de produção** (passo 3 do fluxo, `${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`) só com as perguntas que o pedido não respondeu. Use o `BRIEFING.md` para o resto e declare as suposições na Ficha de produção.
2. Se o pedido não disser o formato, escolha pelo objetivo (veja "Escolha do formato" e o `REPERTORIO-CRIATIVO.md`) e diga em uma linha por quê.
3. Se houver arquivos em `entrada/fotos/` ou o pedido citar fotos, comece pelo `fotos`.
4. Siga o fluxo da squad até o @produtor renderizar e o @critico aprovar a folha de contato.
5. Entregue os arquivos por plataforma, a legenda de cada plataforma e o que medir.
