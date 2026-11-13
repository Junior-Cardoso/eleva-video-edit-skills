# -*- coding: utf-8 -*-
"""Espaço em disco e arquivos temporários da pasta base (nunca apaga sem o "sim" da pessoa).

Uso:
  python limpeza.py verificar                  -> espaço livre do disco da base; diz se está abaixo de 20%
                                                   e se a sugestão de limpeza já foi feita uma vez
  python limpeza.py marcar-sugerido            -> grava que a sugestão já foi feita (não sugerir de novo sozinho)
  python limpeza.py relatorio [<pasta vídeo>]  -> lista os temporários (todos os vídeos, ou um) com tamanho
  python limpeza.py apagar <ids|todos> [<pasta vídeo>] --confirmado
                                               -> apaga de vez os itens do relatório (t01,t02… ou todos).
                                                  Só rodar depois de a pessoa dizer "sim" no chat.

Temporário = dá para refazer e não é entrega:
  prévias antigas (fica a última de cada etapa), testes de render final, renders de componente substituídos
  (versão que o estado não usa mais), stills de conferência, _CLAUDE/_lixo, cópias no public/ do Remotion,
  sobras de render em %TEMP%, downloads brutos de sons (_ferramentas/sons/_entrada).
Nunca entram: Brutos/, Apoio/, Referencias/, Docs/, o estado, o final aprovado e a legenda, o kit, a biblioteca de sons.
Depois do final aprovado (etapa final = concluido) entram também, como "opcional": o áudio extraído
(_CLAUDE/preparar/audio.wav) e os renders de componente ainda usados (só servem para refazer o vídeo).
"""
import glob
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

LIMITE_LIVRE = 0.20
ESTADO_BASE = os.path.join(caminhos.FERRAMENTAS, "estado_base.json")


def tam(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    t = 0
    for raiz, _, arqs in os.walk(p):
        for a in arqs:
            try:
                t += os.path.getsize(os.path.join(raiz, a))
            except OSError:
                pass
    return t


def gb(n):
    return f"{n / 1024 ** 3:.2f} GB" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.0f} MB"


