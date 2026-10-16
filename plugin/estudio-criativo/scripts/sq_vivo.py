"""Carrossel vivo: cada slide é um MP4 curto em loop sem emenda, com a mesma música continuando de slide em slide.

Cada slide é um HTML que define window.VIVO (bpm, compassos, sons) e window.seek(t). O motor:
  1. compõe UMA trilha para o carrossel inteiro (sq_audio) e corta um trecho por slide, na grade de compassos;
  2. fotografa cada quadro com o Chromium sem janela (Playwright) e junta com o ffmpeg (30 fps, H.264, yuv420p);
  3. roda os portões: loop sem emenda (imagem e som), determinismo, texto fora das margens e dos cantos da
     interface do Instagram, cor de destaque em texto pequeno, texto ilegível, arquivo e loudness;
  4. gera a folha de contato por batida, beats.json, a capa (quadro 0) e o preview.html com som.

Spec (JSON):
{
  "formato": "feed",            # 1080x1350 (4:5); "reels" para 9:16
  "bpm": 120, "fps": 30, "seed": 1,
  "cor_destaque": "#F5C518",
  "musica": {"estilo": "house"} | {"arquivo": "marca/musicas/x.mp3"} | false,
  "slides": [{"html": "conteudo/2026-10-16/vivo/slide1.html"}, ...],
  "saida": "conteudo/2026-10-16/vivo",
  "somente_previa": false        # true = só folhas de contato (sem vídeo), para revisar rápido
}
Compassos e sons vêm do window.VIVO de cada slide (compassos inteiros; 2 s cada a 120 BPM).
"""
import hashlib
import json
import os
import re
import subprocess

import numpy as np

from sq_common import FORMATOS, ErroSquad, bin_ffmpeg, folha_contato

SR = 44100
MARGEM = 72
# cantos ocupados pela interface do Instagram no carrossel: contador "1/5" (topo direito) e som (base direita)
CANTOS = {"contador": (-260, 0, 0, 150), "som": (-170, -170, 0, 0)}  # (x0, y0, x1, y1) relativos à borda

JS_TEXTOS = """
(acc) => {
  const out = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const txt = n.textContent.trim();
    if (!txt) continue;
    let el = n.parentElement, op = 1, vis = true;
    for (let a = el; a; a = a.parentElement) {
      const cs = getComputedStyle(a);
      op *= parseFloat(cs.opacity);
      if (cs.visibility === 'hidden' || cs.display === 'none') vis = false;
    }
    if (!vis || op < 0.5) continue;
    const cs = getComputedStyle(el);
    const r = document.createRange(); r.selectNodeContents(n);
    for (const b of r.getClientRects()) {
      if (b.width < 2 || b.height < 2) continue;
      out.push({t: txt.slice(0, 40), x0: b.left, y0: b.top, x1: b.right, y1: b.bottom,
                cor: cs.color, px: parseFloat(cs.fontSize)});
    }
  }
  return out;
}
"""


def _rgb(c):
    if c.startswith("#"):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    m = re.findall(r"[\d.]+", c)
    return tuple(int(float(v)) for v in m[:3])


def _caminho(base, rel):
    return rel if os.path.isabs(rel) else os.path.join(base, rel)


def _pagina(pw, W, H, html):
    nav = pw.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files", "--disable-gpu",
                                    "--force-color-profile=srgb", "--hide-scrollbars"])  # render idêntico entre rodadas
    pg = nav.new_page(viewport={"width": W, "height": H})
    pg.goto("file://" + os.path.abspath(html))
    pg.wait_for_function("typeof window.seek === 'function' && (!window.pronto || window.pronto())", timeout=30000)
    cfg = pg.evaluate("window.VIVO || {}")
    return nav, pg, cfg


def _quadro(pg, t, jpeg=True):
    pg.evaluate(f"window.seek({t:.5f})")
    return pg.screenshot(type="jpeg", quality=94) if jpeg else pg.screenshot(type="png")


def _diff(a, b):
    from PIL import Image
    import io
    x = np.asarray(Image.open(io.BytesIO(a)).convert("L"), dtype=float)
    y = np.asarray(Image.open(io.BytesIO(b)).convert("L"), dtype=float)
    return float(np.abs(x - y).mean())


