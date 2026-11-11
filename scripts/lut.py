# -*- coding: utf-8 -*-
"""Converte o look de cor do perfil numa LUT .cube (33 pontos, Rec.709 -> Rec.709).

Uso:
  py lut.py <perfil> <nome> [--intensidade 0.5] [--cadeia "<filtros ffmpeg>"]

  <perfil>        nome da pasta em <sistema>/perfis (ex.: eleva)
  <nome>          base do arquivo (ex.: eleva_fraca) -> <base>/kit/luts/<nome>_vNN.cube (nunca sobrescreve)
  --intensidade   0..1, mistura entre a imagem original e o look inteiro (padrão 1.0)
  --cadeia        cadeia de filtros; padrão: o bloco ``` de perfis/<perfil>/estilo-cor.md

Só entra o que é por pixel: `vignette` é descartada (vai em cor.vinheta_angulo, aplicada na montagem).
curves/colorbalance rodam no FFmpeg em rgb48; `hue=s=X` vira saturação Rec.709 no numpy
(mesma conta do FFmpeg: escala o croma em torno da luma).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
N = 33


def cadeia_do_perfil(perfil):
    txt = open(os.path.join(caminhos.perfil(perfil), "estilo-cor.md"), encoding="utf-8").read()
    m = re.search(r"```\s*\n(.*?)\n```", txt, re.S)
    if not m:
        sys.exit("estilo-cor.md sem bloco ``` com a cadeia de filtros")
    return m.group(1).strip()


def separar(cadeia):
    """-> (filtros para o ffmpeg, saturação)."""
    partes = cadeia.split(",")  # os valores do perfil não têm vírgula dentro das aspas
    ff, sat = [], 1.0
    for p in partes:
        p = p.strip()
        nome = p.split("=", 1)[0]
        if nome == "vignette":
            continue
        if nome == "hue":
            m = re.search(r"s=([\d.]+)", p)
            sat = float(m.group(1)) if m else 1.0
            continue
        ff.append(p)
    return ",".join(ff), sat


def identidade():
    v = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")  # ordem do .cube: R mais rápido
    return np.stack([r, g, b], -1).reshape(-1, 3)  # (N^3, 3)


def aplicar(rgb, filtros, sat):
    if filtros:
        img = rgb.reshape(N, N * N, 3)  # altura N, largura N*N
        h, w = img.shape[:2]
        with tempfile.TemporaryDirectory() as td:
            a, b = os.path.join(td, "in.raw"), os.path.join(td, "out.raw")
            np.round(img * 65535).astype("<u2").tofile(a)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le",
                            "-s", f"{w}x{h}", "-i", a, "-vf", filtros, "-f", "rawvideo",
                            "-pix_fmt", "rgb48le", b], check=True)
            rgb = np.fromfile(b, "<u2").astype(np.float64).reshape(-1, 3) / 65535
    if sat != 1.0:
        y = rgb @ np.array([0.2126, 0.7152, 0.0722])
        rgb = y[:, None] + sat * (rgb - y[:, None])
    return np.clip(rgb, 0, 1)


def proximo(nome):
    d = os.path.join(caminhos.KIT, "luts")
    os.makedirs(d, exist_ok=True)
    v = 1
    while os.path.exists(os.path.join(d, f"{nome}_v{v:02d}.cube")):
        v += 1
    return os.path.join(d, f"{nome}_v{v:02d}.cube")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("perfil")
    ap.add_argument("nome")
    ap.add_argument("--intensidade", type=float, default=1.0)
    ap.add_argument("--cadeia")
    a = ap.parse_args()
    cadeia = a.cadeia or cadeia_do_perfil(a.perfil)
    filtros, sat = separar(cadeia)
    ident = identidade()
    look = aplicar(ident.copy(), filtros, sat)
    out = np.clip(ident + a.intensidade * (look - ident), 0, 1)
    dest = proximo(a.nome)
    with open(dest, "w", encoding="ascii", newline="\n") as f:
        f.write(f'TITLE "{os.path.basename(dest)[:-5]}"\n')
        f.write(f"# perfil {a.perfil} - intensidade {a.intensidade:.2f}\n")
        f.write(f"# filtros: {filtros} - saturacao {sat}\n")
        f.write(f"LUT_3D_SIZE {N}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
        for r, g, b in out:
            f.write(f"{r:.6f} {g:.6f} {b:.6f}\n")
    print(dest)


if __name__ == "__main__":
    main()
