"""Comando `ritmo`: mede o movimento de um vídeo em números (ideia do método de perícia do showreel-interface,
github.com/Felpborges/showreel-interface; implementação própria, aquele repositório não tem licença).

O que mede, a partir da diferença entre quadros vizinhos (vídeo reduzido a 270 px):
  cortes        quadros com salto de imagem muito acima do normal (troca de cena / chicote)
  na_batida     % dos cortes a no máximo 2 quadros de uma batida da grade (BPM do roteiro)
  quase_parada  % do tempo com quase nenhum movimento (as "seguras" onde o texto é lido)
  amplitude     energia dos momentos fortes ÷ energia dos calmos (p95 / p25): contraste rajada × silêncio
  picos         rajadas de movimento separadas por pelo menos 1 s
  maior_vazio   maior trecho sem corte nem pico (regra: algo novo a cada 2–4 s)

Metas padrão para reel de 15–30 s (escaladas da perícia de um showreel profissional; são HIPÓTESES de qualidade,
não regra de algoritmo): na_batida >= 70%, quase_parada entre 25% e 60%, amplitude >= 3, maior_vazio <= 4 s.

Entrada: {"video": "conteudo/.../reel.mp4", "bpm": 100, "inicio_batida_s": 0}
"""
import os
import subprocess

import numpy as np

from sq_common import ErroSquad, bin_ffmpeg


def _quadros(video, largura=270):
    sonda = subprocess.run([bin_ffmpeg().replace("ffmpeg", "ffprobe"), "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", video],
                           capture_output=True, text=True, check=True).stdout.strip().split(",")
    w, h = int(sonda[0]), int(sonda[1])
    num, den = sonda[2].split("/")
    fps = float(num) / float(den)
    alt = int(round(h * largura / w / 2) * 2)
    bruto = subprocess.run([bin_ffmpeg(), "-loglevel", "error", "-i", video, "-vf", f"scale={largura}:{alt}",
                            "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    q = np.frombuffer(bruto, dtype=np.uint8).reshape(-1, alt, largura).astype(np.float32)
    return q, fps


def medir(video, bpm, inicio=0.0, metas=None):
    q, fps = _quadros(video)
    if len(q) < 3:
        raise ErroSquad("vídeo curto demais para medir")
    e = np.abs(np.diff(q, axis=0)).mean(axis=(1, 2))           # energia de movimento por quadro
    med = float(np.median(e)) + 1e-3
    lim_corte = max(18.0, 6 * med)
    cortes = [i + 1 for i in range(len(e)) if e[i] > lim_corte and (i == 0 or e[i] > 1.8 * e[i - 1])]
    beat = 60.0 / bpm
    def dist_batida(f):
        t = f / fps - inicio
        return abs(t - round(t / beat) * beat) * fps
    na_batida = [c for c in cortes if dist_batida(c) <= 2.0]
    calmo = max(0.3, float(np.percentile(e, 25)))  # piso: fundo 100% parado não explode a razão
    lim_parada = max(0.6, 1.5 * calmo)
    quase = float((e < lim_parada).mean())
    amplitude = float(np.percentile(e, 95) / calmo)
    # picos: máximos locais acima do p90, separados por >= 1 s
    p90 = float(np.percentile(e, 90))
    picos, ultimo = [], -1e9
    for i in range(1, len(e) - 1):
        if e[i] >= p90 and e[i] >= e[i - 1] and e[i] >= e[i + 1] and (i - ultimo) >= fps:
            picos.append(i)
            ultimo = i
    eventos = sorted(set(cortes) | set(picos))
    marcos = [0] + eventos + [len(q) - 1]
    maior_vazio = max((b - a) for a, b in zip(marcos, marcos[1:])) / fps
    m = {"na_batida_min": 0.70, "quase_parada": (0.25, 0.60), "amplitude_min": 3.0, "maior_vazio_max": 4.0}
    m.update(metas or {})
    pct = len(na_batida) / len(cortes) if cortes else 1.0
    checks = {
        "cortes_na_batida": {"ok": pct >= m["na_batida_min"], "valor": round(pct, 2), "cortes": len(cortes),
                             "fora_da_batida_s": [round(c / fps, 2) for c in cortes if c not in na_batida][:10]},
        "quase_parada": {"ok": m["quase_parada"][0] <= quase <= m["quase_parada"][1], "valor": round(quase, 2)},
        "amplitude": {"ok": amplitude >= m["amplitude_min"], "valor": round(amplitude, 1)},
        "algo_novo_a_cada_4s": {"ok": maior_vazio <= m["maior_vazio_max"], "maior_vazio_s": round(maior_vazio, 2)},
    }
    return {"ok": all(c["ok"] for c in checks.values()), "fps": round(fps, 2), "duracao_s": round(len(q) / fps, 2),
            "picos": len(picos), "medidas": checks,
            "aviso": "Metas são hipóteses de qualidade tiradas de perícia de showreel; o olho e o crítico decidem."}


def ritmo_cmd(p, base_dir="."):
    v = p.get("video")
    if not v:
        raise ErroSquad("informe 'video'")
    v = v if os.path.isabs(v) else os.path.join(base_dir, v)
    return medir(v, float(p.get("bpm", 120)), float(p.get("inicio_batida_s", 0)), p.get("metas"))
