---
name: reel
description: "Cria um reels/TikTok/Status sobre um tema, seguindo o guia de motion graphics"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Crie um reels 9:16 de 15 a 30 s sobre: $ARGUMENTS

Siga o fluxo da squad. O @diretor-de-arte escolhe a receita (ou as cenas) e o drop, o @produtor faz primeiro a prévia com `quadros` e depois o render completo, e o @critico revisa a folha de contato. Use um `seed` e uma receita diferentes dos últimos registrados no `historico`. Entregue o MP4, a folha de contato, os portões e as legendas por plataforma.
