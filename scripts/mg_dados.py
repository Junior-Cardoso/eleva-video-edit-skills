# -*- coding: utf-8 -*-
"""Gera o dados.json da composição Remotion de um vídeo de motion (fluxo mg-*), a partir do estado.

Uso:
  py mg_dados.py <pasta_do_video> [--saida <arquivo>]

Lê do estado: voz (arquivo de palavras), roteiro (texto e palavra-chave de cada frase) e cenas.
Escreve (padrão): <F>/remotion-reels/src/videos/<projeto>/dados.json

Tempo: o relógio é o áudio da voz aprovada. frame = round(segundos × 30), com arredondamento
"meio para cima" (igual ao Math.round do JavaScript). Uma função só: quadro().
Grafia da legenda: a do texto do roteiro (não a da pronúncia).
"""
import json
import math
import os
import re
import sys
import unicodedata

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import caminhos  # noqa: E402
REMOTION = caminhos.REMOTION_REELS

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def quadro(seg):
    """Segundos -> frame inteiro (meio para cima, como Math.round do JS)."""
    return int(math.floor(seg * FPS + 0.5))


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w@]", "", s)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    pasta = args[0]
    saida = None
    if "--saida" in args:
        saida = args[args.index("--saida") + 1]

    with open(os.path.join(pasta, "_CLAUDE", "projeto.json"), encoding="utf-8") as f:
        est = json.load(f)
    projeto = est["projeto"]
    voz, rot, cenas = est["voz"], est["roteiro"], est["cenas"]
    if cenas.get("base_voz_versao") != voz.get("versao"):
        sys.exit(f"Alerta: cenas feitas sobre a voz v{cenas.get('base_voz_versao')}, voz atual v{voz.get('versao')}. Refazer o plano antes.")

    with open(os.path.join(pasta, voz["palavras_arquivo"]), encoding="utf-8") as f:
        palavras = json.load(f)

    frases_rot = {fr["id"]: fr for fr in rot["frases"]}
    frases = []
    ordem = []
    for p in palavras:
        if p["frase"] not in ordem:
            ordem.append(p["frase"])
    for fid in ordem:
        ws = [p for p in palavras if p["frase"] == fid]
        fr = frases_rot[fid]
        texto = fr["texto"].split()
        if len(texto) != len(ws):
            print(f"Aviso {fid}: roteiro tem {len(texto)} palavras, voz tem {len(ws)}; uso a grafia da voz.")
            texto = [w["palavra"] for w in ws]
        # palavra-chave (pode ter mais de uma palavra): marca a sequência no texto
        chave = [norm(x) for x in fr.get("palavra_chave", "").split()]
        marcas = [False] * len(texto)
        tn = [norm(x) for x in texto]
        for i in range(len(tn) - len(chave) + 1):
            if chave and tn[i:i + len(chave)] == chave:
                for k in range(len(chave)):
                    marcas[i + k] = True
                break
        frases.append({
            "id": fid,
            "f0": quadro(ws[0]["inicio"]),
            "f1": quadro(ws[-1]["fim"]),
            "palavras": [{"w": texto[i], "f0": quadro(w["inicio"]), "f1": quadro(w["fim"]), "chave": marcas[i]}
                         for i, w in enumerate(ws)],
        })

    lista = []
    for c in cenas["itens"]:
        lista.append({
            "id": c["id"],
            "f0": quadro(c["ini"]),
            "f1": quadro(c["fim"]),
            "batidas": [{"palavra": b["palavra"], "f": quadro(b["t"]),"acao": b["acao"]}
                        for b in c.get("batidas", [])],
        })

    total = quadro(cenas["duracao_video"])
    dados = {
        "projeto": projeto,
        "fps": FPS,
        "largura": 1080,
        "altura": 1920,
        "frames": total,
        "voz": {"versao": voz["versao"], "arquivo": f"{projeto}/voz_v{voz['versao']:02d}.wav", "frames": quadro(voz["duracao"])},
        "base_cenas_versao": cenas["versao"],
        "frases": frases,
        "cenas": lista,
    }
    if not saida:
        saida = os.path.join(REMOTION, "src", "videos", projeto, "dados.json")
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"dados.json: {saida}")
    print(f"{len(frases)} frases, {sum(len(x['palavras']) for x in frases)} palavras, {len(lista)} cenas, {total} frames ({total / FPS:.2f}s)")


if __name__ == "__main__":
    main()
