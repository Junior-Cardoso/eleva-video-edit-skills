# -*- coding: utf-8 -*-
"""Reaproveitar um projeto em outro fluxo (o mesmo bruto, uma transcrição só, as mesmas referências).

Uso:
  python derivar.py <pasta de origem> <aula|cuts|motion|videomotion> [--nome Tema-curto]

- Origem: qualquer projeto que já existe (vídeo aula, cortes, motion ou videomotion), ou um projeto derivado.
- cuts a partir de um vídeo aula: fica na MESMA pasta (bloco `cuts` do estado), reaproveitando transcrição e cor.
- Os outros casos criam um projeto novo dentro da origem principal:
      <origem>/derivados/<fluxo>_<AAAA-MM-DD>_<Tema>/
  com Brutos/, Docs/, Apoio/, Referencias/ (e Assets/referencia/) e _CLAUDE/preparar/ ligados por link físico ao
  original (não ocupam espaço de novo; no Windows precisam estar no mesmo disco, senão são copiados), o briefing copiado
  (editável), e o estado novo do fluxo (estado.py para aula/cuts, mg_estado.py para motion/videomotion) já com os blocos
  herdados: midia, transcricao, silencios, notas_edicao, decupagem (e cor, para aula/cuts) + bloco `origem`.
- A etapa de preparar do fluxo novo vê `origem.herdado` e pula a transcrição.
Depois: abrir o Claude Code na pasta nova e digitar a mestra do fluxo (/editar, /editcuts, /motion, /videomotion).
"""
import json
import os
import shutil
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import mg_estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PASTAS = ["Brutos", "Docs", "Apoio", "Referencias"]
HERDA = ["midia", "transcricao", "silencios", "notas_edicao", "decupagem"]
MESTRA = {"aula": "/editar", "cuts": "/editcuts", "motion": "/motion", "videomotion": "/videomotion"}


def ligar(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return "já existia"
    try:
        os.link(src, dst)
        return "link"
    except OSError:
        shutil.copy2(src, dst)
        return "cópia"


def ligar_pasta(src, dst):
    n = 0
    if not os.path.isdir(src):
        return 0
    for raiz, _, arqs in os.walk(src):
        for a in arqs:
            o = os.path.join(raiz, a)
            ligar(o, os.path.join(dst, os.path.relpath(o, src)))
            n += 1
    return n


def ler_json(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def main(origem, fluxo, nome):
    origem = os.path.abspath(origem)
    est_o = ler_json(os.path.join(origem, "_CLAUDE", "projeto.json"))
    if not est_o:
        sys.exit(f"Sem estado em {origem}\\_CLAUDE\\projeto.json: a origem precisa ser um projeto do fluxo.")
    fluxo_o = est_o.get("fluxo", "aula")
    perfil = est_o.get("perfil", "eleva")
    # cortes a partir de um vídeo aula: mesma pasta
    if fluxo == "cuts" and fluxo_o in ("aula", "cuts"):
        d = estado.ler(origem)
        c = estado.init_cuts(d, "projeto")
        c["etapas"]["iniciar"] = c["etapas"].get("iniciar") if c["etapas"].get("iniciar") == "concluido" else "em_andamento"
        if os.path.exists(os.path.join(origem, "_CLAUDE", "preparar", "palavras.json")):
            c["etapas"]["preparar"] = "nao_precisa"
        estado.gravar(origem, d)
        print(f"Cortes ligados na mesma pasta: {origem}\nPróximo: /editcuts (a /editcuts-iniciar confirma as preferências).")
        return
    raiz = (est_o.get("origem") or {}).get("raiz") or origem
    tema = nome or est_o.get("projeto", "video").split("_", 1)[-1]
    dest = os.path.join(raiz, "derivados", f"{fluxo}_{date.today():%Y-%m-%d}_{tema}")
    if os.path.exists(os.path.join(dest, "_CLAUDE", "projeto.json")):
        sys.exit(f"Já existe um projeto derivado em {dest}. Abra lá, ou use outro --nome.")
    contagem = {}
    for p in PASTAS:
        contagem[p] = ligar_pasta(os.path.join(origem, p), os.path.join(dest, p))
    contagem["Assets/referencia"] = ligar_pasta(os.path.join(origem, "Referencias"), os.path.join(dest, "Assets", "referencia"))
    contagem["preparar"] = ligar_pasta(os.path.join(origem, "_CLAUDE", "preparar"), os.path.join(dest, "_CLAUDE", "preparar"))
    for p in ("Renders",):
        os.makedirs(os.path.join(dest, p), exist_ok=True)
    br = os.path.join(origem, "_CLAUDE", "briefing.md")
    if os.path.exists(br):
        shutil.copy2(br, os.path.join(dest, "_CLAUDE", "briefing.md"))
    if fluxo in ("motion", "videomotion"):
        mg_estado.init(dest, perfil, fluxo)
        ler, gravar = mg_estado.ler, mg_estado.gravar
    else:
        estado.init(dest, perfil, "cuts" if fluxo == "cuts" else "aula")
        ler, gravar = estado.ler, estado.gravar
    d = ler(dest)
    herdados = []
    for b in HERDA + (["cor"] if fluxo in ("aula", "cuts") else []):
        if b in est_o:
            d[b] = est_o[b]
            herdados.append(b)
    if fluxo in ("motion", "videomotion") and "midia" in est_o and "bruto" not in d:
        m = est_o["midia"]
        d["bruto"] = {"principal": m.get("principal"), "arquivos": [a.get("arquivo") for a in m.get("arquivos", [])],
                      "ja_editado": False, "herdado_de": origem.replace("\\", "/")}
        herdados.append("bruto")
    tem_transcricao = os.path.exists(os.path.join(dest, "_CLAUDE", "preparar", "palavras.json"))
    d["origem"] = {"pasta": origem.replace("\\", "/"), "raiz": raiz.replace("\\", "/"), "fluxo": fluxo_o,
                   "projeto": est_o.get("projeto"), "herdado": herdados, "transcricao_herdada": tem_transcricao,
                   "quando": estado.agora()}
    if fluxo == "cuts":
        c = estado.init_cuts(d, "projeto" if "cor" in d else "bruto")
        c["etapas"]["iniciar"] = "em_andamento"
        if tem_transcricao:
            c["etapas"]["preparar"] = "nao_precisa"
    gravar(dest, d)
    # registra o derivado na origem principal (para o status mostrar)
    est_r = ler_json(os.path.join(raiz, "_CLAUDE", "projeto.json"))
    if est_r:
        est_r.setdefault("derivados", []).append({"fluxo": fluxo, "pasta": dest.replace("\\", "/"), "quando": estado.agora()})
        (estado.gravar if est_r.get("fluxo", "aula") in ("aula", "cuts") else mg_estado.gravar)(raiz, est_r)
    print(f"Projeto derivado ({fluxo}) criado em:\n  {dest}")
    print("Ligados da origem: " + ", ".join(f"{k} {v}" for k, v in contagem.items()))
    print(f"Blocos herdados: {', '.join(herdados) or 'nenhum'} · transcrição herdada: {'sim' if tem_transcricao else 'não'}")
    print(f"Próximo: abrir o Claude Code nessa pasta e digitar {MESTRA[fluxo]}.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[1] not in MESTRA:
        sys.exit(__doc__)
    main(a[0], a[1], a[a.index("--nome") + 1] if "--nome" in a else None)
