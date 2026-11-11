# -*- coding: utf-8 -*-
"""Gera _CLAUDE/motion/fala_sequencia.md: a fala no tempo da SEQUÊNCIA (depois dos cortes).

Uso:
  py fala_sequencia.py <pasta_video>
  py fala_sequencia.py <pasta_video> --palavras <ini_seq_s> <fim_seq_s>   (tempo por palavra de um trecho, só na tela)

Formato:
  == s003  seq 00:36.03–00:43.67  (bruto 00:37.80–00:45.43) ==
  f007 [00:36.03–00:39.47] texto da frase   (só as palavras que ficaram no corte)
  ✂ corte em 00:43.667 (frame 1311)       tempo exato do corte, para bordas de componente

- Lê cortes.segmentos (in_f/out_f em frames do bruto, out_f exclusivo) e preparar/palavras.json + frases.json.
- Uma palavra entra se o meio dela cai dentro do segmento. Frase partida entre segmentos aparece em cada um.
- Converte com tempo.py (taxa real em cortes.fps).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def tc(s):
    m, s = divmod(max(s, 0), 60)
    return f"{int(m):02d}:{s:05.2f}"


def carregar(pasta):
    d = estado.ler(pasta)
    cortes = d["cortes"]
    fps = cortes.get("fps", "30/1")
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    with open(os.path.join(prep, "palavras.json"), encoding="utf-8") as f:
        palavras = json.load(f)["palavras"]
    with open(os.path.join(prep, "frases.json"), encoding="utf-8") as f:
        frases = json.load(f)
    if isinstance(frases, dict):
        frases = frases.get("frases", [])
    return cortes, fps, palavras, frases


def mapear(cortes, fps, palavras, frases):
    """Lista de segmentos com frases (palavras no tempo da sequência)."""
    fr_de = {}
    for fr in frases:
        for i in range(fr["i_ini"], fr["i_fim"] + 1):
            fr_de[i] = fr["id"]
    saida = []
    cursor_f = 0
    for seg in cortes["segmentos"]:
        a, b = seg["in_f"], seg["out_f"]
        if seg.get("parte") in ("vinheta", "fechamento"):  # arquivo da marca: sem fala do bruto
            saida.append({"id": seg["id"], "parte": seg["parte"], "seq_ini_f": cursor_f, "seq_fim_f": cursor_f + b - a,
                          "bruto_ini": 0, "bruto_fim": 0, "frases": []})
            cursor_f += b - a
            continue
        s_ini = tempo.segundos(a, fps)
        s_fim = tempo.segundos(b, fps)
        off = tempo.segundos(cursor_f, fps) - s_ini
        grupos = []
        for p in palavras:
            meio = (p["s"] + p["e"]) / 2
            if not (s_ini <= meio < s_fim):
                continue
            if p.get("hesitacao"):
                continue
            fid = fr_de.get(p["i"], "f???")
            if not grupos or grupos[-1]["id"] != fid:
                grupos.append({"id": fid, "w": []})
            grupos[-1]["w"].append({"w": p["w"], "i": p.get("i"), "s": max(p["s"], s_ini) + off,
                                    "e": min(p["e"], s_fim) + off})
        dur_f = b - a
        saida.append({"id": seg["id"], "parte": seg.get("parte", "aula"), "seq_ini_f": cursor_f, "seq_fim_f": cursor_f + dur_f,
                      "bruto_ini": s_ini, "bruto_fim": s_fim, "frases": grupos})
        cursor_f += dur_f
    return saida


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    cortes, fps, palavras, frases = carregar(pasta)
    segs = mapear(cortes, fps, palavras, frases)

    if "--palavras" in a:
        i = a.index("--palavras")
        ini, fim = float(a[i + 1]), float(a[i + 2])
        for sg in segs:
            for g in sg["frases"]:
                for w in g["w"]:
                    if ini <= w["s"] <= fim:
                        print(f"{w['s']:8.3f} {w['e']:8.3f}  {g['id']}  {w['w']}")
        return

    linhas = ["# Fala no tempo da sequência", "",
              f"Cortes v{cortes.get('versao')} · fps {fps} · duração {tc(tempo.segundos(segs[-1]['seq_fim_f'], fps))}",
              "✂ = tempo exato do corte (use nas bordas de componente que começam/terminam no corte)", ""]
    for sg in segs:
        si = tempo.segundos(sg["seq_ini_f"], fps)
        sf = tempo.segundos(sg["seq_fim_f"], fps)
        if sg.get("parte") in ("vinheta", "fechamento"):
            linhas.append(f"== {sg['id']}  {'VINHETA' if sg['parte'] == 'vinheta' else 'ENCERRAMENTO'}  seq {tc(si)}–{tc(sf)} ==")
            linhas.append(f"✂ corte em {sf:.3f} s ({tc(sf)}, frame {sg['seq_fim_f']})")
            linhas.append("")
            continue
        rot = "  GANCHO" if sg.get("parte") == "gancho" else ""
        linhas.append(f"== {sg['id']}{rot}  seq {tc(si)}–{tc(sf)}  (bruto {tc(sg['bruto_ini'])}–{tc(sg['bruto_fim'])}) ==")
        for g in sg["frases"]:
            txt = " ".join(w["w"] for w in g["w"])
            linhas.append(f"{g['id']} [{tc(g['w'][0]['s'])}–{tc(g['w'][-1]['e'])}] {txt}")
        linhas.append(f"✂ corte em {sf:.3f} s ({tc(sf)}, frame {sg['seq_fim_f']})")
        linhas.append("")
    dest = os.path.join(pasta, "_CLAUDE", "motion")
    os.makedirs(dest, exist_ok=True)
    caminho = os.path.join(dest, "fala_sequencia.md")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    print(f"ok: {caminho} ({len(segs)} segmentos)")


if __name__ == "__main__":
    main(sys.argv[1:])
