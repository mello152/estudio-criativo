---
name: story
description: "Cria uma sequencia de stories (Instagram/Facebook) com interacao (enquete, perguntas, quiz ou link)"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, estilo visual, tratamento da foto e estrutura, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Sequência de stories sobre: $ARGUMENTS

De 3 a 6 telas 9:16: gancho → contexto ou bastidor → prova → interação (slide `pergunta` com o sticker indicado) → CTA. Use fotos reais com `foto_texto` quando houver. Siga o fluxo da squad até o @critico aprovar. Entregue os PNGs na ordem, a indicação de qual sticker colocar em cada tela (e onde, conforme as `dicas` do motor) e o texto do link, se houver.
