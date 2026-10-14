"""Trilha sintetizada no BPM do roteiro: bateria, baixo, acordes e efeitos alinhados as batidas."""
import os
import subprocess
import wave

import numpy as np

SR = 44100

TONS = {"la_menor": (220.0, "menor"), "do_maior": (261.63, "maior"), "re_menor": (293.66, "menor"),
        "mi_menor": (164.81, "menor"), "fa_maior": (174.61, "maior"), "sol_maior": (196.0, "maior")}
PROG = {"maior": [0, 7, 9, 5], "menor": [0, 8, 3, 10]}  # I-V-vi-IV  /  i-VI-III-VII
TRIADE = {"maior": [0, 4, 7], "menor": [0, 3, 7]}


def _env(n, ataque, queda):
    t = np.arange(n) / SR
    e = np.exp(-t / max(queda, 1e-4))
    a = int(ataque * SR)
    if a > 0:
        e[:a] *= np.linspace(0, 1, a)
    return e


def _somar(buf, sinal, t):
    i = int(t * SR)
    if i >= len(buf) or i + len(sinal) <= 0:
        return
    j0 = max(0, -i)
    i = max(0, i)
    n = min(len(sinal) - j0, len(buf) - i)
    buf[i:i + n] += sinal[j0:j0 + n]


def _passa_baixa_nao_usado(x, corte):
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.empty_like(x)
    acc = 0.0
    # filtro de um polo (vetorizado por blocos seria mais rapido, mas o sinal e curto)
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def _passa_alta(x):
    return np.concatenate([[0.0], np.diff(x)])


def bumbo():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    freq = 45 + 110 * np.exp(-t * 28)
    fase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(fase) * _env(n, 0.002, 0.16) * 0.95


def caixa(rng):
    n = int(0.22 * SR)
    ruido = _passa_alta(rng.standard_normal(n)) * 0.6
    tom = np.sin(2 * np.pi * 190 * np.arange(n) / SR) * 0.4
    return (ruido + tom) * _env(n, 0.001, 0.07) * 0.55


def chimbal(rng, aberto=False):
    n = int((0.18 if aberto else 0.05) * SR)
    r = _passa_alta(_passa_alta(rng.standard_normal(n)))
    return r * _env(n, 0.0005, 0.06 if aberto else 0.015) * 0.22


def nota(freq, dur, timbre="baixo"):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if timbre == "baixo":
        s = sum(np.sin(2 * np.pi * freq * k * t) / k for k in range(1, 6))
        return s * _env(n, 0.004, dur * 0.6) * 0.35
    if timbre == "pad":
        s = sum(np.sin(2 * np.pi * freq * d * t) for d in (0.997, 1.0, 1.003)) / 3
        env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.3).clip(0, 1)
        return s * env * 0.10
    if timbre == "sino":
        s = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.01 * t)
        return s * _env(n, 0.002, 0.35) * 0.25
    return np.sin(2 * np.pi * freq * t) * _env(n, 0.002, dur / 3) * 0.3


def whoosh(rng, dur=0.5):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    r = rng.standard_normal(n)
    env = np.sin(np.pi * t) ** 2
    claro = _passa_alta(r) * t + r * 0.15 * (1 - t)
    return claro * env * 0.35


def pop():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    f = 520 + 600 * t / 0.09
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03) * 0.35


def ding():
    return nota(1318.5, 0.9, "sino") + nota(1975.5, 0.9, "sino") * 0.6


def riser(rng, dur):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    f = 200 + 1000 * t ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.12 + _passa_alta(rng.standard_normal(n)) * 0.10
    return s * t ** 2


def sintetizar(saida, duracao, bpm, seed, eventos, ffmpeg="ffmpeg", tom=None, drop_batida=None):
    """eventos: lista de (tempo_s, tipo) com tipo em whoosh|pop|ding|riser_ate."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    n = int((duracao + 1.0) * SR)
    mix = np.zeros(n)
    nome_tom = tom or list(TONS)[seed % len(TONS)]
    raiz, modo = TONS.get(nome_tom, TONS["la_menor"])
    prog = PROG[modo]
    total_batidas = int(duracao / beat) + 1
    respiro = drop_batida - 1 if drop_batida else None
    k_bumbo, k_caixa = bumbo(), caixa(rng)
    for b in range(total_batidas):
        t = b * beat
        if t >= duracao:
            break
        intro = b < 2
        if b != respiro and not intro:
            _somar(mix, k_bumbo, t)
            if b % 2 == 1:
                _somar(mix, k_caixa, t)
        # chimbal em colcheias
        _somar(mix, chimbal(rng, aberto=(b % 4 == 3)), t + beat / 2)
        if not intro:
            _somar(mix, chimbal(rng) * 0.7, t)
        # acordes: um por compasso de 4 batidas
        grau = prog[(b // 4) % len(prog)]
        fr = raiz * 2 ** (grau / 12)
        if b % 4 == 0:
            for iv in TRIADE[modo if grau in (0, 5, 7) else ("menor" if modo == "maior" else "maior")]:
                _somar(mix, nota(fr * 2 ** (iv / 12), beat * 4, "pad"), t)
        if b != respiro and not intro:
            _somar(mix, nota(fr / 2, beat * 0.45, "baixo"), t)
            _somar(mix, nota(fr / 2, beat * 0.35, "baixo") * 0.7, t + beat / 2)
    for t, tipo in eventos:
        if tipo == "whoosh":
            s = whoosh(rng)
            _somar(mix, s, t - len(s) / SR / 2)
        elif tipo == "pop":
            _somar(mix, pop(), t)
        elif tipo == "ding":
            _somar(mix, ding(), t)
        elif tipo == "riser_ate":
            dur = beat * 2
            _somar(mix, riser(rng, dur), t - dur)
    mix = mix[: int(duracao * SR)]
    # fade final curto e limitador suave
    f = int(0.4 * SR)
    mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.2)
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    bruto = saida + ".bruto.wav"
    with wave.open(bruto, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # normaliza para -14 LUFS com pico em -1 dBTP
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", bruto, "-af", "loudnorm=I=-14:TP=-1:LRA=11",
                    "-ar", str(SR), "-ac", "2", saida], check=True)
    os.remove(bruto)
    return saida
