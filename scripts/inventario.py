# -*- coding: utf-8 -*-
"""Inventário da mídia do vídeo: ffprobe em cada arquivo de Brutos/, alertas, grava o bloco `midia`.

Uso:
  py inventario.py <pasta_video> [--principal <nome_arquivo>] [--ignorar <nome>[,<nome>]]

- Ordena pela data de gravação (metadado creation_time; sem ele, pelo nome).
- Alertas: ilegível, sem áudio, fps diferente entre arquivos, taxa variável (VFR).
- Principal (câmera): --principal, ou o único listado em midia.brutos do estado, ou o 1º vídeo.
- Arquivos em --ignorar ficam no inventário com "usar": false.
Só stdlib; roda com `py` ou com o python do .venv.
"""
import json
import os
import subprocess
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

EXT_MIDIA = {".mov", ".mp4", ".mxf", ".mkv", ".avi", ".m4v", ".wav", ".mp3", ".aac", ".m4a", ".flac"}


def ffprobe(caminho):
    cmd = ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", caminho]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return None, r.stderr.strip()
    return json.loads(r.stdout), None


def fr(txt):
    try:
        f = Fraction(txt)
        return f if f > 0 else None
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def analisar(caminho):
    info, erro = ffprobe(caminho)
    item = {"arquivo": os.path.basename(caminho)}
    if info is None:
        item["erro"] = erro or "ilegível"
        return item
    fmt = info.get("format", {})
    tags = {k.lower(): v for k, v in (fmt.get("tags") or {}).items()}
    item["duracao_s"] = round(float(fmt.get("duration", 0)), 3)
    item["tamanho_mb"] = round(int(fmt.get("size", 0)) / 1e6, 1)
    item["container"] = fmt.get("format_name")
    item["data_gravacao"] = tags.get("creation_time") or tags.get("com.apple.quicktime.creationdate")
    vids = [s for s in info["streams"] if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic")]
    auds = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    if vids:
        v = vids[0]
        r_ = fr(v.get("r_frame_rate"))
        a_ = fr(v.get("avg_frame_rate"))
        item["video"] = {
            "codec": v.get("codec_name"),
            "largura": v.get("width"),
            "altura": v.get("height"),
            "fps": float(r_) if r_ else None,
            "fps_txt": v.get("r_frame_rate"),
            "fps_medio_txt": v.get("avg_frame_rate"),
            "pix_fmt": v.get("pix_fmt"),
            "frames": int(v["nb_frames"]) if str(v.get("nb_frames", "")).isdigit() else None,
            "timecode": (v.get("tags") or {}).get("timecode") or tags.get("timecode"),
        }
        # VFR: r_frame_rate != avg_frame_rate (tolerância pequena)
        item["video"]["vfr"] = bool(r_ and a_ and abs(float(r_) - float(a_)) > 0.01)
    if auds:
        a = auds[0]
        item["audio"] = {
            "codec": a.get("codec_name"),
            "canais": a.get("channels"),
            "taxa_hz": int(a.get("sample_rate", 0)),
            "faixas": len(auds),
        }
    return item


def main(argv):
    if not argv:
        sys.exit(__doc__)
    pasta = argv[0]
    principal = argv[argv.index("--principal") + 1] if "--principal" in argv else None
    ignorar = set(argv[argv.index("--ignorar") + 1].split(",")) if "--ignorar" in argv else set()
    brutos = os.path.join(pasta, "Brutos")
    nomes = sorted(n for n in os.listdir(brutos) if os.path.splitext(n)[1].lower() in EXT_MIDIA)
    itens = [analisar(os.path.join(brutos, n)) for n in nomes]
    itens.sort(key=lambda i: (i.get("data_gravacao") or "9999", i["arquivo"]))

    d = estado.ler(pasta)
    if principal is None:
        listados = [os.path.basename(b) for b in (d.get("midia") or {}).get("brutos", [])]
        if len(listados) == 1:
            principal = listados[0]
    if principal is None:
        vids = [i for i in itens if "video" in i and i["arquivo"] not in ignorar]
        principal = vids[0]["arquivo"] if vids else None

    alertas = []
    for i in itens:
        i["usar"] = i["arquivo"] not in ignorar
        i["papel"] = "camera" if i["arquivo"] == principal else ("ignorado" if not i["usar"] else "extra")
        if "erro" in i:
            alertas.append(f"{i['arquivo']}: ilegível ({i['erro'][:80]})")
            continue
        if "video" in i and "audio" not in i:
            alertas.append(f"{i['arquivo']}: vídeo sem áudio")
        if i.get("video", {}).get("vfr"):
            alertas.append(f"{i['arquivo']}: taxa variável (VFR) {i['video']['fps_txt']} vs média {i['video']['fps_medio_txt']}")
    fpss = {i["video"]["fps_txt"] for i in itens if i.get("usar") and "video" in i}
    if len(fpss) > 1:
        alertas.append(f"fps diferente entre arquivos usados: {', '.join(sorted(fpss))}")
    extras = [i for i in itens if i["papel"] == "extra"]
    if extras:
        alertas.append("mais de um arquivo em uso: precisa sincronizar (" + ", ".join(e["arquivo"] for e in extras) + ")")

    midia = dict(d.get("midia") or {})
    midia["arquivos"] = itens
    midia["principal"] = f"Brutos/{principal}" if principal else None
    midia["alertas"] = alertas
    d["midia"] = midia
    estado.gravar(pasta, d)

    for i in itens:
        if "erro" in i:
            print(f"- {i['arquivo']}: ERRO")
            continue
        v, a = i.get("video", {}), i.get("audio", {})
        m, s = divmod(i["duracao_s"], 60)
        print(f"- [{i['papel']}] {i['arquivo']}: {int(m)}:{s:05.2f} · {v.get('largura')}x{v.get('altura')} "
              f"{v.get('codec')} {v.get('fps_txt')} · áudio {a.get('codec')} {a.get('canais')}ch {a.get('taxa_hz')} Hz "
              f"· gravado {i.get('data_gravacao')}")
    print("Alertas:" if alertas else "Alertas: nenhum")
    for x in alertas:
        print(f"  ! {x}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
