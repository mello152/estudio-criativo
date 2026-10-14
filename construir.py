#!/usr/bin/env python3
"""Gera os arquivos do Claude Code e do Gemini CLI a partir da fonte unica em nucleo/.

  nucleo/ORQUESTRADOR.md   -> CLAUDE.md e GEMINI.md (instrucoes da sessao principal)
  nucleo/papeis/*.md       -> .claude/agents/*.md e .gemini/agents/*.md (subagentes)
  nucleo/comandos/*.md     -> .claude/commands/*.md e .gemini/commands/*.toml (comandos com /)

Edite sempre o nucleo/ e rode:  python construir.py
Trechos so de uma plataforma ficam entre <!-- so:claude --> ... <!-- /so --> ou <!-- so:gemini --> ... <!-- /so -->.
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
NUCLEO = os.path.join(RAIZ, "nucleo")

AVISO = "<!-- Gerado por construir.py a partir de nucleo/. Edite o nucleo/ e rode: python construir.py -->\n"

PAPEIS = {
    "pesquisador": {
        "descricao": "Pesquisador de tendencias e referencias. Busca na internet o que esta funcionando agora no "
                     "nicho (formatos, ganchos, estetica, concorrentes, datas), analisa links e prints de referencia "
                     "do usuario e devolve um dossie curto com fontes, sem copiar ninguem.",
        "claude_tools": "WebSearch, WebFetch, Read, Glob, Grep",
    },
    "redator": {
        "descricao": "Redator (copywriter) da squad. Escreve ganchos, textos de carrossel, roteiros de reels, "
                     "stories, status do WhatsApp e legendas por plataforma a partir do briefing do estrategista.",
        "claude_tools": "Read, Glob, Grep",
    },
    "diretor-de-arte": {
        "descricao": "Diretor de arte da squad. Transforma briefing e texto em direcao visual executavel pelo motor "
                     "(tipo de slide, receita de reel, estilo), analisa fotos da marca e fotos de referencia e "
                     "escreve a ficha de estilo e prompts de imagem.",
        "claude_tools": "Read, Glob, Grep",
    },
    "produtor": {
        "descricao": "Produtor de midia da squad. Roda o motor (python squad/squad.py): analisa fotos, captura sites, "
                     "gera imagens, renderiza carrossel, post, story, status e reels, roda os portoes de qualidade e "
                     "confere as folhas de contato.",
        "claude_tools": "Bash, Read, Write, Edit, Glob, Grep",
    },
    "critico": {
        "descricao": "Critico e editor-chefe da squad. Avalia texto, direcao e os arquivos prontos com notas, "
                     "advogado do diabo e checagem de riscos (promessa enganosa, dado inventado, direitos, "
                     "originalidade) e devolve APROVADO, REVISAR ou REPROVAR com mudancas priorizadas.",
        "claude_tools": "Read, Glob, Grep",
    },
}

PREAMBULO_PAPEL = """> Você é um subagente da squad de conteúdo deste estúdio. A pasta de trabalho é a raiz do estúdio; cada marca fica em
> `clientes/<cliente>/` (o Estrategista diz qual). Quando este texto citar `BRIEFING.md`, `marca/`, `entrada/` ou
> `conteudo/`, entenda `clientes/<cliente>/BRIEFING.md` etc. Documentos do motor: `squad/REFERENCIA.md`,
> `squad/REPERTORIO-CRIATIVO.md` e `squad/GUIA-MOTION-GRAPHICS.md`. Você não vê a conversa com o usuário: trabalhe com
> o que o Estrategista mandou e diga o que faltou. Nunca apague arquivos do usuário.

