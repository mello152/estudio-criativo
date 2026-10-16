---
name: status
description: "Cria status do WhatsApp (imagem 9:16 e/ou video curto) sobre um tema ou oferta"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Status do WhatsApp sobre: $ARGUMENTS

Quem vê o status já tem o número da marca: é o canal mais quente. Crie de 2 a 4 status com uma mensagem cada (novidade, bastidor, prova, oferta com condição clara ou pergunta direta), em `formato: "status"` com `arte`. Se não houver foto, use também um vídeo `frase_impacto` de 15 s. Texto grande, poucas palavras, CTA "me chama aqui" ou "responde com QUERO". Siga o fluxo da squad e entregue os arquivos na ordem de postagem, com o horário sugerido.
