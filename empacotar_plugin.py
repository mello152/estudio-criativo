#!/usr/bin/env python3
"""Monta o PLUGIN do Claude Code "estudio-criativo" para usar o estúdio dentro de qualquer projeto.

Saída: plugin/estudio-criativo/  (versionada no git: o marketplace deste repositório aponta para ela)

  plugin/estudio-criativo/
    .claude-plugin/plugin.json     manifesto ("skills": ["."] faz o SKILL.md da raiz virar a skill principal)
    SKILL.md                       skill principal (o fluxo completo do estúdio)
    scripts/                       o motor (squad.py e módulos, fontes, modelos, ferramentas)
    references/                    repertório, referência, guias, briefing de produção, papéis, exemplos
    skills/<comando>/SKILL.md      os comandos: /estudio-criativo:reel, :carrossel, :vivo, :status...
    agents/<papel>.md              a squad: pesquisador, redator, diretor-de-arte, produtor, critico

Instalar num projeto (uma vez por máquina):
  claude plugin marketplace add mello152/estudio-criativo
  claude plugin install estudio-criativo@estudio-criativo

Rode sempre depois de mudar nucleo/ ou squad/:   python empacotar_plugin.py
"""
import json
import os
import re
import shutil

from construir import PAPEIS, frontmatter, so_plataforma, yaml_str
from empacotar_skill import montar as montar_skill

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, "plugin", "estudio-criativo")
VERSAO = "4.1.0"
R = "${CLAUDE_PLUGIN_ROOT}"

DOCS_MOTOR = ("REPERTORIO-CRIATIVO", "REFERENCIA", "GUIA-MOTION-GRAPHICS", "CINEMA", "DIRECAO-CINEMA-IA",
              "BRIEFING-DE-PRODUCAO", "CARROSSEL-VIVO", "LOOP-DE-QUALIDADE")


def caminhos_plugin(texto):
    """Troca os caminhos do repositório (squad/...) pelos do plugin instalado."""
    texto = re.sub(r"python3? squad/squad\.py", f'python3 "{R}/scripts/squad.py"', texto)
    texto = texto.replace("`squad/squad.py`", f"`{R}/scripts/squad.py`")
    for d in DOCS_MOTOR:
        texto = texto.replace(f"squad/{d}.md", f"{R}/references/{d}.md")
    texto = texto.replace("squad/modelos/", f"{R}/scripts/modelos/")
    texto = texto.replace("`squad/`", f"`{R}/scripts/`")
    return texto


PREAMBULO_PAPEL = f"""> Você é um subagente da squad do estúdio criativo (plugin). O motor fica em `{R}/scripts/squad.py` e os guias em
> `{R}/references/`. A pasta de trabalho do estúdio (`ESTUDIO_DIR`) e o cliente quem informa é o Estrategista; cada
> marca fica em `<ESTUDIO_DIR>/clientes/<cliente>/`. Quando este texto citar `BRIEFING.md`, `marca/`, `entrada/` ou
> `conteudo/`, entenda `<ESTUDIO_DIR>/clientes/<cliente>/...`. Rode o motor como
> `ESTUDIO_DIR=<pasta> python3 "{R}/scripts/squad.py" <comando> --dir <ESTUDIO_DIR>/clientes/<cliente> --spec <arquivo.json>`.
> Você não vê a conversa com o usuário: trabalhe com o que o Estrategista mandou e diga o que faltou. Nunca apague
> arquivos do usuário.

"""

PREAMBULO_COMANDO = ("Use a skill **estudio-criativo** (o fluxo completo do estúdio: ambiente, modo projeto, briefing de "
                     "produção obrigatório, papéis da squad, regras e entrega). Antes de tudo, siga o começo de todo "
                     "trabalho dela.\n\n")


