---
name: post
description: "Cria um post unico (imagem) para feed - Instagram, Facebook ou LinkedIn"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, estilo visual, tratamento da foto e estrutura, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Post único sobre: $ARGUMENTS

Uma imagem, uma mensagem: aviso, oferta, frase de opinião (`tweet`), dado real (`numero`), depoimento real (`citacao`) ou foto real com texto (`foto_texto`). Formato `feed` (4:5); faça também `quadrado` para LinkedIn se for B2B (use `pacote`). Siga o fluxo da squad e entregue a imagem e as legendas por plataforma.
