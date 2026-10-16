"""Trilha do reel: sintetizada (8 estilos, arranjo em secoes) ou externa (Lyria/Gemini ou arquivo).

Por que existe a v2: a v1 tocava sempre a mesma progressao, o mesmo padrao de bateria e os mesmos
timbres; so mudavam tom e BPM, e todo reel soava igual. Agora cada reel sorteia (ou recebe) um
estilo, uma progressao, uma variacao de groove e uma melodia gerada, com intro, subida, drop e saida
alinhados ao roteiro do video.

Uso pelo motor de reels:
    info = sintetizar(saida_wav, duracao, bpm, seed, eventos, ffmpeg=..., drop_batida=..., estilo="phonk")
    info = trilha_externa(saida_wav, arquivo_mp3, duracao, bpm, eventos, ffmpeg=...)
"""
import json
import os
import subprocess
import wave

import numpy as np

SR = 44100

NOTAS = {"do": 0, "do#": 1, "re": 2, "re#": 3, "mi": 4, "fa": 5, "fa#": 6, "sol": 7, "sol#": 8, "la": 9,
         "la#": 10, "si": 11}
NOME_EN = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
ESCALAS = {"maior": [0, 2, 4, 5, 7, 9, 11], "menor": [0, 2, 3, 5, 7, 8, 10], "dorico": [0, 2, 3, 5, 7, 9, 10],
           "frigio": [0, 1, 3, 5, 7, 8, 10], "mixolidio": [0, 2, 4, 5, 7, 9, 10]}
# compatibilidade com specs antigos ("tom": "la_menor")
TONS_V1 = {"la_menor": ("la", "menor"), "do_maior": ("do", "maior"), "re_menor": ("re", "menor"),
           "mi_menor": ("mi", "menor"), "fa_maior": ("fa", "maior"), "sol_maior": ("sol", "maior")}

# Graus da escala (0 = tonica). Cada estilo sorteia uma progressao de 4 compassos.
PROGRESSOES = {
    "maior": [[0, 4, 5, 3], [0, 5, 3, 4], [3, 4, 0, 5], [0, 3, 5, 4], [5, 3, 0, 4]],
    "menor": [[0, 5, 2, 6], [0, 3, 4, 0], [0, 6, 5, 6], [0, 5, 3, 4], [0, 2, 6, 5]],
    "dorico": [[0, 3, 0, 3], [0, 6, 3, 0]],
    "frigio": [[0, 1, 0, 6], [0, 1, 5, 1]],
    "mixolidio": [[0, 6, 3, 0], [0, 3, 6, 3]],
}

# Padroes de 16 passos (1 compasso). x = forte, o = medio, . = nada. Varias variacoes por estilo.
ESTILOS = {
    "house": {
        "bpm": [120, 124, 126], "modos": ["menor", "dorico"], "meio_tempo": False, "swing": 0.0,
        "grooves": [
            {"bumbo": "x...x...x...x...", "caixa": "....x.......x...", "chimbal": "..x...x...x...x.", "shaker": "oooooooooooooooo"},
            {"bumbo": "x...x...x...x...", "caixa": "....x.......x..o", "chimbal": "..x...x...x...xo", "shaker": ".o.o.o.o.o.o.o.o"},
            {"bumbo": "x...x...x...x.o.", "caixa": "....x.......x...", "chimbal": "..x.o.x...x.o.x.", "shaker": "oooooooooooooooo"},
        ],
        "baixo": "pluck_baixo", "baixo_ritmo": "..x...x...x...x.", "acorde": "stab", "acorde_ritmo": "..x.....x.....x.",
        "lider": "sino", "densidade": 0.35, "sidechain": 0.7, "extras": [], "sfx": ["whoosh", "whoosh_rev", "tick"],
        "acento": "sino",
    },
    "trap": {
        "bpm": [130, 140, 145], "modos": ["menor", "frigio"], "meio_tempo": True, "swing": 0.0,
        "grooves": [
            {"bumbo": "x......x..x.....", "caixa": "........x.......", "chimbal": "x.x.x.x.x.x.xxxx", "rolo": True},
            {"bumbo": "x.....x...x..x..", "caixa": "........x.......", "chimbal": "x.xxx.x.x.x.x.xx", "rolo": True},
            {"bumbo": "x..x......x.....", "caixa": "........x......o", "chimbal": "xxx.x.x.xxx.x.x.", "rolo": True},
        ],
        "baixo": "808", "baixo_ritmo": "x......x..x.....", "acorde": "pad", "acorde_ritmo": "x...............",
        "lider": "sino", "densidade": 0.3, "sidechain": 0.0, "extras": [], "sfx": ["whoosh", "impacto", "fita"],
        "acento": "impacto",
    },
    "phonk": {
        "bpm": [130, 140, 150], "modos": ["frigio", "menor"], "meio_tempo": True, "swing": 0.0,
        "grooves": [
            {"bumbo": "x.....x...x.....", "caixa": "........x.......", "chimbal": "x.x.x.x.x.x.x.x.", "cowbell": True},
            {"bumbo": "x..x..x...x.....", "caixa": "........x.......", "chimbal": "xxxxxxxxxxxxxxxx", "cowbell": True},
        ],
        "baixo": "808_sujo", "baixo_ritmo": "x.....x...x.....", "acorde": "nenhum", "acorde_ritmo": "",
        "lider": "cowbell", "densidade": 0.55, "sidechain": 0.0, "extras": ["saturacao"], "sfx": ["whoosh", "impacto", "fita"],
        "acento": "impacto",
    },
    "funk": {  # batida brasileira (celula 3-3-2), timbres proprios
        "bpm": [125, 128, 130], "modos": ["menor"], "meio_tempo": False, "swing": 0.0,
        "grooves": [
            {"bumbo": "x..x..x...x..x..", "caixa": "....x.......x...", "chimbal": "x.x.x.x.x.x.x.x.", "tambor": "..x..x....x..x.."},
            {"bumbo": "x..x..x.x..x..x.", "caixa": "....x..o....x...", "chimbal": "..x...x...x...x.", "tambor": ".x..x..x.x..x..."},
        ],
        "baixo": "sub", "baixo_ritmo": "x..x..x...x..x..", "acorde": "stab", "acorde_ritmo": "x.....x.....x...",
        "lider": "pluck", "densidade": 0.3, "sidechain": 0.4, "extras": [], "sfx": ["whoosh", "tick", "impacto"],
        "acento": "impacto",
    },
    "lofi": {
        "bpm": [75, 82, 88], "modos": ["dorico", "maior", "menor"], "meio_tempo": False, "swing": 0.18,
        "grooves": [
            {"bumbo": "x.......x.x.....", "caixa": "....x.......x...", "chimbal": "x.x.x.x.x.x.x.x."},
            {"bumbo": "x......x..x.....", "caixa": "....x.......x..o", "chimbal": "x.xox.x.x.xox.x."},
        ],
        "baixo": "sub", "baixo_ritmo": "x.......x.......", "acorde": "piano", "acorde_ritmo": "x.......o.......",
        "lider": "piano", "densidade": 0.25, "sidechain": 0.2, "extras": ["vinil", "abafado"], "cama": 0.6, "sfx": ["whoosh_suave", "tick"],
        "acento": "sino",
    },
    "pop": {
        "bpm": [100, 110, 118], "modos": ["maior", "mixolidio"], "meio_tempo": False, "swing": 0.0,
        "grooves": [
            {"bumbo": "x.......x.x.....", "caixa": "....x.......x...", "chimbal": "x.x.x.x.x.x.x.x.", "palma": "....x.......x..."},
            {"bumbo": "x..x....x.......", "caixa": "....x.......x...", "chimbal": "xxxxxxxxxxxxxxxx", "palma": "....x.......x.x."},
        ],
        "baixo": "pluck_baixo", "baixo_ritmo": "x..x..x.x..x..x.", "acorde": "piano", "acorde_ritmo": "x..x..x...x..x..",
        "lider": "pluck", "densidade": 0.4, "sidechain": 0.35, "extras": [], "sfx": ["whoosh", "pop", "tick"],
        "acento": "sino",
    },
    "acustico": {  # violao (Karplus-Strong), shaker, palmas: bom para comida, servico, loja
        "bpm": [92, 100, 108], "modos": ["maior", "mixolidio"], "meio_tempo": False, "swing": 0.08,
        "grooves": [
            {"bumbo": "x.......x.......", "caixa": "", "chimbal": "", "shaker": "oooooooooooooooo", "palma": "....x.......x..."},
            {"bumbo": "x.....x.x.......", "caixa": "", "chimbal": "", "shaker": "o.oo.oo.o.oo.oo.", "palma": "....x.......x..."},
        ],
        "baixo": "sub", "baixo_ritmo": "x.......x.......", "acorde": "violao", "acorde_ritmo": "x..x..x...x.x...",
        "lider": "violao", "densidade": 0.3, "sidechain": 0.0, "extras": [], "cama": 0.35, "sfx": ["whoosh_suave", "pop"],
        "acento": "sino",
    },
    "cinematico": {  # sem bumbo reto: drone, ostinato de cordas, tambores grandes e braam no drop
        "bpm": [90, 100, 110], "modos": ["menor", "frigio"], "meio_tempo": False, "swing": 0.0,
        "grooves": [
            {"bumbo": "", "caixa": "", "chimbal": "", "tambor": "x.....x...x.....", "ostinato": "xoxoxoxoxoxoxoxo"},
            {"bumbo": "", "caixa": "", "chimbal": "", "tambor": "x..x..x.x.......", "ostinato": "x.xox.xox.xox.xo"},
        ],
        "baixo": "drone", "baixo_ritmo": "x...............", "acorde": "cordas", "acorde_ritmo": "x...............",
        "lider": "nenhum", "densidade": 0.0, "sidechain": 0.0, "extras": ["reverb_grande"],
        "sfx": ["whoosh", "impacto", "whoosh_rev"], "acento": "braam",
    },
}

