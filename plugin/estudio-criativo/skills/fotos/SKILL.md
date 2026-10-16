---
name: fotos
description: "Cria conteudo so a partir das fotos do cliente (carrossel + story/status + reel) - informe a pasta e, se quiser, o objetivo"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Fotos e observações: $ARGUMENTS
(Se não vier uma pasta, use `entrada/fotos/`.)

1. Peça ao @produtor o `fotos` da pasta (com `tratar: true` se as fotos estiverem escuras ou lavadas) e **olhe** a folha de contato.
2. Descarte as fotos tremidas, escuras e repetidas. Defina a história que as fotos contam (chegada, bastidor, antes e depois real, detalhe do produto, ambiente) e a ordem.
3. A partir do `rascunhos.json`, produza:
   - carrossel 4:5 (capa com a melhor foto, uma ideia por slide, CTA no fim);
   - 3 a 4 stories/status 9:16 com `foto_texto` e um `pergunta` com enquete;
   - reel `fotos` de 15 a 20 s.
4. Nunca altere a aparência real do produto nem monte antes e depois falso. Texto só com fatos do `BRIEFING.md`.
5. Siga o fluxo da squad com revisão do @critico e entregue os arquivos, as legendas por plataforma e as pendências (fotos que faltaram).
