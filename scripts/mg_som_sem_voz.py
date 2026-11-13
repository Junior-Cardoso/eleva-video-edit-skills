# -*- coding: utf-8 -*-
"""Som de peças sem narração (vinheta, encerramento): trilha com fade + efeitos alinhados, juntos com a imagem.

Uso:
  py mg_som_sem_voz.py --video <imagem.mp4> --trilha <trilha.wav> --saida <final.mp4>
                       [--sfx "f:arquivo[:ajuste_db[:pico|inicio]]" ...] [--lufs -18]
                       [--fade-in 0.8] [--fade-out 1.2] [--trilha-db 0] [--sfx-db -6]

- f = frame (30 fps) do vídeo; arquivo relativo a <base>/_ferramentas/sons (ver indice.json).
- Efeitos: silêncio inicial cortado, alinhados pelo pico (padrão) ou início, nivelados pelo lufs_m_max
  do índice em (lufs + sfx-db + ajuste), fades de 1 frame.
- Trilha: fade de entrada e de saída terminando no fim do vídeo.
- Mix final em `lufs` (loudnorm linear, 2 passadas), pico −1 dBTP; AAC 48 kHz 320k; vídeo copiado.
- Nunca sobrescreve a saída.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

FPS, SR = 30, 48000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
SONS = caminhos.SONS


def arg(a, n, p=None):
    return a[a.index(n) + 1] if n in a else p


def carregar(c):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", c, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


def main(a):
    video, trilha, saida = arg(a, "--video"), arg(a, "--trilha"), arg(a, "--saida")
    if not (video and trilha and saida):
        sys.exit(__doc__)
    if os.path.exists(saida):
        sys.exit(f"Já existe {saida}.")
    lufs = float(arg(a, "--lufs", -18))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout)
    N = int(round(dur * SR))
    tr = carregar(trilha)
    tr = np.vstack([tr, np.zeros((max(0, N - len(tr)), 2), np.float32)])[:N] * db(float(arg(a, "--trilha-db", 0)))
    fi, fo = int(float(arg(a, "--fade-in", 0.8)) * SR), int(float(arg(a, "--fade-out", 1.2)) * SR)
    env = np.ones(N)
    env[:fi] = np.linspace(0, 1, fi) ** 2
    env[N - fo:] = np.linspace(1, 0, fo) ** 1.6
    mix = tr * env[:, None]
    # nível da trilha como referência para os efeitos
    ref = 20 * np.log10(np.sqrt(np.mean(mix[fi:N - fo] ** 2)) + 1e-9)
    indice = {s["arquivo"]: s for s in json.load(open(os.path.join(SONS, "indice.json"), encoding="utf-8"))["sons"]}
    sfx_db = float(arg(a, "--sfx-db", -6))
    um = int(SR / FPS)
    linhas = []
    for i, x in enumerate(a):
        if x != "--sfx":
            continue
        partes = a[i + 1].split(":")
        fr, arq = int(partes[0]), partes[1]
        aj = float(partes[2]) if len(partes) > 2 else 0.0
        alinhar = partes[3] if len(partes) > 3 else "pico"
        info = indice.get(arq)
        if not info:
            print(f"  ! som não achado: {arq}")
            continue
        s = carregar(os.path.join(SONS, arq))
        e = np.convolve(np.abs(s).max(1), np.ones(480) / 480, "same")
        ini = int(np.argmax(e > e.max() * 0.01))
        s = s[ini:ini + int((info.get("duracao_util_s") or len(s) / SR) * SR)].copy()
        e = e[ini:ini + len(s)]
        n1 = min(um, len(s) // 2)
        s[:n1] *= np.linspace(0, 1, n1)[:, None]
        s[-n1:] *= np.linspace(1, 0, n1)[:, None]
        # rms da trilha (−) ≈ lufs; efeito relativo à trilha
        g = (ref + 3 + sfx_db + aj) - info["lufs_m_max"]
        s *= db(g)
        t0 = int(round(fr / FPS * SR)) - (int(np.argmax(e)) if alinhar == "pico" else 0)
        a0, b0 = max(0, t0), min(N, t0 + len(s))
        if b0 > a0:
            mix[a0:b0] += s[a0 - t0:b0 - t0]
        linhas.append(f"  {fr:4d} f  {os.path.basename(arq).split('__')[0]:28s} {g:+.1f} dB")
    tmp = saida + ".tmp.wav"
    wavfile.write(tmp, SR, mix.astype(np.float32))
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", f"loudnorm=I={lufs}:TP=-1:LRA=20:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8").stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    filtro = (f"loudnorm=I={lufs}:TP=-1:LRA=20:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-i", tmp, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-af", filtro, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", saida], check=True)
    os.remove(tmp)
    fim = subprocess.run(["ffmpeg", "-hide_banner", "-i", saida, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8").stderr
    I = [l for l in fim.splitlines() if l.strip().startswith("I:")][-1].split()[1]
    print(f"OK {saida}  ·  {I} LUFS")
    print("\n".join(linhas))


if __name__ == "__main__":
    main(sys.argv[1:])
