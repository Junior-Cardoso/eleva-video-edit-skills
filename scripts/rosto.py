# -*- coding: utf-8 -*-
"""Rosto por segmento (YuNet do OpenCV) -> centro do zoom da câmera.

Uso:
  py rosto.py <pasta do vídeo> [--quadros 5] [--refazer]

Câmera fixa: basta olhar poucos quadros por segmento (espalhados no take) e tirar a mediana.
Grava o cache em _CLAUDE/camera/rostos.json (chave = id do segmento + in/out; só recalcula o que mudou):
  { "s001": {"in_f":..,"out_f":..,"cx":px,"olhos_y":px,"topo":px,"altura":px,"n":quadros com rosto} }
Pixels no quadro original (1920x1080). Modelo: <sistema>/modelos/face_detection_yunet_2023mar.onnx
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo   # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
MODELO = caminhos.YUNET


def quadro(arq, t, w, h):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", arq, "-frames:v", "1",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    if len(raw) < w * h * 3:
        return None
    return np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3)


def detectar(det, img):
    h, w = img.shape[:2]
    det.setInputSize((w, h))
    _, faces = det.detect(img)
    if faces is None or len(faces) == 0:
        return None
    f = max(faces, key=lambda r: r[2] * r[3])  # maior rosto
    x, y, fw, fh = f[:4]
    olho_d, olho_e = (f[4], f[5]), (f[6], f[7])
    return {"cx": float(x + fw / 2), "olhos_y": float((olho_d[1] + olho_e[1]) / 2),
            "topo": float(y), "altura": float(fh)}


def main(pasta, nq=5, refazer=False):
    d = estado.ler(pasta)
    c = d["cortes"]
    fps = c["fps"]
    arq = os.path.join(pasta, c["fonte"])
    info = next(a for a in d["midia"]["arquivos"] if a["arquivo"] == os.path.basename(c["fonte"]))
    w, h = info["video"]["largura"], info["video"]["altura"]
    saida = os.path.join(pasta, "_CLAUDE", "camera", "rostos.json")
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    cache = {} if refazer or not os.path.exists(saida) else json.load(open(saida, encoding="utf-8"))
    det = cv2.FaceDetectorYN.create(MODELO, "", (w, h), 0.7)
    for s in c["segmentos"]:
        if s.get("parte") in ("vinheta", "fechamento"):  # arquivo da marca, sem rosto: a câmera não age nele
            cache[s["id"]] = {"in_f": s["in_f"], "out_f": s["out_f"], "n": 0, "vinheta": True}
            continue
        k = cache.get(s["id"])
        if k and k["in_f"] == s["in_f"] and k["out_f"] == s["out_f"]:
            continue
        n = max(1, nq if (s["out_f"] - s["in_f"]) > 60 else 2)
        res = []
        for i in range(n):
            fr = s["in_f"] + (s["out_f"] - s["in_f"]) * (i + 0.5) / n
            img = quadro(arq, tempo.segundos(int(fr), fps), w, h)
            r = detectar(det, img) if img is not None else None
            if r:
                res.append(r)
        if not res:
            cache[s["id"]] = {"in_f": s["in_f"], "out_f": s["out_f"], "n": 0}
            print(f"  {s['id']}: sem rosto (usa o do vizinho)")
            continue
        med = {k2: round(float(np.median([r[k2] for r in res])), 1) for k2 in res[0]}
        cache[s["id"]] = {"in_f": s["in_f"], "out_f": s["out_f"], **med, "n": len(res)}
        print(f"  {s['id']}: centro x {med['cx']:.0f} · olhos y {med['olhos_y']:.0f} · topo {med['topo']:.0f} "
              f"· altura {med['altura']:.0f} ({len(res)}/{n})")
    json.dump(cache, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"cache: {saida}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    nq = int(a[a.index("--quadros") + 1]) if "--quadros" in a else 5
    main(a[0], nq, "--refazer" in a)