APELIDOS = {"trap_br": "trap", "drift": "phonk", "brega": "funk", "funk_br": "funk", "eletronico": "house",
            "corporativo": "acustico", "epico": "cinematico", "cinema": "cinematico", "chill": "lofi"}


def estilos_disponiveis():
    return sorted(ESTILOS)


def resolver_estilo(estilo, seed, evitar=None, bpm=None):
    """'auto' ou vazio sorteia pelo seed, pulando os estilos em `evitar` (os ultimos usados).
    Com `bpm`, o sorteio fica entre os estilos cujo andamento combina com o do video."""
    if estilo and estilo != "auto":
        e = APELIDOS.get(estilo, estilo)
        if e not in ESTILOS:
            raise ValueError(f"estilo de trilha desconhecido: {estilo}. Opcoes: {', '.join(estilos_disponiveis())}")
        return e
    opcoes = [e for e in estilos_disponiveis() if e not in (evitar or [])] or estilos_disponiveis()
    if bpm:
        cabe = [e for e in opcoes if min(ESTILOS[e]["bpm"]) - 12 <= bpm <= max(ESTILOS[e]["bpm"]) + 8]
        opcoes = cabe or opcoes
    # rodizio: seeds seguidos caem em estilos diferentes (ordem fixa embaralhada uma vez)
    ordem = list(np.random.default_rng(2026).permutation(opcoes))
    return str(ordem[seed % len(ordem)])


def bpm_sugerido(estilo, seed):
    """BPM do estilo. Estilos de meio tempo (trap, phonk) usam o BPM cheio; os cortes do video caem na batida."""
    e = ESTILOS[resolver_estilo(estilo, seed)]
    return float(e["bpm"][np.random.default_rng(seed + 3).integers(len(e["bpm"]))])


# ---------------------------------------------------------------- utilitarios de sinal

def _env(n, ataque, queda):
    t = np.arange(n) / SR
    e = np.exp(-t / max(queda, 1e-4))
    a = int(ataque * SR)
    if 0 < a < n:
        e[:a] *= np.linspace(0, 1, a)
    return e


def _adsr(n, a, d, s, r):
    e = np.full(n, s, dtype=float)
    ia, idd, ir = int(a * SR), int(d * SR), int(r * SR)
    ia = min(ia, n)
    e[:ia] = np.linspace(0, 1, ia) if ia else e[:ia]
    fim_d = min(n, ia + idd)
    if fim_d > ia:
        e[ia:fim_d] = np.linspace(1, s, fim_d - ia)
    if ir and n > ir:
        e[-ir:] *= np.linspace(1, 0, ir)
    return e


