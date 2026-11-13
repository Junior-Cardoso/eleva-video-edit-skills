# -*- coding: utf-8 -*-
"""Mixagem final do motion narrado (mg-som).

Uso:
  py mg_som.py <pasta_video> --rascunho <rascunho_vNN.json> (--previa | --final) [--versao N]

Lê o rascunho de sons (trilha + efeitos), a voz e a imagem aprovadas (pelo estado,
via mg_estado.py), e gera:
  _CLAUDE/som/trilha_vNN.wav   trilha já nivelada, com fades e ducking
  _CLAUDE/som/mix_vNN.wav      voz + trilha + efeitos, −16 LUFS, pico −1 dBTP
  prévia: _CLAUDE/previas/<projeto>_som_previa_vNN.mp4 (540×960)
  final:  Renders/<projeto>_final_vNN.mp4 (1080×1920, 30 fps, H.264, AAC 48k 320k)

Regras do ofício embutidas:
- relógio = áudio da voz (frame 0 = início dela); frames → s numa função só;
- efeito: corta o silêncio do começo, alinha pelo pico ('pico') ou pelo início ('inicio'),
  nível = LUFS da voz − 12 dB + ajuste_db (pelo lufs_m_max do índice), fades de 1 frame;
- trilha: nivelada a (voz − abaixo_da_voz_db) com a fala, sobe sobe_nas_pausas_db nas pausas
  (ataque 0,2 s, retorno 0,6 s), fade de entrada e de saída;
- avisa: som não achado, mesmo arquivo em < 20 s, dois efeitos colados (< 0,15 s) na camada 1;
- nunca sobrescreve: se o arquivo de saída existir, para.
"""
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
from scipy.io import wavfile

FPS = 30
SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__))
FERR = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import caminhos  # noqa: E402
SONS = caminhos.SONS


def seg(frame):
    return frame / FPS


def amostra(s):
    return int(round(s * SR))


def db(x):
    return 10 ** (x / 20)


def arg(a, n, p=None):
    return a[a.index(n) + 1] if n in a else p


