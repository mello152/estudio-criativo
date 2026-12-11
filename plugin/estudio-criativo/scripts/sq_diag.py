"""Diagnostico: confere se tudo que o motor precisa esta instalado."""
import os
import shutil
import sys

from sq_common import config


def diagnostico():
    r = {"python": sys.version.split()[0]}
    for mod in ("PIL", "numpy", "playwright", "pillow_heif"):
        try:
            __import__(mod)
            r[mod] = "ok"
        except Exception as e:
            r[mod] = f"FALTA ({e})" if mod != "pillow_heif" else "opcional (so para fotos .heic)"
    cfg = config()
    for b in ("ffmpeg", "ffprobe"):
        exe = cfg.get(b, b)
        caminho = exe if os.path.exists(exe) else shutil.which(exe)
        r[b] = caminho or "FALTA (so precisa para reels)"
    if r.get("playwright") == "ok":
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                exe = cfg.get("chromium")
                pw.chromium.launch(args=["--no-sandbox"], **({"executable_path": exe} if exe else {})).close()
            r["chromium"] = "ok"
        except Exception as e:
            r["chromium"] = f"FALTA ({str(e)[:160]}) - so precisa para capturar sites"
    prov = cfg.get("provedor_imagem")
    r["gerador_de_imagem"] = prov or "nao configurado (opcional: coloque GEMINI_API_KEY no .env)"
    try:
        import google.genai  # noqa: F401
        r["google-genai"] = "ok"
    except Exception:
        r["google-genai"] = "opcional (pip install google-genai) - Lyria, voz, Veo e analise pelo Gemini"
    r["gemini_api"] = "chave ok" if cfg.get("gemini_key") else "sem GEMINI_API_KEY (trilha sintetizada continua funcionando)"
    r["cloudflare_api"] = "chave ok" if (cfg.get("cloudflare_account_id") and cfg.get("cloudflare_api_token")) else "opcional (CLOUDFLARE_ACCOUNT_ID + CLOUDFLARE_API_TOKEN para Flux gratis)"
    from sq_luts import LUTS_DISPONIVEIS
    luts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luts")
    luts_ok = [n for n in LUTS_DISPONIVEIS if os.path.isfile(os.path.join(luts_dir, f"{n}.cube"))]
    r["luts"] = f"{len(luts_ok)}/{len(LUTS_DISPONIVEIS)} ok"
    r["git"] = shutil.which("git") or "FALTA (so precisa para ler repositorios)"
    essenciais = ("PIL", "numpy")
    r["ok"] = all(r[k] == "ok" for k in essenciais)
    r["resumo"] = ("Artes e carrosseis: " + ("prontos" if r["ok"] else "instale Pillow e numpy") +
                   " | Reels: " + ("prontos" if "FALTA" not in r["ffmpeg"] + r["ffprobe"] else "instale o ffmpeg") +
                   " | Captura de site: " + ("pronta" if r.get("chromium") == "ok" else "instale playwright+chromium") +
                   " | Imagem por IA: " + ("pronta" if prov else "sem chave") +
                   " | Gemini (musica/voz/Veo/analise): " +
                   ("pronto" if cfg.get("gemini_key") and r["google-genai"] == "ok" else "falta chave ou google-genai"))
    return r
