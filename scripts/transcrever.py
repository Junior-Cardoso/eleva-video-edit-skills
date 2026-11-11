# -*- coding: utf-8 -*-
"""Transcrição local com WhisperX (tempo por palavra) -> _CLAUDE/preparar/palavras.json

Uso (com o python do .venv):
  python transcrever.py <pasta_video> [--modelo large-v3] [--compute int8_float16|int8] [--batch 4]
                        [--termos "Drebes, Eleva, ..."] [--cpu] [--tudo]
                        [--falantes [--min 1 --max 4]]
                        [--importar <arquivo .srt|.vtt|.txt|.json>]

- Áudio: _CLAUDE/preparar/audio.wav (16 kHz mono do bruto INTEIRO; extraído antes com ffmpeg).
- Decupagem: se o estado tem `decupagem` (decupagem.py), transcreve SÓ os trechos que ficam
  (MANTER e GANCHO, menos CORTAR). Os trechos são colados com 0,6 s de silêncio entre eles e os tempos
  voltam para o tempo do bruto. --tudo ignora a decupagem.
- Termos: --termos ou a seção "Termos e nomes próprios" do _CLAUDE/briefing.md (vão como contexto inicial).
- Placa de vídeo: usa CUDA se existir. Sem GPU, para com "SEM_GPU" e avisa; --cpu roda no processador
  (int8; bem mais lento: ~1x a 3x a duração do áudio). A skill pergunta antes.
- --falantes: identifica quem fala (pyannote, via WhisperX). Precisa de um token gratuito do Hugging Face
  na variável HF_TOKEN (gravada pela própria pessoa; o Claude nunca digita o token) com os termos dos modelos
  pyannote aceitos. Cada palavra ganha "spk".
- --importar: usa uma transcrição já pronta em vez de transcrever. Com tempos (SRT, VTT, texto do Meet/Zoom
  com horário, JSON do WhisperX): alinha palavra por palavra no áudio, sem rodar o reconhecimento.
  JSON com palavras: usa direto. Texto sem tempo: recusa (serve só para conferir grafia).
  Os tempos da transcrição importada têm de ser do bruto (o mesmo arquivo).
- compute_type: tenta o pedido; se falhar, cai para int8.
- Palavras sem tempo após o alinhamento (números, siglas) herdam o tempo dos vizinhos.
- Grava o bloco `transcricao` no estado (resumo, sem as palavras).
"""
import gc
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SR = 16000
COLA_S = 0.6
HESITACOES = {"éé", "ééé", "éééé", "eh", "ehh", "hum", "humm", "hmm", "hm", "ahn", "ã", "ãã", "ããã", "han", "hã",
              "aham", "uhm", "uh", "ah", "ahh", "eee", "ee"}


def arg(a, nome, padrao=None):
    if nome not in a:
        return padrao
    i = a.index(nome) + 1
    return a[i] if i < len(a) and not a[i].startswith("--") else padrao


def termos_do_briefing(pasta):
    p = os.path.join(pasta, "_CLAUDE", "briefing.md")
    if not os.path.exists(p):
        return ""
    txt = open(p, encoding="utf-8").read()
    m = re.search(r"##\s*Termos[^\n]*\n(.+?)(\n##|\Z)", txt, re.S)
    return m.group(1).strip().replace("\n", " ") if m else ""


def limpa(w):
    return re.sub(r"[^\wÀ-ÿ]", "", w.lower())


def tipo_palavra(w):
    return "hesitacao" if limpa(w) in HESITACOES else "normal"


def preencher_tempos(palavras):
    """Palavras sem start/end herdam dos vizinhos (fim do anterior / início do próximo)."""
    n = len(palavras)
    for i, p in enumerate(palavras):
        if p.get("s") is None or p.get("e") is None:
            ant = next((palavras[j]["e"] for j in range(i - 1, -1, -1) if palavras[j].get("e") is not None), None)
            prox = next((palavras[j]["s"] for j in range(i + 1, n) if palavras[j].get("s") is not None), None)
            s = ant if ant is not None else prox
            e = prox if prox is not None else ant
            if s is None:
                s = e = 0.0
            if e < s:
                e = s
            p["s"], p["e"] = round(s, 3), round(e, 3)
            p["sem_tempo"] = True