def ler_base():
    try:
        return json.load(open(ESTADO_BASE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def verificar():
    u = shutil.disk_usage(caminhos.BASE)
    livre = u.free / u.total
    b = ler_base()
    print(json.dumps({"disco_total": gb(u.total), "livre": gb(u.free), "livre_pct": round(livre * 100, 1),
                      "abaixo_do_limite": livre < LIMITE_LIVRE, "ja_sugerido": bool(b.get("limpeza_sugerida")),
                      "sugerir_agora": livre < LIMITE_LIVRE and not b.get("limpeza_sugerida")}, ensure_ascii=False))


def marcar():
    b = ler_base()
    b["limpeza_sugerida"] = True
    os.makedirs(os.path.dirname(ESTADO_BASE), exist_ok=True)
    json.dump(b, open(ESTADO_BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok: sugestão de limpeza marcada como feita")


def usados(estado_json):
    """Caminhos (relativos ao vídeo) que o estado ainda usa."""
    try:
        d = json.load(open(estado_json, encoding="utf-8"))
    except (OSError, ValueError):
        return set(), {}
    s = set()
    for it in (d.get("motions") or {}).get("itens", []):
        r = it.get("render") or {}
        if r.get("arquivo"):
            s.add(os.path.normcase(os.path.normpath(r["arquivo"])))
    fx = ((d.get("fixos") or {}).get("render") or {}).get("arquivo")
    if fx:
        s.add(os.path.normcase(os.path.normpath(fx)))
    fin = d.get("final") or {}
    for k in ("atual", "legenda"):
        if fin.get(k):
            s.add(os.path.normcase(os.path.normpath(fin[k])))
    return s, d


def temporarios_video(pv):
    out = []
    em_uso, d = usados(os.path.join(pv, "_CLAUDE", "projeto.json"))
    fechado = (d.get("etapas") or {}).get("final") == "concluido"

    def add(p, motivo, opcional=False):
        if os.path.exists(p):
            out.append({"caminho": p, "motivo": motivo, "bytes": tam(p), "opcional": opcional})

    prev = sorted(glob.glob(os.path.join(pv, "_CLAUDE", "previas", "*.mp4")), key=os.path.getmtime)
    ultima = {}
    for p in prev:
        ultima[re.sub(r"_\d+-\d+_v\d+\.mp4$|_v\d+\.mp4$", "", os.path.basename(p))] = p
    for p in prev:
        if p not in ultima.values():
            add(p, "prévia antiga")
    add(os.path.join(pv, "_CLAUDE", "previas", "quadros"), "quadros de prévia")
    add(os.path.join(pv, "_CLAUDE", "motion", "stills"), "stills de conferência")
    add(os.path.join(pv, "_CLAUDE", "cuts", "legendas"), "legendas renderizadas dos cortes (refaz sozinho)")
    add(os.path.join(pv, "_CLAUDE", "_lixo"), "pasta de espera (_lixo)")
    for p in glob.glob(os.path.join(pv, "Renders", "final", "teste_final_*")):
        add(p, "teste de render final")
    for sub in ("motion", "apoio"):
        for p in glob.glob(os.path.join(pv, "Renders", sub, "*")):
            rel = os.path.normcase(os.path.normpath(os.path.relpath(p, pv)))
            if rel not in em_uso:
                add(p, f"render de {sub} substituído")
            elif fechado:
                add(p, f"render de {sub} usado no final (só para refazer)", opcional=True)
    if fechado:
        add(os.path.join(pv, "_CLAUDE", "preparar", "audio.wav"), "áudio extraído (só para refazer cortes)", opcional=True)
        for p in glob.glob(os.path.join(pv, "Renders", "final", "*_final_v*.mp4")):
            rel = os.path.normcase(os.path.normpath(os.path.relpath(p, pv)))
            if rel not in em_uso:
                add(p, "versão antiga do final")
    proj = os.path.basename(os.path.normpath(pv))
    add(os.path.join(caminhos.REMOTION, "public", proj), "cópias no public/ do Remotion")
    return out


def relatorio(pv=None):
    itens = []
    videos = [pv] if pv else sorted(glob.glob(os.path.join(caminhos.VIDEOS, "*", "")))
    for v in videos:
        for x in temporarios_video(os.path.normpath(v)):
            x["video"] = os.path.basename(os.path.normpath(v))
            itens.append(x)
    if not pv:
        for p in glob.glob(os.path.join(tempfile.gettempdir(), "render_final_*")) + glob.glob(os.path.join(tempfile.gettempdir(), "previa_*")):
            itens.append({"caminho": p, "motivo": "sobra de render em %TEMP%", "bytes": tam(p), "opcional": False, "video": "-"})
        e = os.path.join(caminhos.SONS, "_entrada")
        if os.path.isdir(e):
            itens.append({"caminho": e, "motivo": "downloads brutos de sons (já organizados)", "bytes": tam(e), "opcional": False, "video": "-"})
    for i, x in enumerate(itens, 1):
        x["id"] = f"t{i:02d}"
    total = sum(x["bytes"] for x in itens if not x["opcional"])
    opc = sum(x["bytes"] for x in itens if x["opcional"])
    for x in itens:
        print(f"{x['id']}  {gb(x['bytes']):>9}  {'(opcional) ' if x['opcional'] else ''}{x['motivo']} · {x['video']} · {x['caminho']}")
    print(f"Total: {gb(total)} temporários" + (f" + {gb(opc)} opcionais (depois do final aprovado)" if opc else ""))
    return itens


def apagar(sel, pv, confirmado):
    if not confirmado:
        sys.exit("Faltou --confirmado: só apague depois de a pessoa dizer 'sim' no chat.")
    itens = relatorio(pv)
    alvo = [x for x in itens if (sel == ["todos"] and not x["opcional"]) or x["id"] in sel]
    liberado = 0
    for x in alvo:
        p = x["caminho"]
        try:
            if os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
            liberado += x["bytes"]
            print(f"apagado {x['id']} {p}")
        except OSError as ex:
            print(f"não consegui apagar {p}: {ex}")
    print(f"Liberado: {gb(liberado)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "verificar":
        verificar()
    elif a[0] == "marcar-sugerido":
        marcar()
    elif a[0] == "relatorio":
        relatorio(a[1] if len(a) > 1 else None)
    elif a[0] == "apagar" and len(a) > 1:
        resto = [x for x in a[2:] if not x.startswith("--")]
        apagar(a[1].split(","), resto[0] if resto else None, "--confirmado" in a)
    else:
        sys.exit(__doc__)
