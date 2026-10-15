"""Organizacao do estudio: clientes, estado de cada cliente (o que chegou em entrada/) e novo cliente.

Estrutura (a pasta-raiz e a que voce abre no Claude Code ou no Gemini CLI):
  estudio/
    squad/                 motor
    clientes/_modelo/      modelo copiado para cada cliente novo
    clientes/<cliente>/
      BRIEFING.md          quem e a marca (o que vende, publico, tom, provas, proibicoes)
      marca/marca.json     cores, fontes, logo
      entrada/fotos/       fotos da marca para usar nas pecas
      entrada/referencias/ prints e fotos de referencia (estilo que voce gosta) - nunca publicadas
      entrada/links.txt    sites, perfis e repositorios (um por linha)
      conteudo/            tudo que a squad gera
"""
import json
import os
import re
import shutil
import time
import unicodedata

from sq_common import AQUI, ErroSquad

# ESTUDIO_DIR: pasta de trabalho gravavel (usada quando o motor roda de dentro de uma Skill somente-leitura)
RAIZ = os.path.abspath(os.environ.get("ESTUDIO_DIR") or os.path.dirname(AQUI))
CLIENTES = os.path.join(RAIZ, "clientes")


def _modelo():
    """Modelo de cliente: o do estudio, ou o que vem junto do motor (Skill)."""
    for cand in (os.path.join(CLIENTES, "_modelo"), os.path.join(AQUI, "modelo-cliente"),
                 os.path.join(os.path.dirname(AQUI), "clientes", "_modelo")):
        if os.path.isdir(cand):
            return cand
    raise ErroSquad("modelo de cliente nao encontrado (clientes/_modelo)")
IMAGENS = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif")
VIDEOS = (".mp4", ".mov", ".m4v", ".webm")


def _slug(nome):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def listar_clientes(p=None, base_dir=None):
    if not os.path.isdir(CLIENTES):
        return {"ok": True, "clientes": [], "dica": "Crie o primeiro com: novo_cliente {\"nome\": \"Minha Marca\"}"}
    itens = []
    for d in sorted(os.listdir(CLIENTES)):
        cam = os.path.join(CLIENTES, d)
        if d.startswith(("_", ".")) or not os.path.isdir(cam):
            continue
        itens.append({"cliente": d, "pasta": os.path.relpath(cam, RAIZ)})
    return {"ok": True, "clientes": itens,
            "dica": "Passe --dir clientes/<cliente> nos outros comandos." if itens else
                    "Nenhum cliente ainda. Crie com: novo_cliente {\"nome\": \"Minha Marca\"}"}


def novo_cliente(p, base_dir=None):
    nome = (p.get("nome") or "").strip()
    if not nome:
        raise ErroSquad("informe 'nome'")
    slug = p.get("pasta") or _slug(nome)
    destino = os.path.join(CLIENTES, slug)
    if os.path.exists(destino):
        raise ErroSquad(f"o cliente ja existe: clientes/{slug}")
    os.makedirs(CLIENTES, exist_ok=True)
    shutil.copytree(_modelo(), destino)
    mj = os.path.join(destino, "marca", "marca.json")
    with open(mj, encoding="utf-8") as f:
        marca = json.load(f)
    marca["nome"] = nome
    for k in ("handle", "site", "contato"):
        if p.get(k):
            marca[k] = p[k]
    with open(mj, "w", encoding="utf-8") as f:
        json.dump(marca, f, ensure_ascii=False, indent=2)
    return {"ok": True, "pasta": os.path.relpath(destino, RAIZ),
            "proximo_passo": "Preencha BRIEFING.md (ou responda as perguntas da squad), coloque o logo em "
                             "marca/logo.png, fotos em entrada/fotos e referencias em entrada/referencias."}


def _arquivos(pasta, exts):
    if not os.path.isdir(pasta):
        return []
    out = []
    for dp, _, arqs in os.walk(pasta):
        for a in sorted(arqs):
            if a.lower().endswith(exts):
                out.append(os.path.join(dp, a))
    return out


def _briefing_vazio(caminho):
    """Conta os campos do BRIEFING.md ainda vazios (linhas '- Campo:' sem nada depois)."""
    if not os.path.exists(caminho):
        return None, []
    vazios, total = [], 0
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            m = re.match(r"^- ([^:]{2,60}):\s*(.*)$", linha.strip())
            if m:
                total += 1
                resto = re.sub(r"\(.*?\)", "", m.group(2)).strip()
                if not resto:
                    vazios.append(m.group(1))
    return total, vazios


def estado(p, base_dir="."):
    """Tudo que a squad precisa saber antes de comecar: o que chegou, o que falta e o que ja foi publicado."""
    if os.path.abspath(base_dir) == os.path.abspath(RAIZ):
        return {**listar_clientes(), "aviso": "Escolha o cliente e rode de novo com --dir clientes/<cliente>."}
    ent = os.path.join(base_dir, "entrada")
    rel = lambda x: os.path.relpath(x, base_dir).replace(os.sep, "/")  # noqa: E731
    fotos = [rel(x) for x in _arquivos(os.path.join(ent, "fotos"), IMAGENS)]
    videos = [rel(x) for x in _arquivos(os.path.join(ent, "fotos"), VIDEOS) +
              _arquivos(os.path.join(ent, "videos"), VIDEOS)]
    refs = [rel(x) for x in _arquivos(os.path.join(ent, "referencias"), IMAGENS)]
    links = []
    lt = os.path.join(ent, "links.txt")
    if os.path.exists(lt):
        with open(lt, encoding="utf-8") as f:
            links = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
    total, vazios = _briefing_vazio(os.path.join(base_dir, "BRIEFING.md"))
    marca = os.path.join(base_dir, "marca", "marca.json")
    nome = ""
    if os.path.exists(marca):
        try:
            with open(marca, encoding="utf-8") as f:
                nome = json.load(f).get("nome", "")
        except Exception:
            pass
    hist = []
    hp = os.path.join(base_dir, "conteudo", "historico.jsonl")
    if os.path.exists(hp):
        with open(hp, encoding="utf-8") as f:
            for l in f:
                try:
                    hist.append(json.loads(l))
                except Exception:
                    pass
    usados = set()
    for h in hist:
        for a in h.get("arquivos_usados", []) or []:
            usados.add(a.replace("\\", "/"))
    novas = [f for f in fotos if f not in usados]
    pend = []
    if total is None:
        pend.append("BRIEFING.md nao existe")
    elif vazios and len(vazios) > total * 0.6:
        pend.append(f"briefing quase vazio ({len(vazios)} de {total} campos): pergunte o essencial ao usuario")
    if not os.path.exists(os.path.join(base_dir, "marca", "logo.png")):
        pend.append("sem logo em marca/logo.png (as artes usam o nome da marca)")
    return {
        "ok": True, "cliente": nome or os.path.basename(os.path.abspath(base_dir)), "hoje": time.strftime("%Y-%m-%d"),
        "entrada": {"fotos": fotos, "fotos_novas": novas, "videos": videos, "referencias": refs, "links": links},
        "briefing": {"campos": total, "vazios": vazios[:15]},
        "historico_recente": hist[-7:],
        "pendencias": pend,
        "proximo_passo": "Pergunte ao usuario: pacote diario, semanal ou peca avulsa, e quais pecas "
                         "(imagem/post, carrossel, reels, story, status, TikTok).",
    }
