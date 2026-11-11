# -*- coding: utf-8 -*-
"""Recupera o que o WhisperX engoliu: trechos com som e sem palavra, retranscritos SEM contexto inicial.

Uso (python do .venv):
  .venv/Scripts/python.exe recuperar.py <pasta_video> [--min 0.4] [--modelo large-v3] [--compute int8]

- Energia RMS em janelas de 20 ms; "tem som" = acima do piso de ruído + 12 dB.
- Candidatos: buracos entre palavras >= --min s com >= 0,25 s de som; e palavras esticadas (> 1,2 s).
- Retranscreve cada candidato (faster-whisper, sem prompt, sem VAD, com 0,15 s de margem).
- Só entram palavras cujo meio cai dentro do buraco (não duplica palavras existentes).
- Entram marcadas `recuperado` (e `hesitacao` se forem "éé", "hum"...). Palavras esticadas só viram aviso.
- Atualiza palavras.json e o bloco `transcricao.recuperados`.
"""
import json
import os
import re
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
from transcrever import HESITACOES, limpa  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ALUCINACOES = re.compile(r"legenda|inscreva|obrigad[oa] por assistir|amara\.org|tradução", re.I)


def arg(a, nome, padrao=None):
    return a[a.index(nome) + 1] if nome in a else padrao


def ler_wav(p):
    with wave.open(p, "rb") as wf:
        assert wf.getframerate() == 16000 and wf.getnchannels() == 1
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def energia_db(pcm, jan=320):
    n = len(pcm) // jan
    x = pcm[: n * jan].reshape(n, jan)
    rms = np.sqrt((x ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(rms)


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    minimo = float(arg(a, "--min", "0.4"))
    modelo = arg(a, "--modelo", "large-v3")
    compute = arg(a, "--compute", "int8")
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    pj = json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))
    pal = [p for p in pj["palavras"] if p.get("tipo") != "recuperado"]  # refazer do zero se rodar de novo
    pcm = ler_wav(os.path.join(prep, "audio.wav"))
    dur = len(pcm) / 16000
    db = energia_db(pcm)
    piso = float(np.percentile(db, 10))
    limiar = piso + 12
    som = db > limiar  # janela de 20 ms

    def segundos_de_som(s, e):
        i0, i1 = int(s / 0.02), int(e / 0.02)
        return float(som[i0:i1].sum()) * 0.02

    cand = []
    bordas = [(0.0, None)] + [(p["s"], p["e"]) for p in pal] + [(None, dur)]
    ultimo_fim = 0.0
    for p in pal + [{"s": dur, "e": dur}]:
        s, e = ultimo_fim, p["s"]
        if e - s >= minimo and segundos_de_som(s, e) >= 0.25:
            cand.append({"s": round(s, 3), "e": round(e, 3), "som_s": round(segundos_de_som(s, e), 2)})
        ultimo_fim = max(ultimo_fim, p["e"])
    # com decupagem, só procura dentro dos trechos que ficam (o resto do bruto nem foi transcrito)
    faixas = [(float(x0), float(x1)) for x0, x1 in (pj.get("decupagem") or [])]
    if faixas:
        recortados = []
        for c in cand:
            for x0, x1 in faixas:
                s, e = max(c["s"], x0), min(c["e"], x1)
                if e - s >= minimo and segundos_de_som(s, e) >= 0.25:
                    recortados.append({"s": round(s, 3), "e": round(e, 3), "som_s": round(segundos_de_som(s, e), 2)})
        cand = recortados
    esticadas = [{"i": p["i"], "w": p["w"], "s": p["s"], "e": p["e"]} for p in pal if p["e"] - p["s"] > 1.2]
    print(f"Piso de ruído {piso:.1f} dB, limiar {limiar:.1f} dB. Buracos com som: {len(cand)}. Palavras esticadas: {len(esticadas)}", flush=True)

    novos = []
    if cand:
        from faster_whisper import WhisperModel
        import torch
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        model = WhisperModel(modelo, device=dev, compute_type=compute)
        for c in cand:
            s0 = max(0.0, c["s"] - 0.15)
            e0 = min(dur, c["e"] + 0.15)
            clip = pcm[int(s0 * 16000): int(e0 * 16000)]
            segs, _ = model.transcribe(clip, language="pt", word_timestamps=True, beam_size=5,
                                       condition_on_previous_text=False, vad_filter=False, initial_prompt=None)
            achou = []
            for sg in segs:
                if sg.no_speech_prob > 0.8 or ALUCINACOES.search(sg.text):
                    continue
                for w in sg.words or []:
                    ws, we = s0 + w.start, s0 + w.end
                    meio = (ws + we) / 2
                    if c["s"] <= meio <= c["e"] and w.word.strip():
                        txt = w.word.strip()
                        achou.append({"w": txt, "s": round(ws, 3), "e": round(we, 3), "p": round(w.probability, 3),
                                      "tipo": "recuperado", "hesitacao": limpa(txt) in HESITACOES, "seg": None})
            c["texto"] = " ".join(x["w"] for x in achou)
            novos.extend(achou)
            print(f"  [{c['s']:7.2f}–{c['e']:7.2f}] som {c['som_s']}s -> {c['texto'] or '(nada)'}", flush=True)

    todas = sorted(pal + novos, key=lambda p: (p["s"], p["e"]))
    for i, p in enumerate(todas):
        p["i"] = i
    pj["palavras"] = todas
    pj["recuperacao"] = {"min_s": minimo, "piso_db": round(piso, 1), "limiar_db": round(limiar, 1),
                         "candidatos": cand, "esticadas": esticadas}
    with open(os.path.join(prep, "palavras.json"), "w", encoding="utf-8") as f:
        json.dump(pj, f, ensure_ascii=False, indent=1)

    d = estado.ler(pasta)
    tr = d.setdefault("transcricao", {})
    tr["palavras"] = len(todas)
    tr["recuperados"] = {"trechos": len([c for c in cand if c.get("texto")]), "palavras": len(novos),
                         "hesitacoes": sum(1 for x in novos if x["hesitacao"]),
                         "candidatos_vazios": len([c for c in cand if not c.get("texto")]),
                         "palavras_esticadas": len(esticadas)}
    estado.gravar(pasta, d)
    print(f"OK: {len(novos)} palavras recuperadas em {tr['recuperados']['trechos']} trechos.")


if __name__ == "__main__":
    main(sys.argv[1:])
