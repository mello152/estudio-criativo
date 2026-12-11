#!/usr/bin/env python3
"""Monta a Skill "estudio-criativo" para o Claude chat / Cowork a partir deste repositorio.

Saida: dist/estudio-criativo/ (pasta da skill) e dist/estudio-criativo.zip (para enviar em
Configuracoes > Capacidades > Skills, ou na pasta de skills do Cowork) e dist/estudio-criativo-contexto.md.

  python empacotar_skill.py
"""
import os
import shutil
import zipfile

RAIZ = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(RAIZ, "dist")
NOME = "estudio-criativo"


def copiar_motor(destino):
    origem = os.path.join(RAIZ, "squad")
    os.makedirs(destino, exist_ok=True)
    for item in os.listdir(origem):
        if item in ("__pycache__", "config.json") or item.endswith((".md", ".pyc")):
            continue
        a = os.path.join(origem, item)
        if os.path.isdir(a):
            shutil.copytree(a, os.path.join(destino, item), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(a, destino)
    # modelo de cliente embutido (a skill e somente-leitura; os clientes vao para ESTUDIO_DIR)
    shutil.copytree(os.path.join(RAIZ, "clientes", "_modelo"), os.path.join(destino, "modelo-cliente"))


def montar():
    skill = os.path.join(DIST, NOME)
    shutil.rmtree(skill, ignore_errors=True)
    os.makedirs(skill)
    shutil.copy2(os.path.join(RAIZ, "nucleo", "skill", "SKILL.md"), skill)
    copiar_motor(os.path.join(skill, "scripts"))
    refs = os.path.join(skill, "references")
    os.makedirs(os.path.join(refs, "papeis"))
    for doc in ("REPERTORIO-CRIATIVO.md", "REFERENCIA.md", "GUIA-MOTION-GRAPHICS.md", "CINEMA.md", "DIRECAO-CINEMA-IA.md",
                "BRIEFING-DE-PRODUCAO.md", "CARROSSEL-VIVO.md", "LOOP-DE-QUALIDADE.md"):
        shutil.copy2(os.path.join(RAIZ, "squad", doc), refs)
    shutil.copy2(os.path.join(RAIZ, "nucleo", "skill", "historico-do-projeto.md"), refs)
    shutil.copytree(os.path.join(RAIZ, "nucleo", "exemplos"), os.path.join(refs, "exemplos"))
    for p in os.listdir(os.path.join(RAIZ, "nucleo", "papeis")):
        shutil.copy2(os.path.join(RAIZ, "nucleo", "papeis", p), os.path.join(refs, "papeis", p))

    zp = os.path.join(DIST, f"{NOME}.zip")
    if os.path.exists(zp):
        os.remove(zp)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, _, arqs in os.walk(skill):
            for a in arqs:
                cam = os.path.join(dp, a)
                z.write(cam, os.path.relpath(cam, DIST))  # o zip contem a pasta estudio-criativo/
    shutil.copy2(os.path.join(RAIZ, "nucleo", "skill", "historico-do-projeto.md"),
                 os.path.join(DIST, f"{NOME}-contexto.md"))
    return zp


if __name__ == "__main__":
    zp = montar()
    print(f"Skill pronta: {zp} ({os.path.getsize(zp) // 1024} KB)")
