# Carrossel vivo

Carrossel comum do Instagram em que **cada slide é um MP4 curto em loop**, com o próprio som, e a **mesma música continua** de um slide para o outro. Adaptado de um prompt de referência trazido pelo usuário (16/10/2026). Comando do motor: `vivo`.

## Formato

- Cada slide: 1080×1350 (4:5), 30 fps, H.264 yuv420p, áudio −14 LUFS. Um MP4 por slide, nunca emendados num vídeo só.
- Duração em **compassos inteiros a 120 BPM**: 2 compassos = 4 s, 3 = 6 s, 4 = 8 s.
- **Loop sem emenda**: o último quadro emenda no quadro 0. Todo efeito termina ou volta ao repouso antes do fim; **nenhum acerto nos últimos 0,8 s**.
- **Quadro 0 é um design pronto e legível sozinho**: é a capa do slide e o primeiro quadro depois do swipe.
- **Interface do Instagram**: o contador "1/5" fica no canto superior direito e o ícone de som no inferior direito (posições conforme o prompt de referência; conferir num post real). Margem de segurança de 72 px em todas as bordas e nada de texto nesses dois cantos.

## Contrato de render (o motor exige)

- O slide é um HTML com `window.VIVO = {bpm, compassos, sons}` e `window.seek(t)`: **função pura do tempo**. O motor pede quadros fora de ordem (portão de determinismo).
- Sem `setTimeout` nem `requestAnimationFrame`, sem estado de um quadro para o outro, ruído só com semente (`V.ruido`, `V.grao`), nunca `Math.random`.
- Sem framework de vídeo: HTML + `squad/modelos/vivo-base.js` + Playwright + ffmpeg. HyperFrames e Remotion servem só como referência de ideias de efeito.
- `vivo-base.js` traz: easing (`V.ease.sai/entra/entraSai/volta`), mola (`V.mola`), peso (`V.queda` com quiques e `V.squash`, que estica e achata com volume constante), ritmo (`V.pulso`, `V.naBatida`), repouso para o loop (`V.repousoFinal`), grão com semente e texto que entra por palavra.

## As três regras do movimento

1. **Suavidade**: nada se move linear; tudo acelera e freia.
2. **Peso**: o que cai estica na queda e achata no impacto; o volume nunca muda (mais largo = mais baixo).
3. **Ritmo**: 120 BPM, uma batida a cada 0,5 s. Todo acerto, virada e quique cai numa batida. A folha de contato tem **um quadro por batida** justamente para conferir isso a olho.

## Visual

- Proibido: texto em gradiente, neon, ciano, degradê linear de tela cheia, **tudo entrando só com fade**, brilho em interface, explosão genérica de partículas.
- Proibido texto na cor de destaque abaixo de 90 px (o motor checa com a `cor_destaque` do spec). Proibido logo de plataforma e @ dentro da arte.
- No máximo **uma cor principal + uma de destaque** por slide; uma fonte de título e uma de apoio.
- Texto é texto de verdade, desenhado pelo código, nítido. Nunca imagem de texto. Mínimo 30 px (o motor checa).
- **A cada 2 a 4 segundos algo novo acontece na tela.**

## Som

- Música e efeitos sintetizados pelo motor (trilha v2), a não ser que o usuário forneça um arquivo (`musica.arquivo`).
- Os acertos sonoros de cada slide são declarados em `VIVO.sons` em batidas (`{"batida": 1, "som": "impacto" | "whoosh" | "clique"}`) e caem na grade. O motor grava `audio/beats.json`.
- O motor compõe **uma trilha para o carrossel inteiro** e cada slide recebe os compassos seguintes: quem passa o dedo ouve uma música só.
- A emenda do loop é feita por construção: o fim de cada slide se mistura em 30 ms com a continuação real da música. O motor grava `audio/slideN-loop3x.wav` (o loop repetido 3 vezes) para **ouvir**; medir estalo automaticamente sob chimbal e sub-grave não é confiável.

## Fluxo (antes de mostrar qualquer coisa)

1. **Briefing de produção** (como todo criativo).
2. **BRIEF.md + STORYBOARD.md**: para cada slide, BPM, duração em compassos e **uma linha por batida** com o tempo, o que se mexe e o som. **Mostrar e esperar o OK do usuário antes de escrever código.**
3. Escrever os slides (`slideN.html`) e rodar `vivo` com `"somente_previa": true`: gera capas, folhas por batida e portões de texto e loop, sem vídeo (rápido).
4. **Olhar** cada folha: o acerto visual cai na batida do som? Algo novo a cada 2–4 s? Quadro 0 se sustenta sozinho?
5. Render completo (`vivo`), ouvir os `loop3x.wav`.
6. **Nota de 1 a 10** por slide em: gancho no quadro 0, leitura no celular, suavidade, peso, sincronia do som, loop sem emenda. Corrigir os 3 piores e repetir até **tudo ≥ 8**.
7. Mostrar o `preview.html` (slides lado a lado, em ordem, com som e botão "tocar em sequência") antes de publicar.

## Spec

```json
{"formato": "feed", "bpm": 120, "seed": 4, "cor_destaque": "#F5C518",
 "musica": {"estilo": "house"},
 "slides": [{"html": "conteudo/2026-10-16/vivo/slide1.html"}, {"html": "conteudo/2026-10-16/vivo/slide2.html"}],
 "saida": "conteudo/2026-10-16/vivo"}
```

Saída: `slideN.mp4`, `slideN-capa.png` (quadro 0), `slideN-contato.png` (um quadro por batida), `audio/beats.json`, `audio/slideN.wav`, `audio/slideN-loop3x.wav`, `preview.html`.

Portões por slide: `textos` (margem 72 px, cantos do Instagram, mínimo 30 px, destaque ≥ 90 px), `loop_imagem` (quadro em t = duração igual ao quadro 0), `sem_acerto_no_fim`, `determinismo`, `loop_som`, `arquivo` (resolução, yuv420p, duração exata, −16 a −12 LUFS).

## O que o teste do motor mostrou (16/10/2026)

- Os portões pegaram texto em cor de destaque com 44 px, texto no canto do contador, acerto sonoro em 3,75 s num slide de 4 s, loop de imagem que não fechava e um título que passava da margem quando pulsava.
- A folha por batida pegou o que nenhum portão pega: o impacto visual caía em 0,77 s e o som na batida de 0,5 s.
- 2 slides de 4 s renderizam em cerca de 30 s nesta máquina (quadros em JPEG).
