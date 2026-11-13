# -*- coding: utf-8 -*-
"""Gera uma trilha lofi original (sintetizada, sem licença de terceiros).

Uso: python musica_lofi.py <saida.wav> [--dur 72] [--bpm 78] [--seed 3]

Piano elétrico suave (acordes de 7ª), baixo, bateria abafada (kick, snare com
escovinha, hi-hat), chiado de vinil e um filtro passa-baixa geral, para ficar
atrás da voz sem brigar com ela (região de 1–4 kHz bem contida).
"""
import sys
import numpy as np
import wave

SR = 48000


def arg(a, n, p):
    return type(p)(a[a.index(n) + 1]) if n in a else p


def nota(m):  # midi -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, d, s, r, sustain_len):
    t = np.arange(n) / SR
    e = np.zeros(n)
    a_n, d_n = int(a * SR), int(d * SR)
    sus_end = min(n, int(sustain_len * SR))
    e[:a_n] = np.linspace(0, 1, a_n, endpoint=False)
    e[a_n:a_n + d_n] = np.linspace(1, s, d_n, endpoint=False)
    e[a_n + d_n:sus_end] = s
    rel = n - sus_end
    if rel > 0:
        e[sus_end:] = s * np.exp(-np.arange(rel) / (r * SR))
    return e


def rhodes(f, dur, vel=0.5):
    n = int((dur + 1.5) * SR)
    t = np.arange(n) / SR
    # FM leve = timbre de piano elétrico
    mod = np.sin(2 * np.pi * f * 1.0 * t) * 1.2 * np.exp(-t * 3)
    x = np.sin(2 * np.pi * f * t + mod) * 0.8 + np.sin(2 * np.pi * f * 2 * t) * 0.12 * np.exp(-t * 2)
    x *= env(n, 0.008, 0.6, 0.35, 0.5, dur)
    x *= 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)  # tremolo
    return x * vel


def lowpass(x, fc):
    # passa-baixa de 1 polo aplicado 2x (suave)
    a = np.exp(-2 * np.pi * fc / SR)
    for _ in range(2):
        y = np.empty_like(x)
        acc = 0.0
        b = 1 - a
        for i in range(len(x)):  # loop simples; rápido o bastante para ~70 s? usa vetorização abaixo
            acc = b * x[i] + a * acc
            y[i] = acc
        x = y
    return x


def lowpass_fast(x, fc):
    from scipy.signal import butter, sosfilt
    sos = butter(2, fc, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x)


def highpass_fast(x, fc):
    from scipy.signal import butter, sosfilt
    sos = butter(2, fc, btype="high", fs=SR, output="sos")
    return sosfilt(sos, x)


def kick(rng):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 18) + 45
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * 0.9


def snare(rng):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    ruido = highpass_fast(rng.standard_normal(n), 1200) * np.exp(-t * 16) * 0.35
    corpo = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.25
    return lowpass_fast(ruido + corpo, 5000)


def hat(rng, aberto=False):
    n = int((0.18 if aberto else 0.06) * SR)
    t = np.arange(n) / SR
    x = highpass_fast(rng.standard_normal(n), 7000)
    return x * np.exp(-t * (18 if aberto else 60)) * 0.12


def main(a):
    saida = a[0]
    dur = arg(a, "--dur", 72.0)
    bpm = arg(a, "--bpm", 78.0)
    rng = np.random.default_rng(arg(a, "--seed", 3))
    beat = 60.0 / bpm
    n = int((dur + 2) * SR)
    L = np.zeros(n)
    R = np.zeros(n)

    def add(buf, x, t0, g=1.0):
        i = int(t0 * SR)
        if i >= n:
            return
        j = min(n, i + len(x))
        buf[i:j] += x[: j - i] * g

    # Progressão: Fmaj7 – Em7 – Dm7 – Cmaj7 (2 tempos... 4 tempos cada)
    acordes = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    baixos = [41, 40, 38, 36]
    compasso = 4 * beat
    t = 0.0
    k = 0
    while t < dur:
        ac = acordes[k % 4]
        # acorde levemente "arrastado" (strum) e com swing
        for i, m in enumerate(ac):
            x = rhodes(nota(m + 12), compasso * 0.92, 0.16)
            add(L, x, t + i * 0.018, 0.9 if i % 2 else 1.0)
            add(R, x, t + i * 0.018, 1.0 if i % 2 else 0.9)
        # repique no tempo 3 (só as notas de cima)
        for i, m in enumerate(ac[2:]):
            x = rhodes(nota(m + 24), beat * 0.8, 0.06)
            add(L, x, t + 2.5 * beat + i * 0.02, 0.7)
            add(R, x, t + 2.5 * beat + i * 0.02, 1.0)
        # baixo
        bx = rhodes(nota(baixos[k % 4]), beat * 1.6, 0.30)
        bx = lowpass_fast(bx, 400)
        add(L, bx, t); add(R, bx, t)
        bx2 = lowpass_fast(rhodes(nota(baixos[k % 4] + 7), beat * 0.9, 0.18), 400)
        add(L, bx2, t + 2.5 * beat); add(R, bx2, t + 2.5 * beat)
        # bateria (swing nas colcheias)
        sw = beat * 0.58
        for b in range(4):
            tb = t + b * beat
            if b in (0, 2):
                add(L, kick(rng), tb, 0.8); add(R, kick(rng), tb, 0.8)
            if b == 2 and k % 2 == 1:
                add(L, kick(rng), tb + sw, 0.5); add(R, kick(rng), tb + sw, 0.5)
            if b in (1, 3):
                s = snare(rng)
                add(L, s, tb + 0.012, 0.9); add(R, s, tb + 0.012, 1.0)
            for off in (0, sw):
                h = hat(rng, aberto=(b == 3 and off))
                g = 0.9 if off == 0 else 0.6
                add(L, h, tb + off, g * 1.0); add(R, h, tb + off, g * 0.8)
        t += compasso
        k += 1

    # vinil: chiado + estalos
    chiado = lowpass_fast(rng.standard_normal(n), 3000) * 0.006
    estalos = np.zeros(n)
    for _ in range(int(dur * 6)):
        i = rng.integers(0, n - 200)
        estalos[i:i + 30] += rng.standard_normal(30) * rng.uniform(0.02, 0.08)
    L += chiado + estalos
    R += chiado + estalos * 0.8

    # tom geral: passa-baixa (lofi) e corte de grave sujo
    L = highpass_fast(lowpass_fast(L, 3200), 35)
    R = highpass_fast(lowpass_fast(R, 3200), 35)
    # "wow" de fita: leve variação de volume
    tt = np.arange(n) / SR
    wob = 1 + 0.03 * np.sin(2 * np.pi * 0.35 * tt)
    L *= wob; R *= wob

    st = np.stack([L, R], axis=1)[: int(dur * SR)]
    # fade de entrada curto e saída
    fi, fo = int(0.05 * SR), int(2.0 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    st /= np.max(np.abs(st)) + 1e-9
    st *= 10 ** (-3 / 20)  # pico -3 dBFS
    pcm = (st * 32767).astype(np.int16)
    with wave.open(saida, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"OK {saida} ({dur:.1f}s, {bpm:.0f} bpm)")


if __name__ == "__main__":
    main(sys.argv[1:])
