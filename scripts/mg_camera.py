# -*- coding: utf-8 -*-
"""Câmera do formato Reels (etapas motion-camera e videomotion-camera).

Uso:
  py mg_camera.py <pasta_video> --rascunho _CLAUDE/camera/rascunho_vNN.json [--versao N]

Lê o rascunho de movimentos (escrito pelo Claude), resolve o tempo de cada um pelo dados.json
do vídeo (palavra, cena ou frame), confere e grava:
  remotion-reels/src/videos/<projeto>/camera.json   (lido pela CameraTrilha no render)
  _CLAUDE/camera/plano_vNN.md                        (resumo para a pessoa)
  bloco `camera` no estado (versao, movimentos, eventos_som, base_cenas_versao, avisos)

Rascunho:
  {"deriva": {"de": 1, "para": 1.03}, "inicio": {"s": 1.12},
   "movimentos": [
     {"id": "cam01", "tipo": "revela", "em": {"cena": "c01"}, "dur_s": 1.5, "s": 1},
     {"id": "cam02", "tipo": "punch", "em": {"palavra": "19", "frase": "f13"}, "dur_s": 0.8, "forca": 0.06},
     {"id": "cam03", "tipo": "chicote", "no_corte": "c04", "dur_s": 0.6, "dir": "esq"},
     {"id": "cam04", "tipo": "desliza", "em": {"f": 410}, "dur_s": 0.7, "alvo": [700, 1055], "s": 1.1}
   ]}
  - "inicio": pose no frame 0 (ex.: {"s": 1.12} para começar aproximado e revelar).
  - "em": palavra (+frase opcional, + "antes_f", padrão 2), cena (início; "fim": true para o fim) ou f.
  - "no_corte": só chicote/atravessa — o meio do movimento cai no início da cena citada.
  - tipos: vai, aproxima, recua, desliza, segue, revela, punch, chicote, atravessa.

Avisos (cada um pareceu defeito quando aconteceu):
  - dois movimentos da mesma camada ao mesmo tempo (punch sobre outro movimento é permitido);
  - escala fora de 0,85–1,35;
  - aproximação lenta demais sobre texto (variação de escala < 0,08/s por mais de 1 s → risco de tremor);
  - chicote/atravessa cujo meio não cai num corte de cena (±2 frames);
  - mesma forma repetida em sequência.
"""
import json
import os
import subprocess
import sys
import unicodedata

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import caminhos  # noqa: E402
REMOTION = caminhos.REMOTION_REELS
TIPOS = {"vai", "aproxima", "recua", "desliza", "segue", "revela", "punch", "chicote", "atravessa"}
SOM = {  # evento sugerido para a etapa de som
    "chicote": ("whoosh", 3, "meio"), "atravessa": ("whoosh", 3, "meio"), "punch": ("pop/impacto leve", 2, "pico"),
    "desliza": ("whoosh suave", 1, "meio"), "revela": ("ar", 1, "inicio"), "aproxima": ("ar", 1, "inicio"),
}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def quadro(seg):
    return int(round(seg * FPS))


def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(c for c in s if c.isalnum())


def estado(pasta, *args):
    return subprocess.run([sys.executable, os.path.join(AQUI, "mg_estado.py"), pasta, *args],
                          capture_output=True, text=True, encoding="utf-8")


def resolver_em(em, dados, avisos, mid):
    if "f" in em:
        return int(em["f"])
    if "cena" in em:
        c = next((c for c in dados["cenas"] if c["id"] == em["cena"]), None)
        if not c:
            avisos.append(f"{mid}: cena {em['cena']} não existe")
            return 0
        return int(c["f1"] if em.get("fim") else c["f0"])
    if "palavra" in em:
        alvo = norm(em["palavra"])
        frases = [fr for fr in dados["frases"] if not em.get("frase") or fr["id"] == em["frase"]]
        for fr in frases:
            for w in fr["palavras"]:
                if norm(w["w"]) == alvo:
                    return max(0, int(w["f0"]) - int(em.get("antes_f", 2)))
        avisos.append(f"{mid}: palavra '{em['palavra']}' não achada" + (f" em {em['frase']}" if em.get("frase") else ""))
        return 0
    avisos.append(f"{mid}: sem 'em' nem 'no_corte'")
    return 0


