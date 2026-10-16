# Estúdio criativo — histórico do projeto e contexto

> Cole este arquivo no início de uma conversa nova (ou deixe junto da skill `estudio-criativo`) para o Claude saber tudo o que já foi feito, decidido e aprendido. Leia também `claude/fluxo-claude-opencode-gemini.md` (quem faz o quê) e `claude/referencias-copy.md` (regras de copy).

## Quem é o usuário e o que ele quer

- Usa IA para **marketing, gestão e social media** de pequenos negócios e de vendas particulares no Brasil.
- Quer mandar **pouco** (fotos, prints de referência, links ou poucas palavras) e receber **pronto**: carrossel, post/imagem, story, **Status do WhatsApp**, reels/TikTok, com legendas por plataforma.
- **Antes de produzir, quer ser perguntado**: pacote **diário, semanal ou uma peça** e **quais peças**.
- Exige **senso crítico**, **copy forte** baseada em pesquisa na internet e **crítica com nota**. Reprovou frases fracas ("Tô vendendo meu Fastback", "A família entra fácil") e pediu ganchos de efeito como "OPORTUNIDADE", sempre com motivo.
- Quer o **Gemini cada vez mais integrado** e acabamento **cinematográfico**; achou as trilhas antigas repetitivas.
- Ambientes que usa: **Claude Code** (repositório `mello152/estudio-criativo`), **Gemini CLI/app**, **Claude chat/Cowork** (esta skill) e, desde 15/10/2026, de volta o **OpenCode** com o combo **Work** do 9Router como redator de rascunhos (ver `claude/fluxo-claude-opencode-gemini.md`).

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
6. **Teste do fluxo Claude + OpenCode (Work) + Gemini: Renault Oroch branca (vendedor particular)** — Status de 4 telas. O Work escreveu o rascunho (bom CTA, mas inventou "montada de fábrica"); o Gemini 4 Argon criticou e pegou "carga seca na chuva"; o Claude fechou a copy e renderizou com as placas ocultas. O usuário reprovou "A família entra fácil" (frase vaga que passou sem nota individual) e questionou "carga"; ambas foram trocadas.
7. **v4 (16/10/2026) — trilha nova, Gemini no motor e acabamento de cinema**:
   - **Trilha v2** (`sq_audio.py`): 8 estilos (`house`, `funk`, `trap`, `phonk`, `pop`, `acustico`, `lofi`, `cinematico`), progressões sorteadas, grooves com variação, melodia gerada (motivo e resposta), arranjo em seções (intro, subida, drop, 2ª metade do drop com outro groove, respiro, saída), reverb, sidechain, estéreo e efeitos que variam a cada corte. Estilo em rodízio pelo seed, com `evitar` para não repetir os últimos. Comando `trilha` para ouvir antes.
   - Medição com 8 seeds: a semelhança de timbre entre trilhas caiu de 0,965 para 0,882 e a de harmonia de 0,959 para 0,919 (quanto menor, mais variado). Ouvido humano ainda é o teste final.
   - **Gemini no motor** (`sq_gemini.py`, comando `gemini`): `musica` (Lyria, prompt com os tempos das cenas, biblioteca reaproveitável), `voz` (locução PT-BR, TTS), `video` (Veo só para fundo; recusa prompt com marca/placa/modelo), `analisar` (Gemini 4 Argon: 2ª opinião com nota por tela e decupagem de reel de referência). No reel: `"musica": {"fonte": "lyria" | "arquivo" | "sintetizada"}` e `"locucao"` com a música abaixando sob a voz. Sem chave, cai na sintetizada e avisa.
   - **Acabamento** `"acabamento": "cinema" | "filme" | "noturno"` (cor, vinheta, grão, barras de cinema na abertura) e guia `CINEMA.md` (linguagem de câmera e corte, HyperFrames, Remotion).
   - Repertório com formatos de reel que viralizam em 2026, perfis de referência (vendedores de carro) e números de terceiros marcados como hipótese.

8. **Primeiro teste do briefing de produção: Fastback em vídeo para Status (16/10/2026)** — 2 rodadas de perguntas (pacote, peças, onde posta, dados; música, efeitos, montagem, voz/duração); o usuário escolheu todas as recomendações. Reel premium em HTML (24 s, cinematográfica do motor v2, marcadores, revelação no drop). Crítico: rodada 1 REVISAR 6,8 → rodada 2 APROVADO 8,3. **Aprovado pelo cliente.** Gancho final: "DIRETO COM O DONO · Fastback automático · Sem loja no meio: fala direto comigo"; CTA único "Quer ano, km e valor? Responde FASTBACK".
   - O crítico sugeriu a etiqueta "VENDO O MEU" e foi vetado (repete o "Tô vendendo…" reprovado).
   - Checar as faixas do Status em resolução cheia pegou uma linha quebrada invadindo os 320 px de baixo.