"""

PREAMBULO_COMANDO = ("Antes de tudo, siga o \"Começo de todo trabalho\" do estúdio (cliente → `estado` → o que veio "
                     "na mensagem → pacote e peças, se ainda não estiverem claros).\n\n")


def so_plataforma(texto, plataforma):
    outra = "gemini" if plataforma == "claude" else "claude"
    texto = re.sub(rf"<!-- so:{outra} -->.*?<!-- /so -->", "", texto, flags=re.S)
    return re.sub(rf"<!-- so:{plataforma} -->(.*?)<!-- /so -->", r"\1", texto, flags=re.S)


def frontmatter(texto):
    m = re.match(r"\A---\n(.*?)\n---\n\n?(.*)\Z", texto, re.S)
    if not m:
        return {}, texto
    meta = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2)


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)  # string JSON e valida em YAML


def escrever(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(conteudo)


def construir():
    gerados = []
    with open(os.path.join(NUCLEO, "ORQUESTRADOR.md"), encoding="utf-8") as f:
        orq = f.read()
    for plat, nome in (("claude", "CLAUDE.md"), ("gemini", "GEMINI.md")):
        escrever(os.path.join(RAIZ, nome), AVISO + so_plataforma(orq, plat))
        gerados.append(nome)

    for papel, meta in PAPEIS.items():
        with open(os.path.join(NUCLEO, "papeis", f"{papel}.md"), encoding="utf-8") as f:
            corpo = f.read()
        for plat in ("claude", "gemini"):
            texto = PREAMBULO_PAPEL + so_plataforma(corpo, plat)
            fm = [f"name: {papel}", f"description: {yaml_str(meta['descricao'])}"]
            if plat == "claude":
                fm += [f"tools: {meta['claude_tools']}", "model: inherit"]
            else:
                # sem lista de ferramentas: herda as da sessao (os nomes variam entre versoes do Gemini CLI)
                fm += ["max_turns: 40"]
            destino = os.path.join(RAIZ, f".{plat}", "agents", f"{papel}.md")
            escrever(destino, "---\n" + "\n".join(fm) + "\n---\n\n" + texto)
            gerados.append(os.path.relpath(destino, RAIZ))

    pasta_cmd = os.path.join(NUCLEO, "comandos")
    for arq in sorted(os.listdir(pasta_cmd)):
        if not arq.endswith(".md"):
            continue
        nome = arq[:-3]
        with open(os.path.join(pasta_cmd, arq), encoding="utf-8") as f:
            meta, corpo = frontmatter(f.read())
        corpo = corpo.strip() + "\n"
        if nome != "estudio":
            corpo = PREAMBULO_COMANDO + corpo
        # Claude Code
        fm = [f"description: {yaml_str(meta.get('description', nome))}"]
        if meta.get("argument-hint"):
            fm.append(f"argument-hint: {yaml_str(meta['argument-hint'])}")
        c = so_plataforma(corpo, "claude").replace("{{pedido}}", "$ARGUMENTS")
        escrever(os.path.join(RAIZ, ".claude", "commands", arq), "---\n" + "\n".join(fm) + "\n---\n\n" + c)
        # Gemini CLI (TOML; string literal multilinha nao aceita ''')
        g = so_plataforma(corpo, "gemini").replace("{{pedido}}", "{{args}}")
        if "'''" in g:
            sys.exit(f"comando {arq}: o texto nao pode conter ''' (limite do TOML)")
        toml = (f"description = {json.dumps(meta.get('description', nome), ensure_ascii=False)}\n"
                f"prompt = '''\n{g}'''\n")
        escrever(os.path.join(RAIZ, ".gemini", "commands", f"{nome}.toml"), toml)
        gerados += [f".claude/commands/{arq}", f".gemini/commands/{nome}.toml"]

    # permissoes do Claude Code: motor e pesquisa liberados sem perguntar a cada vez
    cfg = {
        "permissions": {
            "allow": [
                "Bash(python squad/squad.py:*)", "Bash(python3 squad/squad.py:*)", "Bash(py squad/squad.py:*)",
                "Bash(py -3 squad/squad.py:*)", "WebSearch", "WebFetch",
                "Read(./**)", "Edit(./clientes/**)", "Write(./clientes/**)",
            ],
            "deny": ["Read(./.env)"],
        }
    }
    escrever(os.path.join(RAIZ, ".claude", "settings.json"), json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    gerados.append(".claude/settings.json")
    return gerados


if __name__ == "__main__":
    g = construir()
    print(f"{len(g)} arquivos gerados para Claude Code e Gemini CLI.")