def estado(pasta, bloco):
    out = subprocess.run([sys.executable, os.path.join(AQUI, "mg_estado.py"), pasta, bloco, "--json"],
                         capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(out.stdout)
    except Exception:
        sys.exit(f"Não consegui ler o bloco '{bloco}' do estado:\n{out.stdout}{out.stderr}")


def carregar(caminho, canais=2):
    """Qualquer áudio → float32 (n, canais) a 48 kHz, via ffmpeg."""
    cmd = ["ffmpeg", "-v", "error", "-i", caminho, "-f", "f32le", "-acodec", "pcm_f32le",
           "-ac", str(canais), "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, canais).copy()


def envelope(x, janela_s=0.01):
    m = np.abs(x).max(axis=1)
    n = max(1, int(janela_s * SR))
    return np.convolve(m, np.ones(n) / n, mode="same")


def suavizar_ganho(alvo, ataque_s, retorno_s):
    """Ganho em dB amostra a amostra: desce com 'ataque', sobe com 'retorno'."""
    out = np.empty_like(alvo)
    a = 1 - np.exp(-1 / (ataque_s * SR))
    r = 1 - np.exp(-1 / (retorno_s * SR))
    g = alvo[0]
    for i, t in enumerate(alvo):  # 2,5 M amostras: ok em ~2 s
        g += (t - g) * (a if t < g else r)
        out[i] = g
    return out


def proxima_versao(pasta_som, prefixo):
    v = 1
    while os.path.exists(os.path.join(pasta_som, f"{prefixo}_v{v:02d}.wav")):
        v += 1
    return v


def main(a):
    if len(a) < 2 or not ("--previa" in a or "--final" in a) or "--rascunho" not in a:
        sys.exit(__doc__)
    pasta = os.path.abspath(a[0])
    final = "--final" in a
    rasc_path = os.path.join(pasta, arg(a, "--rascunho"))
    rasc = json.load(open(rasc_path, encoding="utf-8"))
    pasta_som = os.path.join(pasta, "_CLAUDE", "som")
    os.makedirs(pasta_som, exist_ok=True)
    versao = int(arg(a, "--versao", 0)) or proxima_versao(pasta_som, "mix")
    vv = f"v{versao:02d}"
    projeto = os.path.basename(pasta)

    voz_e = estado(pasta, "voz")
    render_e = estado(pasta, "render")
    imagem = os.path.join(pasta, render_e["arquivo"])
    dur_video = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "csv=p=0", imagem], capture_output=True, text=True).stdout)
    N = amostra(dur_video)
    avisos = []
    if rasc.get("base_render_versao") != render_e.get("versao"):
        avisos.append(f"rascunho feito sobre render v{rasc.get('base_render_versao')}, render atual v{render_e.get('versao')}")

    medidor = pyln.Meter(SR)

    # ---- voz
    voz = carregar(os.path.join(pasta, voz_e["arquivo"]))
    voz_lufs = medidor.integrated_loudness(voz)
    vbus = np.zeros((N, 2), np.float32)
    vbus[:min(N, len(voz))] = voz[:N]

    # ---- trilha
    t = rasc["trilha"]
    tri = carregar(os.path.join(pasta, t["arquivo"]))
    if len(tri) < N:
        tri = np.vstack([tri, np.zeros((N - len(tri), 2), np.float32)])
    tri = tri[:N]
    tri_lufs = medidor.integrated_loudness(tri)
    alvo_fala = voz_lufs - t["abaixo_da_voz_db"]
    base = alvo_fala - tri_lufs  # ganho com a fala
    fala = np.zeros(N, bool)
    for fr in voz_e["frases"]:
        fala[amostra(fr["inicio"]):amostra(fr["fim"])] = True
    alvo_db = np.where(fala, base, base + t["sobe_nas_pausas_db"]).astype(np.float64)
    g = suavizar_ganho(alvo_db, 0.2, 0.6)
    fade = np.ones(N)
    fi, fo = amostra(t["fade_in_s"]), amostra(t["fade_out_s"])
    fade[:fi] = np.linspace(0, 1, fi)
    fade[N - fo:] = np.linspace(1, 0, fo)
    tbus = (tri * (db(g) * fade)[:, None]).astype(np.float32)

    # ---- efeitos
    indice = {s["arquivo"]: s for s in json.load(open(os.path.join(SONS, "indice.json"), encoding="utf-8"))["sons"]}
    sbus = np.zeros((N, 2), np.float32)
    usados, colocados, linhas = {}, [], []
    um_frame = amostra(1 / FPS)
    for it in rasc["itens"]:
        arq = it["arquivo"]
        info = indice.get(arq)
        p = os.path.join(SONS, arq)
        if info is None or not os.path.exists(p):
            avisos.append(f"{it['id']}: som não achado ({arq})")
            continue
        x = carregar(p)
        env = envelope(x)
        limiar = env.max() * db(-40)
        ini = int(np.argmax(env > limiar))
        util = amostra(info.get("duracao_util_s") or len(x) / SR)
        x = x[ini:ini + util].copy()
        env = env[ini:ini + util]
        nf = min(um_frame, len(x) // 2)
        x[:nf] *= np.linspace(0, 1, nf)[:, None]
        x[-nf:] *= np.linspace(1, 0, nf)[:, None]
        pico = int(np.argmax(env))
        t_ev = amostra(seg(it["f"]))
        start = t_ev - pico if it.get("alinhar", "pico") == "pico" else t_ev
        sob_fala = fala[min(N - 1, max(0, t_ev))]
        abaixo = rasc.get("efeitos_abaixo_da_voz_db", 12) + (rasc.get("extra_sob_fala_db", 0) if sob_fala else 0)
        ganho = (voz_lufs - abaixo + it.get("ajuste_db", 0)) - info["lufs_m_max"]
        x *= db(ganho)
        a0, b0 = max(0, start), min(N, start + len(x))
        if b0 > a0:
            sbus[a0:b0] += x[a0 - start:b0 - start]
        ts = seg(it["f"])
        if arq in usados and ts - usados[arq][1] < 20:
            avisos.append(f"{it['id']}: mesmo arquivo de {usados[arq][0]} há {ts - usados[arq][1]:.1f}s (< 20s)")
        usados[arq] = (it["id"], ts)
        if it.get("camada", 1) == 1:
            for (oid, ot) in colocados:
                if abs(ts - ot) < 0.15:
                    avisos.append(f"{it['id']}: colado em {oid} ({abs(ts - ot):.2f}s)")
            colocados.append((it["id"], ts))
        linhas.append(f"{it['id']}  {ts:6.2f}s  {it['evento'][:44]:44s}  {os.path.basename(arq).split('__')[0]}  {ganho:+.1f} dB")

    # ---- soma e nível final (loudnorm linear, 2 passadas)
    mix = vbus + tbus + sbus
    alvo_i = rasc.get("lufs_alvo", -16)
    tmp = os.path.join(pasta_som, f"_tmp_mix_{vv}.wav")
    wavfile.write(tmp, SR, mix.astype(np.float32))
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af",
                          f"loudnorm=I={alvo_i}:TP=-1:LRA=20:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8").stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    saida_mix = os.path.join(pasta_som, f"mix_{vv}.wav")
    saida_tri = os.path.join(pasta_som, f"trilha_{vv}.wav")
    for s in (saida_mix, saida_tri):
        if os.path.exists(s):
            os.remove(tmp)
            sys.exit(f"Já existe {s}: use --versao com um número novo.")
    filtro = (f"loudnorm=I={alvo_i}:TP=-1:LRA=20:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-af", filtro + ",aresample=48000",
                    "-c:a", "pcm_s24le", saida_mix], check=True)
    os.remove(tmp)
    wavfile.write(saida_tri, SR, (tbus * 32767).clip(-32768, 32767).astype(np.int16))

    fim = subprocess.run(["ffmpeg", "-hide_banner", "-i", saida_mix, "-af",
                          f"loudnorm=I={alvo_i}:TP=-1:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8").stderr
    fm = json.loads(fim[fim.rindex("{"):fim.rindex("}") + 1])

    # ---- vídeo
    if final:
        destino = os.path.join(pasta, "Renders", f"{projeto}_final_{vv}.mp4")
        venc = ["-c:v", "copy"]
    else:
        os.makedirs(os.path.join(pasta, "_CLAUDE", "previas"), exist_ok=True)
        destino = os.path.join(pasta, "_CLAUDE", "previas", f"{projeto}_som_previa_{vv}.mp4")
        venc = ["-vf", "scale=540:960", "-c:v", "libx264", "-crf", "23", "-preset", "fast", "-pix_fmt", "yuv420p"]
    if os.path.exists(destino):
        sys.exit(f"Já existe {destino}: use --versao com um número novo.")
    subprocess.run(["ffmpeg", "-v", "error", "-i", imagem, "-i", saida_mix, "-map", "0:v:0", "-map", "1:a:0",
                    *venc, "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", destino], check=True)

    print(f"Versão {vv}  ·  voz {voz_lufs:.1f} LUFS  ·  trilha {alvo_fala:.1f} LUFS com fala")
    print("\n".join(linhas))
    print(f"\nMix final: {fm['input_i']} LUFS, pico {fm['input_tp']} dBTP")
    print("Avisos:" if avisos else "Avisos: nenhum")
    for x in avisos:
        print("  -", x)
    print(json.dumps({"versao": versao, "mix": os.path.relpath(saida_mix, pasta).replace("\\", "/"),
                      "trilha": os.path.relpath(saida_tri, pasta).replace("\\", "/"),
                      "video": os.path.relpath(destino, pasta).replace("\\", "/"),
                      "lufs": float(fm["input_i"]), "pico_dbtp": float(fm["input_tp"]),
                      "avisos": avisos}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
