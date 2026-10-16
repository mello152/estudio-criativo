---
name: cliente
description: "Cadastra um cliente/marca novo no estudio (a partir do site, das fotos ou de perguntas rapidas)"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

Cadastre este cliente: $ARGUMENTS

1. Rode `novo_cliente` com o nome (e `site`, `handle`, `contato` se vierem).
2. Se houver site, rode `capturar` e use `site.json` (`sugestao_cores_marca`, títulos, contatos) para preencher `marca/marca.json` e o `BRIEFING.md`.
3. Faça no máximo 5 perguntas objetivas para completar o essencial do `BRIEFING.md` (o que vende, para quem, diferenciais reais, tom, objetivo agora, o que não fazer). Só escreva o que for verdade.
4. Peça o logo em PNG (`marca/logo.png`) e diga onde colocar fotos (`entrada/fotos/`) e referências (`entrada/referencias/`).
5. Termine perguntando se já quer um pacote diário ou semanal.
