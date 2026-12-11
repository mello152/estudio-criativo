# Direção de Cinema, Prompts 8 Blocos e Color Grading (IA)

Este guia consolida a metodologia prática de produção audiovisual com IA para anúncios, filmes curtos, stories e reels no Estúdio Criativo (comando `cinema`, módulo `sq_cinema.py` e LUTs em `sq_luts.py`).

## 1. Prompt de Cinema em 8 Blocos

Sempre que dirigir uma cena para **Veo 3**, **Seedance 2.0**, **Kling O1/2.5** ou **Flux / Nano Banana**, estruture o prompt em inglês cinematográfico (mantendo apenas eventuais falas em PT-BR entre aspas):

1. **Sujeito**: quem ou o quê protagoniza o plano, idade/textura/roupa ou materialidade do produto (lembrete: produto real do cliente sempre entra por foto real, nunca inventado).
2. **Contexto / Cenário**: local, hora do dia, atmosfera, elementos de primeiro plano e fundo.
3. **Ação física**: verbo concreto e contínuo que acontece durante a duração do take.
4. **Enquadramento e Movimento de Câmera**: `Eye-level`, `Low angle`, `Close-up íntimo`, `Over-the-shoulder`, `Plano aberto`, `POV` combinados com `Dolly In`, `Dolly Out`, `Orbit`, `Tracking`, `Plano Sequência`, `Estático` ou `Handheld`.
5. **Ótica e Câmera**: sensor (`ARRI ALEXA 35`, `IMAX MK IV 65mm`, `Sony VENICE`, `RED V-RAPTOR`, `Canon C500 Mark II`, `Smartphone POV`), distância focal (`14mm FPV`, `24mm`, `35mm`, `50mm`, `85mm`, `Anamórfica`, `Macro`) e abertura (`f/1.4`, `f/2.0`, `f/2.8`, `f/5.6`).
6. **Iluminação e Estilo**: `Golden Hour`, `Blue Hour`, `Chiaroscuro`, `Split Cool/Warm`, `Volumetric`, `Estúdio Softbox` + estética (`Cinematográfico`, `Comercial Premium`, `UGC Orgânico`, `Editorial Moda`, `Documentário`, `Animação 3D`) e proporção (`9:16`, `16:9`, `4:5`, `1:1`).
7. **Diálogo / Segurança de Texto**: quando houver fala, `Dialogue: character speaks clearly in Brazilian Portuguese: "..." Natural lip sync, no subtitles, no text overlays, no watermark.` Sem fala: `No dialogue, no subtitles, no text overlays, no glitch effects.`
8. **Ambiência e Foley**: `Ambient audio: ...` explícito (vento, louça, passos, vapor) evitando ruído ou música aleatória.

## 2. Quatro Modos do Comando `cinema`

- `cinema_shot`: monta 1 cena completa (prompt Veo 3, prompt Start Frame e prompt Kling Image-to-Video).
- `storyboard_10`: arco completo em 10 painéis (**1–2 Mundo -> 3–4 Personagem/Produto -> 5–7 Tensão -> 8–9 Clímax -> 10 Fecho**) com alternância obrigatória de plano/ângulo entre painéis consecutivos.
- `seedance_json`: roteiro estruturado em JSON com timestamps (`0s-3s`, `3s-6s`, ...) para Seedance 2.0 e Veo 3 multi-shot.
- `kling_sequencia`: plano-sequência **Start Frame + End Frame** gerando o prompt inicial, o prompt final com mesma luz/paleta e o prompt contínuo de transição sem cortes.

## 3. Regra de Produção com Custo Zero vs Vídeo Pago

- **`cinema` (direção/roteiro/JSON)** usa texto (`gemini-3.5-flash-lite` ou gerador estruturado local): funciona no Free Tier sem custo.
- **Imagens estáticas / Start Frames (`imagem`)**: suporta `gemini` com fallback automático para `cloudflare` (`@cf/black-forest-labs/flux-1-schnell`) e geração em lote paralelo via `"lote": [...]`.
- **Reels e Artes (`reel` e `arte`) com Color Grading 3D LUT**: passe `"lut"` (e opcional `"lut_forca": 0.72` em `arte`) usando qualquer um dos 8 `.cube` originais em `squad/luts/`:
  `cinema_quente`, `filme_35mm`, `noturno_neon`, `editorial_luxo`, `fresh_natural`, `varejo_vibrante`, `golden_hour`, `pb_cinema`.