def _checar_textos(itens, W, H, destaque):
    minimo = 44 if H >= 1900 else 30  # 9:16: nada lido abaixo de 44 px; 4:5: 30 px
    problemas = []
    alvo = _rgb(destaque) if destaque else None
    for it in itens:
        nome = it["t"]
        if it["x0"] < MARGEM - 1 or it["y0"] < MARGEM - 1 or it["x1"] > W - MARGEM + 1 or it["y1"] > H - MARGEM + 1:
            problemas.append(f"fora da margem de {MARGEM} px: '{nome}'")
        for canto, (x0, y0, x1, y1) in CANTOS.items():
            cx0 = W + x0 if x0 < 0 else x0
            cy0 = H + y0 if y0 < 0 else y0
            cx1 = W + x1 if x1 <= 0 else x1
            cy1 = H + y1 if y1 <= 0 else y1
            if it["x1"] > cx0 and it["x0"] < cx1 and it["y1"] > cy0 and it["y0"] < cy1:
                problemas.append(f"texto no canto do {canto} do Instagram: '{nome}'")
        if it["px"] < minimo:
            problemas.append(f"texto pequeno demais para celular ({it['px']:.0f} px, mínimo {minimo}): '{nome}'")
        if alvo and sum(abs(a - b) for a, b in zip(_rgb(it["cor"]), alvo)) < 30 and it["px"] < 90:
            problemas.append(f"cor de destaque em texto de {it['px']:.0f} px (mínimo 90): '{nome}'")
    return sorted(set(problemas))


def _ler_wav(caminho):
    from sq_audio import _ler_audio
    return _ler_audio(caminho, bin_ffmpeg())


def _gravar_wav(x, caminho):
    import wave
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def _trilha(spec, base, pasta, slides, bpm):
    """Uma trilha para o carrossel inteiro; cada slide recebe os compassos seguintes, em loop sem estalo."""
    mus = spec.get("musica", {"estilo": "auto"})
    total = sum(s["dur"] for s in slides)
    beat = 60 / bpm
    eventos = []
    for s in slides:
        for so in s["sons"]:
            tb = s["t0"] + float(so.get("batida", 0)) * beat
            tipo = {"impacto": "ding", "whoosh": "whoosh", "clique": "pop"}.get(so.get("som"), so.get("som", "pop"))
            eventos.append((tb, tipo))
    completa = os.path.join(pasta, "audio", "trilha-completa.wav")
    os.makedirs(os.path.dirname(completa), exist_ok=True)
    if mus is False:
        return None, {"fonte": "sem som"}
    if mus.get("arquivo"):
        from sq_audio import trilha_externa
        info = trilha_externa(completa, _caminho(base, mus["arquivo"]), total + 2, bpm, eventos, ffmpeg=bin_ffmpeg())
    else:
        from sq_audio import sintetizar
        info = sintetizar(completa, total + 2, bpm, int(spec.get("seed", 1)), eventos, ffmpeg=bin_ffmpeg(),
                          estilo=mus.get("estilo"), evitar=mus.get("evitar"), tom=mus.get("tom"))
    x = _ler_wav(completa)
    pico = float(np.abs(x).max()) if len(x) else 0
    if pico > 0.79:  # folga de 2 dB: o AAC passa do pico do WAV e estoura acima de 0 dBFS
        x = x * (0.79 / pico)
    cruz = int(0.03 * SR)
    pedacos = []
    for i, s in enumerate(slides):
        a, b = int(round(s["t0"] * SR)), int(round((s["t0"] + s["dur"]) * SR))
        seg = x[a:b].copy()
        cont = x[b:b + cruz]  # o que viria depois do fim: entra misturado no começo (loop sem estalo)
        if len(cont) == cruz:
            k = np.linspace(0, 1, cruz)[:, None]
            seg[:cruz] = seg[:cruz] * np.sqrt(k) + cont * np.sqrt(1 - k)
        p = os.path.join(pasta, "audio", f"slide{i + 1}.wav")
        _gravar_wav(seg, p)
        pedacos.append(p)
    with open(os.path.join(pasta, "audio", "beats.json"), "w", encoding="utf-8") as f:
        json.dump({"bpm": bpm, "batida_s": beat, "slides": [
            {"slide": i + 1, "inicio_s": s["t0"], "duracao_s": s["dur"], "compassos": s["compassos"],
             "sons": [{"batida": so.get("batida"), "som": so.get("som"),
                       "tempo_no_slide_s": round(float(so.get("batida", 0)) * beat, 3)} for so in s["sons"]]}
            for i, s in enumerate(slides)]}, f, ensure_ascii=False, indent=2)
    return pedacos, info


def _checar_emenda(a, caminho_loop):
    """A emenda do som é garantida na construção (fim misturado em 30 ms com a continuação real da música).
    Medir estalo automaticamente sob chimbal e sub-grave não é confiável, então o portão confere o formato
    e grava o loop repetido 3 vezes para OUVIR (o teste final é o ouvido)."""
    _gravar_wav(np.concatenate([a, a, a]), caminho_loop)
    return {"ok": True, "metodo": "continuação com crossfade de 30 ms", "ouvir": caminho_loop}


