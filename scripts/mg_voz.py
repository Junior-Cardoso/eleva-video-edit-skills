# -*- coding: utf-8 -*-
"""Gera a narração do vídeo de motion (Edge TTS, pt-BR) frase por frase, com o tempo de cada palavra.

Uso:
  py -I mg_voz.py <pasta> --amostra [--vozes pt-BR-AntonioNeural,pt-BR-FranciscaNeural] [--frase f01]
  py -I mg_voz.py <pasta> --voz pt-BR-FranciscaNeural [--rate +0%] [--ajustes ajustes.json] [--frases f03,f05]
  py -I mg_voz.py <pasta> --teste f01,f03,f12 --voz ... --ajustes ajustes.json   (antes/depois, sem mexer no estado)

ajustes.json (inflexão por frase; fica gravado no estado em voz.ajustes e vale nas próximas versões):
  {"f01": {"texto": "texto só da voz (opcional)", "rate": "+5%", "pitch": "+6Hz"},
   "f03": {"partes": [{"texto": "Contrate por sóft skíls!", "pitch": "+6Hz", "pausa": 0.15},
                      {"texto": "Desenvolva as rárd skíls.", "pitch": "-3Hz", "rate": "-5%"}]}}
  - Sem "texto"/"partes", a voz lê o campo "voz" do roteiro (ou a legenda). A legenda nunca muda.
  - "partes": a frase é gerada em pedaços, cada um com seu tom e velocidade; "pausa" = silêncio depois dele.
  - Edge TTS gratuito não aceita estilos de emoção (SSML); só rate, pitch (Hz) e a pontuação do texto.

- Cada pedaço é gerado à parte (cache em _CLAUDE/voz/frases/, chave = voz+rate+pitch+texto) e cortado
  pelos limites de palavra (WordBoundary): 0,08s antes da 1ª palavra, 0,20s depois da última.
- Junta com pausas: 0,25s entre frases, 0,5s antes da última (fecho).
- Normaliza para -16 LUFS integrados com limitador suave (o Edge TTS tem picos isolados que, só com
  ganho, deixavam a voz em ~-19,6 LUFS); pico verdadeiro (4x) <= -1 dBTP.
- Grava _CLAUDE/voz/voz_vNN.wav (48 kHz) e palavras_vNN.json; nunca sobrescreve.
- Palavras: cada palavra da LEGENDA recebe tempo (alinhada às palavras faladas; trechos de pronúncia
  diferente dividem o tempo do trecho falado; palavra falada a mais estica a anterior). Palavra da
  legenda sem fala = erro.
- --frases força regerar só essas (as outras vêm do cache).
- Deixa a etapa voz em aguardando_aprovacao.
"""
import argparse
import asyncio
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata

import numpy as np
import pyloudnorm
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d
from scipy.signal import resample_poly

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mg_estado  # noqa: E402

SR = 48000
PAUSA = 0.25
PAUSA_FECHO = 0.5
ANTES, DEPOIS = 0.08, 0.20
ALVO_LUFS = -16.0
PICO_MAX = -1.0
VOZES_AMOSTRA = ["pt-BR-AntonioNeural", "pt-BR-FranciscaNeural", "pt-BR-ThalitaMultilingualNeural"]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


# ---------- Edge TTS ----------
async def _tts(texto, voz, rate, pitch, mp3):
    import edge_tts
    com = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch, boundary="WordBoundary")
    limites = []
    with open(mp3, "wb") as f:
        async for c in com.stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                ini = c["offset"] / 1e7
                limites.append({"texto": c["text"], "inicio": ini, "fim": ini + c["duration"] / 1e7})
    return limites


def tts(texto, voz, rate, pitch, mp3):
    erro = None
    for tentativa in range(6):
        if tentativa:
            time.sleep(2 * tentativa)
        try:
            limites = asyncio.run(_tts(texto, voz, rate, pitch, mp3))
            if limites and os.path.getsize(mp3) > 0:
                return limites
            erro = "sem áudio ou sem limites de palavra"
        except Exception as e:  # rede instável: tenta de novo
            erro = e
    sys.exit(f"Edge TTS falhou ({voz}): {erro}")


