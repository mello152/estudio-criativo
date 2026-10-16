#!/usr/bin/env bash
# Prepara o estudio de conteudo no Mac ou no Linux para usar no Claude Code e no Gemini CLI.
# Rode dentro da pasta do estudio:  bash instalar.sh
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")" && pwd)"
cd "$RAIZ"

echo "==> 1/5 Python e ffmpeg"
PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "ERRO: instale o Python 3 (Mac: brew install python | Ubuntu: sudo apt install python3 python3-venv)" >&2
  exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then brew install ffmpeg || true
  elif command -v apt-get >/dev/null 2>&1; then sudo apt-get install -y ffmpeg || true
  fi
fi
command -v ffmpeg >/dev/null 2>&1 || echo "AVISO: sem ffmpeg os reels nao funcionam (artes, carrosseis e status funcionam)."

echo "==> 2/5 Ambiente Python do estudio (.venv)"
"$PY" -m venv .venv
VPY="$RAIZ/.venv/bin/python"
"$VPY" -m pip install -q --upgrade pip
"$VPY" -m pip install -q pillow numpy playwright
"$VPY" -m pip install -q pillow-heif || echo "pillow-heif nao instalado (so afeta fotos .heic)"
"$VPY" -m pip install -q google-genai || echo "google-genai nao instalado (so afeta Lyria, voz, Veo e analise pelo Gemini)"
"$VPY" -m playwright install chromium || echo "AVISO: Chromium nao instalado (so afeta a captura de sites)."

echo "==> 3/5 Configuracao do motor"
WORKERS=$("$VPY" -c "import os;print(max(1,min(4,(os.cpu_count() or 2)-1)))")
cat > squad/config.json <<EOF
{
  "python": "$VPY",
  "ffmpeg": "$(command -v ffmpeg || echo ffmpeg)",
  "ffprobe": "$(command -v ffprobe || echo ffprobe)",
  "workers": $WORKERS
}
EOF
[ -f .env ] || { cp .env.example .env; echo "Criei o .env. Para gerar imagens com IA, coloque sua GEMINI_API_KEY nele (opcional)."; }

echo "==> 4/5 Agentes e comandos do Claude Code e do Gemini CLI"
"$VPY" construir.py

echo "==> 5/5 Diagnostico"
"$VPY" squad/squad.py diagnostico

echo
echo "Pronto. Abra esta pasta no Claude Code (claude) ou no Gemini CLI (gemini) e digite /estudio."
echo "Os agentes usam: $VPY squad/squad.py ..."
