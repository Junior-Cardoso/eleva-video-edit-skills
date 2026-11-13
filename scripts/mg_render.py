# -*- coding: utf-8 -*-
"""Render do vídeo de motion vertical (fluxo mg-*) no Remotion.

Uso:
  py mg_render.py <pasta_do_video> registrar
  py mg_render.py <pasta_do_video> --previa [--de c01 --ate c02]      (540×960, em _CLAUDE/previas/)
  py mg_render.py <pasta_do_video> --final  [--de c01 --ate c13]      (1080×1920, em Renders/motion/)
  Opções: --frames A-B (no lugar de --de/--ate) · --rotulo <texto> · --sem-estado

O que faz:
  1. Copia a voz aprovada para public/<projeto>/ (guia; o áudio final é da mg-som).
  2. Registra a composição no Root.tsx (id v<data>-<nome>, 1080×1920, 30 fps, duração do dados.json),
     sem mexer nas composições de outros vídeos.
  3. Renderiza com versão nova (nunca sobrescreve), confere com ffprobe e anota no estado (bloco render).
Rode em segundo plano: renders inteiros levam minutos.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import caminhos  # noqa: E402
REMOTION = caminhos.REMOTION_REELS
sys.path.insert(0, AQUI)
import mg_estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def ident(projeto):
    data, _, nome = projeto.partition("_")
    slug = re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")
    return f"v{data.replace('-', '')}-{slug}", "V" + re.sub(r"[^A-Za-z0-9]", "", projeto.title())


def registrar(projeto):
    cid, alias = ident(projeto)
    root = os.path.join(REMOTION, "src", "Root.tsx")
    with open(root, encoding="utf-8") as f:
        txt = f.read()
    if f'id="{cid}"' in txt:
        return cid
    imp = f'import {{ Video as {alias}, TOTAL as {alias}_TOTAL }} from "./videos/{projeto}/Video";\n'
    linhas = txt.split("\n")
    ult = max(i for i, l in enumerate(linhas) if l.startswith("import "))
    linhas.insert(ult + 1, imp.rstrip("\n"))
    txt = "\n".join(linhas)
    comp = f'    <Composition id="{cid}" component={{{alias}}} durationInFrames={{{alias}_TOTAL}} fps={{30}} width={{1080}} height={{1920}} />\n'
    txt = txt.replace("  </>\n);", comp + "  </>\n);")
    if f'id="{cid}"' not in txt:
        sys.exit("Não consegui inserir a composição no Root.tsx (formato inesperado).")
    with open(root, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"Composição registrada no Root.tsx: {cid}")
    return cid


def proxima(pasta, base, ext=".mp4"):
    n = 1
    while os.path.exists(os.path.join(pasta, f"{base}_v{n:02d}{ext}")):
        n += 1
    return os.path.join(pasta, f"{base}_v{n:02d}{ext}"), n


def sonda(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                        "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets:format=duration",
                        "-of", "json", arq], capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"largura": s["width"], "altura": s["height"], "fps": round(int(num) / int(den), 3),
            "frames": int(s["nb_read_packets"]), "duracao": round(float(j["format"]["duration"]), 3)}


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    est = mg_estado.ler(pasta)
    projeto = est["projeto"]
    dados_p = os.path.join(REMOTION, "src", "videos", projeto, "dados.json")
    if not os.path.exists(dados_p):
        sys.exit("Sem dados.json: rode mg_dados.py antes.")
    with open(dados_p, encoding="utf-8") as f:
        dados = json.load(f)
    if dados["base_cenas_versao"] != est["cenas"]["versao"] or dados["voz"]["versao"] != est["voz"]["versao"]:
        sys.exit("dados.json desatualizado em relação ao estado: rode mg_dados.py de novo.")

    # 1. voz como guia
    voz_dst = os.path.join(REMOTION, "public", *dados["voz"]["arquivo"].split("/"))
    os.makedirs(os.path.dirname(voz_dst), exist_ok=True)
    voz_src = os.path.join(pasta, est["voz"]["arquivo"])
    if not os.path.exists(voz_dst) or os.path.getsize(voz_dst) != os.path.getsize(voz_src):
        shutil.copy2(voz_src, voz_dst)

    # 2. composição
    cid = registrar(projeto)
    if "registrar" in a:
        return

    final = "--final" in a
    cenas = {c["id"]: c for c in dados["cenas"]}
    if "--frames" in a:
        f0, f1 = map(int, a[a.index("--frames") + 1].split("-"))
        trecho = f"f{f0}-{f1}"
    else:
        de = a[a.index("--de") + 1] if "--de" in a else dados["cenas"][0]["id"]
        ate = a[a.index("--ate") + 1] if "--ate" in a else dados["cenas"][-1]["id"]
        f0 = cenas[de]["f0"]
        f1 = (cenas[ate]["f1"] if ate != dados["cenas"][-1]["id"] else dados["frames"]) - 1
        trecho = de if de == ate else f"{de}-{ate}"
    f1 = min(f1, dados["frames"] - 1)
    inteiro = f0 == 0 and f1 == dados["frames"] - 1

    if final:
        dst_dir = os.path.join(pasta, "Renders", "motion")
        base = f"{projeto}_imagem" if inteiro else f"{projeto}_imagem_{trecho}"
    else:
        dst_dir = os.path.join(pasta, "_CLAUDE", "previas")
        base = f"{projeto}_previa_{trecho}"
    os.makedirs(dst_dir, exist_ok=True)
    saida, n = proxima(dst_dir, base)

    cmd = ["npx", "remotion", "render", "src/index.ts", cid, saida, f"--frames={f0}-{f1}",
           "--codec=h264", "--crf=18", "--log=error"]
    if not final:
        cmd.append("--scale=0.5")
    print("Renderizando:", " ".join(cmd[3:7]), f"frames {f0}-{f1}", "(prévia 540×960)" if not final else "(final 1080×1920)")
    t = datetime.now()
    r = subprocess.run(cmd, cwd=REMOTION, shell=(os.name == "nt"))
    if r.returncode != 0 or not os.path.exists(saida):
        sys.exit(f"Render falhou (código {r.returncode}).")
    info = sonda(saida)
    esperado = {"largura": 1080 if final else 540, "altura": 1920 if final else 960, "frames": f1 - f0 + 1}
    ok = info["largura"] == esperado["largura"] and info["altura"] == esperado["altura"] and abs(info["frames"] - esperado["frames"]) <= 1 and info["fps"] == 30
    print(f"Pronto em {(datetime.now() - t).seconds}s: {saida}")
    print(f"  {info['largura']}×{info['altura']}, {info['fps']} fps, {info['frames']} frames, {info['duracao']}s  {'OK' if ok else 'CONFERIR: esperado ' + str(esperado)}")

    if "--sem-estado" in a:
        return
    est = mg_estado.ler(pasta)
    rnd = est.setdefault("render", {})
    rnd["composicao"] = cid
    rnd["dados"] = os.path.relpath(dados_p, F).replace("\\", "/")
    rnd["eventos"] = f"remotion-reels/src/videos/{projeto}/eventos.json"
    rnd["base_cenas_versao"] = est["cenas"]["versao"]
    reg = {"arquivo": os.path.relpath(saida, pasta).replace("\\", "/"), "trecho": trecho, "frames": [f0, f1],
           "tipo": "final" if final else "previa", "quando": mg_estado.agora(), "conferido": ok}
    if "--rotulo" in a:
        reg["rotulo"] = a[a.index("--rotulo") + 1]
    if final:
        rnd.setdefault("finais", []).append(reg)
        if inteiro:
            rnd["versao"] = n
            rnd["arquivo"] = reg["arquivo"]
            rnd["cenas_renderizadas"] = [c["id"] for c in dados["cenas"]]
    else:
        rnd.setdefault("previas", []).append(reg)
    mg_estado.gravar(pasta, est)
    print("Estado: render anotado.")


if __name__ == "__main__":
    main()
