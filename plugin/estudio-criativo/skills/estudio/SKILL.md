---
name: estudio
description: "Ponto de partida - manda fotos, referencias, links ou um pedido curto e a squad pergunta se voce quer pacote diario, semanal ou uma peca"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Pedido do usuário (pode estar vazio, ser só um link, só fotos ou poucas palavras): $ARGUMENTS

Siga exatamente o **"Começo de todo trabalho"** do estúdio:
1. Cliente (`clientes`; crie com `novo_cliente` se não houver).
2. `estado` do cliente + o que veio na mensagem (imagens coladas, links). Classifique cada imagem como **foto da marca** ou **referência**.
3. Pergunte o **pacote** (Diário · Semanal · Só uma peça) e as **peças** (Post ou carrossel estático · Carrossel vivo · Reels/TikTok · Story · Status do WhatsApp), junto com no máximo 3 perguntas de briefing se ele estiver vazio. Espere a resposta.
4. Com a resposta, rode o fluxo da squad e entregue: Ficha estratégica, arquivos por plataforma (com as folhas de contato), legendas prontas, horário sugerido, o que medir e pendências.
