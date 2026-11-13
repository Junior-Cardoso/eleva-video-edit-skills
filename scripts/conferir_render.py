# -*- coding: utf-8 -*-
"""Confere um render de componente e, se bater, registra no estado.

Uso:
  python conferir_render.py <pasta do vídeo> <arquivo.mov> [--registrar] [--quadros <pasta>]
  (também aceita fixos_vNN.mov: duração = a sequência inteira; registra em estado.fixos.render)

Confere (ffprobe): 1920x1080, fps do material, nº de frames = fim_f - ini_f do item,
canal alfa presente quando é sobreposição. Recusa o que não bater.
--quadros: extrai 3 quadros (início+20, meio, fim-12) em PNG para olhar.
--registrar: grava motions.itens[id].render = {arquivo, versao, trilha, frames, eventos}
  eventos vêm de <base>/_ferramentas/remotion/src/videos/<projeto>/eventos.json:
  {"mo01": [{"f": 0, "tipo": "entrada"}, {"b": 0, "tipo": "cresce"}, ...]}  (b = índice da batida)
  marcadores (pós, asset faltando) vêm de .../marcadores.json: {"mo01": [{"tipo": "pós", "texto": "..."}]}
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo   # noqa: E402
from render_motion import REMOTION, com_alfa, props_do_item, tela_cheia  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def probe(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                        "-show_entries", "stream=width,height,r_frame_rate,pix_fmt,nb_read_packets,codec_name,profile",
                        "-of", "json", arq], capture_output=True, text=True)
    return json.loads(r.stdout)["streams"][0]


def main(pasta, arq, registrar, quadros):
    d = estado.ler(pasta)
    fps = d["cortes"]["fps"]
    nome = os.path.basename(arq)
    m = re.match(r"(mo\d+|fixos)_v(\d+)\.mov$", nome)
    if not m:
        sys.exit(f"Nome fora do padrão <id>_vNN.mov: {nome}")
    item_id, versao = m.group(1), int(m.group(2))
    fixos = item_id == "fixos"
    if fixos:
        it = {"id": "fixos", "lado": "fixos"}
        esperado = sum(x["out_f"] - x["in_f"] for x in d["cortes"]["segmentos"])
    else:
        it = next(i for i in d["motions"]["itens"] if i["id"] == item_id)
        esperado = it["fim_f"] - it["ini_f"]
    s = probe(arq)
    erros = []
    if (s["width"], s["height"]) != (1920, 1080):
        erros.append(f"resolução {s['width']}x{s['height']}")
    if s["r_frame_rate"] != fps:
        erros.append(f"fps {s['r_frame_rate']} ≠ {fps}")
    nfr = int(s["nb_read_packets"])
    if nfr != esperado:
        erros.append(f"frames {nfr} ≠ {esperado}")
    cheia = tela_cheia(it)
    alfa = "a" in s["pix_fmt"].replace("gray", "")  # yuva444p...
    if com_alfa(it) and not alfa:
        erros.append(f"sem canal alfa ({s['pix_fmt']})")
    print(f"{nome}: {s['codec_name']} {s.get('profile','')} · {s['width']}x{s['height']} · {s['r_frame_rate']} · "
          f"{nfr} frames · {s['pix_fmt']} · {'tela cheia' if cheia else 'sobreposição'}")
    if quadros:
        os.makedirs(quadros, exist_ok=True)
        for fr in (min(20, nfr - 1), nfr // 2, max(0, nfr - 12)):
            t = tempo.segundos(fr, fps)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", arq, "-frames:v", "1",
                            os.path.join(quadros, f"{item_id}_v{versao:02d}_f{fr}.png")])
        print(f"  quadros em {quadros}")
    if erros:
        sys.exit("RECUSADO: " + "; ".join(erros))
    print("  ok")
    if registrar and fixos:
        fx = d.get("fixos") or {}
        fx["render"] = {"arquivo": os.path.relpath(arq, pasta).replace("\\", "/"), "versao": versao, "frames": nfr,
                        "ini_f": 0, "registrado": estado.agora()}
        d["fixos"] = fx
        estado.gravar(pasta, d)
        print("  registrado: fixos.render")
        return
    if registrar:
        ev_path = os.path.join(REMOTION, "src", "videos", d["projeto"], "eventos.json")
        evs = json.load(open(ev_path, encoding="utf-8")).get(item_id, []) if os.path.exists(ev_path) else []
        b = props_do_item(it, fps)["b"]
        lado = "dir" if "direita" in (it.get("lado") or "") else "esq" if "esquerda" in (it.get("lado") or "") else "centro"
        eventos = []
        for e in evs:
            f = e["f"] if "f" in e else b[e["b"]] + e.get("desloc", 0)
            eventos.append({"frame": f, "tipo": e["tipo"], "lado": e.get("lado", lado)})
        mk_path = os.path.join(REMOTION, "src", "videos", d["projeto"], "marcadores.json")
        marcadores = json.load(open(mk_path, encoding="utf-8")).get(item_id, []) if os.path.exists(mk_path) else []
        rel = os.path.relpath(arq, pasta).replace("\\", "/")
        it["render"] = {"arquivo": rel, "versao": versao, "trilha": "V3" if cheia else "V2",
                        "frames": nfr, "eventos": sorted(eventos, key=lambda x: x["frame"]), "marcadores": marcadores,
                        "vidro": it.get("vidro", True),
                        "registrado": estado.agora()}
        estado.gravar(pasta, d)
        print(f"  registrado: motions.{item_id}.render ({len(eventos)} eventos)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    q = a[a.index("--quadros") + 1] if "--quadros" in a else None
    main(a[0], a[1], "--registrar" in a, q)
