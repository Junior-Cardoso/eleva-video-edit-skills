# -*- coding: utf-8 -*-
"""Grava o plano de componentes no estado (blocos `motions` e `camera.intencoes`) e gera _CLAUDE/motion/plano.md.

Uso:
  py plano_motion.py <pasta_video> <plano.json>

plano.json:
  {"itens": [{"id": "mo01", "ini": 9.19, "fim": 16.4, "trecho": "abertura", "lado": "direita",
              "componente": "citação|gráfico barras|apoio card|tema do bloco|...", "origem": "kit-…|ref: 07|novo",
              "dados": {"texto": "...", "fonte": "sebrae.com.br"}, "apoio": "ap01", "porque": "...", "conceito": "...", "batidas": [{"t": 11.25, "palavra": "crescem", "acao": "..."}],
              "vida": "...", "completa": "...", "rotulo": "...", "saida": "fade|corte",
              "assets": ["..."], "inspiracao": ["01-crescimento-limite-agenda"],
              "camera": {"antes": "...", "durante": "...", "depois": "..."}, "status": "aprovado|proposto"}],
   "camera_batidas": [{"t": 37.46, "palavra": "contrário", "acao": "punch"}]}

- Tempos em segundos da SEQUÊNCIA (fala_sequencia.md).
- Item já gravado como "aprovado" mantém o status se o plano novo não disser outro.
- Avisa: componente que atravessa corte (vaza para segmento vizinho); borda a < 0,35 s de um corte que não usa o tempo exato do corte.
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


def cortes_seq(d):
    c = d["cortes"]
    fps = c.get("fps", "30/1")
    cur, lista = 0, []
    for sg in c["segmentos"]:
        cur += sg["out_f"] - sg["in_f"]
        lista.append((sg["id"], tempo.segundos(cur, fps)))
    return lista[:-1], fps  # o último é o fim do vídeo


def avisos(it, cortes):
    av = []
    dentro = [f"{sid}→ ({t:.3f})" for sid, t in cortes if it["ini"] + 0.01 < t < it["fim"] - 0.01]
    if dentro:
        av.append("atravessa corte(s) " + ", ".join(dentro))
    for borda in ("ini", "fim"):
        for sid, t in cortes:
            dlt = abs(it[borda] - t)
            if 0.001 < dlt < 0.35:
                av.append(f"{borda} {it[borda]:.3f} a {dlt:.2f}s do corte {t:.3f}: usar o tempo exato do corte?")
    return av


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    pasta, arq = a[0], a[1]
    with open(arq, encoding="utf-8") as f:
        plano = json.load(f)
    d = estado.ler(pasta)
    cortes, fps = cortes_seq(d)
    antigos = {i["id"]: i for i in (d.get("motions") or {}).get("itens", [])}
    itens = []
    for it in plano["itens"]:
        velho = antigos.get(it["id"])
        if "status" not in it:
            it["status"] = velho["status"] if velho and velho.get("status") == "aprovado" else "proposto"
        it["ini_f"] = tempo.frame(it["ini"], fps)
        it["fim_f"] = tempo.frame(it["fim"], fps)
        it["avisos"] = avisos(it, cortes)
        if velho and velho.get("render") and "render" not in it:  # não perder o que já foi renderizado
            it["render"] = velho["render"]
            if (velho.get("ini_f"), velho.get("fim_f")) != (it["ini_f"], it["fim_f"]):
                it["avisos"].append("tempo mudou depois do render: renderizar de novo")
        itens.append(it)
    d["motions"] = {"versao_cortes": d["cortes"].get("versao"), "atualizado": estado.agora(),
                    "plano": "_CLAUDE/motion/plano.md", "itens": itens}
    d.setdefault("camera", {})["intencoes"] = {
        "por_item": {i["id"]: i.get("camera", {}) for i in itens},
        "batidas": plano.get("camera_batidas", []),
    }
    estado.gravar(pasta, d)

    total_s = sum(s["out_f"] - s["in_f"] for s in d["cortes"]["segmentos"]) / float(tempo.taxa(fps))
    vivos = [i for i in itens if i.get("status") != "riscado"]
    L = ["# Plano de componentes", "",
         f"Cortes v{d['cortes'].get('versao')} · tempos da sequência · {len(vivos)} itens · "
         f"{len(vivos) / max(1e-6, total_s / 60):.1f} por minuto (perfil: 2–3)", ""]
    for i in itens:
        L.append(f"## {i['id']} · {tc(i['ini'])}–{tc(i['fim'])} · {i['lado']} · {i['componente']} [{i['status']}]")
        L.append(f"- **Trecho:** {i.get('trecho', '')}")
        L.append(f"- **Conceito:** {i.get('conceito', '')}")
        for k, rot in (("origem", "Origem"), ("porque", "Por quê"), ("apoio", "Apoio")):
            if i.get(k):
                L.append(f"- **{rot}:** {i[k]}")
        if i.get("dados"):
            L.append("- **Dados:** " + json.dumps(i["dados"], ensure_ascii=False))
        for b in i.get("batidas", []):
            L.append(f"  - {tc(b['t'])} «{b['palavra']}» → {b['acao']}")
        for k, rot in (("vida", "Vida"), ("completa", "Completa"), ("rotulo", "Rótulo"), ("saida", "Saída")):
            if i.get(k):
                L.append(f"- **{rot}:** {i[k]}")
        if i.get("inspiracao"):
            L.append(f"- **Inspiração:** {', '.join(i['inspiracao'])}")
        if i.get("assets"):
            L.append(f"- **Assets:** {', '.join(i['assets'])}")
        cam = i.get("camera", {})
        if cam:
            L.append("- **Câmera:** " + " · ".join(f"{k}: {v}" for k, v in cam.items()))
        for av in i["avisos"]:
            L.append(f"- ⚠ {av}")
        L.append("")
    if plano.get("camera_batidas"):
        L.append("## Batidas de câmera fora dos componentes")
        for b in plano["camera_batidas"]:
            L.append(f"- {tc(b['t'])} «{b['palavra']}» → {b['acao']}")
    dest = os.path.join(pasta, "_CLAUDE", "motion", "plano.md")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"ok: {len(itens)} itens gravados; {dest}")
    for i in itens:
        for av in i["avisos"]:
            print(f"  ⚠ {i['id']}: {av}")


if __name__ == "__main__":
    main(sys.argv[1:])
