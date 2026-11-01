#!/bin/bash
# Renderiza os videos (rodar de qualquer pasta). Uso: ./renderizar.sh [numeros dos videos]
cd "$(dirname "$0")/../../../.."
for n in ${@:-1 2 3 4 5 6}; do for f in celular computador; do
  python3 squad/squad.py reel --dir clientes/talk-farma --spec clientes/talk-farma/conteudo/2026-11-01/video$n-$f.json > clientes/talk-farma/conteudo/2026-11-01/log-video$n-$f.json 2>&1
  echo "video$n-$f feito"
done; done
