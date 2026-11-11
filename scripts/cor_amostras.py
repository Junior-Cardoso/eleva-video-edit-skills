# -*- coding: utf-8 -*-
"""Quadros do corte (aberto e fechado), com e sem LUT, numa folha + medições.

Uso:
  py cor_amostras.py <pasta do vídeo> <nome> [--luts a.cube,b.cube] [--rotulos fraca,media] [--n 6]

  Tira --n quadros espalhados pelo corte, do BRUTO (tempos do corte), ~1/3 no plano fechado
  (recorte pela escala da câmera e pelo rosto). Para cada LUT aplica `lut3d` no quadro.
  Saída em _CLAUDE/cor/:
    quadros/<nome>_<i>_<rotulo>.png
    folha_<nome>.jpg        (linhas = quadros, colunas = antes + LUTs)
    pele_<nome>.jpg         (rosto de perto, mesma ordem)
    medicoes_<nome>.json    + tabela no terminal

Medições (0–255, RGB Rec.709): luma média; % estourado (algum canal >= 253);
% esmagado (luma <= 4); branco = desvio B−R e G−média no 1% mais claro não estourado
(perto de 0 = neutro); pele = média RGB de um recorte das bochechas (R/G e G/B);
camiseta = desvio-padrão da luma num recorte do peito (detalhe no preto).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

W, H = 1920, 1080
CONV = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"


def ler(pasta, bloco):
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "estado.py"),
                          pasta, bloco, "--json"], capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(out.stdout)
    except Exception:
        return {}


def escala_em(t, seg, base, movs):
    """Escala da câmera no tempo t (bruto) dentro do segmento."""
    b = next((x for x in base if x["id"] == seg["id"]), None)
    esc = b["escala_ini"] if b else 100.0
    for m in sorted((m for m in movs if m["seg"] == seg["id"]), key=lambda m: m["t"]):
        if m["t"] + m.get("dur", 0) <= t:
            esc = m.get("para_val", esc)
        elif m["t"] <= t:
            esc = m.get("para_val", esc)  # no meio do movimento: considera o destino
    if b and b["escala_ini"] != b["escala_fim"] and not any(m["seg"] == seg["id"] for m in movs):
        frac = (t - seg["s"]) / max(seg["e"] - seg["s"], 1e-6)
        esc = b["escala_ini"] + frac * (b["escala_fim"] - b["escala_ini"])
    return esc


def escolher(segs, base, movs, n):
    """~2/3 aberto e ~1/3 fechado, espalhados pelo corte."""
    total = sum(s["e"] - s["s"] for s in segs)
    cand = []
    for k in range(40):
        alvo = total * (k + 0.5) / 40
        acc = 0
        for s in segs:
            d = s["e"] - s["s"]
            if acc + d >= alvo:
                t = s["s"] + (alvo - acc)
                cand.append((alvo, t, s, escala_em(t, s, base, movs)))
                break
            acc += d
    fech = [c for c in cand if c[3] >= 108]
    aber = [c for c in cand if c[3] < 104]
    n_f = min(len(fech), max(1, n // 3))
    n_a = n - n_f

    def espalhar(lst, k):
        if k <= 0 or not lst:
            return []
        idx = np.linspace(0, len(lst) - 1, k).round().astype(int)
        return [lst[i] for i in sorted(set(idx))]

    return sorted(espalhar(aber, n_a) + espalhar(fech, n_f), key=lambda c: c[0])


def recorte(esc, rosto):
    if esc <= 100.5:
        return None
    w, h = W / (esc / 100), H / (esc / 100)
    cx = rosto.get("cx", W / 2) if rosto else W / 2
    oy = rosto.get("olhos_y", H * 0.3) if rosto else H * 0.3
    x = min(max(cx - w / 2, 0), W - w)
    y = min(max(oy - h * 0.25, 0), H - h)
    return f"crop={int(w)}:{int(h)}:{int(x)}:{int(y)},scale={W}:{H}:flags=lanczos"


def extrair(bruto, t, crop, lut, dest):
    vf = CONV + ("," + crop if crop else "")
    if lut:
        # LUT em RGB full (como a montagem aplica); caminho escapado para o filtro
        p = lut.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        vf += f",lut3d=file='{p}':interp=tetrahedral"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", bruto, "-frames:v", "1",
                    "-vf", vf, dest], check=True)


def caixa_pele(rosto, crop_info):
    a = rosto["altura"]
    x0, x1 = rosto["cx"] - 0.18 * a, rosto["cx"] + 0.18 * a
    y0, y1 = rosto["olhos_y"] + 0.12 * a, rosto["olhos_y"] + 0.38 * a
    return transf((x0, y0, x1, y1), crop_info)


def caixa_camiseta(rosto, crop_info):
    a = rosto["altura"]
    # peito, entre o queixo e as mãos (as mãos costumam ficar mais abaixo)
    x0, x1 = rosto["cx"] - 0.35 * a, rosto["cx"] + 0.35 * a
    y0, y1 = rosto["topo"] + 1.2 * a, rosto["topo"] + 1.55 * a
    return transf((x0, y0, min(x1, W), min(y1, H)), crop_info)


def caixa_rosto(rosto, crop_info):
    a = rosto["altura"]
    return transf((rosto["cx"] - 0.75 * a, rosto["topo"] - 0.15 * a,
                   rosto["cx"] + 0.75 * a, rosto["topo"] + 1.35 * a), crop_info)


def transf(box, ci):
    x0, y0, x1, y1 = box
    if ci:
        cx, cy, k = ci
        x0, x1 = (x0 - cx) * k, (x1 - cx) * k
        y0, y1 = (y0 - cy) * k, (y1 - cy) * k
    return tuple(int(min(max(v, 0), lim)) for v, lim in zip((x0, y0, x1, y1), (W, H, W, H)))


def medir(img, rosto, ci):
    a = np.asarray(img).astype(np.float64)
    y = a @ np.array([0.2126, 0.7152, 0.0722])
    est = (a >= 253).any(-1)
    m = {"luma": round(y.mean(), 1), "estourado_pct": round(est.mean() * 100, 2),
         "esmagado_pct": round((y <= 4).mean() * 100, 2)}
    ok = ~est
    lim = np.percentile(y[ok], 99)
    br = a[ok & (y >= lim)].mean(0)
    m["branco_rgb"] = [round(v, 1) for v in br]
    m["branco_B_R"] = round(br[2] - br[0], 1)
    if rosto:
        x0, y0, x1, y1 = caixa_pele(rosto, ci)
        p = a[y0:y1, x0:x1].reshape(-1, 3).mean(0)
        m["pele_rgb"] = [round(v, 1) for v in p]
        m["pele_R_G"] = round(p[0] / max(p[1], 1), 3)
        m["pele_G_B"] = round(p[1] / max(p[2], 1), 3)
        x0, y0, x1, y1 = caixa_camiseta(rosto, ci)
        if y1 > y0 + 10:
            c = y[y0:y1, x0:x1]
            m["camiseta_luma"] = round(c.mean(), 1)
            m["camiseta_detalhe"] = round(c.std(), 1)
    return m


def fonte(tam):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("nome")
    ap.add_argument("--luts", default="")
    ap.add_argument("--rotulos", default="")
    ap.add_argument("--n", type=int, default=6)
    a = ap.parse_args()
    pasta = os.path.abspath(a.pasta)
    cortes, cam = ler(pasta, "cortes"), ler(pasta, "camera")
    rostos_p = os.path.join(pasta, "_CLAUDE", "camera", "rostos.json")
    rostos = json.load(open(rostos_p, encoding="utf-8")) if os.path.exists(rostos_p) else {}
    bruto = os.path.join(pasta, cortes["fonte"])
    luts = [x for x in a.luts.split(",") if x]
    rot = ["antes"] + ([x for x in a.rotulos.split(",") if x] or
                       [os.path.basename(x)[:-5] for x in luts])
    out = os.path.join(pasta, "_CLAUDE", "cor")
    qd = os.path.join(out, "quadros")
    os.makedirs(qd, exist_ok=True)

    amostras = escolher([s for s in cortes["segmentos"] if s.get("parte") not in ("vinheta", "fechamento")],
                        cam.get("base", []), cam.get("movimentos", []), a.n)
    linhas, med = [], []
    for i, (pos, t, seg, esc) in enumerate(amostras, 1):
        rosto = rostos.get(seg["id"])
        crop = recorte(esc, rosto)
        ci = None
        if crop:
            w, h, x, y = (float(v) for v in crop.split(",")[0][5:].split(":"))
            ci = (x, y, W / w)
        imgs = []
        for r, lut in zip(rot, [None] + luts):
            p = os.path.join(qd, f"{a.nome}_{i}_{r}.png")
            extrair(bruto, t, crop, lut, p)
            im = Image.open(p).convert("RGB")
            imgs.append(im)
            med.append({"quadro": i, "seg": seg["id"], "t_bruto": round(t, 2),
                        "t_corte": round(pos, 2), "escala": round(esc), "versao": r,
                        **medir(im, rosto, ci)})
        linhas.append((i, seg["id"], pos, esc, imgs, rosto, ci))

    # folha geral
    cw, chh, top = 640, 360, 40
    ft, fs = fonte(22), fonte(18)
    folha = Image.new("RGB", (cw * len(rot), top + chh * len(linhas)), (18, 18, 18))
    d = ImageDraw.Draw(folha)
    for j, r in enumerate(rot):
        d.text((j * cw + 12, 8), r.upper(), fill=(255, 140, 50), font=ft)
    for k, (i, sid, pos, esc, imgs, _, _) in enumerate(linhas):
        for j, im in enumerate(imgs):
            folha.paste(im.resize((cw, chh), Image.LANCZOS), (j * cw, top + k * chh))
        rotq = f"{i} · {sid} · {int(pos // 60)}:{int(pos % 60):02d} · {'fechado ' + str(round(esc)) + '%' if esc >= 104 else 'aberto'}"
        d.rectangle((0, top + k * chh, 330, top + k * chh + 28), fill=(0, 0, 0))
        d.text((8, top + k * chh + 3), rotq, fill=(255, 255, 255), font=fs)
    folha.save(os.path.join(out, f"folha_{a.nome}.jpg"), quality=90)

    # rosto de perto
    pw = 420
    pele = Image.new("RGB", (pw * len(rot), top + pw * len(linhas)), (18, 18, 18))
    d = ImageDraw.Draw(pele)
    for j, r in enumerate(rot):
        d.text((j * pw + 12, 8), r.upper(), fill=(255, 140, 50), font=ft)
    for k, (i, sid, pos, esc, imgs, rosto, ci) in enumerate(linhas):
        if not rosto:
            continue
        box = caixa_rosto(rosto, ci)
        for j, im in enumerate(imgs):
            pele.paste(im.crop(box).resize((pw, pw), Image.LANCZOS), (j * pw, top + k * pw))
        d.text((8, top + k * pw + 4), str(i), fill=(255, 255, 255), font=ft)
    pele.save(os.path.join(out, f"pele_{a.nome}.jpg"), quality=90)

    json.dump(med, open(os.path.join(out, f"medicoes_{a.nome}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    cols = ["quadro", "versao", "escala", "luma", "estourado_pct", "esmagado_pct", "branco_B_R",
            "pele_R_G", "pele_G_B", "camiseta_luma", "camiseta_detalhe"]
    print("\t".join(cols))
    for m in med:
        print("\t".join(str(m.get(c, "")) for c in cols))
    print(os.path.join(out, f"folha_{a.nome}.jpg"))
    print(os.path.join(out, f"pele_{a.nome}.jpg"))


if __name__ == "__main__":
    main()
