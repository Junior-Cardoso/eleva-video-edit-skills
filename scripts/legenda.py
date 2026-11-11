# -*- coding: utf-8 -*-
"""Legenda .srt no tempo da SEQUÊNCIA, a partir das palavras (sempre gerada e guardada; queimar é opcional).

Uso:
  python legenda.py <pasta do vídeo> [--max 42] [--linhas 2]

- Usa a fala mapeada pelo corte (fala_sequencia.mapear): gancho, aula; a vinheta fica sem legenda.
- Aplica transcricao.correcoes ({"errado": "certo"}) palavra por palavra.
- Linhas de até --max caracteres, até --linhas por bloco; quebra em pontuação, pausa > 0,5 s ou troca de segmento.
- Hesitações ("ééé", "hum") não entram.
Saída: Renders/final/<projeto>.srt (versões _vNN se já existir) e _CLAUDE/legenda/<projeto>.srt
(cópia de trabalho, para a futura skill de cortes com legenda).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import fala_sequencia as fs  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PAUSA = 0.5
FIM_FRASE = (".", "?", "!", "…")


def srt_tc(s):
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def corrigir(w, corr):
    nucleo = re.sub(r"^[^\wÀ-ÿ]+|[^\wÀ-ÿ]+$", "", w)
    if nucleo in corr:
        return w.replace(nucleo, corr[nucleo])
    low = nucleo.lower()
    for k, v in corr.items():
        if k.lower() == low:
            return w.replace(nucleo, v)
    return w


def blocos(ws, maxc, nlin):
    out, cur = [], []

    def texto(lst):
        return " ".join(x["w"] for x in lst)

    def fecha():
        if cur:
            out.append(list(cur))
            cur.clear()

    for i, w in enumerate(ws):
        if cur and (w["s"] - cur[-1]["e"] > PAUSA or w["seg"] != cur[-1]["seg"]):
            fecha()
        cur.append(w)
        if len(texto(cur)) > maxc * nlin:
            ult = cur.pop()
            fecha()
            cur.append(ult)
        elif w["w"].endswith(FIM_FRASE) and len(texto(cur)) > maxc * 0.6:
            fecha()
    fecha()
    res = []
    for b in out:
        t = texto(b)
        if len(t) > maxc and nlin > 1:  # quebra em 2 linhas, perto do meio
            palavras = t.split(" ")
            melhor, alvo, acc = 1, len(t) / 2, 0
            for k in range(1, len(palavras)):
                acc = len(" ".join(palavras[:k]))
                if abs(acc - alvo) < abs(len(" ".join(palavras[:melhor])) - alvo) and acc <= maxc:
                    melhor = k
            t = " ".join(palavras[:melhor]) + "\n" + " ".join(palavras[melhor:])
        res.append((b[0]["s"], b[-1]["e"], t))
    return res


def main(pasta, maxc, nlin):
    d = estado.ler(pasta)
    corr = (d.get("transcricao") or {}).get("correcoes") or {}
    cortes, fps, palavras, frases = fs.carregar(pasta)
    hes = {p["i"] for p in palavras if p.get("tipo") == "hesitacao"}
    ws = []
    for seg in fs.mapear(cortes, fps, palavras, frases):
        for g in seg["frases"]:
            for w in g["w"]:
                if w.get("i") in hes:
                    continue
                ws.append({"w": corrigir(w["w"], corr), "s": w["s"], "e": w["e"], "seg": seg["id"]})
    res = blocos(ws, maxc, nlin)
    linhas = []
    for k, (s, e, t) in enumerate(res, 1):
        e = max(e, s + 0.6)
        if k < len(res):
            e = min(e, res[k][0] - 0.02)
        linhas += [str(k), f"{srt_tc(s)} --> {srt_tc(e)}", t, ""]
    txt = "\n".join(linhas)
    pr = os.path.join(pasta, "Renders", "final")
    os.makedirs(pr, exist_ok=True)
    saida = os.path.join(pr, f"{d['projeto']}.srt")
    n = 2
    while os.path.exists(saida):
        saida = os.path.join(pr, f"{d['projeto']}_v{n:02d}.srt")
        n += 1
    open(saida, "w", encoding="utf-8").write(txt)
    pl = os.path.join(pasta, "_CLAUDE", "legenda")
    os.makedirs(pl, exist_ok=True)
    open(os.path.join(pl, f"{d['projeto']}.srt"), "w", encoding="utf-8").write(txt)
    d = estado.ler(pasta)
    d.setdefault("final", {})["legenda"] = os.path.relpath(saida, pasta).replace("\\", "/")
    estado.gravar(pasta, d)
    print(f"legenda: {saida} ({len(res)} blocos)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    main(a[0], int(a[a.index("--max") + 1]) if "--max" in a else 42, int(a[a.index("--linhas") + 1]) if "--linhas" in a else 2)
