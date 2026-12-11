# Cinema no reel: acabamento, câmera, corte e som

Guia para reel "premium" (produto de destaque, lançamento, carro). Vale para o motor (`reel`) e para o reel montado em HTML próprio (Playwright, 30 fps). Atualizado em 16/10/2026.

## 1. O que o motor já faz

| Recurso | Como pedir | Quando usar |
|---|---|---|
| Acabamento de cor, vinheta e grão | `"acabamento": "cinema"` (ou `"filme"`, `"noturno"`) | todo reel de produto; `noturno` para carro escuro/noite |
| Color grading LUT 3D (`.cube`) | `"lut": "cinema_quente"` (ou `filme_35mm`, `noturno_neon`, `editorial_luxo`, `fresh_natural`, `varejo_vibrante`, `golden_hour`, `pb_cinema`) | em `reel` (FFmpeg `lut3d`) e `arte` (Pillow 3D LUT + `"lut_forca"`) |
| Direção IA 8 blocos & Storyboards | comando `cinema` (`squad/DIRECAO-CINEMA-IA.md`) | prompts Veo/Seedance/Kling, 10 painéis, Start & End Frame |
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

## 2b. Física e ritmo medidos (do método de perícia do showreel-interface)

Ideias tiradas da perícia de um showreel profissional feita no repositório showreel-interface (Felipe Borges); texto e código nossos.

**Seis leis de física para qualquer movimento:**
1. **Antecipação → rajada → assentamento**: entra devagar (6–8 quadros), passa rápido (2–3 quadros), assenta longo (10–12 quadros). A rajada é curta; o assentamento é longo.
2. **Motion blur só na rajada**: parado e lento são nítidos; só o que cruza mais que a própria largura por quadro borra (1 a 3 elementos por vídeo).
3. **Continuidade de vetor**: o que entra na cena nova entra na direção em que a velha saiu.
4. **O elemento vira a transição**: não existe "camada de transição"; uma coisa da cena muda de papel (o card vira a tela, a palavra vira risco).
5. **Deriva só nas pausas**: no máximo 3% de escala durante a leitura; fora delas, parado é parado.
6. **O soco pousa na batida** (até 2 quadros) e o **drop recebe a maior mudança de enquadramento** do vídeo.

**Arco por duração** (hook → pivô → capítulos → virada → assinatura): em 15 s cabem 2 capítulos, 1 drop e 1 soco; em 30 s, 3–4 capítulos.

**Medir em vez de achar** (`ritmo`): cortes a até 2 quadros da batida (meta ≥ 70%), quase-parada entre 25% e 60% (as pausas de leitura), amplitude rajada × calma ≥ 3, e nada novo por mais de 4 s. O reel do Fastback aprovado pelo cliente mediu 88% na batida, mas 69% de quase-parada e um vazio de 4,1 s: a próxima versão ganha mais uma rajada no meio.

**Tradução para a marca**: os dispositivos do vídeo (título, capítulo, prova, linha do tempo, anotação, assinatura) viram o átomo de interface que o público da marca já conhece (o botão do app do cliente, o cardápio, a vitrine do site). A identidade vem da interface real, não de um logo animado.

**Regras de logo e marca** (ler o manual da marca antes de desenhar): tamanho mínimo e respiro do logo; numa transição o logo só sofre corte, fade, deslocamento e escala uniforme, nunca blur, rotação, distorção, recolor, sombra ou contorno; o movimento forte fica com os outros elementos. Fonte de marca com licença restrita só entra com aviso e versão livre junto. Marca de terceiros (Fiat, iFood, Instagram) não entra como logo animado na arte.

## 3. HyperFrames (HeyGen): o que levar

`heygen-com/hyperframes`, licença Apache-2.0, aberto em 2026. É o mesmo princípio do nosso reel premium (HTML → MP4 determinístico), feito para agentes, com skills para Claude Code, Gemini CLI e OpenCode e um catálogo de 455 blocos e componentes. Uso no estúdio:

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
