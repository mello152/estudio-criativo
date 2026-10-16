# Briefing de produção (obrigatório antes de todo criativo)

Regra do usuário (16/10/2026): **toda vez** que formos montar criativos, a squad pergunta antes o que ele quer: peças, onde vai ser postado, objetivo, música, efeitos e como montar. De forma profissional: perguntas objetivas com opções, a recomendação da squad em primeiro lugar e o motivo em poucas palavras.

## Como perguntar

- **No máximo 2 rodadas**, com até 4 perguntas cada. A 2ª rodada muda conforme as peças escolhidas na 1ª.
- **Recomendação primeiro**: a 1ª opção de cada pergunta é a que a squad recomenda para esse negócio e objetivo, marcada "(Recomendado)" e com o motivo na descrição. O usuário sempre pode escrever outra resposta.
- **Pule só o que o pedido já respondeu** de forma explícita (ex.: "status em phonk" já responde peça e música). Nunca pule a rodada inteira por pressa ou por ser "teste".
- **Sem resposta** (tarefa agendada ou o usuário saiu): siga com as recomendações e escreva no topo da entrega "Usei as opções recomendadas: ...".
- Depois das respostas, mostre a **Ficha de produção** (tabela curta abaixo) e comece a produzir. Salve a ficha em `conteudo/AAAA-MM-DD/briefing-producao.md`.

## Rodada 1 — Entrega

| # | Pergunta | Tipo | Opções |
|---|---|---|---|
| 1 | Que pacote você quer? | uma | Diário · Semanal (calendário de 7 dias + produção) · Só uma peça |
| 2 | Quais peças entram? | várias | Post ou carrossel estático · **Carrossel vivo** (cada slide um vídeo curto em loop, a música continua de um slide para o outro) · Reels/TikTok · Story + Status do WhatsApp |
| 3 | Onde vai ser postado? | várias | Instagram (feed, Reels, Stories) · TikTok · Status do WhatsApp · Facebook / LinkedIn |
| 4 | Qual é o objetivo principal? | uma | Mensagens no WhatsApp/DM · Venda de uma oferta · Alcance (gente nova) · Confiança/autoridade |

Se o briefing do cliente estiver vazio, troque a pergunta 4 por "O que você vende e para quem?" e deixe o objetivo para a rodada 2.

## Rodada 2 — Direção criativa

### Se houver vídeo (Reels, TikTok, Status em vídeo)

| # | Pergunta | Opções (a 1ª é a recomendada para o caso) |
|---|---|---|
| 1 | **Música** | estilo recomendado pela tabela abaixo · 2º estilo da tabela · Música gerada pelo Gemini (Lyria), instrumental · Som em alta escolhido no app na hora de postar (o vídeo vai sem trilha) |
| 2 | **Efeitos e acabamento** | Cinema (cor, grão, barras na abertura) · Dinâmico (cortes na batida, zoom, whip pan) · Limpo/minimalista · Premium com marcadores e luz passando no produto |
| 3 | **Como montar** | Revelação no drop (gancho → detalhes → produto → CTA) · Antes e depois · Tour/lista de destaques · POV / bastidor |
| 4 | **Voz e duração** | Sem voz, 15–20 s · Sem voz, 25–30 s · Locução gerada (Gemini, PT-BR) · Voz do próprio cliente (ele grava) |

### Se forem só peças estáticas (post, carrossel, story, status em imagem)

| # | Pergunta | Opções |
|---|---|---|
| 1 | **Estilo visual** | Escuro premium (preto, grafite, 1 cor de destaque) · Cores da marca · Claro editorial · Print de post (estilo X/Threads) |
| 2 | **Tratamento da foto** | Foto real com texto · Estúdio (produto recortado, fundo escuro, sombra) · Marcadores apontando os itens · Grade/colagem |
| 3 | **Estrutura** | Lista salvável · Mito x verdade / comparativo · Foto + legenda curta por tela · Pergunta/enquete para conversar |
| 4 | **Voz do cliente** | Usar a voz confirmada · Montar agora (3 a 5 textos reais) · Seguir o tom do briefing (voz estimada) |

### Se houver carrossel vivo

O carrossel vivo é uma opção própria na rodada 1 (pedido do usuário, 16/10/2026). Se escolhido, as perguntas de **música, efeitos e como montar** do vídeo valem para ele, e a montagem oferece: **Revelação no drop** · **Linha de montagem** (algo atravessa a borda de um slide para o outro) · **Lista que se monta** (um item por batida) · **Antes e depois**. Depois do briefing vem o **STORYBOARD por batida para aprovação** antes de qualquer código (`CARROSSEL-VIVO.md`). Se o usuário quiser os dois, faça o estático primeiro, aprove, e o quadro 0 de cada vídeo é o PNG aprovado.

Com vídeo **e** estático no mesmo pacote, use as 4 perguntas do vídeo e acrescente o estilo visual na Ficha como recomendação (o usuário corrige se quiser).
Se a dúvida "foto da marca ou referência?" existir, ela entra no lugar da pergunta menos importante.

## Música recomendada por negócio (1ª e 2ª opção)

| Negócio / momento | 1ª | 2ª |
|---|---|---|
| Carro, moto, produto premium, revelação | Cinematográfica | Phonk |
| Moda, tênis, público jovem | Trap | House |
| Promoção, evento, delivery jovem | Funk (batida 3-3-2) | House |
| Comida, café, padaria, serviço local | Acústico (violão) | Pop |
| Loja, estética, lançamento | House | Pop |
| Bastidor calmo, rotina, estudo | Lo-fi | Acústico |

Passe sempre em `musica.evitar` os 2 estilos dos últimos reels do cliente (`historico`).

## Ficha de produção (mostrar e salvar)

```
## Ficha de produção — <cliente>, <data>
| Item | Escolha |
|---|---|
| Pacote e peças | ... |
| Onde posta | ... |
| Objetivo | ... |
| Música | estilo / fonte (sintetizada, Lyria, som do app) |
| Efeitos | acabamento + transições |
| Montagem | estrutura + duração |
| Voz | ... |
| Visual | ... |
| Suposições | o que a squad decidiu sem perguntar |
```

Tradução para o motor: música → `musica.estilo` / `musica.fonte` (som do app → `"audio": false`); efeitos → `acabamento` e `transicao`; montagem → receita do `reel` (`produto`, `fotos`, `passo_a_passo`, `frase_impacto`, cenas próprias) ou reel premium em HTML; voz → `gemini` `voz` + `locucao`; visual → `estilo`, `decoracao` e tipos de slide do `arte`.
