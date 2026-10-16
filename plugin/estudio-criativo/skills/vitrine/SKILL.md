---
name: vitrine
description: "Cria conteudo mostrando um site, sistema ou repositorio do GitHub (portfolio ou cliente) - informe a URL"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Crie um pacote de conteúdo mostrando este projeto: $ARGUMENTS

1. Se for um site, peça ao @produtor para usar `capturar`. Se for um repositório do GitHub ou uma pasta, use `repo` (e capture o site do projeto, se houver).
2. Antes de criar, confirme no `BRIEFING.md` (ou me pergunte) se o projeto pode ser divulgado e o que não pode aparecer. Nunca mostre dados de clientes, chaves ou telas sensíveis.
3. Extraia de 3 a 4 benefícios reais (do site ou do README) e transforme cada recurso em resultado para quem usa.
4. Produza: um reels `vitrine_site` (celular e computador rolando a página real), um carrossel 4:5 com slides `celular`/`navegador` e uma arte de story/status, além de `legendas.md` por plataforma (incluindo LinkedIn, se o projeto for B2B).
5. Siga o fluxo completo da squad, com revisão visual do @critico antes da entrega, e salve tudo em `conteudo/<data de hoje>-vitrine/`.
