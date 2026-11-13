# -*- coding: utf-8 -*-
"""Caminhos da máquina, num lugar só. Todos os scripts importam daqui.

Lê `<sistema>/skills/editar/config.json`, gravado no primeiro uso (instalar.ps1 ou primeiro_uso.py):
  {"base": "D:/EDICAO", "perfil_padrao": "eleva"}
Tudo o mais deriva da pasta base:
  <base>/_sistema       este repositório (skills, scripts, remotion-base, kit-base, referências fixas, perfis)
  <base>/_ferramentas   .venv, remotion (projeto de render com node_modules), sons, cache de modelos
  <base>/kit            assets aprovados (base protegida + promovidos) e marca
  <base>/videos         um vídeo por pasta: AAAA-MM-DD_Nome/
Sem config: só funciona no layout padrão (repositório clonado em <base>/_sistema); fora dele, para e pede o
primeiro_uso.py configurar (nunca adivinha a base, para não escrever na pasta de outro fluxo).
"""
import json
import os
import sys

SISTEMA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(SISTEMA, "skills", "editar", "config.json")


def _ler():
    if os.path.exists(CONFIG):
        with open(CONFIG, encoding="utf-8-sig") as f:
            return json.load(f)
    return {}


_cfg = _ler()
if _cfg.get("base"):
    BASE = os.path.abspath(_cfg["base"])
elif os.path.basename(SISTEMA).lower() == "_sistema":
    BASE = os.path.dirname(SISTEMA)  # layout padrão: <base>/_sistema
else:
    sys.exit("Pasta base não configurada. Rode: py scripts/primeiro_uso.py configurar \"<pasta base>\" "
             "(o /editar faz isso no primeiro uso).")
PERFIL = _cfg.get("perfil_padrao", "eleva")
FERRAMENTAS = os.path.join(BASE, "_ferramentas")
KIT = os.path.join(BASE, "kit")
VIDEOS = os.path.join(BASE, "videos")
REMOTION = os.path.join(FERRAMENTAS, "remotion")
REMOTION_REELS = os.path.join(FERRAMENTAS, "remotion-reels")  # projeto de render vertical (/motion, /videomotion)
SONS = os.path.join(FERRAMENTAS, "sons")
PYTHON = os.path.join(FERRAMENTAS, ".venv", "Scripts" if os.name == "nt" else "bin",
                      "python.exe" if os.name == "nt" else "python")

REMOTION_BASE = os.path.join(SISTEMA, "remotion-base")
REMOTION_REELS_BASE = os.path.join(SISTEMA, "remotion-reels")
KIT_REELS = os.path.join(KIT, "reels")  # kit vertical (componentes mg-*: índice e amostras)
KIT_BASE = os.path.join(SISTEMA, "kit-base")
REFERENCIAS_FIXAS = os.path.join(SISTEMA, "referencias", "fixas")
PERFIS = os.path.join(SISTEMA, "perfis")
MODELOS = os.path.join(SISTEMA, "modelos")
LUTS = os.path.join(KIT, "luts")
YUNET = os.path.join(MODELOS, "face_detection_yunet_2023mar.onnx")


def perfil(nome=None):
    return os.path.join(PERFIS, nome or PERFIL)


def marca(nome=None):
    """Pasta da marca no kit da base (logo, vinheta, fechamento, marca.json)."""
    return os.path.join(KIT, "marca", nome or PERFIL)


def ffmpeg_caminho(p):
    """Caminho para dentro de um filtro do FFmpeg (lut3d=file=..., movie=...): barras normais e ':' escapado."""
    return os.path.abspath(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for k in ("SISTEMA", "BASE", "FERRAMENTAS", "KIT", "VIDEOS", "REMOTION", "REMOTION_REELS", "SONS", "PYTHON", "PERFIL"):
        print(f"{k:12} {globals()[k]}")
    print(f"{'config':12} {CONFIG if os.path.exists(CONFIG) else '(sem config: base = pasta acima do sistema)'}")