# ---------- decupagem: colar só os trechos que ficam ----------
def faixas_da_decupagem(d):
    dec = d.get("decupagem") or {}
    return [(float(a), float(b)) for a, b in dec.get("transcrever", [])]


def colar(audio, faixas):
    """Concatena os trechos com COLA_S de silêncio. Devolve (áudio colado, mapa [(ini_colado, ini_bruto, dur)])."""
    import numpy as np
    partes, mapa, pos = [], [], 0.0
    gap = np.zeros(int(COLA_S * SR), dtype=audio.dtype)
    for a, b in faixas:
        x = audio[int(a * SR):int(b * SR)]
        if len(x) == 0:
            continue
        if partes:
            partes.append(gap)
            pos += COLA_S
        mapa.append((pos, a, len(x) / SR))
        partes.append(x)
        pos += len(x) / SR
    return (np.concatenate(partes) if partes else audio[:0]), mapa


def para_bruto(t, mapa):
    """Tempo no áudio colado -> tempo no bruto. Tempo caído no silêncio de cola vai para a borda mais próxima."""
    if t is None or not mapa:
        return t
    for ini_c, ini_b, dur in mapa:
        if t < ini_c:
            return round(ini_b, 3)
        if t <= ini_c + dur:
            return round(ini_b + (t - ini_c), 3)
    ini_c, ini_b, dur = mapa[-1]
    return round(ini_b + dur, 3)


# ---------- importar transcrição pronta ----------
_TC = r"(?:\d{1,2}:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?"


