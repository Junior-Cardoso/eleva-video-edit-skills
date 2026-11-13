# -*- coding: utf-8 -*-
"""Cortes verticais para Reels (/editcuts): seleção por frase -> segmentos de cada corte + frases da legenda.

Uso:
  python cuts.py <pasta do vídeo> _CLAUDE/cuts/selecao_vNN.json

selecao_vNN.json (escrito pelo Claude a partir de frases.md, aprovado pela pessoa):
  {"cortes": [{"id": "c01", "titulo": "Por que a empresa não cresce", "porque": "abre com pergunta forte…",
               "manter": [[i_ini, i_fim, "f120-f126 obs"], …],     # índices de palavras (palavras.json), inclusive
               "chaves": ["300 lojas", "dono"],                       # palavras em laranja na legenda (+ números, sozinhos)
               "foco": {"c01s02": "dir"},                             # opcional: quem enquadrar (esq | dir | x em px do bruto)
               "encerramento": true}]}                                # padrão true: vinheta vertical no fim

Para cada corte: bordas por energia e pausas (mesma conta do cortes.py), respeitando a decupagem; no fim, o encerramento
vertical (kit/marca/<perfil>/vertical/*encerramento*). A legenda vem das palavras (sem hesitação, com transcricao.correcoes),
agrupadas em frases curtas (≤ 6 palavras / ~30 caracteres; quebra em pontuação, pausa > 0,45 s ou troca de segmento).
Grava `cuts.itens` (preserva o status de quem não mudou) e _CLAUDE/cuts/relatorio_vNN.txt.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
import cortes as C  # noqa: E402
import estado  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MAX_PALAVRAS = 6
MAX_CHARS = 30
PAUSA_FRASE = 0.45
FIM = (".", "?", "!", "…", ":", ";")


def limpa(w):
    return re.sub(r"[^\wÀ-ÿ]", "", w.lower())


def encerramento_vertical(fps):
    pv = os.path.join(caminhos.marca(), "vertical")
    if not os.path.isdir(pv):
        return None
    arqs = sorted(f for f in os.listdir(pv) if "encerramento" in f.lower() and f.lower().endswith((".mp4", ".mov")))
    if not arqs:
        return None
    arq = os.path.join(pv, arqs[0])
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    n = tempo.frame(float(r.stdout.strip()), fps)
    return {"parte": "fechamento", "arquivo": arq.replace("\\", "/"), "in_f": 0, "out_f": n,
            "s": 0.0, "e": round(tempo.segundos(n, fps), 3), "frases": [], "texto": ""}


def corrigir(w, corr):
    nucleo = re.sub(r"^[^\wÀ-ÿ]+|[^\wÀ-ÿ]+$", "", w)
    for k, v in corr.items():
        if k.lower() == nucleo.lower():
            return w.replace(nucleo, v)
    return w


def frases_legenda(segs, W, mantidas, fps, corr, chaves):
    toks_chave = set()
    for c in chaves:
        toks_chave.update(limpa(x) for x in c.split())
    ws, pos = [], 0
    for s in segs:
        n = s["out_f"] - s["in_f"]
        if s.get("arquivo"):
            pos += n
            continue
        a, b = tempo.segundos(s["in_f"], fps), tempo.segundos(s["out_f"], fps)
        off = tempo.segundos(pos, fps) - a
        for w in W:
            m = (w["s"] + w["e"]) / 2
            if w["i"] in mantidas and a <= m < b and w.get("tipo") != "hesitacao":
                txt = corrigir(w["w"], corr)
                ws.append({"w": txt, "s": max(w["s"], a) + off, "e": min(w["e"], b) + off, "seg": s["id"],
                           "chave": limpa(txt) in toks_chave or bool(re.search(r"\d", txt))})
        pos += n
    frases, cur = [], []

    def fecha():
        if cur:
            frases.append(list(cur))
            cur.clear()

    for w in ws:
        if cur and (w["s"] - cur[-1]["e"] > PAUSA_FRASE or w["seg"] != cur[-1]["seg"]
                    or len(cur) >= MAX_PALAVRAS or len(" ".join(x["w"] for x in cur + [w])) > MAX_CHARS):
            fecha()
        cur.append(w)
        if w["w"].endswith(FIM):
            fecha()
    fecha()
    out = []
    for k, fr in enumerate(frases, 1):
        pal = [{"w": x["w"], "f0": tempo.frame(x["s"], fps), "f1": tempo.frame(x["e"], fps), "chave": x["chave"]} for x in fr]
        out.append({"id": f"l{k:03d}", "f0": pal[0]["f0"], "f1": pal[-1]["f1"], "palavras": pal})
    return out


def main(pasta, arq_sel):
    d = estado.ler(pasta)
    fps = d["midia"]["arquivos"][[a["arquivo"] for a in d["midia"]["arquivos"]].index(
        os.path.basename(d["midia"]["principal"]))]["video"]["fps_txt"]
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    W = json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))["palavras"]
    frases = json.load(open(os.path.join(prep, "frases.json"), encoding="utf-8"))
    if isinstance(frases, dict):
        frases = frases.get("frases", [])
    sil = json.load(open(os.path.join(prep, "silencios.json"), encoding="utf-8"))["silencios"]
    db = C.carregar_energia(os.path.join(prep, "audio.wav"))
    dur_bruto = len(db) * C.JANELA
    sel = json.load(open(arq_sel, encoding="utf-8"))
    corr = (d.get("transcricao") or {}).get("correcoes") or {}
    dcp = d.get("decupagem") or {}
    fica = [tuple(x) for x in (dcp.get("manter") or []) + (dcp.get("gancho") or [])]
    c_estado = estado.init_cuts(d)
    velhos = {x["id"]: x for x in c_estado.get("itens", [])}
    itens, rel, avisos = [], [], []
    for corte in sel["cortes"]:
        cid = corte["id"]
        lista = []
        for a, b, *obs in corte["manter"]:
            ids = [i for i in range(a, b + 1)
                   if not fica or any(x0 <= (W[i]["s"] + W[i]["e"]) / 2 <= x1 for x0, x1 in fica)]
            if len(ids) < b - a + 1:
                avisos.append(f"{cid}: {b - a + 1 - len(ids)} palavra(s) fora da decupagem saíram")
            if ids:
                lista.append([ids[0], ids[-1], *obs])
        mantidas = set()
        for a, b, *_ in lista:
            mantidas.update(range(a, b + 1))
        auto = []
        segs = C.construir(lista, "aula", W, frases, sil, db, dur_bruto, fps, mantidas, 0, auto)
        for k, s in enumerate(segs, 1):
            s["id"] = f"{cid}s{k:02d}"
        if corte.get("encerramento", True):
            enc = encerramento_vertical(fps)
            if enc:
                segs.append({"id": f"{cid}fec", **enc})
            else:
                avisos.append(f"{cid}: sem encerramento vertical em kit/marca/<perfil>/vertical/")
        leg = frases_legenda(segs, W, mantidas, fps, corr, corte.get("chaves", []))
        total = sum(s["out_f"] - s["in_f"] for s in segs)
        fala = sum(s["out_f"] - s["in_f"] for s in segs if not s.get("arquivo"))
        texto = " ".join(s["texto"] for s in segs if s.get("texto"))
        item = {"id": cid, "titulo": corte.get("titulo", ""), "porque": corte.get("porque", ""), "segmentos": segs,
                "dur_s": round(tempo.segundos(total, fps), 1), "fala_s": round(tempo.segundos(fala, fps), 1),
                "legenda": leg, "foco": corte.get("foco", {}), "chaves": corte.get("chaves", []), "texto": texto}
        v = velhos.get(cid)
        mesmo = v and [(x["in_f"], x["out_f"]) for x in v.get("segmentos", [])] == [(x["in_f"], x["out_f"]) for x in segs]
        item["status"] = v.get("status", "proposto") if mesmo else "proposto"
        for k in ("previa", "final"):
            if mesmo and v.get(k):
                item[k] = v[k]
        if not (30 <= item["fala_s"] <= 60):
            avisos.append(f"{cid}: fala de {item['fala_s']} s (padrão 30–60 s)")
        itens.append(item)
        rel.append(f"{cid} · {item['fala_s']} s de fala ({item['dur_s']} s com o encerramento) · {item['titulo']}")
        for s in segs:
            rel.append(f"   {s['id']:8} [{s['s']:8.2f}-{s['e']:8.2f}] {s.get('texto', '') or '(encerramento)'}"[:160])
        rel.append("")
    d = estado.ler(pasta)
    c = estado.init_cuts(d)
    c["itens"] = itens
    c["selecao"] = os.path.relpath(arq_sel, pasta).replace("\\", "/")
    c["fps"] = fps
    c["avisos"] = avisos
    c["atualizado"] = estado.agora()
    estado.gravar(pasta, d)
    pc = os.path.join(pasta, "_CLAUDE", "cuts")
    os.makedirs(pc, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(pc, f"relatorio_v{n:02d}.txt")):
        n += 1
    rel_txt = "\n".join(rel + (["Avisos:"] + [f"- {x}" for x in avisos] if avisos else []))
    open(os.path.join(pc, f"relatorio_v{n:02d}.txt"), "w", encoding="utf-8").write(rel_txt + "\n")
    print(rel_txt)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
