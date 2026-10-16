# Extensões e recursos do Gemini para o estúdio

Atualizado em 16/10/2026. Instale no computador onde o Gemini CLI roda.

| O quê | Para quê | Instalação | Observação |
|---|---|---|---|
| **Nano Banana** (`gemini-cli-extensions/nanobanana`, Apache-2.0) | `/generate`, `/edit`, `/pattern` (texturas de fundo), `/story` (sequência de imagens), `/icon`, `/diagram` | `gemini extensions install https://github.com/gemini-cli-extensions/nanobanana` | usa `NANOBANANA_API_KEY` (a mesma chave do AI Studio). Modelo padrão: `gemini-3.1-flash-image-preview`. Só fundo e ilustração; produto é foto real. |
| **HyperFrames** (`heygen-com/hyperframes`, Apache-2.0) | reel em HTML com catálogo de transições, luz, grão, câmera e o fluxo `music-to-video` | o repositório tem `gemini-extension.json`; ver o guia de plugins dele | Node 22+. Ver `squad/CINEMA.md`. |
| **GenMedia MCP** (`GoogleCloudPlatform/vertex-ai-creative-studio`, Apache-2.0) | Imagen/Nano Banana, Veo, Lyria, TTS e AVTool (ffmpeg) por MCP | instalador no README de `experiments/mcp-genmedia` | exige projeto no Google Cloud (Vertex) e bucket; só vale se você já usa Google Cloud. |
| **Motor do estúdio** (`python squad/squad.py gemini ...`) | `musica` (Lyria), `voz` (TTS), `video` (Veo, só fundo), `analisar` (Gemini 4 Argon) | `pip install google-genai` + `GEMINI_API_KEY` no `.env` | é o caminho principal: funciona no Claude Code, no Gemini CLI e no OpenCode. |

## No app do Gemini (sem programar)

- **Gemini 4 Argon**: 2ª opinião da copy e decupagem de reels de referência (cole o vídeo e peça gancho, cortes, uso da música e por que funciona).
- **Criar imagem (Nano Banana)**: fundos e texturas sem texto, 9:16 ou 4:5.
- **Música (Lyria)**: peça sempre "instrumental, sem voz", com BPM, clima e onde fica o ponto alto ("drop aos 6 segundos"). Baixe e use no motor com `"musica": {"fonte": "arquivo", "arquivo": "..."}`.