def main(a):
    if len(a) < 3 or "--rascunho" not in a:
        sys.exit(__doc__)
    pasta = os.path.abspath(a[0])
    projeto = os.path.basename(pasta)
    rasc_p = os.path.join(pasta, a[a.index("--rascunho") + 1])
    rasc = json.load(open(rasc_p, encoding="utf-8"))
    pasta_v = os.path.join(REMOTION, "src", "videos", projeto)
    dados = json.load(open(os.path.join(pasta_v, "dados.json"), encoding="utf-8"))
    cortes = sorted({int(c["f0"]) for c in dados["cenas"]} | {int(c["f1"]) for c in dados["cenas"]})
    avisos, movs = [], []

    for m in rasc["movimentos"]:
        mid = m.get("id", "?")
        if m.get("tipo") not in TIPOS:
            avisos.append(f"{mid}: tipo '{m.get('tipo')}' desconhecido")
            continue
        dur = int(m["dur"]) if "dur" in m else quadro(m.get("dur_s", 0.6))
        if "no_corte" in m:
            c = next((c for c in dados["cenas"] if c["id"] == m["no_corte"]), None)
            f0 = int(c["f0"]) - dur // 2 if c else 0
            if not c:
                avisos.append(f"{mid}: cena {m['no_corte']} não existe")
        else:
            f0 = resolver_em(m.get("em", {}), dados, avisos, mid)
        out = {"id": mid, "tipo": m["tipo"], "f": f0, "dur": dur}
        for k in ("s", "alvo", "forca", "dir", "blur", "curva"):
            if k in m:
                out[k] = m[k]
        movs.append(out)

    movs.sort(key=lambda m: m["f"])
    # conferências
    camada = [m for m in movs if m["tipo"] != "punch"]
    for x, y in zip(camada, camada[1:]):
        if y["f"] < x["f"] + x["dur"]:
            avisos.append(f"{y['id']} começa antes de {x['id']} terminar (mesma camada)")
    s_atual = rasc.get("inicio", {}).get("s", 1.0)
    for m in movs:
        if "s" in m:
            if not 0.85 <= m["s"] <= 1.35:
                avisos.append(f"{m['id']}: escala {m['s']} fora de 0,85–1,35")
            taxa = abs(m["s"] - s_atual) / max(m["dur"] / FPS, 1e-6)
            if m["dur"] > FPS and 0 < taxa < 0.08 and m["tipo"] in ("aproxima", "vai", "segue"):
                avisos.append(f"{m['id']}: aproximação lenta ({taxa:.3f}/s) por {m['dur']/FPS:.1f}s — risco de tremor no texto; prefira deslize ou deriva")
            s_atual = m["s"]
        if m["tipo"] in ("chicote", "atravessa"):
            meio = m["f"] + m["dur"] // 2
            if not any(abs(meio - c) <= 2 for c in cortes):
                avisos.append(f"{m['id']}: o meio ({meio}) não cai num corte de cena")
    for x, y in zip(movs, movs[1:]):
        if x["tipo"] == y["tipo"] and x["tipo"] in ("chicote", "atravessa", "punch") and y["f"] - x["f"] < 3 * FPS:
            avisos.append(f"{y['id']}: mesma forma ({y['tipo']}) logo depois de {x['id']} — varie")

    eventos = []
    for m in movs:
        if m["tipo"] in SOM:
            mat, forca, onde = SOM[m["tipo"]]
            fr = m["f"] + (m["dur"] // 2 if onde == "meio" else int(m["dur"] * 0.3) if onde == "pico" else 0)
            eventos.append({"f": fr, "cam": m["id"], "tipo": m["tipo"], "material": mat, "forca": forca})

    camera = {"deriva": rasc.get("deriva", {"de": 1, "para": 1.03}), "movimentos": movs, "eventos_som": eventos}
    if rasc.get("inicio"):
        camera["inicio"] = rasc["inicio"]
    # versão
    cam_dir = os.path.join(pasta, "_CLAUDE", "camera")
    os.makedirs(cam_dir, exist_ok=True)
    v = int(a[a.index("--versao") + 1]) if "--versao" in a else 1
    while "--versao" not in a and os.path.exists(os.path.join(cam_dir, f"plano_v{v:02d}.md")):
        v += 1
    plano = os.path.join(cam_dir, f"plano_v{v:02d}.md")
    if os.path.exists(plano):
        sys.exit(f"Já existe {plano}: use outra --versao.")
    with open(os.path.join(pasta_v, "camera.json"), "w", encoding="utf-8") as fh:
        json.dump(camera, fh, ensure_ascii=False, indent=1)
    linhas = [f"# Câmera v{v:02d} — {projeto}", "", f"Deriva: {camera['deriva']['de']} → {camera['deriva']['para']}", ""]
    for m in movs:
        extra = " ".join(f"{k}={m[k]}" for k in ("s", "alvo", "forca", "dir") if k in m)
        linhas.append(f"- **{m['id']}** · {m['f']/FPS:5.2f}s · {m['tipo']} · {m['dur']/FPS:.2f}s {extra}")
    linhas += ["", "## Avisos", *(f"- {x}" for x in avisos)] if avisos else ["", "Avisos: nenhum"]
    open(plano, "w", encoding="utf-8").write("\n".join(linhas) + "\n")

    cenas_v = json.loads(estado(pasta, "cenas", "--json").stdout or "{}").get("versao")
    bloco = {"versao": v, "rascunho": os.path.relpath(rasc_p, pasta).replace("\\", "/"),
             "plano": os.path.relpath(plano, pasta).replace("\\", "/"),
             "arquivo": f"remotion-reels/src/videos/{projeto}/camera.json",
             "movimentos": len(movs), "eventos_som": eventos, "avisos": avisos, "base_cenas_versao": cenas_v}
    r = estado(pasta, "--set", "camera", json.dumps(bloco, ensure_ascii=False))
    print("\n".join(linhas))
    print(r.stdout.strip()[:200])


if __name__ == "__main__":
    main(sys.argv[1:])
