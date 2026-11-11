# -*- coding: utf-8 -*-
"""Renderiza componentes do plano no Remotion (<base>/_ferramentas/remotion), com fundo transparente.

Uso:
  python render_motion.py <pasta do vídeo> <ids> [--so-props] [--still <frame>]
     <ids>: "mo01" | "mo01,mo04" | "todos" | "fixos"
  python render_motion.py <pasta do vídeo> --registrar     (só regrava src/videos/registro.ts e o public/)

Antes de renderizar:
  - regrava src/videos/registro.ts com todas as pastas src/videos/*/index.tsx (cada uma exporta `composicoes`);
  - sincroniza public/: marca/<perfil>/ (do kit) e <projeto>/ (arquivos de Apoio/ e _CLAUDE/assets/, por link
    quando dá, para não duplicar no disco).
Para cada item:
  - props: dur = fim_f - ini_f; b = [round((t_batida - ini) * fps)] na ordem do plano (+ item.props, se houver)
    -> _CLAUDE/motion/props/<id>_vNN.json
  - render: Renders/motion/<id>_vNN.mov (versão nova; nunca sobrescreve)
      sobreposição -> ProRes 4444 com alfa (png, yuva444p10le)
      tela cheia   -> ProRes 4444 com alfa se a saída revela o vídeo por baixo; senão ProRes 422 HQ
  - composição: v<AAAAMMDD>-<id> (no index.tsx do vídeo)
  - fixos: composição "fixos" (logo + rodapé), props de estado.fixos, duração = a sequência inteira
--still <frame>: em vez do vídeo, um PNG do quadro pedido em _CLAUDE/motion/stills/ (conferir antes do render).
Rodar em segundo plano: os renders saem em fila, um por vez.
"""
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
import estado  # noqa: E402
import tempo   # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REMOTION = caminhos.REMOTION
NPX = "npx.cmd" if os.name == "nt" else "npx"


def comp_id(projeto, item):
    return "v" + projeto[:10].replace("-", "") + "-" + item


def tela_cheia(it):
    return "tela cheia" in (it.get("lado") or "")


def com_alfa(it):
    """Sobreposição sempre; tela cheia só quando a saída revela o vídeo por baixo."""
    return (not tela_cheia(it)) or "revel" in (it.get("saida") or "")


def proxima_versao(pasta_saida, item, ext):
    n = 1
    while os.path.exists(os.path.join(pasta_saida, f"{item}_v{n:02d}.{ext}")):
        n += 1
    return n


def props_do_item(it, fps):
    ini = it["ini"]
    b = [int(round((x["t"] - ini) * float(tempo.taxa(fps)))) for x in it.get("batidas", [])]
    return {"dur": it["fim_f"] - it["ini_f"], "b": b, **(it.get("props") or {})}


def registrar():
    pv = os.path.join(REMOTION, "src", "videos")
    pastas = sorted(p for p in os.listdir(pv) if os.path.isfile(os.path.join(pv, p, "index.tsx")))
    linhas = ["// GERADO pelo render_motion.py: não editar à mão. Uma linha por pasta em src/videos/ com index.tsx.",
              'import type { CompDef } from "@base/tipos";']
    for i, p in enumerate(pastas):
        linhas.append(f'import {{ composicoes as c{i} }} from "./{p}";')
    linhas += ["", "export const composicoes: CompDef[] = [" + ", ".join(f"...c{i}" for i in range(len(pastas))) + "];", ""]
    open(os.path.join(pv, "registro.ts"), "w", encoding="utf-8").write("\n".join(linhas))
    return pastas


def _ligar(src, dst):
    if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)  # mesmo disco: não ocupa espaço de novo
    except OSError:
        shutil.copy2(src, dst)


def sincronizar_publico(pasta, d):
    pub = os.path.join(REMOTION, "public")
    marca = caminhos.marca(d.get("perfil"))
    if os.path.isdir(marca):
        for raiz, _, arqs in os.walk(marca):
            for a in arqs:
                src = os.path.join(raiz, a)
                if os.path.getsize(src) < 300 * 1024 * 1024:
                    _ligar(src, os.path.join(pub, "marca", d.get("perfil") or caminhos.PERFIL, os.path.relpath(src, marca)))
    for sub in ("Apoio", os.path.join("_CLAUDE", "assets")):
        o = os.path.join(pasta, sub)
        if not os.path.isdir(o):
            continue
        for raiz, _, arqs in os.walk(o):
            for a in arqs:
                src = os.path.join(raiz, a)
                if a.startswith(".") or "baixados" in raiz:
                    continue
                _ligar(src, os.path.join(pub, d["projeto"], os.path.relpath(src, o)))


