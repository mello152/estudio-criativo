"""Le um repositorio (GitHub ou pasta local) para virar conteudo: descricao, stack, recursos e imagens."""
import json
import os
import re
import shutil
import subprocess
from collections import Counter

from sq_common import ErroSquad

EXT_LING = {".php": "PHP", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "React/TypeScript",
            ".jsx": "React", ".py": "Python", ".vue": "Vue", ".blade.php": "Laravel Blade", ".go": "Go",
            ".rb": "Ruby", ".java": "Java", ".kt": "Kotlin", ".dart": "Flutter/Dart", ".cs": "C#", ".swift": "Swift",
            ".css": "CSS", ".scss": "SCSS", ".html": "HTML", ".sql": "SQL"}
IGNORAR = {".git", "node_modules", "vendor", "dist", "build", ".next", "storage", "__pycache__", ".venv", "venv"}


def _stack(raiz):
    stack = []
    pj = os.path.join(raiz, "package.json")
    if os.path.exists(pj):
        try:
            d = json.load(open(pj, encoding="utf-8"))
            deps = {**d.get("dependencies", {}), **d.get("devDependencies", {})}
            for nome, rot in [("next", "Next.js"), ("react", "React"), ("vue", "Vue"), ("svelte", "Svelte"),
                              ("express", "Express"), ("tailwindcss", "Tailwind CSS"), ("prisma", "Prisma"),
                              ("@nestjs/core", "NestJS"), ("vite", "Vite"), ("electron", "Electron")]:
                if nome in deps:
                    stack.append(rot)
        except Exception:
            pass
    cj = os.path.join(raiz, "composer.json")
    if os.path.exists(cj):
        try:
            d = json.load(open(cj, encoding="utf-8"))
            req = d.get("require", {})
            if "laravel/framework" in req:
                stack.append("Laravel")
            if "livewire/livewire" in req:
                stack.append("Livewire")
            if "filament/filament" in req:
                stack.append("Filament")
        except Exception:
            pass
    for arq, rot in [("requirements.txt", "Python"), ("pyproject.toml", "Python"), ("Dockerfile", "Docker"),
                     ("docker-compose.yml", "Docker Compose"), ("pubspec.yaml", "Flutter")]:
        if os.path.exists(os.path.join(raiz, arq)):
            stack.append(rot)
    return list(dict.fromkeys(stack))


def ler_repo(p, base_dir="."):
    origem = p.get("url") or p.get("pasta")
    if not origem:
        raise ErroSquad("informe 'url' (GitHub) ou 'pasta' (local)")
    if p.get("url"):
        nome = re.sub(r"\.git$", "", origem.rstrip("/").split("/")[-1])
        raiz = os.path.join(base_dir, "fontes", "repos", nome)
        if not os.path.exists(raiz):
            if not shutil.which("git"):
                raise ErroSquad("git nao encontrado para clonar o repositorio")
            r = subprocess.run(["git", "clone", "--depth", "1", origem, raiz], capture_output=True, text=True)
            if r.returncode != 0:
                raise ErroSquad(f"nao consegui clonar (repositorio privado precisa de acesso): {r.stderr[-300:]}")
    else:
        raiz = origem if os.path.isabs(origem) else os.path.join(base_dir, origem)
        nome = os.path.basename(os.path.abspath(raiz))
    if not os.path.isdir(raiz):
        raise ErroSquad(f"pasta nao encontrada: {raiz}")
    readme = ""
    for cand in ("README.md", "readme.md", "README.MD", "Readme.md", "README.txt"):
        if os.path.exists(os.path.join(raiz, cand)):
            readme = open(os.path.join(raiz, cand), encoding="utf-8", errors="ignore").read()
            break
    linhas = [l.strip() for l in readme.splitlines()]
    descricao = next((l for l in linhas if l and not l.startswith(("#", "!", "[", "<", "```", "|", "-", "*"))), "")
    secoes = [l.lstrip("#").strip() for l in linhas if l.startswith("##")][:15]
    recursos = [re.sub(r"^[-*]\s*(\[.\]\s*)?", "", l) for l in linhas if re.match(r"^[-*]\s+\S", l)][:20]
    cont = Counter()
    imagens = []
    for dp, dirs, arqs in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        for a in arqs:
            al = a.lower()
            ext = ".blade.php" if al.endswith(".blade.php") else os.path.splitext(al)[1]
            if ext in EXT_LING:
                cont[EXT_LING[ext]] += 1
            if al.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")) and len(imagens) < 40:
                caminho = os.path.join(dp, a)
                if os.path.getsize(caminho) > 15000:
                    imagens.append(os.path.relpath(caminho, base_dir))
    imgs_readme = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", readme)[:10]
    info = {"ok": True, "nome": nome, "pasta": os.path.relpath(raiz, base_dir), "descricao": descricao,
            "secoes_readme": secoes, "recursos_readme": recursos, "stack": _stack(raiz),
            "linguagens": [l for l, _ in cont.most_common(6)], "imagens_no_repo": imagens[:20],
            "imagens_do_readme": imgs_readme,
            "aviso": "So publique o que for verdade e o que o cliente autorizar mostrar. Nunca exponha .env, chaves, "
                     "dados de clientes ou codigo privado sem permissao."}
    return info
