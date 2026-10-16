---
name: diario
description: "Gera o pacote de conteudo do dia (reels + carrossel/post + story/status + legendas por plataforma), variando em relacao aos ultimos dias"
disable-model-invocation: true
argument-hint: "[pedido curto]"
---

Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo trabalho dela.

**Antes de produzir:** faça o briefing de produção (`${CLAUDE_PLUGIN_ROOT}/references/BRIEFING-DE-PRODUCAO.md`): onde vai ser postado, objetivo, música, efeitos, como montar, voz e duração, com a opção recomendada primeiro. Pule só o que este pedido já respondeu. Mostre a Ficha de produção e então siga.


Crie o pacote de conteúdo de hoje para este projeto. Observações do usuário (podem estar vazias): $ARGUMENTS

1. Leia o `BRIEFING.md` e o `marca/marca.json`. Se faltar o essencial, pergunte (no máximo 3 perguntas) ou siga com suposições declaradas.
2. Consulte `historico` (e `conteudo/calendario-AAAA-Www.md`, se existir) e escolha pilar, tema, formato e receita de reel que não repitam os últimos dias.
3. Siga o fluxo da squad: @redator → @diretor-de-arte → @critico → @produtor → @critico (revisão visual).
4. Se eu não disse quais peças, pergunte (Post ou carrossel estático · Carrossel vivo · Reels/TikTok · Story · Status do WhatsApp). Sem resposta, o padrão é:
   - um reels 9:16 de 15 a 30 s (Instagram, TikTok, Shorts, Facebook e Status do WhatsApp);
   - um carrossel 4:5 **ou** um post único (alterne com o dia anterior);
   - 2 a 4 stories/status 9:16 (um com enquete);
   - `legendas.md` com as legendas por plataforma, o CTA único e o horário sugerido.
   Use primeiro as fotos novas de `entrada/fotos/` (comando `fotos`) e as referências de `entrada/referencias/`. Tudo em `conteudo/<data de hoje AAAA-MM-DD>/`.
5. Termine com a Ficha estratégica, a lista de arquivos por plataforma, os portões do reel e as pendências. Depois que eu aprovar, registre no `historico`.
