# -*- coding: utf-8 -*-
"""Rascunho de efeitos sonoros -> sons alinhados, com nível e trilha, no estado (bloco sfx).

Uso:
  py sfx.py <pasta do vídeo> [_CLAUDE/sfx/rascunho_vNN.json]   (padrão: o rascunho mais novo)

Rascunho (o Claude escreve): lista de
  {"id": "sfx07", "evento": "mo04.e1", "camada": "principal|grave|apoio|doce|cauda",
   "som": "whoosh/air-woosh", "alinhar": "pico|inicio|fim", "desloc_f": 0, "db": 0, "nota": "..."}
  - som: <categoria>/<nome> do índice (<base>/_ferramentas/sons/indice.json)
  - alinhar pico: o pico do som cai em evento + desloc_f; inicio: o som começa ali; fim: termina ali (riser)
  - entrada de componente com alinhar=pico: desloc padrão +8 f (a entrada leva ~15 f com ease-out; freia ~8 f)
  - db: ajuste fino sobre o nível da categoria

Nível: alvo = LUFS da voz + recuo da categoria (perfil: 12–18 dB abaixo da voz) + db,
       medido pela loudness momentânea máxima do som; teto de pico do efeito −10 dBFS.
Trilhas: A2, A3 (A5+ se faltar), sem sobreposição, na ordem do rascunho (só organizam a mistura no render final).
Os sons ficam na biblioteca (<base>/_ferramentas/sons); o estado guarda o caminho. Grava sfx.itens e _CLAUDE/sfx/plano.md.
Avisos: som não achado, evento não achado, repetido < 20 s, evento sem principal, dois principais colados (< 10 f),
        som sob tela cheia vindo de corte/câmera, som começando antes do 0, evento mudou desde o rascunho.
"""
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import caminhos  # noqa: E402
SONS = caminhos.SONS
RECUO = {"whoosh": -16, "pop": -15, "clique": -15, "ui": -15, "ding": -17, "impacto": -12,
         "grave": -14, "riser": -18, "transicao": -15}
TETO_DBFS = -10.0
CHEGADA_F = 8
REPETE_S = 20
COLADO_F = 10


def tc(s):
    m, s = divmod(max(s, 0), 60)
    return f"{int(m):02d}:{s:05.2f}"


