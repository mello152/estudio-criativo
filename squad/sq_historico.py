"""Historico de publicacoes do projeto (conteudo/historico.jsonl): ajuda a variar formato, receita e tema."""
import json
import os
import time

from sq_common import ErroSquad


def historico(p, base_dir="."):
    arq = os.path.join(base_dir, "conteudo", "historico.jsonl")
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    if p.get("registrar"):
        item = dict(p["registrar"])
        item.setdefault("data", time.strftime("%Y-%m-%d"))
        with open(arq, "a", encoding="utf-8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
        return {"ok": True, "registrado": item}
    itens = []
    if os.path.exists(arq):
        with open(arq, encoding="utf-8") as f:
            for l in f:
                l = l.strip()
                if l:
                    try:
                        itens.append(json.loads(l))
                    except json.JSONDecodeError:
                        pass
    n = int(p.get("ultimos", 14))
    ult = itens[-n:]
    contagem = {}
    for campo in ("formato", "receita", "pilar", "tema"):
        c = {}
        for it in ult:
            v = it.get(campo)
            if v:
                c[v] = c.get(v, 0) + 1
        contagem[campo] = c
    if not isinstance(n, int):
        raise ErroSquad("'ultimos' deve ser numero")
    return {"ok": True, "total": len(itens), "ultimos": ult, "contagem_recente": contagem,
            "dica": "Evite repetir a mesma receita/formato/tema dos ultimos dias."}