def _somar(buf, sinal, t, ganho=1.0):
    """Soma um sinal mono ou estereo (n, 2) no buffer estereo a partir de t segundos."""
    i = int(round(t * SR))
    if sinal.ndim == 1:
        sinal = np.stack([sinal, sinal], axis=1)
    if i >= len(buf) or i + len(sinal) <= 0:
        return
    j0 = max(0, -i)
    i = max(0, i)
    n = min(len(sinal) - j0, len(buf) - i)
    buf[i:i + n] += sinal[j0:j0 + n] * ganho


def _pan(x, p):
    """p em -1..1 (lei de potencia constante)."""
    ang = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis=1)


def _passa_alta(x):
    return np.concatenate([[0.0], np.diff(x)])


def _filtro_fft(x, corte, tipo="baixa"):
    """Filtro estatico no dominio da frequencia (rapido, sem scipy)."""
    if len(x) < 8:
        return x
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    if tipo == "baixa":
        h = 1 / np.sqrt(1 + (f / max(corte, 1)) ** 4)
    else:
        h = 1 / np.sqrt(1 + (max(corte, 1) / np.maximum(f, 1e-3)) ** 4)
    if X.ndim == 2:
        h = h[:, None]
    return np.fft.irfft(X * h, n=len(x), axis=0)


def _varredura(x, cortes, bloco=4096):
    """Filtro passa-baixa variando no tempo: `cortes` e uma funcao t(0..1) -> Hz. Blocos com sobreposicao."""
    n = len(x)
    if n < bloco:
        return _filtro_fft(x, cortes(1.0))
    saida = np.zeros_like(x)
    peso = np.zeros(n)
    janela = np.hanning(bloco)
    passo = bloco // 2
    for i in range(0, n, passo):
        seg = x[i:i + bloco]
        m = len(seg)
        w = janela[:m] if m == bloco else np.hanning(m) if m > 2 else np.ones(m)
        y = _filtro_fft(seg * (w[:, None] if seg.ndim == 2 else w), cortes(min(1.0, (i + m / 2) / n)))
        saida[i:i + m] += y
        peso[i:i + m] += w
    peso[peso < 1e-3] = 1.0
    return saida / (peso[:, None] if x.ndim == 2 else peso)


def _reverb(x, segundos=1.6, mistura=0.25, seed=0, brilho=6000):
    """Reverb por convolucao com ruido de decaimento exponencial (estereo decorrelacionado)."""
    rng = np.random.default_rng(seed)
    n = int(segundos * SR)
    t = np.arange(n) / SR
    dec = np.exp(-t * 6.9 / segundos)
    saida = np.zeros_like(x)
    for c in range(2):
        ir = rng.standard_normal(n) * dec
        ir = _filtro_fft(ir, brilho)
        ir[: int(0.012 * SR)] = 0  # pre-delay
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        L = len(x) + n
        N = 1 << int(np.ceil(np.log2(L)))
        y = np.fft.irfft(np.fft.rfft(x[:, c], N) * np.fft.rfft(ir, N), N)[: len(x)]
        saida[:, c] = y
    return x * (1 - mistura) + saida * mistura


def _passos(padrao):
    """'x..o' -> lista de (passo, velocidade)."""
    return [(i, 1.0 if ch == "x" else 0.6) for i, ch in enumerate(padrao or "") if ch in "xo"]


# ---------------------------------------------------------------- bateria

def bumbo(estilo="padrao", rng=None):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    if estilo == "lofi":
        freq, q = 50 + 70 * np.exp(-t * 35), 0.22
    elif estilo in ("trap", "phonk"):
        freq, q = 48 + 130 * np.exp(-t * 40), 0.18
    else:
        freq, q = 45 + 110 * np.exp(-t * 28), 0.16
    s = np.sin(2 * np.pi * np.cumsum(freq) / SR) * _env(n, 0.001, q)
    clique = _passa_alta(rng.standard_normal(int(0.004 * SR))) * 0.3 if rng is not None else 0
    s[: int(0.004 * SR)] += clique
    return np.tanh(s * 1.4) * 0.9


def caixa(rng, estilo="padrao"):
    n = int(0.28 * SR)
    ruido = _passa_alta(rng.standard_normal(n)) * 0.6
    corpo = np.sin(2 * np.pi * (180 + 40 * np.exp(-np.arange(n) / SR * 30)) * np.arange(n) / SR) * 0.45
    q = 0.1 if estilo in ("trap", "phonk") else 0.07
    s = (ruido + corpo) * _env(n, 0.001, q)
    if estilo == "lofi":
        s = _filtro_fft(s, 3500)
    return s * 0.55


def palma(rng):
    n = int(0.25 * SR)
    s = np.zeros(n)
    for k, atraso in enumerate((0, 0.011, 0.022)):
        i = int(atraso * SR)
        r = _passa_alta(rng.standard_normal(n - i)) * _env(n - i, 0.0005, 0.012 if k < 2 else 0.09)
        s[i:] += r
    return _filtro_fft(s, 9000) * 0.4


def chimbal(rng, aberto=False, vel=1.0):
    n = int((0.2 if aberto else 0.05) * SR)
    r = _passa_alta(_passa_alta(rng.standard_normal(n)))
    return r * _env(n, 0.0005, 0.07 if aberto else 0.014) * 0.2 * vel


def shaker(rng, vel=1.0):
    n = int(0.07 * SR)
    r = _passa_alta(rng.standard_normal(n))
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 3
    return r * env * 0.08 * vel


