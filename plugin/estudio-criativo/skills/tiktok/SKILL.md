---
name: tiktok
description: "Cria conteudo nativo para TikTok (video 9:16 ou carrossel em modo foto) sobre um tema"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


TikTok sobre: $ARGUMENTS

Tom nativo, cara de celular, nada de anúncio. Escolha entre:
- **vídeo** 15–30 s (`reel`; `fotos` se houver fotos, `frase_impacto` se for opinião, ou outra receita);
- **modo foto**: 4 a 8 slides `foto_texto` (fotos reais) ou `tweet`, formato `retrato` (3:4) ou `story`.

Gancho nos 2 primeiros segundos/no 1º slide, texto curto em caixa, nada importante nas bordas. A música em alta é escolhida no app (não use música sem direito no arquivo). Entregue os arquivos, a legenda de 1–2 linhas com 3–5 hashtags de nicho e a sugestão de som/tema para buscar no app.