def pedaco(pasta, nome, texto, voz, rate, pitch, forcar):
    """Um pedaço gerado (com cache), já cortado; limites relativos ao início do corte."""
    d = os.path.join(pasta, "_CLAUDE", "voz", "frases")
    os.makedirs(d, exist_ok=True)
    chave = hashlib.sha1(f"{voz}|{rate}|{pitch}|{texto}".encode("utf-8")).hexdigest()[:10]
    mp3 = os.path.join(d, f"{nome}_{chave}.mp3")
    js = mp3[:-4] + ".json"
    if forcar or not (os.path.exists(mp3) and os.path.exists(js)):
        limites = tts(texto, voz, rate, pitch, mp3)
        with open(js, "w", encoding="utf-8") as f:
            json.dump(limites, f, ensure_ascii=False, indent=1)
    with open(js, encoding="utf-8") as f:
        limites = json.load(f)
    audio = decodificar(mp3)
    a = max(0, int((limites[0]["inicio"] - ANTES) * SR))
    b = min(len(audio), int((limites[-1]["fim"] + DEPOIS) * SR))
    corte = a / SR
    return audio[a:b], [{"texto": w["texto"], "inicio": w["inicio"] - corte, "fim": w["fim"] - corte}
                        for w in limites]


def partes_da_frase(f, ajuste, rate):
    base_r, base_p = ajuste.get("rate", rate), ajuste.get("pitch", "+0Hz")
    if ajuste.get("partes"):
        return [{"texto": p["texto"], "rate": p.get("rate", base_r), "pitch": p.get("pitch", base_p),
                 "pausa": float(p.get("pausa", 0.0))} for p in ajuste["partes"]]
    return [{"texto": ajuste.get("texto") or f.get("voz") or f["texto"], "rate": base_r, "pitch": base_p,
             "pausa": 0.0}]


def frase_audio(pasta, f, voz, rate, ajuste, forcar):
    audios, limites, t = [], [], 0.0
    partes = partes_da_frase(f, ajuste, rate)
    for k, p in enumerate(partes):
        nome = f["id"] if len(partes) == 1 else f"{f['id']}p{k + 1}"
        au, lim = pedaco(pasta, nome, p["texto"], voz, p["rate"], p["pitch"], forcar)
        limites += [{"texto": w["texto"], "inicio": t + w["inicio"], "fim": t + w["fim"]} for w in lim]
        audios.append(au)
        t += len(au) / SR
        if k < len(partes) - 1 and p["pausa"] > 0:
            audios.append(np.zeros(int(round(p["pausa"] * SR)), dtype=np.float32))
            t += len(audios[-1]) / SR
    return np.concatenate(audios), limites


def decodificar(arquivo):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", arquivo, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


# ---------- nível ----------
def pico_dbtp(x):
    up = resample_poly(x, 4, 1)
    p = float(np.max(np.abs(up))) if len(up) else 0.0
    return 20 * np.log10(p) if p > 0 else -120.0


def limitar(x, teto_db):
    """Limitador suave com antecipação (~5 ms): o ganho desce antes do pico e volta devagar."""
    teto = 10 ** (teto_db / 20)
    a = np.abs(x)
    g = np.minimum(1.0, teto / np.maximum(a, 1e-9))
    jan = int(0.005 * SR) | 1
    g = minimum_filter1d(g, size=2 * jan + 1)            # antecipa e segura
    k = np.hanning(2 * jan + 1)
    g = np.convolve(g, k / k.sum(), mode="same")          # suaviza (sem cliques)
    return x * np.minimum(g, 1.0)


def normalizar(x):
    med = pyloudnorm.Meter(SR)
    y = x.astype(np.float64)
    for _ in range(4):  # ganho até o alvo, limitador no pico, mede de novo
        y = y * (10 ** ((ALVO_LUFS - med.integrated_loudness(y)) / 20))
        y = limitar(y, PICO_MAX - 0.7)
    pk = pico_dbtp(y)
    if pk > PICO_MAX:
        y = y * (10 ** ((PICO_MAX - 0.05 - pk) / 20))
    return y.astype(np.float32), med.integrated_loudness(y), pico_dbtp(y)


def gravar_wav(caminho, x):
    wavfile.write(caminho, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))


# ---------- palavras ----------
def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", t)