def escrever(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(conteudo)


def montar():
    montar_skill()  # dist/estudio-criativo: SKILL.md + scripts/ + references/
    shutil.rmtree(SAIDA, ignore_errors=True)
    shutil.copytree(os.path.join(RAIZ, "dist", "estudio-criativo"), SAIDA)

    escrever(os.path.join(SAIDA, ".claude-plugin", "plugin.json"), json.dumps({
        "name": "estudio-criativo",
        "description": "Estúdio de conteúdo para redes sociais em português: briefing de produção, copy com crítica e "
                       "nota, carrossel, post, story, Status do WhatsApp, reels e carrossel vivo prontos (PNG, PDF, "
                       "MP4) com trilha própria, Gemini (Lyria, voz, Veo) e portões de qualidade.",
        "version": VERSAO,
        "author": {"name": "André Mello"},
        "repository": "https://github.com/mello152/estudio-criativo",
        "keywords": ["marketing", "social media", "instagram", "reels", "carrossel", "whatsapp", "pt-br"],
        "skills": ["."],
    }, ensure_ascii=False, indent=2) + "\n")

    # comandos -> skills chamadas pelo usuário (/estudio-criativo:<nome>)
    pasta_cmd = os.path.join(RAIZ, "nucleo", "comandos")
    comandos = []
    for arq in sorted(os.listdir(pasta_cmd)):
        if not arq.endswith(".md"):
            continue
        nome = arq[:-3]
        with open(os.path.join(pasta_cmd, arq), encoding="utf-8") as f:
            meta, corpo = frontmatter(f.read())
        corpo = so_plataforma(corpo, "claude").replace("{{pedido}}", "$ARGUMENTS")
        corpo = caminhos_plugin(PREAMBULO_COMANDO + corpo)
        fm = [f"name: {nome}", f"description: {yaml_str(meta.get('description', nome))}",
              "disable-model-invocation: true", 'argument-hint: "[pedido curto]"']
        escrever(os.path.join(SAIDA, "skills", nome, "SKILL.md"), "---\n" + "\n".join(fm) + "\n---\n\n" + corpo)
        comandos.append(nome)

    # papéis -> agentes
    for papel, meta in PAPEIS.items():
        with open(os.path.join(RAIZ, "nucleo", "papeis", f"{papel}.md"), encoding="utf-8") as f:
            corpo = caminhos_plugin(so_plataforma(f.read(), "claude"))
        fm = [f"name: {papel}", f"description: {yaml_str(meta['descricao'].replace('python squad/squad.py', 'o motor do estudio'))}",
              f"tools: {meta['claude_tools']}", "model: inherit"]
        escrever(os.path.join(SAIDA, "agents", f"{papel}.md"), "---\n" + "\n".join(fm) + "\n---\n\n" + PREAMBULO_PAPEL + corpo)

    # skill principal: caminhos e nome
    sk = os.path.join(SAIDA, "SKILL.md")
    with open(sk, encoding="utf-8") as f:
        s = f.read()
    s = s.replace("Esta pasta (onde está este arquivo) é a `SKILL_DIR` (no plugin do Claude Code, é a raiz do plugin).",
                  f"A `SKILL_DIR` é `{R}` (a raiz deste plugin).")
    s += ("\n## 7. Comandos do plugin\n\nO usuário também pode chamar direto: " +
          ", ".join(f"`/estudio-criativo:{c}`" for c in comandos) +
          ". Os subagentes da squad são `estudio-criativo:pesquisador`, `:redator`, `:diretor-de-arte`, `:produtor` "
          "e `:critico`.\n")
    escrever(sk, s)

    # o plugin não leva o zip nem arquivos de sistema
    for lixo in ("__pycache__",):
        for dp, dns, _ in os.walk(SAIDA):
            if lixo in dns:
                shutil.rmtree(os.path.join(dp, lixo))
    return SAIDA, comandos


def marketplace():
    escrever(os.path.join(RAIZ, ".claude-plugin", "marketplace.json"), json.dumps({
        "name": "estudio-criativo",
        "description": "Estúdio criativo de André Mello para o Claude Code",
        "owner": {"name": "André Mello"},
        "plugins": [{
            "name": "estudio-criativo",
            "source": "./plugin/estudio-criativo",
            "description": "Criativos prontos para redes sociais (carrossel, reels, story, Status, carrossel vivo) "
                           "com briefing, crítica com nota e motor próprio.",
        }],
    }, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    pasta, cmds = montar()
    marketplace()
    print(f"Plugin pronto em {os.path.relpath(pasta, RAIZ)} com {len(cmds)} comandos e {len(PAPEIS)} agentes.")