def props_fixos(d, fps):
    fx = d.get("fixos") or {}
    total = sum(s["out_f"] - s["in_f"] for s in d["cortes"]["segmentos"])
    perfil = d.get("perfil") or caminhos.PERFIL
    marca_json = os.path.join(caminhos.marca(perfil), "marca.json")
    logo = None
    if fx.get("logo", True):
        nome = fx.get("logo_arquivo")
        if not nome and os.path.exists(marca_json):
            nome = json.load(open(marca_json, encoding="utf-8")).get("logo_fundo_escuro")
        logo = f"marca/{perfil}/{nome}" if nome else None
    rod = fx.get("rodape")
    if rod and rod.get("janelas_s"):
        rod = {**rod, "janelas": [[tempo.frame(a, fps), tempo.frame(b, fps)] for a, b in rod["janelas_s"]]}
        rod.pop("janelas_s", None)
    return {"dur": total, "logo": logo, "rodape": rod if rod and rod.get("janelas") else None,
            "logoDe": tempo.frame(fx.get("logo_de_s", 0), fps)}


def main(pasta, ids, so_props, still):
    d = estado.ler(pasta)
    fps = d["cortes"]["fps"]
    if not os.path.isdir(REMOTION):
        sys.exit(f"Projeto Remotion não existe em {REMOTION}. Rode o primeiro_uso.py (instala o Remotion).")
    pastas = registrar()
    sincronizar_publico(pasta, d)
    print(f"registro.ts: {len(pastas)} vídeos · public/ sincronizado", flush=True)
    if ids == ["--registrar"]:
        return
    saida_dir = os.path.join(pasta, "Renders", "motion")
    props_dir = os.path.join(pasta, "_CLAUDE", "motion", "props")
    os.makedirs(saida_dir, exist_ok=True)
    os.makedirs(props_dir, exist_ok=True)
    if ids == ["fixos"]:
        alvo = [{"id": "fixos", "_fixos": True}]
    else:
        itens = d["motions"]["itens"]
        alvo = [i for i in itens if i.get("status") != "riscado"] if ids == ["todos"] else [i for i in itens if i["id"] in ids]
        falta = set(ids) - {i["id"] for i in itens} - {"todos"}
        if falta:
            sys.exit(f"Itens não existem no plano: {sorted(falta)}")
    for it in alvo:
        n = proxima_versao(saida_dir, it["id"], "mov")
        props = props_fixos(d, fps) if it.get("_fixos") else props_do_item(it, fps)
        pp = os.path.join(props_dir, f"{it['id']}_v{n:02d}.json")
        json.dump(props, open(pp, "w", encoding="utf-8"), ensure_ascii=False)
        cid = "fixos" if it.get("_fixos") else comp_id(d["projeto"], it["id"])
        if still is not None:
            sd = os.path.join(pasta, "_CLAUDE", "motion", "stills")
            os.makedirs(sd, exist_ok=True)
            out = os.path.join(sd, f"{it['id']}_f{still}.png")
            cmd = [NPX, "remotion", "still", cid, out, f"--props={pp}", f"--frame={still}", "--log=error"]
        else:
            out = os.path.join(saida_dir, f"{it['id']}_v{n:02d}.mov")
            cmd = [NPX, "remotion", "render", cid, out, f"--props={pp}", "--log=error", "--concurrency=4"]
            if not it.get("_fixos") and not com_alfa(it):
                cmd += ["--codec=prores", "--prores-profile=hq", "--image-format=jpeg", "--jpeg-quality=95"]
            else:
                cmd += ["--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"]
        print(f"[{it['id']}] {'still' if still is not None else f'v{n:02d}'} · {props['dur']} frames"
              + (f" · b={props.get('b')}" if props.get("b") else ""), flush=True)
        if so_props:
            continue
        r = subprocess.run(cmd, cwd=REMOTION)
        if r.returncode != 0 and still is None and "--gl=angle" not in cmd:
            print(f"[{it['id']}] falhou; tentando de novo com --gl=angle", flush=True)
            r = subprocess.run(cmd + ["--gl=angle"], cwd=REMOTION)
        if r.returncode != 0:
            print(f"[{it['id']}] FALHOU (código {r.returncode})", flush=True)
            continue
        print(f"[{it['id']}] ok -> {out}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    st = int(a[a.index("--still") + 1]) if "--still" in a else None
    main(a[0], a[1].split(",") if a[1] != "--registrar" else ["--registrar"], "--so-props" in a, st)