9. **v4.1 (16/10/2026) — plugin do Claude Code e repositórios do Felpborges** — o estúdio virou plugin com marketplace no próprio repositório (`claude plugin marketplace add mello152/estudio-criativo`), com modo projeto (`<projeto>/estudio/`), 15 comandos e 5 agentes; carrossel vivo como opção própria no briefing; masterização para celular (grave de 66–91% para 37–52%); comandos `copy` (linter anti-IA PT-BR, MIT), `ritmo` (movimento medido) e `miniatura`; loop de qualidade com três críticos (adaptado do loop-de-design, MIT). Detalhes em `claude/repositorios-felpborges-e-plugin.md`.

### Copy atual da Oroch (Status)

| Tela | Texto |
|---|---|
| 1 | DIRETO COM O DONO · Oroch cabine dupla **já equipada** · Sem margem de loja |
| 2 | Caçamba **protegida** · Capota marítima e santo antônio: bagagem fechada e fora da vista |
| 3 | Conforto de carro, **caçamba** de picape · Cabine dupla, 4 portas, estribos e rack de teto |
| 4 | Quer ano, km e **valor**? · Conhece alguém procurando picape? Manda meu contato pra ele · botão "Responde OROCH aqui" |

## Lições aprendidas (aplique sempre)

1. **Gancho = o que é + por que vale olhar.** "Fastback *automático* direto com o dono" > "Tô vendendo meu Fastback".
2. **"OPORTUNIDADE" sempre com o motivo** (sem margem de loja, único dono, km baixo, abaixo da FIPE — só se for verdade).
3. **Recurso → benefício**: automático → "trânsito sem estresse"; porta-malas → "cabe a bagagem da família".
4. **Sem preço informado?** Vire CTA: "Quer ano, km e valor? Me chama".
5. **No Status do WhatsApp, peça o envio**: "Conhece alguém procurando picape? Manda meu contato pra ele" ou "Responde OROCH aqui" (evite prometer "encaminhar status").
6. **Só afirme o que a foto ou o dono confirmam** (o crítico cortou "lanternas em LED", "montada de fábrica" e "carga seca na chuva").
7. **Capa/1ª tela**: gancho grande; se tiver etiqueta + subtítulo, dê espaço ao texto.
8. **Mostre ao usuário** os 3 ganchos, o escolhido e a tabela de notas. Nunca entregue sem a revisão visual das imagens.
9. **Rascunho de outra IA não é copy final**: Work e Gemini sugerem; o Claude critica com nota antes de renderizar.
10. **Crítica com nota por tela/slide**, não só do conjunto. Frase vaga ("entra fácil") não passa.
11. **Fale a língua do comprador do produto**: veja como o fabricante e a imprensa posicionam o produto. Oroch = picape de lazer e família → "bagagem, viagem, lazer", não "carga".
12. **Trilha não se repete**: escolha o estilo pelo comprador e passe os 2 últimos em `evitar`. Som em alta do Instagram/TikTok é escolhido no app, nunca baixado para o arquivo.
13. **Briefing de produção sempre (pedido do usuário, 16/10/2026)**: antes de todo criativo, perguntar pacote, peças, onde vai ser postado, objetivo, música, efeitos, como montar e voz/duração, com a recomendação primeiro. Ver `BRIEFING-DE-PRODUCAO.md`.
14. **Trilha precisa soar no celular**: grave dominante some no alto-falante do telefone; o motor masteriza para celular.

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
- Oroch: ano, km e valor `[PRECISA DE DADO]`.
- OpenCode do notebook ainda com a squad v1; decidir se atualiza para a v4.
- Gemini (Lyria, voz, Veo, analisar): código conferido contra o SDK `google-genai` 2.31 e o formato das requisições, mas **sem chamada real** (falta `GEMINI_API_KEY`). Primeiro teste com a chave: `gemini` `musica` curta.
- Trilha v2: falta o ouvido do usuário (amostra enviada em vídeo).
- Gemini CLI ainda não testado de verdade.

## Referências usadas na pesquisa

- Regras de copy e anúncio: ver `claude/referencias-copy.md` (marketingskills de Corey Haines, copilot-copywriting-skill, posicionamento do fabricante).
- Venda de carro: Localiza Seminovos (anúncio que converte), PrivateAuto e Chase (título específico, fatos primeiro, sem hype, CTA claro).
- Fastback: avaliações na Autoo e Motoragora (porta-malas, desempenho e custo-benefício como pontos fortes).
- Oroch: Autoo, "Com inédita Oroch, Renault cria a picape de lazer" (lazer, família, caçamba de 683 litros, não é para muita carga).
- Plataformas (hipóteses de blogs): envios por alcance, retenção, salvamentos e originalidade pesam na distribuição.
- Gemini: documentação oficial (ai.google.dev) e `google-gemini/cookbook` (Lyria, TTS, Veo, Gemini 4 Argon).
- GitHub: FranciscoMoretti/carousel-generator, NaufalRizqullah/tiktok-carousel-generator, coreyhaines31/marketingskills, eumakerdev/copilot-copywriting-skill, social-media-skills/skills, Vincentwei1021/video-shotcraft, heygen-com/hyperframes, gemini-cli-extensions/nanobanana, GoogleCloudPlatform/vertex-ai-creative-studio.