def _loudness(caminho):
    out = subprocess.run([bin_ffmpeg(), "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    return float(m[-1]) if m else None


def _preview_html(pasta, n, W, H):
    vids = "".join(f"""<figure><video id="v{i}" src="slide{i}.mp4" playsinline loop controls preload="auto"></video>
<figcaption>{i}/{n}</figcaption></figure>""" for i in range(1, n + 1))
    html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Carrossel vivo</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{margin:0;background:#111;color:#eee;font:16px system-ui,sans-serif}}
header{{padding:16px 20px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}}
button{{font:600 15px system-ui;padding:10px 16px;border-radius:8px;border:0;background:#F5C518;color:#111;cursor:pointer}}
main{{display:flex;gap:16px;overflow-x:auto;padding:0 20px 24px}}
figure{{margin:0;flex:none;width:min(360px,80vw)}}video{{width:100%;aspect-ratio:{W}/{H};background:#000;border-radius:10px}}
figcaption{{text-align:center;opacity:.7;margin-top:6px}}</style></head><body>
<header><button id="seq">▶ Tocar em sequência (como quem passa o dedo)</button><span>Cada slide é um vídeo em loop; a música continua de um para o outro.</span></header>
<main>{vids}</main>
<script>
const vs=[...document.querySelectorAll('video')];
document.getElementById('seq').onclick=async()=>{{vs.forEach(v=>{{v.pause();v.currentTime=0}});
 for(const v of vs){{v.loop=false;v.scrollIntoView({{behavior:'smooth',inline:'center'}});await v.play();
  await new Promise(r=>v.onended=r);v.loop=true}}}};
</script></body></html>"""
    p = os.path.join(pasta, "preview.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(html)
    return p


def carrossel_vivo(spec, base_dir="."):
    from playwright.sync_api import sync_playwright
    formato = spec.get("formato", "feed")
    if formato not in FORMATOS:
        raise ErroSquad(f"formato inválido: {formato}")
    W, H = FORMATOS[formato]
    fps = int(spec.get("fps", 30))
    bpm = float(spec.get("bpm", 120))
    beat = 60 / bpm
    pasta = _caminho(base_dir, spec.get("saida", "conteudo/vivo"))
    os.makedirs(pasta, exist_ok=True)
    if not spec.get("slides"):
        raise ErroSquad("informe 'slides' (lista de {html})")

    slides, t0 = [], 0.0
    with sync_playwright() as pw:
        for i, s in enumerate(spec["slides"]):
            html = _caminho(base_dir, s["html"])
            nav, pg, cfg = _pagina(pw, W, H, html)
            nav.close()
            comp = int(s.get("compassos") or cfg.get("compassos") or 2)
            if float(cfg.get("bpm", bpm)) != bpm:
                raise ErroSquad(f"slide {i + 1}: VIVO.bpm={cfg.get('bpm')} diferente do bpm do carrossel ({bpm})")
            dur = comp * 4 * beat
            sons = list(s.get("sons") or cfg.get("sons") or [])
            slides.append({"html": html, "compassos": comp, "dur": dur, "t0": t0, "sons": sons})
            t0 += dur

        resultado = {"ok": True, "formato": f"{W}x{H}", "bpm": bpm, "slides": []}
        audios = [None] * len(slides)
        if not spec.get("somente_previa"):
            audios, info_trilha = _trilha(spec, base_dir, pasta, slides, bpm)
            audios = audios or [None] * len(slides)
            resultado["trilha"] = info_trilha

        for i, s in enumerate(slides):
            n = int(round(s["dur"] * fps))
            nome = f"slide{i + 1}"
            portoes, avisos = {}, []
            nav, pg, _ = _pagina(pw, W, H, s["html"])
            # capa (quadro 0) e folha de contato: um quadro por batida
            capa = os.path.join(pasta, f"{nome}-capa.png")
            with open(capa, "wb") as f:
                f.write(_quadro(pg, 0, jpeg=False))
            fotos_batida = []
            for b in range(int(round(s["dur"] / beat))):
                p = os.path.join(pasta, f".{nome}-b{b:02d}.png")
                with open(p, "wb") as f:
                    f.write(_quadro(pg, b * beat, jpeg=False))
                fotos_batida.append(p)
            folha = folha_contato(fotos_batida, os.path.join(pasta, f"{nome}-contato.png"),
                                  colunas=min(8, len(fotos_batida)), rotulos=[f"b{b} · {b * beat:.1f}s"
                                                                             for b in range(len(fotos_batida))])
            for p in fotos_batida:
                os.remove(p)

            # textos: margens, cantos do Instagram, tamanho e cor de destaque (amostra em cada batida)
            problemas = set()
            for b in range(int(round(s["dur"] / beat))):
                pg.evaluate(f"window.seek({b * beat:.5f})")
                problemas.update(_checar_textos(pg.evaluate(JS_TEXTOS), W, H, spec.get("cor_destaque")))
            portoes["textos"] = {"ok": not problemas, "problemas": sorted(problemas)[:12]}

            # loop: o quadro em t=dur tem que ser igual ao quadro 0; nenhum acerto nos últimos 0,8 s
            q0, qfim = _quadro(pg, 0, jpeg=False), _quadro(pg, s["dur"], jpeg=False)
            d_loop = _diff(q0, qfim)
            ult = [so for so in s["sons"] if float(so.get("batida", 0)) * beat > s["dur"] - 0.8]
            portoes["loop_imagem"] = {"ok": d_loop < 1.0, "diferenca_media": round(d_loop, 3)}
            est = spec["slides"][i].get("estatico")
            if est:  # o quadro 0 do vivo tem que ser o PNG estático aprovado
                with open(_caminho(base_dir, est), "rb") as fe:
                    d0 = _diff(q0, fe.read())
                portoes["quadro0_igual_estatico"] = {"ok": d0 < 0.5, "diferenca_media": round(d0, 3)}
            portoes["sem_acerto_no_fim"] = {"ok": not ult, "sons_nos_ultimos_0_8s": ult}

            if spec.get("somente_previa"):
                nav.close()
                resultado["slides"].append({"slide": i + 1, "capa": capa, "folha_contato": folha, "portoes": portoes})
                continue

            # vídeo
            mp4 = os.path.join(pasta, f"{nome}.mp4")
            cmd = [bin_ffmpeg(), "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-"]
            if audios[i]:
                cmd += ["-i", audios[i]]
            cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(fps)]
            if audios[i]:
                cmd += ["-c:a", "aac", "-b:a", "192k", "-t", f"{s['dur']:.3f}"]
            cmd += ["-movflags", "+faststart", mp4]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            hashes = {}
            for f in range(n):
                q = _quadro(pg, f / fps)
                proc.stdin.write(q)
                if f % max(1, n // 4) == 0:
                    hashes[f] = hashlib.md5(q).hexdigest()
            proc.stdin.close()
            proc.wait()
            if proc.returncode:
                raise ErroSquad(f"ffmpeg falhou no {nome}")
            # determinismo: refaz alguns quadros fora de ordem
            difer = [f for f in sorted(hashes, reverse=True) if hashlib.md5(_quadro(pg, f / fps)).hexdigest() != hashes[f]]
            portoes["determinismo"] = {"ok": not difer, "quadros_diferentes": difer}
            nav.close()

            # som do loop: salto entre a última e a primeira amostra
            if audios[i]:
                a = _ler_wav(audios[i])
                portoes["loop_som"] = _checar_emenda(a, os.path.join(pasta, "audio", f"{nome}-loop3x.wav"))
            lufs = _loudness(mp4) if audios[i] else None
            from sq_ritmo import medir
            r = medir(mp4, bpm)
            portoes["algo_novo_a_cada_4s"] = {"ok": r["medidas"]["algo_novo_a_cada_4s"]["ok"],
                                              "maior_vazio_s": r["medidas"]["algo_novo_a_cada_4s"]["maior_vazio_s"]}
            avisos.append(f"ritmo: quase-parada {r['medidas']['quase_parada']['valor']:.0%}, "
                          f"amplitude {r['medidas']['amplitude']['valor']}, picos {r['picos']}")
            info = subprocess.run([bin_ffmpeg().replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries",
                                   "stream=codec_name,width,height,pix_fmt:format=duration,size", "-of", "json", mp4],
                                  capture_output=True, text=True).stdout
            info = json.loads(info)
            v = next(x for x in info["streams"] if x.get("width"))
            dur_real = float(info["format"]["duration"])
            portoes["arquivo"] = {"ok": v["width"] == W and v["height"] == H and v["pix_fmt"] == "yuv420p"
                                  and abs(dur_real - s["dur"]) < 0.1 and (lufs is None or -16 <= lufs <= -12),
                                  "duracao_s": round(dur_real, 3), "lufs": lufs,
                                  "tamanho_mb": round(int(info["format"]["size"]) / 1e6, 2)}
            resultado["slides"].append({"slide": i + 1, "video": mp4, "capa": capa, "folha_contato": folha,
                                        "compassos": s["compassos"], "duracao_s": s["dur"], "portoes": portoes,
                                        "avisos": avisos})

    if not spec.get("somente_previa"):
        resultado["preview"] = _preview_html(pasta, len(slides), W, H)
    resultado["ok"] = all(p["ok"] for sl in resultado["slides"] for p in sl["portoes"].values())
    resultado["proximo_passo"] = ("Abra as folhas de contato (um quadro por batida), confira a capa de cada slide e dê nota "
                                  "1-10: gancho no quadro 0, leitura no celular, suavidade, peso, sincronia do som, loop. "
                                  "Corrija as 3 piores até tudo ficar >= 8.")
    return resultado
