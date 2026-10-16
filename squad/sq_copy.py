"""Comando `copy`: passa o linter anti-texto-de-IA (PT-BR) em todo texto de uma peça.

Usa ferramentas/antigenerico.py (MIT, Felipe Borges, pipeline-de-sites/super-copy). Ele é SUBTRATIVO: caça tiques
de IA ("incrível", "jornada", "não é só X, é Y", travessões em série, regra de três de qualidades) e números de
prova suspeitos ("+500 clientes", "nota 4,9"). Não substitui o crítico: frase vaga sem tique ("cabe a bagagem da
família") passa aqui e é o crítico que pega.

Entrada (uma ou mais):
  {"arquivos": ["conteudo/.../carrossel.json", "conteudo/.../legendas.md", "conteudo/.../slide1.html"]}
  {"texto": "linha avulsa"}
Saída: nota 0-5 por arquivo (5 = limpo) e cada achado com o trecho.
"""
import json
import os
import re

from ferramentas.antigenerico import auditar, texto_markdown, texto_visivel

CHAVES_TEXTO = {"texto", "titulo", "subtitulo", "gancho", "frases", "itens", "etiqueta", "botao", "contato",
                "legenda", "cta", "pergunta", "opcoes", "rotulo", "selo", "destaque", "sub", "nome", "l", "linhas"}


def _strings(obj, chave=None):
    if isinstance(obj, str):
        if chave is None or chave in CHAVES_TEXTO:
            yield re.sub(r"\*([^*]+)\*", r"\1", obj)
    elif isinstance(obj, list):
        for x in obj:
            yield from _strings(x, chave)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("imagem", "imagens", "fotos", "saida", "html", "marca", "arquivo", "logo", "fonte"):
                continue
            yield from _strings(v, k if isinstance(v, (str, list)) else None)


def _nota(hits):
    return max(0, 5 - len([k for k, v in hits.items() if v]))


def _texto_de(caminho):
    with open(caminho, encoding="utf-8") as f:
        bruto = f.read()
    if caminho.endswith(".json"):
        return "\n".join(_strings(json.loads(bruto)))
    if caminho.endswith((".html", ".htm")):
        return texto_visivel(bruto)
    return texto_markdown(bruto)


def copy_cmd(p, base_dir="."):
    alvos = []
    if p.get("texto"):
        alvos.append(("texto", p["texto"]))
    for a in p.get("arquivos", []):
        cam = a if os.path.isabs(a) else os.path.join(base_dir, a)
        alvos.append((a, _texto_de(cam)))
    res = []
    for nome, txt in alvos:
        h = auditar(txt)
        res.append({"onde": nome, "nota": f"{_nota(h)}/5", "limpo": _nota(h) == 5,
                    "achados": {k: v for k, v in h.items() if v}})
    return {"ok": all(r["limpo"] for r in res), "resultados": res,
            "lembrete": "Linter de tiques de IA. Frase vaga sem tique passa aqui: o crítico continua obrigatório."}
