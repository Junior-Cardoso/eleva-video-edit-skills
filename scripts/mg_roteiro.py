# -*- coding: utf-8 -*-
"""Grava o roteiro no estado do vídeo e gera _CLAUDE/roteiro/roteiro_vNN.md (+ .json).

Uso:
  py -I mg_roteiro.py <pasta_do_video> <entrada.json>

entrada.json:
  {"recorte": "...", "cta": "...",
   "frases": [{"id": "f01", "texto": "legenda", "voz": "como a voz lê (opcional)",
               "palavra_chave": "...", "imagem": "sugestão em uma linha"}],
   "pronuncia": [{"tela": "onboarding", "voz": "onbórding"}],
   "observacoes": ["..."]}

- Versão nova a cada chamada (roteiro.versao + 1); nunca sobrescreve um roteiro_vNN.
- Ids fNN: estáveis entre versões; um id repetido ou fora do padrão é recusado.
- Contagem de palavras pelo texto da voz (ou da legenda); tempo a 2,5 palavras/s.
- Deixa a etapa roteiro em aguardando_aprovacao.
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime

PALAVRAS_POR_SEG = 2.5

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def agora():
    return datetime.now().isoformat(timespec="seconds")


def gravar_atomico(caminho, texto):
    d = os.path.dirname(caminho)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texto)
        os.replace(tmp, caminho)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def contar(texto):
    return len(re.findall(r"[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*", texto))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    pasta, entrada = sys.argv[1], sys.argv[2]
    est_path = os.path.join(pasta, "_CLAUDE", "projeto.json")
    with open(est_path, encoding="utf-8") as f:
        est = json.load(f)
    with open(entrada, encoding="utf-8") as f:
        rot = json.load(f)

    ids = [fr["id"] for fr in rot["frases"]]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"f\d{2}", i) for i in ids):
        sys.exit(f"Ids inválidos ou repetidos: {ids}")

    versao = int(est.get("roteiro", {}).get("versao", 0)) + 1
    d = os.path.join(pasta, "_CLAUDE", "roteiro")
    os.makedirs(d, exist_ok=True)
    md_path = os.path.join(d, f"roteiro_v{versao:02d}.md")
    js_path = os.path.join(d, f"roteiro_v{versao:02d}.json")
    if os.path.exists(md_path) or os.path.exists(js_path):
        sys.exit(f"{md_path} já existe; o estado está atrás dos arquivos. Confira antes.")

    total = 0
    for fr in rot["frases"]:
        fr["palavras"] = contar(fr.get("voz") or fr["texto"])
        total += fr["palavras"]
    seg = round(total / PALAVRAS_POR_SEG, 1)

    bloco = {"versao": versao, "atualizado_em": agora(), "recorte": rot.get("recorte", ""),
             "cta": rot.get("cta", ""), "frases": rot["frases"], "pronuncia": rot.get("pronuncia", []),
             "observacoes": rot.get("observacoes", []), "palavras": total, "segundos_estimados": seg,
             "arquivo": f"_CLAUDE/roteiro/roteiro_v{versao:02d}.md"}

    linhas = [f"# Roteiro v{versao:02d} — {est.get('projeto', '')}", "",
              f"- Recorte: {bloco['recorte']}", f"- CTA: {bloco['cta']}",
              f"- {total} palavras · ~{seg}s a {PALAVRAS_POR_SEG} palavras/s", ""]
    for fr in rot["frases"]:
        txt = fr["texto"]
        kw = fr.get("palavra_chave", "")
        if kw and kw in txt:
            txt = txt.replace(kw, f"**{kw}**", 1)
        linhas.append(f"**{fr['id']}** {txt}  ({fr['palavras']} pal.)")
        if fr.get("voz"):
            linhas.append(f"  - voz: {fr['voz']}")
        if fr.get("imagem"):
            linhas.append(f"  - imagem: {fr['imagem']}")
        linhas.append("")
    if bloco["pronuncia"]:
        linhas += ["## Pronúncia", "| Tela | Voz |", "|---|---|"]
        linhas += [f"| {p['tela']} | {p['voz']} |" for p in bloco["pronuncia"]]
        linhas.append("")
    if bloco["observacoes"]:
        linhas += ["## Observações"] + [f"- {o}" for o in bloco["observacoes"]] + [""]

    gravar_atomico(js_path, json.dumps(bloco, ensure_ascii=False, indent=2) + "\n")
    gravar_atomico(md_path, "\n".join(linhas))

    est["roteiro"] = bloco
    est.setdefault("etapas", {})["roteiro"] = "aguardando_aprovacao"
    est.setdefault("historico", []).append({"quando": agora(), "etapa": "roteiro",
                                            "status": f"aguardando_aprovacao (v{versao:02d})"})
    gravar_atomico(est_path, json.dumps(est, ensure_ascii=False, indent=2) + "\n")
    print(f"Roteiro v{versao:02d}: {len(ids)} frases, {total} palavras, ~{seg}s -> {md_path}")


if __name__ == "__main__":
    main()
