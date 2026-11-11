# -*- coding: utf-8 -*-
"""Junta os eventos que podem pedir som, no tempo da SEQUÊNCIA, e mede a loudness da voz.

Uso:
  py eventos_som.py <pasta do vídeo>            -> _CLAUDE/sfx/eventos.json + lista na tela
  py eventos_som.py <pasta do vídeo> --sem-lufs (não mede a voz de novo)

Fontes (todas já no tempo da sequência, salvo os cortes):
  motions.itens[].render.eventos  -> ini_f + frame  (ids moNN.e1, moNN.e2…; mais precisos)
  motions.itens[].fim_f           -> saída           (moNN.saida)
  camera.eventos_som              -> punch / chegada (camNN)
  cortes.segmentos + camera.base  -> corte com ou sem troca de plano (corte.sNNN)
Cada evento: frame, t, tipo, fonte, palavra dita no instante, frames até o próximo evento,
'sob_tela_cheia' quando cai debaixo de um componente em V3.
Ids estáveis entre rodadas: derivam do id do item e da ordem dos eventos dele.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo  # noqa: E402
import fala_sequencia as fs  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def medir_voz(pasta, d):
    c = d["cortes"]
    fps = c["fps"]
    arq = os.path.join(pasta, c["fonte"])
    partes, n = [], 0
    for s in c["segmentos"]:
        if s.get("parte") in ("vinheta", "fechamento"):  # vinheta/encerramento têm som próprio: fora da medida da voz
            continue
        a, b = tempo.segundos(s["in_f"], fps), tempo.segundos(s["out_f"], fps)
        partes.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[a{n}]")
        n += 1
    fc = ";".join(partes) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[o];[o]ebur128=peak=true[x]"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-filter_complex", fc, "-map", "[x]", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", txt)
    lra = re.search(r"LRA:\s+(-?[\d.]+) LU", txt)
    pk = re.search(r"Peak:\s+(-?[\d.]+) dBFS", txt)
    return {"lufs_i": float(i.group(1)) if i else None, "lra": float(lra.group(1)) if lra else None,
            "pico_dbtp": float(pk.group(1)) if pk else None}


def main(pasta, medir=True):
    d = estado.ler(pasta)
    c = d["cortes"]
    fps = c["fps"]
    cortes, _, palavras, frases = fs.carregar(pasta)
    mapa = fs.mapear(cortes, fps, palavras, frases)
    ws = [w for seg in mapa for g in seg["frases"] for w in g["w"]]

    def palavra(f):
        t = tempo.segundos(f, fps)
        melhor, dist = "", 9e9
        for w in ws:
            if w["s"] <= t <= w["e"]:
                return w["w"]
            dd = min(abs(w["s"] - t), abs(w["e"] - t))
            if dd < dist:
                melhor, dist = w["w"], dd
        return f"({melhor})" if dist <= 0.4 else "—"

    itens = d["motions"]["itens"]
    telas = [(it["ini_f"], it["ini_f"] + it["render"]["frames"], it["id"]) for it in itens
             if it.get("render") and it["render"].get("trilha") == "V3"]

    def sob_tela(f, dono=None):
        return next((tid for a, b, tid in telas if a <= f < b and tid != dono), None)

    ev = []
    for it in itens:
        r = it.get("render")
        if not r:
            continue
        for k, e in enumerate(r.get("eventos", []), 1):
            ev.append({"id": f"{it['id']}.e{k}", "frame": it["ini_f"] + e["frame"], "tipo": e["tipo"],
                       "fonte": "motion", "item": it["id"], "trilha": r.get("trilha"), "lado": e.get("lado"),
                       "componente": it.get("componente", ""), "trecho": it.get("trecho")})
        ev.append({"id": f"{it['id']}.saida", "frame": it["ini_f"] + r["frames"], "tipo": "saida",
                   "fonte": "motion", "item": it["id"], "trilha": r.get("trilha"),
                   "componente": it.get("componente", ""), "trecho": it.get("trecho")})
    for e in (d.get("camera") or {}).get("eventos_som", []):
        ev.append({"id": e["id"], "frame": e["frame"], "tipo": e["tipo"], "fonte": "camera", "forca": e.get("forca")})
    base = {b["id"]: b for b in (d.get("camera") or {}).get("base", [])}
    pos, ant = 0, None
    for s in c["segmentos"]:
        if ant is not None:
            b0, b1 = base.get(ant["id"], {}), base.get(s["id"], {})
            troca = b0.get("escala_fim") != b1.get("escala_ini")
            tipo = "corte com troca de plano" if troca else "jump cut"
            if s.get("parte") == "vinheta":
                tipo = "vinheta (tem som próprio: sem efeito em cima)"
            elif s.get("parte") == "fechamento":
                tipo = "encerramento (tem som próprio: sem efeito em cima)"
            elif ant.get("parte") == "vinheta":
                tipo = "fim da vinheta (começa a aula)"
            ev.append({"id": f"corte.{s['id']}", "frame": pos, "tipo": tipo, "fonte": "corte", "troca_plano": troca})
        pos += s["out_f"] - s["in_f"]
        ant = s
    total = pos
    ev.sort(key=lambda e: (e["frame"], e["id"]))
    for i, e in enumerate(ev):
        e["t"] = round(tempo.segundos(e["frame"], fps), 3)
        e["palavra"] = palavra(e["frame"])
        prox = next((x["frame"] for x in ev[i + 1:] if x["frame"] > e["frame"]), total)
        e["ate_proximo_f"] = prox - e["frame"]
        st = sob_tela(e["frame"], e.get("item"))
        if st:
            e["sob_tela_cheia"] = st

    saida = {"fps": fps, "total_f": total, "eventos": ev}
    arq = os.path.join(pasta, "_CLAUDE", "sfx", "eventos.json")
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    velho = {}
    if os.path.exists(arq):
        velho = json.load(open(arq, encoding="utf-8"))
    saida["voz"] = medir_voz(pasta, d) if medir else velho.get("voz")
    json.dump(saida, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    d = estado.ler(pasta)
    sfx = d.get("sfx") or {}
    sfx.update({"eventos": "_CLAUDE/sfx/eventos.json", "voz": saida["voz"], "versao_cortes": c.get("versao"),
                "atualizado": estado.agora()})
    d["sfx"] = sfx
    estado.gravar(pasta, d)

    print(f"voz: {saida['voz']}")
    print(f"{len(ev)} eventos · {tempo.segundos(total, fps):.1f}s")
    for e in ev:
        extra = e.get("componente", "")[:28] if e["fonte"] == "motion" else (e.get("forca") or "")
        sob = f" [sob {e['sob_tela_cheia']}]" if e.get("sob_tela_cheia") else ""
        print(f"{e['id']:12} {e['frame']:5d} {fs.tc(e['t'])} {e['tipo']:24} +{e['ate_proximo_f']:<4d} {e['palavra'][:18]:18} {extra}{sob}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    main(a[0], "--sem-lufs" not in a)
