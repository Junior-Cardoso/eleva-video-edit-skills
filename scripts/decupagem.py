# -*- coding: utf-8 -*-
"""Lê a decupagem do editor e grava no estado o que fica, o que sai e o gancho (tempo do bruto).

Uso:
  python decupagem.py <pasta do vídeo> <arquivo.txt>      (ou _CLAUDE/decupagem.txt, se omitido)
  python decupagem.py <pasta do vídeo> --limpar           (remove a decupagem do estado: transcreve tudo)

Formato (uma linha por trecho; maiúsculas ou minúsculas; '|' separa a observação):
  MANTER 00:02:10 - 00:14:35 | abertura e bloco 1
  CORTAR 00:05:02 - 00:05:40 | erro, regravou
  GANCHO 00:41:12 - 00:41:38 | frase que resume o vídeo
- Tudo o que não está em MANTER ou GANCHO sai do vídeo e nem é transcrito.
- CORTAR tira um pedaço de dentro de um MANTER (ou de um GANCHO).
- Só CORTAR, sem nenhum MANTER (a pessoa listou só o que sai): fica o bruto inteiro, menos os CORTAR.
- GANCHO vai para o começo do vídeo, antes da vinheta (pode repetir um trecho que também está em MANTER).
- Tempos: hh:mm:ss, mm:ss (minutos podem passar de 59: 75:30) ou com fração (00:02:10.5).
  Fim do trecho pode ser "fim" (até o final do bruto). Separador: "-", "–", "a" ou "até".
- Linhas que começam com # e linhas vazias são ignoradas.
- "fim" e "só CORTAR" precisam da duração do bruto (rode inventario.py antes).
O Claude converte o que a pessoa escrever solto ("de 2:10 até 14:35 fica") para este formato antes de rodar.

Grava `decupagem` no estado: itens (d01…), `transcrever` (MANTER ∪ GANCHO − CORTAR, unidos), `gancho`,
`cortar`, totais; e `_CLAUDE/preparar/decupagem.md` (tabela para a pessoa confirmar).
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TIPOS = {"MANTER": "manter", "FICA": "manter", "CORTAR": "cortar", "SAI": "cortar", "GANCHO": "gancho", "HOOK": "gancho"}
TC = r"\d{1,3}(?::\d{1,2}){1,2}(?:[.,]\d+)?"
FIM = r"fim|final|end"
LINHA = re.compile(rf"^\s*(\w+)\s+({TC})\s*(?:-|–|—|a|até|ate)\s*({TC}|{FIM})\s*(?:\|\s*(.*))?$", re.I)


def seg(tc):
    p = [float(x) for x in tc.replace(",", ".").split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def tc(s):
    h, r = divmod(max(0.0, s), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:05.2f}"


def unir(faixas):
    out = []
    for a, b in sorted(faixas):
        if out and a <= out[-1][1] + 0.05:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def subtrair(faixas, tirar):
    out = []
    for a, b in faixas:
        pedacos = [[a, b]]
        for c, d in tirar:
            novos = []
            for x, y in pedacos:
                if d <= x or c >= y:
                    novos.append([x, y])
                else:
                    if c > x:
                        novos.append([x, c])
                    if d < y:
                        novos.append([d, y])
            pedacos = novos
        out += [p for p in pedacos if p[1] - p[0] >= 0.3]
    return out


def duracao_bruto(pasta, d):
    m = d.get("midia") or {}
    for a in m.get("arquivos", []):
        if a.get("arquivo") == os.path.basename(m.get("principal", "") or ""):
            if a.get("duracao_s"):
                return float(a["duracao_s"])
    p = m.get("principal")
    if p:
        arq = p if os.path.isabs(p) else os.path.join(pasta, "Brutos", os.path.basename(p))
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                           capture_output=True, text=True)
        try:
            return float(r.stdout.strip())
        except ValueError:
            pass
    return None


def main(a):
    if not a:
        sys.exit(__doc__)
    pasta = a[0]
    d = estado.ler(pasta)
    if "--limpar" in a:
        d.pop("decupagem", None)
        estado.gravar(pasta, d)
        print("Decupagem removida: a transcrição vai cobrir o bruto inteiro.")
        return
    arq = a[1] if len(a) > 1 else os.path.join(pasta, "_CLAUDE", "decupagem.txt")
    if not os.path.exists(arq):
        sys.exit(f"Não achei {arq}.")
    dur = duracao_bruto(pasta, d)
    itens, erros = [], []
    for n, l in enumerate(open(arq, encoding="utf-8-sig").read().splitlines(), 1):
        if not l.strip() or l.strip().startswith("#"):
            continue
        m = LINHA.match(l)
        if not m or m.group(1).upper() not in TIPOS:
            erros.append(f"linha {n}: não entendi \"{l.strip()}\"")
            continue
        if re.fullmatch(FIM, m.group(3), re.I):
            if not dur:
                erros.append(f"linha {n}: \"fim\" precisa da duração do bruto (rode inventario.py antes)")
                continue
            ini, fim = seg(m.group(2)), dur
        else:
            ini, fim = seg(m.group(2)), seg(m.group(3))
        if fim <= ini:
            erros.append(f"linha {n}: fim antes do início ({m.group(2)} - {m.group(3)})")
            continue
        itens.append({"id": f"d{len(itens) + 1:02d}", "tipo": TIPOS[m.group(1).upper()], "ini": round(ini, 3),
                      "fim": round(fim, 3), "nota": (m.group(4) or "").strip(), "linha": n})
    if erros:
        sys.exit("DECUPAGEM COM ERRO (nada foi gravado):\n  " + "\n  ".join(erros))
    avisos = []
    if dur:
        for x in itens:
            if x["ini"] >= dur:
                sys.exit(f"DECUPAGEM COM ERRO (nada foi gravado):\n  linha {x['linha']}: começa em {tc(x['ini'])}, "
                         f"depois do fim do bruto ({tc(dur)})")
            if x["fim"] > dur + 0.5:
                avisos.append(f"{x['id']} termina em {tc(x['fim'])}, depois do fim do bruto ({tc(dur)}): cortado no fim")
                x["fim"] = round(dur, 3)
    manter = unir([[x["ini"], x["fim"]] for x in itens if x["tipo"] == "manter"])
    gancho = [[x["ini"], x["fim"]] for x in itens if x["tipo"] == "gancho"]
    cortar = unir([[x["ini"], x["fim"]] for x in itens if x["tipo"] == "cortar"])
    so_cortar = False
    if not manter:
        if not cortar:
            sys.exit("A decupagem não tem nenhum MANTER nem CORTAR: nada a aplicar.")
        if not dur:
            sys.exit("Só CORTAR (sem MANTER) precisa da duração do bruto: rode inventario.py antes.")
        manter, so_cortar = [[0.0, round(dur, 3)]], True
        avisos.append("sem MANTER: fica o bruto inteiro, menos os CORTAR")
    for x in itens:
        if x["tipo"] == "cortar" and not any(a0 <= x["ini"] and x["fim"] <= b0 for a0, b0 in manter + gancho):
            avisos.append(f"{x['id']} (CORTAR) não está dentro de um MANTER/GANCHO: não muda nada")
    if len(gancho) > 3:
        avisos.append(f"{len(gancho)} trechos de GANCHO: o comum é 1 a 3")
    transcrever = unir(subtrair(manter, cortar) + subtrair(gancho, cortar))
    total_m = sum(b - a for a, b in subtrair(manter, cortar))
    total_g = sum(b - a for a, b in subtrair(gancho, cortar))
    d = estado.ler(pasta)
    d["decupagem"] = {"arquivo": os.path.relpath(arq, pasta).replace("\\", "/"), "itens": itens,
                      "manter": subtrair(manter, cortar), "gancho": subtrair(gancho, cortar), "cortar": cortar,
                      "transcrever": transcrever, "total_manter_s": round(total_m, 1), "total_gancho_s": round(total_g, 1),
                      "bruto_s": dur, "so_cortar": so_cortar, "avisos": avisos, "atualizado": estado.agora()}
    estado.gravar(pasta, d)
    total_t = sum(b - a for a, b in transcrever)
    poupa = f" (deixa de transcrever {tc(dur - total_t)}, {100 * (1 - total_t / dur):.0f}% do bruto)" if dur and dur > total_t else ""
    md = ["# Decupagem", "", f"Bruto: {tc(dur) if dur else '?'} · fica: {tc(total_m)} · gancho: {tc(total_g)} · "
          f"vai ser transcrito: {tc(total_t)}{poupa}", "",
          "| id | tipo | início | fim | duração | observação |", "|---|---|---|---|---|---|"]
    for x in itens:
        md.append(f"| {x['id']} | {x['tipo'].upper()} | {tc(x['ini'])} | {tc(x['fim'])} | {x['fim'] - x['ini']:.1f} s | {x['nota']} |")
    if avisos:
        md += ["", "## Avisos", *[f"- {v}" for v in avisos]]
    os.makedirs(os.path.join(pasta, "_CLAUDE", "preparar"), exist_ok=True)
    open(os.path.join(pasta, "_CLAUDE", "preparar", "decupagem.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1:])