def main(pasta, arq_r=None):
    d = estado.ler(pasta)
    fps = d["cortes"]["fps"]
    rate = float(tempo.taxa(fps))
    ev = json.load(open(os.path.join(pasta, "_CLAUDE", "sfx", "eventos.json"), encoding="utf-8"))
    evs = {e["id"]: e for e in ev["eventos"]}
    voz = ev["voz"]["lufs_i"]
    idx = {s["arquivo"].rsplit("__", 1)[0]: s for s in json.load(open(os.path.join(SONS, "indice.json"), encoding="utf-8"))["sons"]}
    if not arq_r:
        arq_r = sorted(glob.glob(os.path.join(pasta, "_CLAUDE", "sfx", "rascunho_v*.json")))[-1]
    elif not os.path.isabs(arq_r):
        arq_r = os.path.join(pasta, arq_r)
    rasc = json.load(open(arq_r, encoding="utf-8"))
    itens_r = rasc["itens"] if isinstance(rasc, dict) else rasc
    snap = rasc.get("eventos_frames", {}) if isinstance(rasc, dict) else {}

    avisos, itens = [], []
    for r in itens_r:
        e = evs.get(r["evento"])
        s = idx.get(r["som"])
        if not e:
            avisos.append(f"{r['id']}: evento {r['evento']} não achado")
            continue
        if not s:
            avisos.append(f"{r['id']}: som {r['som']} não achado na biblioteca")
            continue
        if r["evento"] in snap and snap[r["evento"]] != e["frame"]:
            avisos.append(f"{r['id']}: evento {r['evento']} mudou ({snap[r['evento']]} -> {e['frame']})")
        alin = r.get("alinhar", "inicio")
        desloc = r.get("desloc_f")
        if desloc is None:
            desloc = CHEGADA_F if (alin == "pico" and e["tipo"] == "entrada" and e["fonte"] == "motion") else 0
        alvo = e["frame"] + desloc
        dur_f = max(2, math.ceil(s["duracao_util_s"] * rate) + 2)
        dur_f = min(dur_f, math.ceil(s["duracao_s"] * rate))
        if alin == "pico":
            ini = alvo - round(s["pico_s"] * rate)
        elif alin == "fim":
            ini = alvo - dur_f
        else:
            ini = alvo
        if ini < 0:
            avisos.append(f"{r['id']}: começaria antes do 0 (cortado no 0)")
        cat = s["categoria"]
        ganho = voz + RECUO.get(cat, -16) + r.get("db", 0) - (s["lufs_m_max"] or -20)
        if s["pico_dbfs"] + ganho > TETO_DBFS:
            ganho = TETO_DBFS - s["pico_dbfs"]
        if e.get("sob_tela_cheia") and e["fonte"] in ("corte", "camera"):
            avisos.append(f"{r['id']}: {r['evento']} está sob tela cheia ({e['sob_tela_cheia']})")
        in_f = max(0, -ini)
        itens.append({"id": r["id"], "evento": r["evento"], "evento_tipo": e["tipo"], "palavra": e.get("palavra"),
                      "camada": r.get("camada", "principal"), "som": r["som"], "categoria": cat,
                      "arquivo_bib": s["arquivo"], "alinhar": alin, "desloc_f": desloc,
                      "ini_f": max(0, ini), "fim_f": ini + dur_f, "in_f": in_f, "out_f": dur_f,
                      "ganho_db": round(ganho, 1), "db": r.get("db", 0), "nota": r.get("nota", "")})

    # repetição e principais
    for i, a in enumerate(itens):
        for b in itens[:i]:
            if a["som"] == b["som"] and abs(a["ini_f"] - b["ini_f"]) < REPETE_S * rate:
                avisos.append(f"{a['id']}: mesmo som de {b['id']} a {abs(a['ini_f'] - b['ini_f']) / rate:.1f}s")
    princ = sorted((evs[x["evento"]]["frame"], x["id"]) for x in itens if x["camada"] == "principal")
    for (f0, i0), (f1, i1) in zip(princ, princ[1:]):
        if f1 - f0 < COLADO_F:
            avisos.append(f"{i1}: principal colado em {i0} ({f1 - f0} f)")
    com_p = {x["evento"] for x in itens if x["camada"] == "principal"}
    for x in itens:
        if x["evento"] not in com_p:
            avisos.append(f"{x['id']}: evento {x['evento']} sem som principal")
            com_p.add(x["evento"])

    # trilhas
    trilhas = ["A2", "A3", "A5", "A6"]
    ocupado = {t: [] for t in trilhas}
    for x in sorted(itens, key=lambda x: (x["ini_f"], x["id"])):
        for t in trilhas:
            if all(x["ini_f"] >= b or x["ini_f"] + x["out_f"] - x["in_f"] <= a for a, b in ocupado[t]):
                ocupado[t].append((x["ini_f"], x["ini_f"] + x["out_f"] - x["in_f"]))
                x["trilha"] = t
                break
        if x["trilha"] not in ("A2", "A3"):
            avisos.append(f"{x['id']}: sem espaço em A2/A3, foi para {x['trilha']}")

    # os sons ficam na biblioteca (não são copiados para o vídeo): caminho absoluto
    for x in itens:
        x["arquivo"] = os.path.join(SONS, x["arquivo_bib"]).replace("\\", "/")

    d = estado.ler(pasta)
    sfx = d.get("sfx") or {}
    sfx.update({"rascunho": os.path.relpath(arq_r, pasta).replace("\\", "/"), "itens": itens, "avisos": avisos,
                "plano": "_CLAUDE/sfx/plano.md", "atualizado": estado.agora()})
    d["sfx"] = sfx
    estado.gravar(pasta, d)

    # plano.md
    por_cat = {}
    for x in itens:
        por_cat[x["categoria"]] = por_cat.get(x["categoria"], 0) + 1
    linhas = [f"# Efeitos sonoros — {d['projeto']}", "",
              f"Voz: {voz} LUFS integrado. Efeitos: recuo por categoria {RECUO} dB, teto de pico {TETO_DBFS} dBFS.",
              f"{len(itens)} sons · " + ", ".join(f"{k} {v}" for k, v in sorted(por_cat.items())), "",
              "| id | seq | evento | palavra | camada | som | alinhar | ganho | trilha | nota |", "|---|---|---|---|---|---|---|---|---|---|"]
    for x in itens:
        linhas.append(f"| {x['id']} | {tc(x['ini_f'] / rate)} | {x['evento']} ({x['evento_tipo']}) | {x['palavra']} | {x['camada']} | "
                      f"{x['som']} | {x['alinhar']}{'+' + str(x['desloc_f']) if x['desloc_f'] else ''} | {x['ganho_db']:+.1f} dB | {x['trilha']} | {x['nota']} |")
    if avisos:
        linhas += ["", "## Avisos", *[f"- {a}" for a in avisos]]
    open(os.path.join(pasta, "_CLAUDE", "sfx", "plano.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")

    print(f"{len(itens)} sons · " + ", ".join(f"{k} {v}" for k, v in sorted(por_cat.items())))
    for x in itens:
        print(f"{x['id']} {tc(x['ini_f'] / rate)} {x['evento']:10} {x['camada']:9} {x['som']:38} {x['ganho_db']:+6.1f} dB {x['trilha']}")
    print("avisos:" if avisos else "sem avisos")
    for a in avisos:
        print("  -", a)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    main(a[0], a[1] if len(a) > 1 else None)
