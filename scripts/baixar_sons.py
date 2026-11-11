# -*- coding: utf-8 -*-
"""Biblioteca inicial de efeitos (Mixkit Free License: uso comercial, sem crédito) -> <base>/_ferramentas/sons/

Uso:
  python baixar_sons.py [--lista]      (--lista só mostra o que seria baixado: ~32 sons, ~15 MB)
Baixa em sons/_entrada/ (<categoria>__<id>__<nome>.wav|mp3) e roda o indexar_sons.py (padroniza em WAV 48 kHz,
tira o silêncio do começo e mede duração útil, pico, forma, brilho e loudness). Só rodar com o "sim" da pessoa.
Sons que faltarem depois: anotar em sons/faltando.md e buscar de novo só em fontes de licença clara.
"""
import os
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

LISTA = [
    ("whoosh", 1489, "air-woosh"), ("whoosh", 1492, "cinematic-whoosh-fast"), ("whoosh", 1490, "fast-whoosh-transition"),
    ("whoosh", 1464, "quick-swoosh-accent"), ("whoosh", 1461, "short-wind-swoosh"), ("whoosh", 168, "fast-air-sweep"),
    ("whoosh", 1493, "swirling-whoosh"), ("whoosh", 1486, "cinematic-tunnel-reverb-woosh"),
    ("pop", 3005, "explainer-light-pop"), ("pop", 2356, "dry-pop-up"), ("pop", 2358, "long-pop"), ("pop", 2364, "hard-pop-click"),
    ("clique", 2568, "cool-interface-click-tone"), ("clique", 2577, "interface-device-click"),
    ("clique", 1120, "modern-click-box-check"), ("clique", 1125, "typewriter-soft-click"),
    ("ui", 3124, "modern-technology-select"), ("ui", 2573, "interface-option-select"),
    ("riser", 790, "cinematic-trailer-riser"), ("riser", 1144, "short-space-stutter-riser"),
    ("impacto", 2902, "movie-impact-intro-presentation"), ("impacto", 772, "quick-zoom-impact"),
    ("impacto", 1143, "cinematic-whoosh-deep-impact"),
    ("grave", 2299, "short-bass-hit"), ("grave", 2303, "futuristic-bass-hit"),
    ("ding", 2867, "confirmation-tone"), ("ding", 1107, "page-forward-single-chime"),
    ("transicao", 3120, "technology-transition-slide"), ("transicao", 2638, "magic-transition-sweep"),
    ("transicao", 2608, "air-zoom-vacuum"),
]
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}.{ext}"


def baixar(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
        f.write(r.read())


def main(so_lista):
    ent = os.path.join(caminhos.SONS, "_entrada")
    if so_lista:
        for c, i, n in LISTA:
            print(f"{c:10} {i:5} {n}")
        print(f"{len(LISTA)} sons do Mixkit (~15 MB) -> {ent}")
        return
    os.makedirs(ent, exist_ok=True)
    falhas = []
    for c, i, n in LISTA:
        if any(os.path.exists(os.path.join(ent, f"{c}__{i}__{n}.{e}")) for e in ("wav", "mp3")):
            continue
        ok = False
        for ext in ("wav", "mp3"):
            try:
                baixar(URL.format(id=i, ext=ext), os.path.join(ent, f"{c}__{i}__{n}.{ext}"))
                ok = True
                break
            except Exception:
                continue
        if not ok:
            falhas.append(f"{c} {i} {n}")
    print(f"baixados em {ent}" + (f"; falharam: {falhas}" if falhas else ""))
    py = caminhos.PYTHON if os.path.exists(caminhos.PYTHON) else sys.executable
    subprocess.run([py, os.path.join(os.path.dirname(os.path.abspath(__file__)), "indexar_sons.py")], check=True)


if __name__ == "__main__":
    main("--lista" in sys.argv)
