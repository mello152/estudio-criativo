# Estúdio criativo — histórico do projeto e contexto

> Cole este arquivo no início de uma conversa nova (ou deixe junto da skill `estudio-criativo`) para o Claude saber tudo o que já foi feito, decidido e aprendido.

## Quem é o usuário e o que ele quer

- Usa IA para **marketing, gestão e social media** de pequenos negócios e de vendas particulares no Brasil.
- Quer mandar **pouco** (fotos, prints de referência, links ou poucas palavras) e receber **pronto**: carrossel, post/imagem, story, **Status do WhatsApp**, reels/TikTok, com legendas por plataforma.
- **Antes de produzir, quer ser perguntado**: pacote **diário, semanal ou uma peça** e **quais peças**.
- Exige **senso crítico**, **copy forte** baseada em pesquisa na internet e **crítica com nota**. Reprovou frases fracas ("Tô vendendo meu Fastback") e pediu ganchos de efeito como "OPORTUNIDADE", sempre com motivo.
- Ambientes que usa: **Claude Code** (repositório `mello152/estudio-criativo`), **Gemini CLI/app**, e agora **Claude chat/Cowork** (esta skill). Abandonou o OpenCode.

## Linha do tempo

1. **v1 (recebida em zip)** — squad para OpenCode: estrategista, redator, diretor de arte, crítico, produtor + motor Python (carrossel, story/status, reels com motion graphics e trilha, captura de site, leitura de repositório, imagem via 9Router).
2. **v2** — virou sistema criativo:
   - 7 tipos de slide novos: `tweet` (print de post), `manchete` (editorial), `comparativo` (mito x verdade / antes x depois), `checklist`, `grade` (colagem), `foto_texto` (foto com legenda estilo TikTok) e `pergunta` (story com espaço para sticker);
   - decorações `editorial`, `caderno`, `continua` (carrossel contínuo) e barra de `progresso`;
   - formato 3:4 `retrato` (grade do Instagram, modo foto do TikTok);
   - `fotos`: nota técnica (nitidez, luz, contraste, resolução), repetidas, capa sugerida, onde o texto cabe, rascunhos prontos;
   - `pacote`: mesmos slides em vários formatos;
   - reels `fotos` (só com fotos) e `frase_impacto` (só texto);
   - agente **pesquisador** e `REPERTORIO-CRIATIVO.md` (formatos em alta, banco de ganchos, stories, status, TikTok), com pesquisa na web e no GitHub.
3. **v3** — saiu do OpenCode e foi para **Claude Code e Gemini CLI**:
   - fonte única em `nucleo/` gerando `.claude/` e `.gemini/` (`construir.py`);
   - estrutura por cliente: `clientes/<marca>/{BRIEFING.md, marca/, entrada/fotos, entrada/referencias, entrada/links.txt, conteudo/}`;
   - fluxo inicial obrigatório: cliente → estado → classificar fotos (marca x referência) → **perguntar pacote e peças**;
   - imagem por IA pela API do Gemini (`GEMINI_API_KEY`), com imagens de referência;
   - instaladores Windows e Mac/Linux; Gem para o app do Gemini.
   - Testado de verdade no Claude Code: carregou 5 subagentes e 14 comandos e produziu stories + status.
4. **Repositório próprio** — tudo saiu do `dashboard-financeira` e foi para `mello152/estudio-criativo` (privado).
5. **Teste real: Fiat Fastback branco (vendedor particular)** — 4 fotos (frente ¾, traseira, painel, porta-malas), pacote diário Story + Status.
   - v1 da copy foi **reprovada pelo usuário**: "Tô vendendo meu Fastback" não tinha gancho e a crítica foi pulada.
   - v2 aprovada: pesquisa de anúncio de carro + pontos fortes do Fastback, 3 ganchos comparados, crítica com nota, render e revisão visual.
   - Melhorias no motor que saíram do teste: foto horizontal em 9:16 vai inteira sobre fundo desfocado; `foco_x`; `etiqueta` em `foto_texto`; mais espaço para o gancho quando há etiqueta/subtítulo; Status do WhatsApp sem seta de sticker.

## Lições aprendidas (aplique sempre)

1. **Gancho = o que é + por que vale olhar.** "Fastback *automático* direto com o dono" > "Tô vendendo meu Fastback".
2. **"OPORTUNIDADE" sempre com o motivo** (sem margem de loja, único dono, km baixo, abaixo da FIPE — só se for verdade).
3. **Recurso → benefício**: automático → "trânsito sem estresse"; porta-malas → "cabe a bagagem da família".
4. **Sem preço informado?** Vire CTA: "Quer ano, km e valor? Me chama".
5. **No Status do WhatsApp, peça o envio**: "Conhece alguém procurando SUV automático? Encaminha este status".
6. **Só afirme o que a foto ou o dono confirmam** (o crítico cortou "lanternas em LED").
7. **Capa/1ª tela**: gancho grande; se tiver etiqueta + subtítulo, dê espaço ao texto.
8. **Mostre ao usuário** os 3 ganchos, o escolhido e a tabela de notas. Nunca entregue sem a revisão visual das imagens.

### Copy aprovada do Fastback (exemplo de referência)

| Tela | Texto |
|---|---|
| Story 1 | OPORTUNIDADE · Fastback **automático** direto com o dono · Sem margem de loja |
| Story 2 | Visual SUV cupê que **chama atenção** · Rodas de liga e vidros escurecidos |
| Story 3 | Trânsito sem estresse: **automático** · Multimídia de tela grande e ar-condicionado |
| Story 4 | Cabe a **bagagem da família** · Porta-malas grande, com tampão |
| Story 5 | Quer **ano, km e valor**? · caixa de perguntas |
| Status 4 | Conhece alguém procurando **SUV automático**? · Encaminha este status ou me responde aqui |

Notas do crítico: gancho antigo 3; "Procurando um SUV automático? Olha esse" 6,5; escolhido 8,5.

## Pendências conhecidas

- Fastback: ano, versão, km e valor `[PRECISA DE DADO]`; confirmar câmbio automático.
- Gemini CLI ainda não testado de verdade (arquivos gerados conforme a documentação).
- Geração de imagem por IA testada só com resposta simulada (falta chave real).

## Referências usadas na pesquisa

- Venda de carro: Localiza Seminovos (anúncio que converte), PrivateAuto e Chase (título específico, fatos primeiro, sem hype, CTA claro).
- Fastback: avaliações na Autoo e Motoragora (porta-malas, desempenho e custo-benefício como pontos fortes).
- Plataformas (hipóteses de blogs): envios por alcance, retenção, salvamentos e originalidade pesam na distribuição.
- GitHub: FranciscoMoretti/carousel-generator, NaufalRizqullah/tiktok-carousel-generator, coreyhaines31/marketingskills, social-media-skills/skills, Vincentwei1021/video-shotcraft.
