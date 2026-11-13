# -*- coding: utf-8 -*-
"""Gera uma trilha lo-fi hip hop original (sintetizada, sem licença de terceiros).

Uso: python musica_lofi_hiphop.py <saida.wav> [--dur 54] [--bpm 84] [--seed 1] [--caixa 1.0]

Mesmo timbre quente do musica_lofi.py (piano elétrico, vinil, passa-baixa),
com batida boom-bap mais presente: kick com ataque, caixa encorpada com
ghost notes, hi-hat em colcheias com swing e semicolcheias no fim da frase,
baixo acompanhando o kick. A semente escolhe a progressão (jazz, em 7ª/9ª)
e as variações da bateria. Reaproveita as funções do musica_lofi.py sem mudá-lo.
"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from musica_lofi import SR, arg, nota, rhodes, lowpass_fast, highpass_fast  # noqa: E402


def kick(rng):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t * 20) + 50
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
    clique = highpass_fast(rng.standard_normal(n), 2000) * np.exp(-t * 250) * 0.15
    return np.tanh(1.8 * (x + clique)) * 0.8


CAIXA = 1.0  # --caixa: 1 = caixa marcada; ~0,4 = caixa macia (tipo vassourinha), mais abafada


def snare(rng, vel=1.0):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    macia = 1 - CAIXA
    ruido = highpass_fast(rng.standard_normal(n), 1000) * np.exp(-t * (15 - 6 * macia)) * 0.42
    corpo = np.sin(2 * np.pi * 200 * t) * np.exp(-t * 22) * 0.38 * CAIXA
    x = np.tanh((1 + 0.5 * CAIXA) * (ruido + corpo))
    return lowpass_fast(x, 5500 - 2500 * macia) * vel * 0.85 * CAIXA


def hat(rng, aberto=False):
    n = int((0.2 if aberto else 0.05) * SR)
    t = np.arange(n) / SR
    return highpass_fast(rng.standard_normal(n), 7000) * np.exp(-t * (16 if aberto else 70)) * 0.16


PROGRESSOES = [
    # Fmaj7 – Em7 – Dm9 – Cmaj7 (a do lo-fi atual)
    ([[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60, 64], [48, 52, 55, 59]], [41, 40, 38, 36]),
    # Dm9 – G13 – Cmaj9 – A7(b9) (ii–V–I com volta)
    ([[50, 53, 57, 60, 64], [53, 57, 59, 64], [52, 55, 59, 62], [49, 55, 58, 61]], [38, 43, 36, 45]),
    # Ebmaj7 – Dm7 – Cm9 – Bbmaj7
    ([[51, 55, 58, 62], [50, 53, 57, 60], [48, 51, 55, 58, 62], [46, 50, 53, 57]], [39, 38, 36, 34]),
]


def main(a):
    saida = a[0]
    dur = arg(a, "--dur", 54.0)
    bpm = arg(a, "--bpm", 84.0)
    seed = arg(a, "--seed", 1)
    global CAIXA
    CAIXA = arg(a, "--caixa", 1.0)
    rng = np.random.default_rng(seed)
    acordes, baixos = PROGRESSOES[seed % len(PROGRESSOES)]
    beat = 60.0 / bpm
    sw = beat * 0.6  # swing da colcheia
    n = int((dur + 2) * SR)
    L, R = np.zeros(n), np.zeros(n)

    def add(x, t0, gl=1.0, gr=1.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(x))
        L[i:j] += x[: j - i] * gl
        R[i:j] += x[: j - i] * gr

    compasso = 4 * beat
    t, k = 0.0, 0
    while t < dur:
        ac, bx = acordes[k % 4], baixos[k % 4]
        # acordes (strum leve) + repique no "e" do 2
        for i, m in enumerate(ac):
            x = rhodes(nota(m + 12), compasso * 0.9, 0.15)
            add(x, t + i * 0.016, 0.9 if i % 2 else 1.0, 1.0 if i % 2 else 0.9)
        for i, m in enumerate(ac[-2:]):
            add(rhodes(nota(m + 24), beat * 0.6, 0.05), t + 1.5 * beat + sw - beat * 0.5 + i * 0.02, 0.7, 1.0)
        # baixo seguindo o kick
        b1 = lowpass_fast(rhodes(nota(bx), beat * 1.2, 0.32), 380)
        add(b1, t)
        b2 = lowpass_fast(rhodes(nota(bx + (7 if k % 2 else 12)), beat * 0.7, 0.22), 380)
        add(b2, t + 2 * beat + sw)
        # bateria boom-bap
        kicks = [0, 2 * beat + sw] if k % 2 == 0 else [0, beat + sw, 2 * beat + sw]
        for tk in kicks:
            add(kick(rng), t + tk, 0.9, 0.9)
        for b in (1, 3):
            add(snare(rng), t + b * beat + 0.015, 0.95, 1.0)
        add(snare(rng, 0.22), t + 3 * beat + sw + 0.01, 0.8, 0.9)  # ghost
        fim_frase = k % 4 == 3
        for b in range(4):
            tb = t + b * beat
            for j, off in enumerate((0, sw)):
                vel = (1.0 if j == 0 else 0.6) * rng.uniform(0.85, 1.1)
                add(hat(rng, aberto=(b == 3 and j == 1 and k % 2 == 1)), tb + off, vel, vel * 0.85)
            if fim_frase and b == 3:  # rufar de hats no fim da frase
                for q in (0.25, 0.75):
                    add(hat(rng), tb + q * beat, 0.4, 0.35)
        t += compasso
        k += 1

    # vinil
    chiado = lowpass_fast(rng.standard_normal(n), 3000) * 0.006
    estalos = np.zeros(n)
    for _ in range(int(dur * 6)):
        i = rng.integers(0, n - 200)
        estalos[i:i + 30] += rng.standard_normal(30) * rng.uniform(0.02, 0.08)
    L += chiado + estalos
    R += chiado + estalos * 0.8

    # tom lo-fi: passa-baixa, corte de grave sujo, leve "wow" de fita
    L = highpass_fast(lowpass_fast(L, 3600), 38)
    R = highpass_fast(lowpass_fast(R, 3600), 38)
    tt = np.arange(n) / SR
    wob = 1 + 0.03 * np.sin(2 * np.pi * 0.33 * tt)
    st = np.stack([L * wob, R * wob], axis=1)[: int(dur * SR)]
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
