# -*- coding: utf-8 -*-
"""Gera uma trilha trip hop original (sintetizada, sem licença de terceiros).

Uso: python musica_triphop.py <saida.wav> [--dur 54] [--bpm 90] [--seed 1]

Mais ritmado que o lo-fi: bateria boom-bap pesada e saturada (kick cheio, caixa
seca com ambiência, hi-hats em semicolcheia com swing), baixo sub escuro, pad de
piano elétrico em tom menor, um motivo de sino esparso e chiado de vinil.
Compasso 1 só com pad e hats (entrada), a batida entra no compasso 2.
A região da fala (1,5–4 kHz) é rebaixada para ficar atrás da voz.
A semente muda a progressão, as variações da bateria e o motivo.
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def arg(a, n, p):
    return type(p)(a[a.index(n) + 1]) if n in a else p


def nota(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filt(x, fc, tipo):
    return sosfilt(butter(2, fc, btype=tipo, fs=SR, output="sos"), x)


def banda(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def adsr(n, a, d, s, r, sus):
    e = np.zeros(n)
    an, dn = max(1, int(a * SR)), max(1, int(d * SR))
    se = min(n, int(sus * SR))
    e[:an] = np.linspace(0, 1, an, endpoint=False)[: n]
    e[an:an + dn] = np.linspace(1, s, dn, endpoint=False)[: max(0, min(dn, n - an))]
    e[an + dn:se] = s
    if n > se:
        e[se:] = s * np.exp(-np.arange(n - se) / (r * SR))
    return e


def rhodes(f, dur, vel, ataque=0.008):
    n = int((dur + 1.2) * SR)
    t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * f * t) * 0.9 * np.exp(-t * 2.5)
    x = np.sin(2 * np.pi * f * t + mod) * 0.8 + np.sin(2 * np.pi * f * 2.001 * t) * 0.08
    x *= adsr(n, ataque, 0.8, 0.45, 0.6, dur)
    x *= 1 + 0.12 * np.sin(2 * np.pi * 3.2 * t)
    return x * vel


def sino(f, vel):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 4))
    return x * np.exp(-t * 2.8) * vel


def sub(f, dur, vel):
    n = int((dur + 0.3) * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t)
    x = np.tanh(1.6 * x) / np.tanh(1.6)
    return filt(filt(x * adsr(n, 0.01, 0.35, 0.45, 0.08, dur), 260, "low"), 45, "high") * vel


def kick(rng):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 130 * np.exp(-t * 22) + 48
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    clique = filt(rng.standard_normal(n), 2500, "high") * np.exp(-t * 300) * 0.25
    return np.tanh(2.2 * (x + clique)) * 0.72


def snare(rng):
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    ruido = banda(rng.standard_normal(n), 900, 6500) * (np.exp(-t * 14) * 0.5 + np.exp(-t * 4) * 0.06)
    corpo = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 22) * 0.45
    x = np.tanh(1.8 * (ruido + corpo))
    # ambiência curta (ecos densos e abafados)
    y = x.copy()
    for k, g in ((0.023, 0.35), (0.041, 0.25), (0.067, 0.18), (0.093, 0.12)):
        i = int(k * SR)
        y[i:] += filt(x, 3000, "low")[: n - i] * g
    return y * 0.8


def hat(rng, aberto=False):
    n = int((0.22 if aberto else 0.05) * SR)
    t = np.arange(n) / SR
    return filt(rng.standard_normal(n), 7500, "high") * np.exp(-t * (14 if aberto else 75)) * 0.30


def shaker(rng):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    e = np.minimum(t / 0.02, 1) * np.exp(-t * 35)
    return banda(rng.standard_normal(n), 4000, 10000) * e * 0.12


PROGRESSOES = [
    # Am9 – Fmaj7 – Dm9 – Em7
    ([[57, 60, 64, 67, 71], [53, 57, 60, 64], [50, 53, 57, 60, 64], [52, 55, 59, 62]], [33, 29, 26, 28]),
    # Dm9 – Bbmaj7 – Gm7 – A7sus
    ([[50, 53, 57, 60, 64], [46, 50, 53, 57], [43, 46, 50, 53], [45, 50, 52, 55]], [26, 34, 31, 33]),
    # Cm9 – Abmaj7 – Fm9 – Gm7
    ([[48, 51, 55, 58, 62], [44, 48, 51, 55], [41, 44, 48, 51, 55], [43, 46, 50, 53]], [36, 32, 29, 31]),
]


def main(a):
    saida = a[0]
    dur = arg(a, "--dur", 54.0)
    bpm = arg(a, "--bpm", 90.0)
    seed = arg(a, "--seed", 1)
    rng = np.random.default_rng(seed)
    acordes, baixos = PROGRESSOES[seed % len(PROGRESSOES)]
    beat = 60.0 / bpm
    s16 = beat / 4
    swing = s16 * 0.16  # atraso das semicolcheias pares
    n = int((dur + 2) * SR)
    L, R = np.zeros(n), np.zeros(n)

    def add(x, t0, gl=1.0, gr=1.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(x))
        L[i:j] += x[: j - i] * gl
        R[i:j] += x[: j - i] * gr

    # padrões de kick em semicolcheias (0..15) — boom-bap com variações
    kicks = [[0, 7, 10], [0, 3, 10, 11], [0, 7, 8, 14]]
    motivo = [rng.choice([0, 2, 3]) for _ in range(4)]
    compasso = 4 * beat
    t, k = 0.0, 0
    while t < dur:
        ac, bx = acordes[k % 4], baixos[k % 4]
        cheio = k >= 1
        # pad (ataque lento, abafado)
        for i, m in enumerate(ac):
            x = filt(rhodes(nota(m + 12), compasso * 0.95, 0.19, ataque=0.10), 2600, "low")
            add(x, t + i * 0.012, 1.0 if i % 2 else 0.8, 0.8 if i % 2 else 1.0)
        # baixo sub: nota longa no 1 e retomada no "e" do 3
        if cheio:
            add(sub(nota(bx + 12), beat * 1.3, 0.24), t)
            add(sub(nota(bx + (19 if k % 2 else 24)), beat * 1.1, 0.18), t + 2.5 * beat)
        # motivo de sino a cada 2 compassos
        if k % 2 == 1:
            for j, grau in enumerate(motivo[:3]):
                m = ac[grau] + 24
                add(sino(nota(m), 0.10), t + (1.5 + j * 0.75) * beat, 0.7, 1.0)
        # bateria
        pk = kicks[(k + seed) % len(kicks)] if k % 4 == 3 else kicks[0]
        for s in range(16):
            ts = t + s * s16 + (swing if s % 2 else 0)
            if cheio and s in pk:
                add(kick(rng), ts, 0.9, 0.9)
            if cheio and s in (4, 12):
                add(snare(rng), ts + 0.01, 0.95, 1.0)
            if cheio and k % 4 == 3 and s == 15:
                add(snare(rng), ts + 0.01, 0.25, 0.3)  # ghost no fim da frase
            vel = (1.0 if s % 4 == 0 else 0.55 if s % 2 == 0 else 0.35) * rng.uniform(0.85, 1.1)
            aberto = s == 14 and k % 2 == 1
            add(hat(rng, aberto), ts, vel * 0.9, vel * 1.0)
            if cheio and s % 2 == 1:
                add(shaker(rng), ts, 0.6, 1.0)
        t += compasso
        k += 1

    # vinil
    chiado = filt(rng.standard_normal(n), 2500, "low") * 0.005
    estalos = np.zeros(n)
    for _ in range(int(dur * 5)):
        i = rng.integers(0, n - 200)
        estalos[i:i + 25] += rng.standard_normal(25) * rng.uniform(0.02, 0.07)
    L += chiado + estalos
    R += chiado + estalos * 0.8

    # tom geral: cola de saturação leve, abafado em cima, região da fala rebaixada
    out = []
    for x in (L, R):
        x = filt(filt(x, 7000, "low"), 40, "high")
        x = x - 0.45 * banda(x, 1500, 4000)
        x = np.tanh(1.3 * x / (np.max(np.abs(x)) + 1e-9))
        out.append(x)
    st = np.stack(out, axis=1)[: int(dur * SR)]
    fi, fo = int(0.05 * SR), int(2.0 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    st /= np.max(np.abs(st)) + 1e-9
    st *= 10 ** (-3 / 20)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(saida, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"OK {saida} ({dur:.1f}s, {bpm:.0f} bpm, seed {seed})")


if __name__ == "__main__":
    main(sys.argv[1:])
