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
- Sem framework de vídeo: HTML + `vivo-base.js` + Playwright + ffmpeg. **Copie** `squad/modelos/vivo-base.js` (no plugin: `scripts/modelos/vivo-base.js`) para a pasta dos slides e inclua com `<script src="vivo-base.js"></script>`: assim funciona igual no repositório, na skill e dentro de qualquer projeto. HyperFrames e Remotion servem só como referência de ideias de efeito.
- **Slide de foto real (carro, imóvel, produto, loja):** copie também `squad/modelos/vivo-foto.js` e as fontes Poppins. Ele monta o slide inteiro a partir de uma config: câmera por quadros-chave, soco de câmera, placas desfocadas que acompanham o zoom, marcadores que carimbam na batida (largura medida de verdade, presos à margem e longe do contador), traço de luz de transição e rodapé "arrasta pro lado →". Lições do Fastback: título em 100 px ancorado a 200 px da base (abaixo disso o ícone de som corta), foto ocupando 1000 px de altura (sobra escura embaixo parece inacabada), grão sorteado pelo número do quadro módulo o total (senão o portão de loop falha) e, para mostrar espaço, suba a câmera em vez de dar zoom no escuro.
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

## Do estático ao vivo

- Quando o pacote tem os dois, **o estático vem primeiro** e é aprovado; o quadro 0 de cada vídeo é exatamente o PNG aprovado (`"estatico": "...png"` no slide: o motor exige diferença zero).
- **A ordem de leitura vira a ordem do movimento**: o olho já tem um caminho no slide parado (número → nome → apoio → cartão → CTA); o vivo percorre esse caminho na grade, uma coisa por batida. É isso que faz o movimento servir à ideia em vez de enfeitar.
- **Entradas que funcionam**: carimbo (escala com peso, achata no pouso), deslize com easing, máscara (o texto sobe de dentro de um recorte), fio que se desenha, letra por letra quando a ideia é "queimar", "digitar", "carimbar". Nunca só fade.
- **Entre slides (linha de montagem)**: no fim do slide N algo sai pela borda direita e no começo do N+1 entra pela esquerda. Funciona com loop porque, no quadro 0 e no último, o objeto está **fora da tela** dos dois lados. Declare um whoosh nessa batida.
- **Pelo menos 3 coisas se movendo ao mesmo tempo** em slide de impacto (fundo, meio, frente em velocidades diferentes = parallax), mas cada uma com função. Pergunta final: "o movimento serve à ideia do slide ou é enfeite?". Enfeite sai.

## Armadilhas (cada uma custou uma rodada em quem já fez)

Lições do criador-de-carrosseis-simples (Felipe Borges), conferidas e aplicadas aqui:
1. **Nunca `will-change: transform`**: o Chrome reaproveita a textura numa escala antiga e o texto borra.
2. Chrome com `--disable-gpu --force-color-profile=srgb` (o motor já usa): renders idênticos entre rodadas.
3. Achatamento no pouso de uma palavra ao lado de outra: achate para um lado só (`transform-origin` no canto), com metade da força, ou come o espaço entre as palavras.
4. O loop não fecha se algo ainda "respira" no último quadro: toda respiração termina antes do fim (`V.repousoFinal`).
5. Por `file://`, `fetch` de JSON não funciona: dados vão dentro do HTML (ou sirva a pasta por HTTP).
6. Som abafado no celular: o motor masteriza para celular (grave perto de 25–40% da energia, harmônicos do baixo acima de 120 Hz, agudo contido). Antes desta correção, nossas trilhas tinham 66–91% da energia abaixo de 120 Hz.

## O que o teste do motor mostrou (16/10/2026)

- Os portões pegaram texto em cor de destaque com 44 px, texto no canto do contador, acerto sonoro em 3,75 s num slide de 4 s, loop de imagem que não fechava e um título que passava da margem quando pulsava.
- A folha por batida pegou o que nenhum portão pega: o impacto visual caía em 0,77 s e o som na batida de 0,5 s.
- 2 slides de 4 s renderizam em cerca de 30 s nesta máquina (quadros em JPEG).
- Portões novos: `quadro0_igual_estatico` e `algo_novo_a_cada_4s` (medido com o `ritmo`).
