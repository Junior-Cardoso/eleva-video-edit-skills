# -*- coding: utf-8 -*-
"""Acha notas faladas: "nota de edição" … "fim da nota" -> _CLAUDE/preparar/notas.md + bloco `notas_edicao`.

Uso:
  py notas.py <pasta_video>

- Tolera variações: "nota de/da/do edição", "nota edição", "nota de edicão"; "fim da/de/do nota", "fim nota".
- Início e fim incluem as expressões (o trecho inteiro sai do corte).
- Abertura sem fechamento: termina na próxima pausa >= 1 s, confiança "baixa".
- A interpretação e a etapa ficam vazias: o Claude preenche (estado.py --set notas_edicao.itens...).
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)


def tc(s):
    m, s = divmod(s, 60)
    return f"{int(m):02d}:{s:05.2f}"


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    pal = json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))["palavras"]
    n = [norm(p["w"]) for p in pal]

    def abre(i):  # devolve índice da última palavra da expressão, ou None
        if n[i] != "nota":
            return None
        j = i + 1
        if j < len(n) and n[j] in {"de", "da", "do"}:
            j += 1
        if j < len(n) and n[j].startswith("edi"):
            return j
        return None

    def fecha(i):
        if n[i] != "fim":
            return None
        j = i + 1
        if j < len(n) and n[j] in {"de", "da", "do"}:
            j += 1
        if j < len(n) and n[j] == "nota":
            return j
        return None

    itens = []
    i = 0
    while i < len(pal):
        j = abre(i)
        if j is None:
            i += 1
            continue
        k = j + 1
        fim_idx, conf = None, "alta"
        while k < len(pal):
            f = fecha(k)
            if f is not None:
                fim_idx = f
                break
            if abre(k) is not None:
                break
            k += 1
        if fim_idx is None:
            conf = "baixa"
            fim_idx = j
            for m in range(j + 1, len(pal)):
                fim_idx = m
                if m + 1 < len(pal) and pal[m + 1]["s"] - pal[m]["e"] >= 1.0:
                    break
            corpo = pal[j + 1: fim_idx + 1]
        else:
            corpo = pal[j + 1: k]
        itens.append({
            "id": f"nt{len(itens) + 1:02d}",
            "s": pal[i]["s"], "e": pal[fim_idx]["e"],
            "i_ini": pal[i]["i"], "i_fim": pal[fim_idx]["i"],
            "texto": " ".join(p["w"] for p in corpo),
            "confianca": conf, "interpretacao": "", "etapa": "",
        })
        i = fim_idx + 1

    with open(os.path.join(prep, "notas.md"), "w", encoding="utf-8") as f:
        f.write("# Notas faladas\n\n")
        if not itens:
            f.write("Nenhuma nota de edição encontrada.\n")
        for it in itens:
            f.write(f"- **{it['id']}** [{tc(it['s'])}–{tc(it['e'])}] (confiança {it['confianca']}): {it['texto']}\n")
            f.write(f"  - interpretação: {it['interpretacao'] or '(a preencher)'} · etapa: {it['etapa'] or '?'}\n")
    d = estado.ler(pasta)
    d["notas_edicao"] = {"arquivo": "_CLAUDE/preparar/notas.md", "total": len(itens), "itens": itens}
    estado.gravar(pasta, d)
    print(f"OK: {len(itens)} notas faladas.")
    for it in itens:
        print(f"  {it['id']} [{tc(it['s'])}–{tc(it['e'])}] {it['confianca']}: {it['texto'][:100]}")


if __name__ == "__main__":
    main(sys.argv[1:])
