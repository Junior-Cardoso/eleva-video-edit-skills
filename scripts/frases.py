# -*- coding: utf-8 -*-
"""Gera _CLAUDE/preparar/frases.md: uma linha por frase, timecode do bruto. É o que as etapas leem.

Uso:
  py frases.py <pasta_video> [--pausa 0.55] [--quebra 0.7]

Formato:
  f012 [03:12.40–03:18.05] texto da frase
       ⏸ 1,2 s                      (pausa >= --pausa entre frases)
  {éé} = hesitação · ⟨texto⟩ = recuperado (o WhisperX tinha engolido) · 📝 = nota falada
- Quebra a frase em . ? ! , em pausa >= --quebra s, e em vírgula quando passa de ~28 palavras.
- Aplica transcricao.correcoes do estado só na exibição ({"errado": "certo"}, palavra inteira).
- Grava o bloco `transcricao.frases` (contagem) e um índice compacto por frase em frases.json.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def arg(a, nome, padrao=None):
    return a[a.index(nome) + 1] if nome in a else padrao


def tc(s):
    m, s = divmod(s, 60)
    return f"{int(m):02d}:{s:05.2f}"


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    pausa = float(arg(a, "--pausa", "0.55"))
    quebra = float(arg(a, "--quebra", "0.7"))
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    pal = sorted(json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))["palavras"],
                 key=lambda p: p["s"])
    d = estado.ler(pasta)
    corr = (d.get("transcricao") or {}).get("correcoes") or {}
    notas = (d.get("notas_edicao") or {}).get("itens") or []
    em_nota = {}
    for nt in notas:
        for i in range(nt["i_ini"], nt["i_fim"] + 1):
            em_nota[i] = nt["id"]

    def corrige(w):
        for errado, certo in corr.items():
            w = re.sub(rf"(?<![\wÀ-ÿ]){re.escape(errado)}(?![\wÀ-ÿ])", certo, w, flags=re.I)
        return w

    frases, atual = [], []
    for k, p in enumerate(pal):
        if atual:
            gap = p["s"] - atual[-1]["e"]
            nota_mudou = em_nota.get(p["i"]) != em_nota.get(atual[-1]["i"])
            if gap >= quebra or nota_mudou:
                frases.append(atual); atual = []
        atual.append(p)
        w = p["w"]
        if re.search(r"[.?!…]$", w) or (len(atual) >= 28 and w.endswith(",")):
            frases.append(atual); atual = []
    if atual:
        frases.append(atual)

    linhas, indice = [], []
    for n, fr in enumerate(frases, 1):
        fid = f"f{n:03d}"
        if linhas:
            gap = fr[0]["s"] - frases[n - 2][-1]["e"]
            if gap >= pausa:
                linhas.append(f"     ⏸ {gap:.1f} s".replace(".", ","))
        partes = []
        for p in fr:
            w = corrige(p["w"])
            if p.get("tipo") == "recuperado":
                w = f"⟨{w}⟩"
            if p.get("tipo") == "hesitacao" or p.get("hesitacao"):
                w = f"{{{w}}}"
            partes.append(w)
        nt = em_nota.get(fr[0]["i"])
        pref = f"📝 {nt} " if nt else ""
        linhas.append(f"{fid} [{tc(fr[0]['s'])}–{tc(fr[-1]['e'])}] {pref}{' '.join(partes)}")
        indice.append({"id": fid, "s": fr[0]["s"], "e": fr[-1]["e"], "i_ini": fr[0]["i"], "i_fim": fr[-1]["i"]})

    cab = ("# Frases (tempo do bruto)\n\n"
           f"Legenda: {{éé}} hesitação · ⟨texto⟩ recuperado · ⏸ pausa ≥ {pausa:.2f} s · 📝 nota falada\n\n").replace(".", ",", 1)
    with open(os.path.join(prep, "frases.md"), "w", encoding="utf-8") as f:
        f.write(cab + "\n".join(linhas) + "\n")
    with open(os.path.join(prep, "frases.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=0)
    d = estado.ler(pasta)
    d.setdefault("transcricao", {})["frases"] = {"arquivo": "_CLAUDE/preparar/frases.md", "total": len(frases)}
    estado.gravar(pasta, d)
    print(f"OK: {len(frases)} frases -> {os.path.join(prep, 'frases.md')}")


if __name__ == "__main__":
    main(sys.argv[1:])
