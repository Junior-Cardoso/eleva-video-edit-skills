# -*- coding: utf-8 -*-
"""Material de apoio (vídeos e imagens que a pessoa mandou em Apoio/): inventário e B-roll em tela cheia.

Uso:
  python apoio.py <pasta do vídeo> inventario
      lista Apoio/ (tipo, duração, resolução) e grava `apoio.itens` (ap01…) no estado
  python apoio.py <pasta do vídeo> tela-cheia <moNN> [--de 3.5] [--zoom 1.06] [--sem-som]
      prepara o item do plano moNN (lado "tela cheia", com `apoio: apNN`) como vídeo opaco 1920×1080
      da duração do item: vídeo -> trecho a partir de --de; imagem -> movimento lento (Ken Burns, --zoom)
      -> Renders/apoio/moNN_vNN.mp4 e registra motions.itens[moNN].render {trilha V3, opaco: true}
Apoio em CARD (janela de vidro na lateral, como o "EXEMPLO" das referências) não passa por aqui:
é um componente do Remotion que usa o arquivo (render_motion.py copia o Apoio/ para public/<projeto>/).
O som do vídeo de apoio não entra (a voz continua por baixo).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

VIDEO = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi")
IMAGEM = (".jpg", ".jpeg", ".png", ".webp")


def probe(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                        "-of", "json", arq], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        return {}
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"duracao_s": round(float(j.get("format", {}).get("duration", 0) or 0), 2),
            "largura": v.get("width"), "altura": v.get("height"),
            "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", []))}


def inventario(pasta):
    pa = os.path.join(pasta, "Apoio")
    if not os.path.isdir(pa):
        print("Sem pasta Apoio/: nenhum material de apoio.")
        return
    d = estado.ler(pasta)
    velhos = {x["arquivo"]: x for x in (d.get("apoio") or {}).get("itens", [])}
    itens = []
    for nome in sorted(os.listdir(pa)):
        ext = os.path.splitext(nome)[1].lower()
        if ext not in VIDEO + IMAGEM:
            continue
        rel = f"Apoio/{nome}"
        x = velhos.get(rel) or {}
        info = probe(os.path.join(pa, nome))
        itens.append({"id": x.get("id") or f"ap{len(itens) + 1:02d}", "arquivo": rel,
                      "tipo": "video" if ext in VIDEO else "imagem", **info, "descricao": x.get("descricao", "")})
    ids = set()
    for i, x in enumerate(itens):  # ids estáveis, sem repetir
        while x["id"] in ids:
            x["id"] = f"ap{i + 1:02d}"
        ids.add(x["id"])
    d["apoio"] = {"itens": itens, "atualizado": estado.agora()}
    estado.gravar(pasta, d)
    for x in itens:
        extra = f"{x['duracao_s']:.1f}s" if x["tipo"] == "video" else ""
        print(f"{x['id']}  {x['tipo']:6} {x.get('largura')}x{x.get('altura')} {extra:7} {x['arquivo']}  {x['descricao']}")
    print(f"{len(itens)} arquivos de apoio. A descrição de cada um vai no estado (apoio.itens[].descricao).")


def tela_cheia(pasta, mo, de, zoom):
    d = estado.ler(pasta)
    fps = d["cortes"]["fps"]
    it = next((i for i in d["motions"]["itens"] if i["id"] == mo), None)
    if not it:
        sys.exit(f"{mo} não está no plano.")
    ap_id = it.get("apoio")
    ap = next((x for x in (d.get("apoio") or {}).get("itens", []) if x["id"] == ap_id), None)
    if not ap:
        sys.exit(f"{mo} não tem `apoio` (apNN) válido no plano.")
    n = it["fim_f"] - it["ini_f"]
    dur = tempo.segundos(n, fps)
    src = os.path.join(pasta, ap["arquivo"])
    od = os.path.join(pasta, "Renders", "apoio")
    os.makedirs(od, exist_ok=True)
    v = 1
    while os.path.exists(os.path.join(od, f"{mo}_v{v:02d}.mp4")):
        v += 1
    out = os.path.join(od, f"{mo}_v{v:02d}.mp4")
    enquadra = "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1"
    if ap["tipo"] == "imagem":
        z = f"zoompan=z='1+({zoom}-1)*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps=30"
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf",
               f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,{z},format=yuv420p",
               "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-an", out]
    else:
        if ap.get("duracao_s") and de + dur > ap["duracao_s"] + 0.05:
            print(f"AVISO: o vídeo de apoio tem {ap['duracao_s']}s; a partir de {de}s faltam "
                  f"{de + dur - ap['duracao_s']:.1f}s (o último quadro fica parado).")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{de:.3f}", "-i", src, "-vf",
               f"{enquadra},fps=30,tpad=stop_mode=clone:stop_duration={dur:.3f},format=yuv420p",
               "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-an", out]
    subprocess.run(cmd, check=True)
    d = estado.ler(pasta)
    it = next(i for i in d["motions"]["itens"] if i["id"] == mo)
    it["render"] = {"arquivo": os.path.relpath(out, pasta).replace("\\", "/"), "versao": v, "trilha": "V3",
                    "opaco": True, "frames": n, "eventos": [{"frame": 0, "tipo": "entrada", "lado": "centro"}],
                    "marcadores": [], "registrado": estado.agora()}
    estado.gravar(pasta, d)
    print(f"{mo}: {out} ({n} quadros) registrado como tela cheia opaca")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    if a[1] == "inventario":
        inventario(a[0])
    elif a[1] == "tela-cheia" and len(a) > 2:
        de = float(a[a.index("--de") + 1]) if "--de" in a else 0.0
        zoom = float(a[a.index("--zoom") + 1]) if "--zoom" in a else 1.06
        tela_cheia(a[0], a[2], de, zoom)
    else:
        sys.exit(__doc__)