def _seg_tc(s):
    p = [float(x) for x in s.strip().replace(",", ".").split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def importar(arq, dur_total):
    """-> ("palavras", lista) se já vier com palavras; ("segmentos", [{start,end,text,spk?}]) se vier com tempos."""
    txt = open(arq, encoding="utf-8-sig", errors="replace").read()
    ext = os.path.splitext(arq)[1].lower()
    if ext == ".json":
        j = json.loads(txt)
        if isinstance(j, dict) and "palavras" in j:
            return "palavras", j["palavras"]
        segs = j.get("segments", j) if isinstance(j, dict) else j
        if segs and isinstance(segs, list) and segs[0].get("words"):
            ws = []
            for s in segs:
                for w in s.get("words", []):
                    ws.append({"w": w.get("word", "").strip(), "s": w.get("start"), "e": w.get("end"),
                               "p": w.get("score", 0) or 0, "spk": w.get("speaker")})
            return "palavras", [w for w in ws if w["w"]]
        return "segmentos", [{"start": s["start"], "end": s["end"], "text": s.get("text", "")} for s in segs]
    # SRT / VTT: "00:01:02,500 --> 00:01:05,000"
    blocos = re.findall(rf"({_TC})\s*-->\s*({_TC})[^\n]*\n(.+?)(?:\n\s*\n|\Z)", txt, re.S)
    if blocos:
        segs = []
        for a, b, corpo in blocos:
            t = re.sub(r"<[^>]+>", "", corpo).strip().replace("\n", " ")
            if t:
                segs.append({"start": _seg_tc(a), "end": _seg_tc(b), "text": t})
        return "segmentos", segs
    # Meet/Zoom e texto com horário na linha: "00:01:02 Nome: fala" ou "Nome 00:01:02" + fala embaixo
    linhas = [l.rstrip() for l in txt.splitlines()]
    marcas = []
    for i, l in enumerate(linhas):
        m = re.search(rf"(?:^|\s)({_TC})(?:\s|$)", l)
        if m and len(l) < 200:
            resto = (l[:m.start()] + " " + l[m.end():]).strip()
            spk, fala = None, resto
            mm = re.match(r"^([^:]{2,40}):\s*(.*)$", resto)
            if mm:
                spk, fala = mm.group(1).strip(), mm.group(2)
            elif resto and len(resto.split()) <= 4 and not resto.endswith((".", "?", "!")):
                spk, fala = resto, ""
            marcas.append([_seg_tc(m.group(1)), spk, fala, i])
    if len(marcas) >= 2:
        segs = []
        for k, (t, spk, fala, i) in enumerate(marcas):
            fim_linha = marcas[k + 1][3] if k + 1 < len(marcas) else len(linhas)
            corpo = " ".join([fala] + [x for x in linhas[i + 1:fim_linha] if x.strip()]).strip()
            fim = marcas[k + 1][0] if k + 1 < len(marcas) else dur_total
            if corpo:
                segs.append({"start": t, "end": max(t + 0.3, fim), "text": corpo, "spk": spk})
        return "segmentos", segs
    sys.exit("SEM_TEMPO: a transcrição importada não tem tempos (texto corrido). Ela não serve para cortar: "
             "rode a transcrição normal e use este texto só para conferir a grafia de nomes e termos.")


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    modelo = arg(a, "--modelo", "large-v3")
    compute = arg(a, "--compute", "int8_float16")
    batch = int(arg(a, "--batch", "4"))
    termos = arg(a, "--termos") or termos_do_briefing(pasta)
    imp = arg(a, "--importar")
    wav = os.path.join(pasta, "_CLAUDE", "preparar", "audio.wav")
    saida = os.path.join(pasta, "_CLAUDE", "preparar", "palavras.json")
    if not os.path.exists(wav):
        sys.exit(f"Falta {wav} (extraia com ffmpeg -ac 1 -ar 16000).")
    d0 = estado.ler(pasta)
    faixas = [] if "--tudo" in a else faixas_da_decupagem(d0)

    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu" and "--cpu" not in a:
        sys.exit("SEM_GPU: o PyTorch não achou placa de vídeo (torch.cuda.is_available() = False). "
                 "No processador funciona, mas é bem mais lento. Rode de novo com --cpu, se a pessoa concordar.")
    if device == "cpu":
        compute = "int8"
        batch = min(batch, 4)
    print(f"Dispositivo: {device} {torch.cuda.get_device_name(0) if device == 'cuda' else ''}", flush=True)

    import whisperx
    audio_bruto = whisperx.load_audio(wav)
    dur = len(audio_bruto) / SR
    mapa = None
    audio = audio_bruto
    if faixas and not imp:
        audio, mapa = colar(audio_bruto, faixas)
        print(f"Decupagem: {len(mapa)} trechos, {len(audio) / SR / 60:.1f} min de {dur / 60:.1f} min do bruto", flush=True)
    prompt = f"Vídeo do Drebes, do Grupo Eleva. Termos: {termos}" if termos else None

    t0 = time.time()
    usado = compute if not imp else "-"
    palavras_prontas = None
    spk_seg = []
    if imp:
        tipo, conteudo = importar(imp, dur)
        if tipo == "palavras":
            palavras_prontas = conteudo
            print(f"Importado com palavras: {len(conteudo)}", flush=True)
        else:
            if faixas:  # descarta o que está fora da decupagem
                conteudo = [s for s in conteudo if any(x0 - 0.5 <= s["start"] <= x1 + 0.5 for x0, x1 in faixas)]
            res = {"segments": conteudo}
            spk_seg = [s.get("spk") for s in conteudo]
            print(f"Importado com tempos por frase: {len(conteudo)} segmentos (vou alinhar palavra por palavra)", flush=True)
    else:
        asr = {"initial_prompt": prompt, "condition_on_previous_text": False}
        try:
            model = whisperx.load_model(modelo, device, compute_type=compute, language="pt", asr_options=asr)
            res = model.transcribe(audio, batch_size=batch, language="pt")
        except Exception as ex:  # compute_type sem suporte ou falta de memória
            if compute == "int8":
                raise
            print(f"compute_type {compute} falhou ({str(ex)[:120]}); tentando int8.", flush=True)
            gc.collect()
            if device == "cuda":
                torch.cuda.empty_cache()
            usado = "int8"
            model = whisperx.load_model(modelo, device, compute_type="int8", language="pt", asr_options=asr)
            res = model.transcribe(audio, batch_size=batch, language="pt")
        print(f"Transcrição: {len(res['segments'])} segmentos em {time.time() - t0:.0f}s ({usado})", flush=True)
        del model
        gc.collect()
        if device == "cuda":
            torch.cuda.empty_cache()
    t_asr = time.time() - t0

    t1 = time.time()
    al = None
    if palavras_prontas is None:
        al_model, meta = whisperx.load_align_model(language_code="pt", device=device)
        al = whisperx.align(res["segments"], al_model, meta, audio, device, return_char_alignments=False)
        print(f"Alinhamento: {time.time() - t1:.0f}s", flush=True)
    t_al = time.time() - t1

    if "--falantes" in a and al is not None:
        tok = os.environ.get("HF_TOKEN")
        if not tok:
            print("SEM_TOKEN: sem token do Hugging Face; pulei a identificação de quem fala.", flush=True)
        else:
            try:
                try:
                    from whisperx.diarize import DiarizationPipeline
                except ImportError:
                    DiarizationPipeline = whisperx.DiarizationPipeline
                kw = {}
                if arg(a, "--min"):
                    kw["min_speakers"] = int(arg(a, "--min"))
                if arg(a, "--max"):
                    kw["max_speakers"] = int(arg(a, "--max"))
                dia = DiarizationPipeline(use_auth_token=tok, device=device)
                al = whisperx.assign_word_speakers(dia(audio, **kw), al)
                print("Quem fala: identificado.", flush=True)
            except Exception as ex:
                print(f"Identificação de quem fala falhou ({str(ex)[:160]}); segui sem.", flush=True)

    palavras, segmentos = [], []
    if palavras_prontas is not None:
        for w in palavras_prontas:
            p = {"w": w["w"], "s": w.get("s"), "e": w.get("e"), "p": round(w.get("p", 0) or 0, 3),
                 "tipo": tipo_palavra(w["w"]), "seg": 0}
            if w.get("spk"):
                p["spk"] = w["spk"]
            palavras.append(p)
    else:
        for si, seg in enumerate(al["segments"]):
            s0, e0 = seg.get("start", 0), seg.get("end", 0)
            if mapa:
                s0, e0 = para_bruto(s0, mapa), para_bruto(e0, mapa)
            segmentos.append({"seg": si, "s": round(s0 or 0, 3), "e": round(e0 or 0, 3), "texto": seg.get("text", "").strip()})
            spk_imp = spk_seg[si] if si < len(spk_seg) else None
            for w in seg.get("words", []):
                txt = w.get("word", "").strip()
                if not txt:
                    continue
                s, e = w.get("start"), w.get("end")
                if mapa:
                    s, e = para_bruto(s, mapa), para_bruto(e, mapa)
                p = {"w": txt, "s": round(s, 3) if s is not None else None, "e": round(e, 3) if e is not None else None,
                     "p": round(w.get("score", 0) or 0, 3), "tipo": tipo_palavra(txt), "seg": si}
                spk = w.get("speaker") or spk_imp
                if spk:
                    p["spk"] = spk
                palavras.append(p)
    preencher_tempos(palavras)
    for i, p in enumerate(palavras):
        p["i"] = i

    out = {
        "fonte": "Brutos/" + os.path.basename(d0.get("midia", {}).get("principal", "") or ""),
        "duracao_s": round(dur, 3),
        "modelo": modelo if not imp else f"importado:{os.path.basename(imp)}",
        "compute_type": usado, "batch": batch, "device": device,
        "contexto_inicial": prompt,
        "decupagem": [list(x) for x in faixas] if faixas else None,
        "segmentos": segmentos,
        "palavras": palavras,
    }
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    d = estado.ler(pasta)
    tr = dict(d.get("transcricao") or {})
    spks = sorted({p["spk"] for p in palavras if p.get("spk")})
    tr.update({
        "arquivo": "_CLAUDE/preparar/palavras.json",
        "modelo": out["modelo"], "compute_type": usado, "batch": batch, "device": device,
        "palavras": len(palavras), "segmentos": len(segmentos),
        "sem_tempo": sum(1 for p in palavras if p.get("sem_tempo")),
        "hesitacoes": sum(1 for p in palavras if p["tipo"] == "hesitacao"),
        "decupagem": bool(faixas),
        "falantes": spks or None,
        "tempo_s": {"asr": round(t_asr), "alinhamento": round(t_al)},
    })
    tr.setdefault("correcoes", {})
    tr.setdefault("nomes_falantes", {})
    d["transcricao"] = tr
    estado.gravar(pasta, d)
    print(f"OK: {len(palavras)} palavras, {tr['sem_tempo']} sem tempo (herdado), {tr['hesitacoes']} hesitações"
          + (f", falantes {spks}" if spks else "") + f" -> {saida}")


if __name__ == "__main__":
    main(sys.argv[1:])
