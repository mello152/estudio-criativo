# Cinema no reel: acabamento, câmera, corte e som

Guia para reel "premium" (produto de destaque, lançamento, carro). Vale para o motor (`reel`) e para o reel montado em HTML próprio (Playwright, 30 fps). Atualizado em 16/10/2026.

## 1. O que o motor já faz

| Recurso | Como pedir | Quando usar |
|---|---|---|
| Acabamento de cor, vinheta e grão | `"acabamento": "cinema"` (ou `"filme"`, `"noturno"`) | todo reel de produto; `noturno` para carro escuro/noite |
| Barras de cinema na abertura | vêm com o acabamento (2 s); `{"estilo": "cinema", "barras_s": 0}` desliga | abertura de reel premium |
| Trilha com intro, subida, drop e respiro | `"musica": {"estilo": "cinematico"}` ou outro estilo | sempre; o drop coincide com a cena `drop` |
| Braam + impacto no drop | automático no estilo `cinematico` | revelação do produto |
| Locução com a música abaixando sob a voz | `"locucao": {...}` | explicação curta, status |

## 2. Linguagem de cinema que funciona no 9:16

1. **Abrir no meio da ação.** O primeiro quadro já é o produto ou o resultado; nada de logo primeiro.
2. **Um movimento de câmera por plano**: aproximação lenta (push-in) para desejo, afastamento (pull-out) para revelar contexto, paralaxe 2.5D (produto recortado com `rembg` na frente, fundo desfocado atrás, movendo em velocidades diferentes) para profundidade.
3. **Corte na batida.** Cortes caem no tempo forte; o momento principal cai no drop. Ritmo de 1 corte a cada 1–2 s no começo e planos mais longos na prova.
4. **Corte por semelhança (match cut).** Mesma forma ou mesma posição de um plano para o outro (roda → farol redondo; prato → tampa da panela).
5. **Rampa de velocidade.** Desacelera no detalhe (acabamento, textura), acelera na transição.
6. **Luz que passa.** Um traço de luz (light sweep) atravessando a lataria ou a embalagem vende acabamento melhor que qualquer adjetivo.
7. **Som antes da imagem (J-cut).** O impacto ou o whoosh começa poucos quadros antes do corte; dá sensação de produção cara.
8. **Texto mínimo e grande**, dentro da área segura (sem nada nos 220 px de cima e nos 320 px de baixo do Status).
9. **Fechar com o produto parado**, nítido, e o CTA. Movimento demais no fim atrapalha a leitura.

## 3. HyperFrames (HeyGen): o que levar

`heygen-com/hyperframes`, licença Apache-2.0, aberto em março de 2026. É o mesmo princípio do nosso reel premium (HTML → MP4 determinístico), feito para agentes, com skills para Claude Code, Gemini CLI e OpenCode e um catálogo de 455 blocos e componentes. Uso no estúdio:

- **Como biblioteca de efeitos**, não como motor novo: transições (`whip-pan-cut`, `zoom-through-transition`, `transitions-light`, `transitions-blur`), luz (`light-leak`, `organic-light-leak-overlay`, `light-sweep-pass`, `vfx-anamorphic-flare`, `lens-flare`), textura (`grain-overlay`, `warm-grain`), câmera (`camera-dolly-zoom`, `camera-shake`, `parallax-zoom`, `cinematic-zoom`), ritmo (`beat-accent`, `beat-freeze-cut`, `beat-pulse-background`), produto (`product-promo`, `product-turntable`), texto (`kinetic-type`, `caption-kinetic-slam`).
- **Fluxo `music-to-video`**: analisa a batida da música uma vez e monta o vídeo em cima do grid. Bom para reel com trilha do Lyria.
- **Instalação** (no computador, não aqui): Claude Code `claude plugin marketplace add heygen-com/hyperframes` e `claude plugin install hyperframes@hyperframes`; OpenCode `npx skills add heygen-com/hyperframes`; Gemini CLI tem `gemini-extension.json` no repositório. Precisa de Node 22+.
- **Regra**: o produto continua sendo a foto real; os efeitos do catálogo vão em volta.

## 4. Remotion

`remotion-dev/remotion` (cerca de 39 mil estrelas em março de 2026). Vídeo em React, com pacotes de `light-leaks`, `motion-blur`, `noise`, `captions`. Licença própria: grátis para pessoa física e empresa de até 3 funcionários; acima disso precisa de licença paga. Como nosso motor já é HTML, o HyperFrames encaixa melhor; o Remotion fica como alternativa.

## 5. Checklist do reel premium

- [ ] Primeiro quadro já mostra o produto ou o resultado
- [ ] Um movimento de câmera por plano, sem zoom e pan ao mesmo tempo
- [ ] Cortes na batida; revelação no drop
- [ ] Som de impacto/whoosh levemente antes do corte
- [ ] `acabamento` aplicado; grão discreto (não pode parecer sujeira)
- [ ] Produto parado e nítido no fim, com CTA
- [ ] Placas e dados pessoais ocultos; nada de texto nas bordas do 9:16
