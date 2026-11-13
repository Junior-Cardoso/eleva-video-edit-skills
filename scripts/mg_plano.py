# -*- coding: utf-8 -*-
"""Plano de cenas do motion narrado (mg-motion-mapa): confere, grava no estado e gera plano_vNN.md.

Uso:
  py mg_plano.py <pasta> <plano.json> [--forcar]

plano.json: {"cenas": [{id, frases:[fNN], componente, adaptacao, conceito, camera, saida,
             batidas:[{palavra, acao}] (t opcional), assets:[], storyboard:{...} (opcional)}],
             "fecho_segura": 2.5, "observacoes": [...]}

O script calcula:
- ini/fim de cada cena pelas frases (corte no meio da pausa entre frases; 1a cena começa em 0;
  a última termina em duração da voz + fecho_segura);
- t de cada batida pela palavra na voz aprovada (primeira ocorrência nas frases da cena;
  "palavra#2" = segunda ocorrência).
Confere: cenas cobrem a voz inteira, sem buraco nem sobreposição; toda frase está em uma cena só;
toda batida existe; fecho com tempo de leitura. Preserva status 'aprovada' das cenas já gravadas
(--forcar regrava mesmo assim).
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mg_estado as E  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^\w@]", "", s)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    pasta, arq = a[0], a[1]
    forcar = "--forcar" in a
    d = E.ler(pasta)
    voz = d.get("voz") or {}
    if d.get("etapas", {}).get("voz") != "concluido":
        sys.exit("A voz não está concluída: termine a mg-voz antes do plano.")
    with open(arq, encoding="utf-8") as f:
        plano = json.load(f)
    with open(os.path.join(pasta, voz["palavras_arquivo"]), encoding="utf-8") as f:
        palavras = json.load(f)
    if isinstance(palavras, dict):
        palavras = palavras["palavras"]
    frases = {fr["id"]: fr for fr in voz["frases"]}
    ordem = [fr["id"] for fr in voz["frases"]]
    dur = float(voz["duracao"])
    segura = float(plano.get("fecho_segura", 2.5))
    erros = []

    cenas = plano["cenas"]
    usadas = [f for c in cenas for f in c["frases"]]
    if usadas != ordem:
        faltam = [f for f in ordem if f not in usadas]
        erros.append(f"frases fora de ordem, repetidas ou faltando (faltam {faltam}); ordem da voz: {ordem}")

    for i, c in enumerate(cenas):
        if not re.fullmatch(r"c\d{2}", c["id"]):
            erros.append(f"{c['id']}: id deve ser cNN")
        primeira, ultima = frases[c["frases"][0]], frases[c["frases"][-1]]
        if i == 0:
            c["ini"] = 0.0
        else:
            ant = frases[cenas[i - 1]["frases"][-1]]
            c["ini"] = round((ant["fim"] + primeira["inicio"]) / 2, 3)
        if i == len(cenas) - 1:
            c["fim"] = round(dur + segura, 3)
        else:
            prox = frases[cenas[i + 1]["frases"][0]]
            c["fim"] = round((ultima["fim"] + prox["inicio"]) / 2, 3)
        ws = [w for w in palavras if w["frase"] in c["frases"]]
        for b in c.get("batidas", []):
            alvo, n = (b["palavra"].split("#") + ["1"])[:2]
            achadas = [w for w in ws if norm(w["palavra"]) == norm(alvo)]
            if len(achadas) < int(n):
                erros.append(f"{c['id']}: batida '{b['palavra']}' não está na fala da cena")
                continue
            w = achadas[int(n) - 1]
            b["t"] = round(float(b.get("t_extra", 0)) + w["inicio"], 3) if "t_extra" in b else w["inicio"]
            b["t"] = round(b["t"], 3)
            if not (c["ini"] <= b["t"] <= c["fim"]):
                erros.append(f"{c['id']}: batida '{b['palavra']}' fora da cena")
        c.setdefault("status", "proposta")
        c["duracao"] = round(c["fim"] - c["ini"], 3)
    if cenas and cenas[-1]["fim"] - dur < 2:
        erros.append("fecho sem tempo de leitura (precisa de ~2s depois da última palavra)")
    if erros:
        sys.exit("Plano não gravado:\n- " + "\n- ".join(erros))

    antigo = d.get("cenas") or {}
    aprovadas = {c["id"]: c for c in antigo.get("itens", []) if c.get("status") == "aprovada"}
    for i, c in enumerate(cenas):
        if c["id"] in aprovadas and not forcar:
            cenas[i] = {**aprovadas[c["id"]], "ini": c["ini"], "fim": c["fim"], "duracao": c["duracao"]}
    versao = int(antigo.get("versao", 0)) + 1
    pasta_motion = os.path.join(pasta, "_CLAUDE", "motion")
    os.makedirs(pasta_motion, exist_ok=True)
    md = os.path.join(pasta_motion, f"plano_v{versao:02d}.md")
    with open(os.path.join(pasta_motion, f"plano_v{versao:02d}.json"), "w", encoding="utf-8") as f:
        json.dump({**plano, "cenas": cenas}, f, ensure_ascii=False, indent=2)

    L = [f"# Plano de cenas v{versao:02d} — {d.get('projeto')}", "",
         f"Voz v{voz['versao']} ({dur:.1f}s) · vídeo {cenas[-1]['fim']:.1f}s · {len(cenas)} cenas · 1080×1920, 30 fps", ""]
    for c in cenas:
        L.append(f"## {c['id']} · {mmss(c['ini'])}–{mmss(c['fim'])} ({c['duracao']:.1f}s) · {c['componente']}")
        L.append(f"- Frases: {', '.join(c['frases'])} — " + " / ".join(
            next(r['texto'] for r in d['roteiro']['frases'] if r['id'] == f) for f in c['frases']))
        for k in ("adaptacao", "conceito", "camera", "saida"):
            if c.get(k):
                L.append(f"- {k.capitalize()}: {c[k]}")
        for b in c.get("batidas", []):
            L.append(f"  - {b['t']:.2f}s «{b['palavra'].split('#')[0]}» → {b['acao']}")
        if c.get("storyboard"):
            L.append("- Storyboard:")
            for k, v in c["storyboard"].items():
                L.append(f"  - {k}: {v}")
        if c.get("assets"):
            L.append(f"- Assets: {', '.join(c['assets'])}")
        L.append("")
    if plano.get("observacoes"):
        L += ["## Observações"] + [f"- {o}" for o in plano["observacoes"]] + [""]
    with open(md, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    d["cenas"] = {"versao": versao, "base_voz_versao": voz["versao"], "atualizado_em": E.agora(),
                  "arquivo": os.path.relpath(md, pasta).replace("\\", "/"),
                  "duracao_video": cenas[-1]["fim"], "fecho_segura": segura,
                  "observacoes": plano.get("observacoes", []), "itens": cenas}
    if d["etapas"].get("motion_mapa") in ("pendente", "em_andamento"):
        d["etapas"]["motion_mapa"] = "aguardando_aprovacao"
        d.setdefault("historico", []).append({"quando": E.agora(), "etapa": "motion_mapa",
                                              "status": "aguardando_aprovacao"})
    E.gravar(pasta, d)
    print(f"Plano v{versao:02d} gravado: {len(cenas)} cenas, {cenas[-1]['fim']:.2f}s → {d['cenas']['arquivo']}")
    for c in cenas:
        print(f"{c['id']} · {mmss(c['ini'])}–{mmss(c['fim'])} · " +
              " ".join(f"{b['palavra'].split('#')[0]}@{b['t']:.2f}" for b in c.get("batidas", [])))


if __name__ == "__main__":
    main(sys.argv[1:])
