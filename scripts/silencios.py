# -*- coding: utf-8 -*-
"""Mapa de silêncios (>= 0,3 s) a partir dos tempos das palavras; silencedetect do FFmpeg só de apoio.

Uso:
  py silencios.py <pasta_video> [--min 0.3] [--db -35]

- Base: buracos entre palavras (inclui hesitações e recuperadas, que são som).
- Apoio: silencedetect no audio.wav; cada silêncio ganha "confirmado" (>= 60% coberto pelo silencedetect).
  Não confirmado = buraco sem palavra mas com som (respiração, ruído, fala não transcrita).
- Grava _CLAUDE/preparar/silencios.json e o bloco `silencios` do estado.
Só mapeia; não corta nada.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def arg(a, nome, padrao=None):
    return a[a.index(nome) + 1] if nome in a else padrao


def silencedetect(wav, db, minimo):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
                        f"silencedetect=noise={db}dB:d={minimo}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(ini, fim + [None] * (len(ini) - len(fim))))


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    minimo = float(arg(a, "--min", "0.3"))
    db = float(arg(a, "--db", "-35"))
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    pj = json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))
    dur = pj["duracao_s"]
    pal = sorted(pj["palavras"], key=lambda p: p["s"])
    sd = [(s, e if e is not None else dur) for s, e in silencedetect(os.path.join(prep, "audio.wav"), db, 0.1)]

    def cobertura(s, e):
        tot = sum(max(0.0, min(e, b) - max(s, a_)) for a_, b in sd)
        return tot / (e - s) if e > s else 0

    lista = []
    fim_ant, i_ant = 0.0, None
    for p in pal + [{"s": dur, "e": dur, "i": None}]:
        s, e = fim_ant, p["s"]
        if e - s >= minimo:
            lista.append({"s": round(s, 3), "e": round(e, 3), "dur": round(e - s, 2),
                          "antes": i_ant, "depois": p["i"],
                          "confirmado": cobertura(s, e) >= 0.6})
        if p["e"] >= fim_ant:
            fim_ant, i_ant = p["e"], p["i"]
    for n, x in enumerate(lista, 1):
        x["id"] = f"si{n:03d}"

    out = {"min_s": minimo, "silencedetect_db": db, "silencios": lista}
    with open(os.path.join(prep, "silencios.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    faixas = {"0,3–0,55": 0, "0,55–1": 0, "1–2": 0, ">2": 0}
    for x in lista:
        k = "0,3–0,55" if x["dur"] < 0.55 else "0,55–1" if x["dur"] < 1 else "1–2" if x["dur"] < 2 else ">2"
        faixas[k] += 1
    d = estado.ler(pasta)
    d["silencios"] = {"arquivo": "_CLAUDE/preparar/silencios.json", "min_s": minimo, "total": len(lista),
                      "segundos": round(sum(x["dur"] for x in lista), 1), "por_duracao": faixas,
                      "nao_confirmados": sum(1 for x in lista if not x["confirmado"])}
    estado.gravar(pasta, d)
    print(f"OK: {len(lista)} silêncios, {d['silencios']['segundos']} s no total. Faixas: {faixas}. "
          f"Sem confirmação do silencedetect: {d['silencios']['nao_confirmados']}")


if __name__ == "__main__":
    main(sys.argv[1:])
