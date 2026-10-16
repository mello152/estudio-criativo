# Loop de qualidade (para peça de destaque)

Adaptado do **Loop de Design** de Felipe Borges (github.com/Felpborges/loop-de-design, licença MIT), que parte do **Gauntlet Loop** de Matt Shumer. Versão do estúdio: em português, ligada ao nosso crítico e ao motor.

Use em: carrossel vivo, reel premium, lançamento, peça com referência dada pelo usuário, ou quando o usuário pedir "leva mais longe". Para peça do dia a dia, o crítico normal basta.

## 1. A barra (antes de construir)

Com a referência aberta de verdade (arquivo, print, vídeo salvo pelo usuário ou decupado com `gemini` `analisar` `modo: "decupar"`), escreva em `conteudo/AAAA-MM-DD/barra.md` de **5 a 7 mecanismos observáveis**. Mecanismo, não adjetivo:

- ruim: "parece premium", "tem energia";
- bom: "a palavra-chave tem 3× a altura do resto", "uma cor de destaque só, nos números", "todo corte cai na batida", "algo atravessa a borda entre slides", "nenhuma entrada só com fade".

Sem referência concreta, proponha 3 com uma frase de motivo cada e use a mais exigente que sirva ao objetivo. Mostre a barra ao usuário junto com o storyboard.

## 2. Os três críticos (contexto novo, só o resultado renderizado)

Cada crítico é um subagente separado (`critico`), que **vê só as imagens e vídeos prontos** (folha de contato, folha por batida, capa, quadros), nunca o código nem a intenção.

| Crítico | Julga contra | Ignora |
|---|---|---|
| **Briefing** | a Ficha de produção e a ficha estratégica: faz o que foi pedido, para quem, com o CTA certo? | estética |
| **Marca/sistema** | `marca/marca.json`, `BRIEFING.md`, regras do estúdio (cores, fonte, área segura, dado inventado, voz) | se ficou bonito |
| **Visual** | `barra.md`, com o nosso quadro e o da referência **lado a lado, sem rótulo de origem**: qual é melhor e qual a maior lacuna? | se cumpre o objetivo |

Regras:
- **Veredito binário**: APROVADO ou REPROVADO. Os três precisam aprovar.
- **Uma lacuna por rodada**: a reprovação volta com o maior problema só. Dez reparos de uma vez viram dez remendos rasos.
- Críticos são duros; elogio não ajuda.
- O usuário continua vendo a **tabela de notas por tela** (ele pediu crítica com nota): as notas mostram onde está fraco; quem decide se passa é o veredito binário.
- Registre em `conteudo/AAAA-MM-DD/progresso.md`: rodada, veredito de cada crítico, a lacuna e o que foi feito.

## 3. Limites

- Sem número fixo de rodadas; o fim é vencer a barra ou o usuário mandar parar. Se ele der um teto, ao atingir mostre o que ainda reprova e a maior lacuna, e peça autorização para seguir.
- Nunca enfraqueça a barra para caber no teto. Limite atingido não vira aprovação.
- O loop não aumenta escopo nem gasta crédito (Veo, Lyria) sem um sim.

## O que faz o loop falhar

Referência vaga ou olhada por cima; o construtor julgando o próprio trabalho; crítico que leu o código; nota subindo sozinha a cada rodada; barra cheia de adjetivos.