def tambor(freq=70, dur=0.9, rng=None):
    """Tambor grande (taiko/surdo): seno com queda de pitch + ruido."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 0.6 * np.exp(-t * 18))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, dur * 0.35)
    if rng is not None:
        s += _filtro_fft(rng.standard_normal(n), 900) * _env(n, 0.001, 0.05) * 0.4
    return np.tanh(s * 1.5) * 0.8


def cowbell(freq=560, dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    q = lambda f: np.sign(np.sin(2 * np.pi * f * t))  # noqa: E731
    s = (q(freq) + q(freq * 1.48)) * 0.5
    s = _filtro_fft(s, 4500) * _env(n, 0.001, dur * 0.3)
    return s * 0.28


# ---------------------------------------------------------------- instrumentos tonais

def _serra(freq, n, detune=(0.995, 1.0, 1.005), harm=14):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for d in detune:
        f = freq * d
        kmax = max(1, min(harm, int((SR / 2) / max(f, 1))))
        for k in range(1, kmax + 1):
            s += np.sin(2 * np.pi * f * k * t + d * k) / k
    return s / (len(detune) * 1.6)


def violao(freq, dur, rng, brilho=0.5):
    """Karplus-Strong vetorizado por periodo."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    y = np.zeros(n + p + 1)
    y[:p] = rng.uniform(-1, 1, p)
    y[:p] = _filtro_fft(y[:p], 2000 + 6000 * brilho) if p > 8 else y[:p]
    perda = 0.996
    i = p
    while i < n + p:
        fim = min(i + p, n + p)
        a = y[i - p:fim - p]
        b = y[i - p + 1:fim - p + 1] if fim - p + 1 <= len(y) else np.append(y[i - p + 1:], 0)
        y[i:fim] = perda * 0.5 * (a + b[: fim - i])
        i = fim
    return y[p:n + p] * _env(n, 0.001, dur) * 0.45


def tocar(timbre, freq, dur, rng, vel=1.0):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    if timbre == "pad":
        s = _serra(freq, n, harm=8)
        s = _filtro_fft(s, 1800)
        return s * _adsr(n, min(0.4, dur / 3), 0.2, 0.8, min(0.6, dur / 3)) * 0.10 * vel
    if timbre == "cordas":
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        s = sum(np.sin(2 * np.pi * np.cumsum(np.full(n, freq * d) * vib) / SR * k) / k
                for d in (0.997, 1.003) for k in range(1, 7))
        s = _filtro_fft(s, 2600)
        return s * _adsr(n, min(0.5, dur / 3), 0.3, 0.85, min(0.8, dur / 3)) * 0.05 * vel
    if timbre == "stab":
        s = _filtro_fft(_serra(freq, n, harm=12), 2400)
        return s * _env(n, 0.003, 0.12) * 0.22 * vel
    if timbre == "piano":
        s = sum(np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (2 + k * 1.5)) / k for k in range(1, 7))
        trem = 1 + 0.03 * np.sin(2 * np.pi * 4.5 * t)  # rhodes leve
        return s * trem * _env(n, 0.003, max(0.4, dur * 0.7)) * 0.22 * vel
    if timbre == "pluck":
        s = _serra(freq, n, detune=(0.998, 1.002), harm=10)
        s = _varredura(s, lambda x: 5000 * (1 - x) + 600) if n > 8192 else _filtro_fft(s, 2500)
        return s * _env(n, 0.002, 0.18) * 0.25 * vel
    if timbre == "sino":
        s = np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 6)
        return s * _env(n, 0.001, 0.5) * 0.18 * vel
    if timbre == "violao":
        return violao(freq, max(dur, 0.6), rng) * vel
    if timbre == "cowbell":
        return cowbell(freq * 2, min(dur, 0.35)) * vel
    if timbre in ("808", "808_sujo"):
        f = freq * (1 + 0.5 * np.exp(-t * 40))  # ataque com queda
        s = np.sin(2 * np.pi * np.cumsum(f) / SR)
        s = s * _adsr(n, 0.002, 0.1, 0.85, min(0.15, dur / 3))
        s = np.tanh(s * (3.5 if timbre == "808_sujo" else 1.3))
        return s * 0.5 * vel
    if timbre == "sub":
        s = np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(4 * np.pi * freq * t)
        return s * _adsr(n, 0.005, 0.05, 0.9, min(0.08, dur / 3)) * 0.42 * vel
    if timbre == "pluck_baixo":
        s = _filtro_fft(_serra(freq, n, detune=(1.0,), harm=10), 900)
        return s * _env(n, 0.003, dur * 0.6) * 0.5 * vel
    if timbre == "drone":
        s = _serra(freq, n, detune=(0.993, 1.0, 1.007), harm=6) + 0.6 * np.sin(2 * np.pi * freq / 2 * t)
        s = _filtro_fft(s, 500)
        return s * _adsr(n, min(1.0, dur / 3), 0.5, 0.9, min(1.0, dur / 3)) * 0.18 * vel
    return np.sin(2 * np.pi * freq * t) * _env(n, 0.002, dur / 3) * 0.3 * vel


# ---------------------------------------------------------------- efeitos sonoros (variam por corte)

def sfx(tipo, rng, dur=None):
    if tipo in ("whoosh", "whoosh_suave"):
        d = dur or rng.uniform(0.35, 0.6)
        n = int(d * SR)
        x = np.linspace(0, 1, n)
        r = rng.standard_normal(n)
        sobe = rng.random() < 0.5
        s = _varredura(r, (lambda u: 300 + 7000 * u) if sobe else (lambda u: 7300 - 7000 * u))
        s *= np.sin(np.pi * x) ** 2
        return s * (0.12 if tipo == "whoosh_suave" else 0.3)
    if tipo == "whoosh_rev":
        n = int((dur or 0.7) * SR)
        x = np.linspace(0, 1, n)
        s = _varredura(rng.standard_normal(n), lambda u: 400 + 9000 * u ** 2) * x ** 3
        return s * 0.3
    if tipo == "impacto":
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        boom = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 9)) / SR) * _env(n, 0.001, 0.5)
        ruido = _filtro_fft(rng.standard_normal(n), 2500) * _env(n, 0.001, 0.15) * 0.5
        return np.tanh((boom + ruido) * 1.6) * 0.55
    if tipo == "braam":
        n = int(2.2 * SR)
        s = _serra(55, n, detune=(0.99, 1.0, 1.01), harm=20) + _serra(82.4, n, detune=(0.995, 1.005), harm=16)
        s = _varredura(s, lambda u: 2800 * (1 - u) + 300)
        return np.tanh(s * 2.0) * _adsr(n, 0.02, 0.3, 0.7, 1.2) * 0.35
    if tipo == "pop":
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f0 = rng.uniform(420, 680)
        f = f0 + 600 * t / 0.09
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03) * 0.3
    if tipo == "tick":
        n = int(0.03 * SR)
        return _passa_alta(rng.standard_normal(n)) * _env(n, 0.0003, 0.006) * 0.35
    if tipo == "fita":  # "tape stop" curto
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        f = 300 * (1 - t / 0.4) ** 2 + 30
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / 0.4) * 0.25
    if tipo == "sino":
        return tocar("sino", 1318.5, 0.9, rng) + tocar("sino", 1975.5, 0.9, rng) * 0.6
    if tipo == "riser":
        d = dur or 1.0
        n = int(d * SR)
        u = np.linspace(0, 1, n)
        f = 200 + 1400 * u ** 2
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10 + _varredura(rng.standard_normal(n), lambda v: 500 + 9000 * v ** 2) * 0.16
        return s * u ** 2
    return np.zeros(1)