def alinhar(legenda, faladas):
    """legenda: lista de tokens da legenda; faladas: [{texto,inicio,fim}] já no tempo final.
    Devolve [(inicio, fim)] por token da legenda."""
    L = [norm(t) for t in legenda]
    F = [w for w in faladas if norm(w["texto"])]
    B = [norm(w["texto"]) for w in F]
    tempos = [None] * len(legenda)
    sm = difflib.SequenceMatcher(None, L, B, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                tempos[i1 + k] = [F[j1 + k]["inicio"], F[j1 + k]["fim"]]
        elif op == "replace":
            ini, fim = F[j1]["inicio"], F[j2 - 1]["fim"]
            pesos = [max(1, len(L[i])) for i in range(i1, i2)]
            tot, acc = sum(pesos), ini
            for k, i in enumerate(range(i1, i2)):
                dur = (fim - ini) * pesos[k] / tot
                tempos[i] = [acc, acc + dur]
                acc += dur
        elif op == "insert":  # falado sem palavra na legenda: estica a anterior
            if i1 > 0 and tempos[i1 - 1]:
                tempos[i1 - 1][1] = F[j2 - 1]["fim"]
        # "delete" (legenda sem fala) fica None -> erro
    return tempos


def tokens(texto):
    return [t for t in texto.split() if norm(t)]


# ---------- montagem ----------
def montar(pasta, frases, voz, rate, ajustes, forcar, pausa_fecho=True):
    partes, palavras, resumo, t, erros = [], [], [], 0.0, []
    for n, f in enumerate(frases):
        if n > 0:
            p = PAUSA_FECHO if (pausa_fecho and n == len(frases) - 1) else PAUSA
            partes.append(np.zeros(int(round(p * SR)), dtype=np.float32))
            t += len(partes[-1]) / SR
        aj = ajustes.get(f["id"], {})
        audio, lim = frase_audio(pasta, f, voz, rate, aj, f["id"] in forcar)
        faladas = [{"texto": w["texto"], "inicio": t + w["inicio"], "fim": t + w["fim"]} for w in lim]
        leg = tokens(f["texto"])
        chave = set(norm(x) for x in f.get("palavra_chave", "").split())
        for tok, tm in zip(leg, alinhar(leg, faladas)):
            if tm is None:
                erros.append(f"{f['id']}: '{tok}' sem tempo")
                continue
            palavras.append({"palavra": tok, "inicio": round(tm[0], 3), "fim": round(tm[1], 3),
                             "frase": f["id"], "chave": norm(tok) in chave})
        dur = len(audio) / SR
        resumo.append({"id": f["id"], "inicio": round(t, 3), "fim": round(t + dur, 3)})
        partes.append(audio)
        t += dur
    if erros:
        sys.exit("Palavras sem tempo:\n  " + "\n  ".join(erros))
    y, lufs, pk = normalizar(np.concatenate(partes))
    return y, lufs, pk, palavras, resumo


def amostras(pasta, d, vozes, fid):
    frase = next((f for f in d["roteiro"]["frases"] if f["id"] == fid), None) or sys.exit(f"Frase {fid}?")
    out = os.path.join(pasta, "_CLAUDE", "voz", "amostras")
    os.makedirs(out, exist_ok=True)
    for v in vozes:
        audio, _ = pedaco(pasta, f"amostra_{fid}_{v}", frase.get("voz") or frase["texto"], v, "+0%", "+0Hz", False)
        y, lufs, pk = normalizar(audio)
        nome = os.path.join(out, f"{fid}_{v.replace('pt-BR-', '').replace('Neural', '')}.wav")
        gravar_wav(nome, y)
        print(f"{v:<34} {len(y) / SR:5.2f}s  {nome}")


def teste(pasta, d, ids, voz, rate, ajustes):
    frases = [f for f in d["roteiro"]["frases"] if f["id"] in ids]
    out = os.path.join(pasta, "_CLAUDE", "voz", "testes")
    os.makedirs(out, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(out, f"teste{n:02d}_antes.wav")):
        n += 1
    curto = voz.replace("pt-BR-", "").replace("Neural", "")
    for rotulo, aj in (("antes", {}), ("depois", ajustes)):
        y, lufs, pk, palavras, resumo = montar(pasta, frases, voz, rate, aj, set(), pausa_fecho=False)
        nome = os.path.join(out, f"teste{n:02d}_{rotulo}.wav")
        gravar_wav(nome, y)
        with open(nome[:-4] + "_palavras.json", "w", encoding="utf-8") as fh:
            json.dump(palavras, fh, ensure_ascii=False, indent=1)
        print(f"{rotulo:<7} {curto}  {len(y) / SR:5.2f}s  {lufs:.1f} LUFS  {nome}")
        for r in resumo:
            print(f"   {r['id']}  {r['inicio']:5.2f}s → {r['fim']:5.2f}s")


def gerar(pasta, d, voz, rate, ajustes, forcar):
    rot = d["roteiro"]
    frases = rot["frases"]
    vbloco = d.get("voz") or {}
    versao = int(vbloco.get("versao") or 0) + 1
    vdir = os.path.join(pasta, "_CLAUDE", "voz")
    wav = os.path.join(vdir, f"voz_v{versao:02d}.wav")
    pjs = os.path.join(vdir, f"palavras_v{versao:02d}.json")
    if os.path.exists(wav) or os.path.exists(pjs):
        sys.exit(f"{wav} já existe; nada foi sobrescrito.")

    y, lufs, pk, palavras, resumo = montar(pasta, frases, voz, rate, ajustes, forcar)
    gravar_wav(wav, y)
    with open(pjs, "w", encoding="utf-8") as fh:
        json.dump(palavras, fh, ensure_ascii=False, indent=1)

    rel = lambda p: os.path.relpath(p, pasta).replace("\\", "/")
    d = mg_estado.ler(pasta)
    d["voz"] = {"versao": versao, "voz": voz, "velocidade": rate, "ajustes": ajustes,
                "arquivo": rel(wav), "palavras_arquivo": rel(pjs), "palavras": len(palavras),
                "duracao": round(len(y) / SR, 3), "lufs": round(lufs, 1), "pico_dbtp": round(pk, 1),
                "pausas": {"entre_frases": PAUSA, "antes_fecho": PAUSA_FECHO},
                "frases": resumo, "base_roteiro_versao": rot["versao"], "atualizado_em": mg_estado.agora()}
    d["etapas"]["voz"] = "aguardando_aprovacao"
    d.setdefault("historico", []).append({"quando": mg_estado.agora(), "etapa": "voz",
                                          "status": f"aguardando_aprovacao (v{versao})"})
    mg_estado.gravar(pasta, d)

    print(f"Voz v{versao:02d}: {voz}, rate {rate}  ·  {len(y) / SR:.2f}s  ·  {lufs:.1f} LUFS, pico {pk:.1f} dBTP")
    print(f"  {wav}")
    for r_ in resumo:
        txt = next(f["texto"] for f in frases if f["id"] == r_["id"])
        print(f"  {r_['id']}  {r_['inicio']:6.2f}s  {txt}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--amostra", action="store_true")
    ap.add_argument("--vozes", default=",".join(VOZES_AMOSTRA))
    ap.add_argument("--frase", default="f01")
    ap.add_argument("--teste", default="")
    ap.add_argument("--voz")
    ap.add_argument("--rate", default=None)
    ap.add_argument("--ajustes", default=None, help="JSON com ajustes por frase (soma aos do estado)")
    ap.add_argument("--frases", default="")
    a = ap.parse_args()
    d = mg_estado.ler(a.pasta)
    if (d.get("etapas") or {}).get("roteiro") != "concluido":
        sys.exit("Roteiro não está concluído; termine a mg-roteiro antes.")
    if a.amostra:
        return amostras(a.pasta, d, a.vozes.split(","), a.frase)
    ant = d.get("voz") or {}
    voz = a.voz or ant.get("voz") or sys.exit("Diga a voz (--voz).")
    rate = a.rate or ant.get("velocidade") or "+0%"
    ajustes = dict(ant.get("ajustes") or {})
    if a.ajustes:
        with open(a.ajustes, encoding="utf-8") as fh:
            ajustes.update(json.load(fh))
    if a.teste:
        return teste(a.pasta, d, set(a.teste.split(",")), voz, rate, ajustes)
    gerar(a.pasta, d, voz, rate, ajustes, set(filter(None, a.frases.split(","))))


if __name__ == "__main__":
    main()
