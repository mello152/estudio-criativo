---
name: carrossel
description: "Cria um carrossel 4:5 (Instagram/Facebook, e PDF para LinkedIn se pedir) sobre um tema"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, estilo visual, tratamento da foto e estrutura, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Crie um carrossel 4:5 sobre: $ARGUMENTS

De 5 a 10 slides: capa com gancho, um slide por ideia, CTA no último. Escolha a linguagem do carrossel no `REPERTORIO-CRIATIVO.md` (print de post, editorial, lista salvável, mito x verdade, contínuo, caderno...) e diga por quê; não repita a do último carrossel. Siga o fluxo da squad até o @produtor renderizar com `arte` e o @critico aprovar a folha de contato. Entregue os PNGs, a folha de contato e as legendas de Instagram e Facebook (e LinkedIn, se fizer sentido, com `"pdf": true`).