# ---------------------------------------------------------------- composicao

def _tonica(nome_tom, modo, seed):
    if nome_tom and nome_tom in TONS_V1:
        nota, modo = TONS_V1[nome_tom]
        return NOTAS[nota], modo
    if nome_tom and "_" in nome_tom:
        nota, m = nome_tom.split("_", 1)
        if nota in NOTAS and m in ESCALAS:
            return NOTAS[nota], m
    return int(np.random.default_rng(seed).integers(12)), modo


def _freq(semitom_abs, oitava):
    """semitom_abs: 0=Do. oitava 4 = Do4 (261,63 Hz)."""
    return 261.63 * 2 ** ((semitom_abs - 0) / 12 + (oitava - 4))


def _acorde(escala, grau, tonica, sete=False):
    graus = [grau, grau + 2, grau + 4] + ([grau + 6] if sete else [])
    return [tonica + escala[g % 7] + 12 * (g // 7) for g in graus]


def _motivo(rng, escala, densidade, compassos=1):
    """Ritmo + graus de 1 compasso (16 passos). Notas fortes caem em tons do acorde (0, 2, 4)."""
    notas = []
    for p in range(16 * compassos):
        forte = p % 4 == 0
        if rng.random() < (densidade * (1.6 if forte else 0.8)):
            grau = int(rng.choice([0, 2, 4])) if forte else int(rng.choice([0, 1, 2, 3, 4, 5, 6, 7]))
            dur = int(rng.choice([1, 2, 2, 3, 4]))
            notas.append((p, grau, dur))
    return notas or [(0, 0, 4), (8, 2, 4)]


def _secoes(n_compassos, drop_compasso):
    """Rotula cada compasso: intro, subida, drop, corpo, saida."""
    rot = ["corpo"] * n_compassos
    if drop_compasso is not None and 1 <= drop_compasso < n_compassos:
        for c in range(n_compassos):
            if c < drop_compasso - 1:
                rot[c] = "intro" if c == 0 else "corpo_leve"
            elif c == drop_compasso - 1:
                rot[c] = "subida"
            else:
                k = c - drop_compasso
                rot[c] = "drop_b" if (k // 4) % 2 == 1 else "drop"
                if k % 8 == 7 and c < n_compassos - 2:
                    rot[c] = "respiro"
    else:
        if n_compassos >= 3:
            rot[0] = "intro"
        meio = n_compassos // 2
        for c in range(meio, n_compassos):
            rot[c] = "corpo_b"
        if n_compassos >= 6:
            rot[meio - 1] = "respiro"
    if n_compassos >= 4:
        rot[-1] = "saida" if rot[-1] != "subida" else rot[-1]
    return rot


CAMADAS = {  # bateria, baixo, acorde, lider, filtro(0..1 = aberto)
    "intro": (0.0, 0.0, 1.0, 0.0, 0.25),
    "corpo_leve": (0.6, 0.7, 1.0, 0.0, 0.55),
    "subida": (0.8, 0.6, 1.0, 0.0, 0.6),
    "corpo": (1.0, 1.0, 1.0, 0.0, 1.0),
    "corpo_b": (1.0, 1.0, 0.9, 1.0, 1.0),
    "drop": (1.0, 1.0, 1.0, 1.0, 1.0),
    "drop_b": (1.0, 1.0, 1.0, 1.0, 1.0),
    "respiro": (0.35, 0.5, 1.0, 0.0, 0.55),
    "saida": (0.5, 0.6, 1.0, 0.6, 0.7),
}


def sintetizar(saida, duracao, bpm, seed, eventos, ffmpeg="ffmpeg", tom=None, drop_batida=None, estilo=None,
               evitar=None, info_saida=None):
    """Gera a trilha. eventos: lista de (tempo_s, tipo) com tipo em whoosh|pop|ding|riser_ate.

    Retorna um dicionario com o que foi usado (estilo, tom, progressao, groove) para registrar no historico
    e evitar repetir no proximo reel.
    """
    nome_estilo = resolver_estilo(estilo, seed, evitar, bpm)
    rng = np.random.default_rng(seed * 101 + estilos_disponiveis().index(nome_estilo))
    E = ESTILOS[nome_estilo]
    beat = 60.0 / bpm
    passo = beat / 4
    meio = E["meio_tempo"]
    compasso = beat * 4
    n_comp = int(np.ceil(duracao / compasso)) + 1
    drop_comp = int(drop_batida // 4) if drop_batida else None
    secoes = _secoes(n_comp, drop_comp)

    modo = E["modos"][int(rng.integers(len(E["modos"])))]
    tonica, modo = _tonica(tom, modo, int(rng.integers(1 << 30)))
    escala = ESCALAS[modo]
    prog = PROGRESSOES[modo][int(rng.integers(len(PROGRESSOES[modo])))]
    grooves = E["grooves"]
    g_a = int(rng.integers(len(grooves)))
    g_b = (g_a + 1) % len(grooves)
    motivo = _motivo(rng, escala, E["densidade"]) if E["densidade"] > 0 else []
    resposta = _motivo(rng, escala, E["densidade"]) if E["densidade"] > 0 else []

    N = int((duracao + 2.5) * SR)
    bat = np.zeros((N, 2))
    baixo = np.zeros((N, 2))
    harm = np.zeros((N, 2))
    lider = np.zeros((N, 2))
    fx = np.zeros((N, 2))
    gatilhos_bumbo = []

    k_bumbo = bumbo(nome_estilo, rng)
    k_caixa = caixa(rng, nome_estilo)
    k_palma = palma(rng)

    def tempo(c, p):
        t = c * compasso + p * passo
        if E["swing"] and p % 2 == 1:
            t += passo * E["swing"]
        return t + rng.normal(0, 0.002) if nome_estilo in ("lofi", "acustico") else t

    for c in range(n_comp):
        t0 = c * compasso
        if t0 >= duracao:
            break
        sec = secoes[c]
        l_bat, l_baixo, l_acorde, l_lider, _ = CAMADAS[sec]
        if E["acorde"] == "nenhum" and l_lider == 0:
            l_lider = 0.7  # sem acordes, a melodia segura a intro
        G = grooves[g_b if sec in ("corpo_b", "drop") else (g_b + 1) % len(grooves) if sec == "drop_b" else g_a]
        if sec == "intro" and l_bat == 0:  # intro com um pulso leve, nunca muda
            for p, v in _passos(G.get("chimbal") or G.get("shaker") or "x...x...x...x..."):
                _somar(bat, _pan(chimbal(rng, vel=0.45 * v), 0.25), tempo(c, p))
        grau = prog[c % len(prog)]
        notas_acorde = _acorde(escala, grau, tonica, sete=nome_estilo in ("lofi", "acustico", "pop"))
        ultimo = c + 1 < n_comp and secoes[c + 1] != sec

        # ---- bateria
        if l_bat > 0:
            for p, v in _passos(G.get("bumbo")):
                _somar(bat, k_bumbo * v * l_bat, tempo(c, p))
                gatilhos_bumbo.append(tempo(c, p))
            for p, v in _passos(G.get("caixa")):
                _somar(bat, _pan(k_caixa, 0.05) * v * l_bat, tempo(c, p))
            for p, v in _passos(G.get("palma")):
                _somar(bat, _pan(k_palma, -0.1) * v * l_bat, tempo(c, p))
            for p, v in _passos(G.get("chimbal")):
                _somar(bat, _pan(chimbal(rng, aberto=(v < 1 and nome_estilo == "house"), vel=v), 0.25) * l_bat,
                       tempo(c, p))
            for p, v in _passos(G.get("shaker")):
                _somar(bat, _pan(shaker(rng, v), -0.35) * l_bat, tempo(c, p))
            for p, v in _passos(G.get("tambor")):
                f = 62 if nome_estilo == "cinematico" else 140
                _somar(bat, _pan(tambor(f * (1.0 if v == 1 else 1.3), 0.9 if f < 100 else 0.25, rng), 0.0) * v * l_bat * 0.8,
                       tempo(c, p))
            if G.get("rolo") and (ultimo or c % 2 == 1):  # rolo de chimbal do trap
                ini = 12 if not ultimo else 8
                div = int(rng.choice([2, 3]))
                for k in range((16 - ini) * div):
                    _somar(bat, _pan(chimbal(rng, vel=0.5 + 0.5 * k / ((16 - ini) * div)), 0.25) * l_bat,
                           t0 + (ini + k / div) * passo)
            if G.get("cowbell"):
                pass  # o cowbell do phonk e o lider (melodia)
            if ultimo and nome_estilo not in ("trap", "phonk", "cinematico"):  # virada de caixa
                for k in range(4 if rng.random() < 0.5 else 8):
                    _somar(bat, _pan(k_caixa * (0.4 + 0.08 * k), 0.05), t0 + (12 + k * (4 / (4 if k < 4 else 8))) * passo * (1 if k < 4 else 0.5))
        if nome_estilo == "cinematico" and l_bat > 0:  # ostinato de cordas
            for p, v in _passos(G.get("ostinato")):
                nota = notas_acorde[0] + (12 if v == 1 else 19)
                _somar(harm, _pan(tocar("stab", _freq(nota, 3), passo * 0.9, rng, 0.7 * v), 0.3), tempo(c, p))

        # ---- baixo
        if l_baixo > 0:
            raiz = notas_acorde[0] % 12 + tonica - tonica
            for p, v in _passos(E["baixo_ritmo"]):
                dur = passo * (6 if E["baixo"] in ("808", "808_sujo", "drone") else 2.5)
                if E["baixo"] == "drone":
                    dur = compasso
                oit = 1 if E["baixo"] in ("808", "808_sujo", "sub", "drone") else 2
                _somar(baixo, tocar(E["baixo"], _freq(raiz, oit), dur, rng, v * l_baixo), tempo(c, p))

        # ---- harmonia
        if E["acorde"] != "nenhum" and l_acorde > 0:
            ritmo = _passos(E["acorde_ritmo"])
            for p, v in ritmo:
                dur = compasso if len(ritmo) == 1 else passo * (3 if E["acorde"] != "violao" else 6)
                for j, nota in enumerate(notas_acorde):
                    atraso = j * 0.012 if E["acorde"] in ("violao", "piano") else 0
                    _somar(harm, _pan(tocar(E["acorde"], _freq(nota, 3 if E["acorde"] != "stab" else 4), dur, rng,
                                            v * l_acorde), (j - 1) * 0.35), tempo(c, p) + atraso)

        if E.get("cama"):  # pad baixo continuo: tira os buracos entre os golpes
            for j, nota in enumerate(notas_acorde[:3]):
                _somar(harm, _pan(tocar("pad", _freq(nota, 3), compasso * 1.05, rng, E["cama"]), (j - 1) * 0.5), t0)

        # ---- melodia (motivo e resposta alternados)
        if E["lider"] != "nenhum" and l_lider > 0 and motivo:
            frase = motivo if (c % 4) in (0, 2) else resposta
            oit = 5 if E["lider"] in ("sino", "pluck") else 4
            if sec == "drop_b":  # segunda metade do drop: melodia uma oitava acima e com a resposta primeiro
                frase = resposta if (c % 4) in (0, 2) else motivo
                oit += 1 if E["lider"] not in ("cowbell",) else 0
            for p, g, d in frase:
                nota = tonica + escala[(grau + g) % 7] + 12 * ((grau + g) // 7)
                _somar(lider, _pan(tocar(E["lider"], _freq(nota, oit), passo * d, rng, 0.9 * l_lider), 0.2),
                       tempo(c, p))

    # ---- efeitos nos cortes: variados, sem repetir sempre o mesmo
    paleta = E["sfx"]
    ultimo_sfx = None
    for t, tipo in eventos:
        if tipo == "whoosh":
            opcoes = [s for s in paleta if s != ultimo_sfx and s not in ("impacto", "pop", "tick")] or ["whoosh"]
            esc = opcoes[int(rng.integers(len(opcoes)))]
            s = sfx(esc, rng)
            _somar(fx, _pan(s, float(rng.uniform(-0.5, 0.5))), t - (len(s) / SR if esc == "whoosh_rev" else len(s) / SR / 2))
            ultimo_sfx = esc
        elif tipo == "pop":
            if rng.random() < 0.55:  # nem todo corte ganha "pop"
                esc = "tick" if "tick" in paleta and rng.random() < 0.5 else "pop"
                _somar(fx, _pan(sfx(esc, rng), float(rng.uniform(-0.3, 0.3))), t)
        elif tipo == "ding":
            _somar(fx, sfx(E["acento"], rng), t)
            if E["acento"] == "braam":
                _somar(fx, sfx("impacto", rng) * 0.8, t)
        elif tipo == "riser_ate":
            d = beat * 2
            _somar(fx, sfx("riser", rng, d), t - d)

    # ---- mixagem
    total = int(duracao * SR)
    filtro = np.ones(total)
    for c in range(n_comp):
        a, b = int(c * compasso * SR), min(total, int((c + 1) * compasso * SR))
        if a >= total:
            break
        filtro[a:b] = CAMADAS[secoes[c]][4]
    filtro = np.convolve(filtro, np.ones(2048) / 2048, mode="same")

    def corte(u):
        i = min(total - 1, int(u * total))
        return 300 + filtro[i] ** 2 * 15000

    harm = harm[:total]
    lider = lider[:total]
    baixo = baixo[:total]
    bat = bat[:total]
    fx = fx[:total]
    if filtro.min() < 0.99:
        harm = _varredura(harm, corte)
        lider = _varredura(lider, corte)
    rev_s = 2.8 if "reverb_grande" in E["extras"] else 1.4
    harm = _reverb(harm, rev_s, 0.35 if "reverb_grande" in E["extras"] else 0.22, seed)
    lider = _reverb(lider, rev_s, 0.25, seed + 1)
    fx = _reverb(fx, 1.2, 0.18, seed + 2)

    if E["sidechain"] > 0 and gatilhos_bumbo:  # "respiracao" do baixo e dos acordes no bumbo
        sc = np.ones(total)
        dur_sc = int(min(beat * 0.9, 0.35) * SR)
        curva = 1 - E["sidechain"] * np.exp(-np.arange(dur_sc) / SR / (dur_sc / SR / 3))
        for t in gatilhos_bumbo:
            i = int(t * SR)
            if 0 <= i < total:
                m = min(dur_sc, total - i)
                sc[i:i + m] = np.minimum(sc[i:i + m], curva[:m])
        baixo *= sc[:, None]
        harm *= sc[:, None]

    mix = bat * 0.9 + baixo * 0.85 + harm * 1.0 + lider * 0.75 + fx * 0.9
    if "vinil" in E["extras"]:
        chiado = _filtro_fft(rng.standard_normal(total), 5000, "alta") * 0.012
        estalos = (rng.random(total) > 0.99985) * rng.uniform(0.05, 0.2, total)
        mix += np.stack([chiado + estalos, chiado + estalos], axis=1)
    if "abafado" in E["extras"]:
        mix = _filtro_fft(mix, 7000)
    if "saturacao" in E["extras"]:
        mix = np.tanh(mix * 1.6) / 1.2

    f = int(0.5 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    mix = np.tanh(mix * 1.1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    _gravar(mix, saida, ffmpeg)
    info = {"fonte": "sintetizada", "estilo": nome_estilo, "bpm": bpm, "tom": f"{NOME_EN[tonica % 12]} {modo}",
            "progressao": prog, "groove": [g_a, g_b], "secoes": secoes[:int(np.ceil(duracao / compasso))]}
    if info_saida:
        with open(info_saida, "w", encoding="utf-8") as fh:
            json.dump(info, fh, ensure_ascii=False, indent=2)
    return info


def bandas(mix):
    """Parte da energia em grave (<120 Hz), médio e agudo (>2 kHz)."""
    m = mix.mean(axis=1) if mix.ndim == 2 else mix
    X = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / SR)
    tot = X.sum() + 1e-12
    return {"grave": float(X[f < 120].sum() / tot), "medio": float(X[(f >= 120) & (f < 2000)].sum() / tot),
            "agudo": float(X[f >= 2000].sum() / tot)}


def masterizar_celular(mix, alvo_grave=0.25):
    """O alto-falante do celular quase não toca abaixo de 120 Hz. Grave dominante = música fraca e abafada no
    telefone, mesmo a -14 LUFS. Aqui: corta subsônico, traz o grave para ~25% da energia e soma harmônicos do
    baixo (saturação filtrada acima de 120 Hz) para o grave continuar "existindo" no celular.
    Referência de equilíbrio: perícia do criador-de-carrosseis-simples (Felipe Borges), grave ~17% e agudo ~3,5%."""
    antes = bandas(mix)
    if antes["grave"] <= alvo_grave + 0.05:
        return mix, antes, antes
    X = np.fft.rfft(mix, axis=0)
    f = np.fft.rfftfreq(len(mix), 1 / SR)[:, None]
    passa_alta = 1 / np.sqrt(1 + (30 / np.maximum(f, 1e-3)) ** 6)       # corta < 30 Hz
    grave = 1 / np.sqrt(1 + (f / 120) ** 4)                               # faixa < 120 Hz
    ganho = np.sqrt(alvo_grave * (1 - antes["grave"]) / ((1 - alvo_grave) * antes["grave"]))
    H = passa_alta * (grave * ganho + (1 - grave))
    baixo_original = np.fft.irfft(X * grave, n=len(mix), axis=0)
    y = np.fft.irfft(X * H, n=len(mix), axis=0)
    # harmônicos do baixo: satura e guarda só o que fica acima de 120 Hz (o celular toca isso)
    sat = np.tanh(baixo_original * 4.0)
    S = np.fft.rfft(sat, axis=0)
    harm = np.fft.irfft(S * (1 - grave) * (1 / np.sqrt(1 + (f / 1500) ** 4)), n=len(mix), axis=0)
    y = y + harm * 0.18 * (np.abs(y).max() / (np.abs(harm).max() + 1e-9))
    depois = bandas(y)
    if depois["agudo"] > 0.12:  # chimbal e harmônicos não podem ficar estridentes
        Y = np.fft.rfft(y, axis=0)
        alvo = 0.10
        g = np.sqrt(alvo * (1 - depois["agudo"]) / ((1 - alvo) * depois["agudo"]))
        prat = 1 / np.sqrt(1 + (2000 / np.maximum(f, 1e-3)) ** 4)          # faixa > 2 kHz
        y = np.fft.irfft(Y * (prat * g + (1 - prat)), n=len(y), axis=0)
    y /= max(1e-6, np.abs(y).max()) / 0.9
    return y, antes, bandas(y)


def _gravar(mix, saida, ffmpeg, celular=True):
    """Grava WAV estéreo, masteriza para celular e normaliza para -14 LUFS com pico em -1 dBTP."""
    if celular:
        mix, _, _ = masterizar_celular(mix)
    bruto = saida + ".bruto.wav"
    with wave.open(bruto, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", bruto, "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false",
                    "-ar", str(SR), "-ac", "2", saida], check=True)
    os.remove(bruto)


# ---------------------------------------------------------------- trilha externa (Lyria/Gemini ou arquivo)

def _ler_audio(arquivo, ffmpeg):
    bruto = subprocess.run([ffmpeg, "-loglevel", "error", "-i", arquivo, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                           check=True, capture_output=True).stdout
    return np.frombuffer(bruto, dtype=np.float32).reshape(-1, 2).astype(float)


def _envelope_ataques(x):
    mono = x.mean(axis=1)
    h = 512
    n = len(mono) // h
    e = np.sqrt((mono[: n * h].reshape(n, h) ** 2).mean(axis=1))
    d = np.maximum(0, np.diff(e, prepend=e[:1]))
    return d / (d.max() + 1e-9), h


def alinhar_ao_grid(x, bpm, max_desloc=6.0):
    """Procura, nos primeiros segundos, o deslocamento cujos ataques mais coincidem com o grid de batidas."""
    env, h = _envelope_ataques(x)
    fps = SR / h
    beat = 60.0 / bpm
    melhor, melhor_t = -1, 0.0
    for d in np.arange(0, min(max_desloc, len(x) / SR / 3), 1 / fps):
        idx = (d + np.arange(0, 12) * beat) * fps
        idx = idx[idx < len(env) - 1].astype(int)
        if len(idx) < 4:
            break
        s = env[idx].mean()
        if s > melhor:
            melhor, melhor_t = s, float(d)
    return melhor_t


def trilha_externa(saida, arquivo, duracao, bpm, eventos, ffmpeg="ffmpeg", inicio=None, volume_sfx=0.8, seed=1,
                   alinhar=True):
    """Usa uma musica pronta (Lyria/Gemini, biblioteca licenciada ou trilha do cliente) e soma os efeitos dos cortes."""
    rng = np.random.default_rng(seed)
    x = _ler_audio(arquivo, ffmpeg)
    ini = inicio if inicio is not None else (alinhar_ao_grid(x, bpm) if alinhar else 0.0)
    total = int(duracao * SR)
    trecho = x[int(ini * SR): int(ini * SR) + total]
    if len(trecho) < total:  # musica curta: repete com cruzamento
        reps = [trecho]
        while sum(len(r) for r in reps) < total:
            reps.append(x)
        trecho = np.concatenate(reps)[:total]
    mix = trecho.copy()
    fx = np.zeros((total + SR, 2))
    for t, tipo in eventos:
        if tipo == "whoosh" and rng.random() < 0.6:
            s = sfx("whoosh_suave", rng)
            _somar(fx, s, t - len(s) / SR / 2)
        elif tipo == "ding":
            _somar(fx, sfx("impacto", rng) * 0.6, t)
    mix += fx[:total] * volume_sfx
    fi, fo = int(0.15 * SR), int(0.6 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix /= max(1e-6, np.abs(mix).max()) / 0.95
    _gravar(mix, saida, ffmpeg)
    return {"fonte": "externa", "arquivo": os.path.basename(arquivo), "inicio_s": round(ini, 2), "bpm": bpm}


def mixar_locucao(wav_musica, arquivo_voz, inicio_s=0.3, volume=1.0, ffmpeg="ffmpeg", reducao_db=10.0):
    """Soma a locucao na trilha e abaixa a musica (ducking) so enquanto a voz fala."""
    m = _ler_audio(wav_musica, ffmpeg)
    v = _ler_audio(arquivo_voz, ffmpeg) * volume
    total = len(m)
    voz = np.zeros_like(m)
    i = int(inicio_s * SR)
    n = max(0, min(len(v), total - i))
    voz[i:i + n] = v[:n]
    env = np.abs(voz.mean(axis=1))
    janela = int(0.05 * SR)
    env = np.convolve(env, np.ones(janela) / janela, mode="same")
    fala = (env > 0.01).astype(float)
    suave = int(0.25 * SR)
    fala = np.convolve(fala, np.ones(suave) / suave, mode="same").clip(0, 1)
    ganho = 1 - fala * (1 - 10 ** (-reducao_db / 20))
    mix = m * ganho[:, None] + voz
    mix /= max(1e-6, np.abs(mix).max()) / 0.95
    _gravar(mix, wav_musica, ffmpeg)
    return wav_musica


def trilha_cmd(p, base_dir="."):
    """Comando `trilha`: gera so o audio (previa rapida para ouvir estilos antes do reel)."""
    from sq_common import bin_ffmpeg
    estilo = p.get("estilo", "auto")
    seed = int(p.get("seed", 1))
    est = resolver_estilo(estilo, seed, p.get("evitar"))
    bpm = float(p.get("bpm") or bpm_sugerido(est, seed))
    dur = float(p.get("duracao", 15))
    saida = p.get("saida") or f"conteudo/trilhas/{est}-{int(bpm)}-s{seed}.wav"
    saida = saida if os.path.isabs(saida) else os.path.join(base_dir, saida)
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    beat = 60 / bpm
    cortes = p.get("cortes_s") or [round(beat * 8 * k, 3) for k in range(1, int(dur / (beat * 8)) + 1)]
    eventos = [(t, "whoosh") for t in cortes] + [(t + 0.15, "pop") for t in cortes]
    drop_b = p.get("drop_batida")
    if p.get("drop_s"):
        drop_b = int(round(float(p["drop_s"]) / beat))
    if drop_b:
        eventos += [(drop_b * beat, "riser_ate"), (drop_b * beat + 0.05, "ding")]
    info = sintetizar(saida, dur, bpm, seed, eventos, ffmpeg=bin_ffmpeg(), tom=p.get("tom"), drop_batida=drop_b,
                      estilo=est)
    return {"ok": True, "arquivo": saida, **info}
