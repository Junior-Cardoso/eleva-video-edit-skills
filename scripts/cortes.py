# -*- coding: utf-8 -*-
"""Etapa cortes: decisões por frase -> segmentos (bordas por energia + folga, em frames).

Uso:
  py cortes.py <pasta do vídeo> <decisoes.json>

decisoes.json (escrito pelo Claude, em _CLAUDE/cortes/):
  {"gancho": [[i_ini, i_fim, "f120-f121 frase que resume"], ...],  # opcional: vai para o começo, antes da vinheta
   "vinheta": true,                                             # padrão true: entra a vinheta do kit (se existir)
   "fechamento": true,                                          # padrão true: entra o encerramento do kit no fim
   "manter": [[i_ini, i_fim, "f001-f005 obs"], ...],      # a aula, na ordem gravada; índices de palavras, inclusive
   "marcadores": [{"tipo": "hesitação", "i": 89, "texto": "..."},   # "i" = palavra, ou "t" = segundos do bruto
                  ...]}

Estrutura da sequência: [gancho] -> [vinheta] -> aula -> [encerramento]. Cada segmento tem `parte`
(gancho | vinheta | aula | fechamento). Vinheta (vin01) e encerramento (fec01) são segmentos com `arquivo` próprio
(kit/marca/<perfil>/vinheta/ e fechamento/, *.mp4|mov), in_f/out_f no arquivo deles; sem arquivo no kit, não entram
e o estado marca `vinheta_faltando` / `fechamento_faltando`.
Decupagem (estado.decupagem): palavras fora de MANTER/GANCHO ou dentro de CORTAR nunca entram (aviso).

Regras (perfil estilo-cortes): pausa > pausa_max sai; respiro ~0,25 s nas pausas cortadas
(metade de cada lado); folga de ~2-3 frames junto de fala descartada.
Grava os blocos `cortes` e `marcadores` no estado (versão nova a cada rodada)
e um relatório em _CLAUDE/cortes/relatorio_vNN.txt.
"""
import json
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
import estado  # noqa: E402
import tempo   # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PAUSA_MAX = 0.55      # s: pausa maior que isso sai
RESPIRO = 0.25        # s: ar que fica onde uma pausa foi cortada (total, metade de cada lado)
FOLGA = 0.08          # s: junto de fala descartada
LIMIAR_DB = -35.0     # mesmo limiar do silencedetect da etapa preparar
JANELA = 0.01         # s


def carregar_energia(wav_path):
    with wave.open(wav_path, "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    hop = int(sr * JANELA)
    m = len(x) // hop
    rms = np.sqrt((x[: m * hop].reshape(m, hop) ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(rms)


def voz(db, t):
    i = int(t / JANELA)
    return 0 <= i < len(db) and db[i] >= LIMIAR_DB


def inicio_por_energia(db, t, lo, hi):
    """Volta enquanto há voz (não comer sílaba); se t está em silêncio, avança até a voz."""
    if voz(db, t):
        while t - JANELA > lo and voz(db, t - JANELA):
            t -= JANELA
        return t, t - JANELA <= lo  # colado = voz chega até o limite
    u = t
    while u < hi and not voz(db, u):
        u += JANELA
    return (u if u < hi else t), False


def fim_por_energia(db, t, lo, hi):
    if voz(db, t):
        while t + JANELA < hi and voz(db, t + JANELA):
            t += JANELA
        return t + JANELA, t + JANELA >= hi
    u = t
    while u > lo and not voz(db, u):
        u -= JANELA
    return (u + JANELA if u > lo else t), False


def main(pasta, arq_dec):
    d = estado.ler(pasta)
    fps = d["midia"]["arquivos"][[a["arquivo"] for a in d["midia"]["arquivos"]].index(
        os.path.basename(d["midia"]["principal"]))]["video"]["fps_txt"]
    prep = os.path.join(pasta, "_CLAUDE", "preparar")
    W = json.load(open(os.path.join(prep, "palavras.json"), encoding="utf-8"))["palavras"]
    frases = json.load(open(os.path.join(prep, "frases.json"), encoding="utf-8"))
    sil = json.load(open(os.path.join(prep, "silencios.json"), encoding="utf-8"))["silencios"]
    db = carregar_energia(os.path.join(prep, "audio.wav"))
    dur_bruto = len(db) * JANELA
    dec = json.load(open(arq_dec, encoding="utf-8"))

    avisos = []
    dcp = d.get("decupagem") or {}
    fica = [tuple(x) for x in (dcp.get("manter") or []) + (dcp.get("gancho") or [])]

    def permitido(i):
        if not fica:
            return True
        m = (W[i]["s"] + W[i]["e"]) / 2
        return any(a0 <= m <= b0 for a0, b0 in fica)

    def limpar(lista, nome):
        """Tira das faixas as palavras fora da decupagem (parte a faixa onde precisar)."""
        out, fora = [], []
        for a, b, *obs in lista:
            cur = None
            for i in range(a, b + 1):
                if permitido(i):
                    cur = [i, i, *obs] if cur is None else [cur[0], i, *obs]
                else:
                    if cur:
                        out.append(cur)
                        cur = None
                    fora.append(i)
            if cur:
                out.append(cur)
        grupos = []
        for i in fora:
            if grupos and i == grupos[-1][-1] + 1:
                grupos[-1].append(i)
            else:
                grupos.append([i])
        for g in grupos:
            avisos.append(f"{nome}: {len(g)} palavra(s) fora da decupagem saíram ({g[0]}–{g[-1]}: '{W[g[0]]['w']} … {W[g[-1]]['w']}')")
        return out

    # abertura e encerramento 16:9 só no vídeo aula; em motion/videomotion (Reels) e cortes ficam desligados por padrão
    aula = d.get("fluxo", "aula") == "aula"
    dec.setdefault("vinheta", aula)
    dec.setdefault("fechamento", aula)
    dec["manter"] = limpar(dec["manter"], "manter")
    dec["gancho"] = limpar(dec.get("gancho") or [], "gancho")
    mantidas = set()
    for a, b, *_ in dec["manter"] + dec["gancho"]:
        mantidas.update(range(a, b + 1))
    segs, auto_marc = [], []
    for parte in ("gancho", "aula"):
        lista = dec["gancho"] if parte == "gancho" else dec["manter"]
        if parte == "aula":
            segs += marca_seg(dec, fps, avisos, "vinheta")
        n0 = sum(1 for x in segs if x.get("parte") not in ("vinheta", "fechamento"))
        segs += construir(lista, parte, W, frases, sil, db, dur_bruto, fps, mantidas, n0, auto_marc)

    segs += marca_seg(dec, fps, avisos, "fechamento")

    # 3) marcadores (tempo do bruto)
    marcs = []
    for m in dec.get("marcadores", []) + auto_marc:
        t = W[m["i"]]["s"] if "i" in m else m["t"]
        marcs.append({"tipo": m["tipo"], "t": round(t, 3), "texto": m["texto"], "autor": "claude"})
    marcs.sort(key=lambda m: m["t"])
    for k, m in enumerate(marcs, 1):
        m["id"] = f"m{k:03d}"

    versao = ((d.get("cortes") or {}).get("versao") or 0) + 1
    dur_corte = sum(x["out_f"] - x["in_f"] for x in segs)
    d["cortes"] = {"versao": versao, "fonte": d["midia"]["principal"], "fps": fps,
                   "decisoes": os.path.relpath(arq_dec, pasta).replace("\\", "/"),
                   "duracao_bruto_s": round(dur_bruto, 2),
                   "duracao_corte_s": round(tempo.segundos(dur_corte, fps), 2),
                   "gancho": bool(dec["gancho"]),
                   "vinheta_faltando": bool(dec.get("vinheta", True)) and not any(x.get("parte") == "vinheta" for x in segs),
                   "fechamento_faltando": bool(dec.get("fechamento", True)) and not any(x.get("parte") == "fechamento" for x in segs),
                   "avisos": avisos,
                   "segmentos": segs}
    d["marcadores"] = {"versao_cortes": versao, "itens": marcs}
    estado.gravar(pasta, d)

    pasta_c = os.path.join(pasta, "_CLAUDE", "cortes")
    os.makedirs(pasta_c, exist_ok=True)
    rel = [f"Cortes v{versao:02d}: {len(segs)} segmentos, bruto {dur_bruto:.1f}s -> corte {tempo.segundos(dur_corte, fps):.1f}s", ""]
    for x in segs:
        rel.append(f"{x['id']} {x.get('parte', 'aula'):7} [{x['s']:7.2f}-{x['e']:7.2f}] {','.join(x['frases'])}  {x['texto']}")
    rel.append("")
    for m in marcs:
        rel.append(f"{m['id']} {m['t']:7.2f} {m['tipo']}: {m['texto']}")
    if avisos:
        rel += ["", "Avisos:"] + [f"- {v}" for v in avisos]
    p_rel = os.path.join(pasta_c, f"relatorio_v{versao:02d}.txt")
    open(p_rel, "w", encoding="utf-8").write("\n".join(rel) + "\n")
    print(rel[0])
    if d["cortes"]["vinheta_faltando"]:
        print("Vinheta: nenhum arquivo em kit/marca/<perfil>/vinheta/ (entra quando existir; rodar cortes de novo)")
    if d["cortes"]["fechamento_faltando"]:
        print("Encerramento: nenhum arquivo em kit/marca/<perfil>/fechamento/ (entra quando existir; rodar cortes de novo)")
    print(f"Marcadores: {len(marcs)}  ·  avisos: {len(avisos)}  ·  relatório: {p_rel}")


def marca_seg(dec, fps, avisos, parte):
    """Segmento com arquivo próprio da marca: parte = "vinheta" (vin01) ou "fechamento" (fec01)."""
    if not dec.get(parte, True):
        return []
    pv = os.path.join(caminhos.marca(), parte)
    arqs = sorted(f for f in os.listdir(pv) if f.lower().endswith((".mp4", ".mov", ".mkv", ".webm"))) if os.path.isdir(pv) else []
    if not arqs:
        return []
    arq = os.path.join(pv, arqs[0])
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    try:
        n = tempo.frame(float(r.stdout.strip()), fps)
    except ValueError:
        avisos.append(f"{parte} ilegível: {arq}")
        return []
    return [{"id": "vin01" if parte == "vinheta" else "fec01", "parte": parte, "arquivo": arq.replace("\\", "/"), "in_f": 0, "out_f": n,
             "s": 0.0, "e": round(tempo.segundos(n, fps), 3), "frases": [], "texto": ""}]


def construir(lista, parte, W, frases, sil, db, dur_bruto, fps, mantidas, n0, auto_marc):
    # 1) juntar faixas contíguas e cortar nas pausas longas
    pecas = []  # (s, e, tipo_borda_ini, tipo_borda_fim, lim_ini, lim_fim)
    for a, b, *obs in lista:
        s, e = W[a]["s"], W[b]["e"]
        # palavra final/inicial inflada pela transcrição: o silêncio manda
        for x in sil:
            if W[b]["s"] < x["s"] < e:
                e = x["s"]
            if s < x["e"] < W[a]["e"]:
                s = x["e"]
        # limites duros: fala descartada vizinha
        lim_ini = 0.0
        borda_ini = "pausa"
        if a > 0 and (a - 1) not in mantidas and W[a]["s"] - W[a - 1]["e"] < PAUSA_MAX:
            lim_ini = min(W[a - 1]["e"], s)
            borda_ini = "take"
        lim_fim = dur_bruto
        borda_fim = "pausa"
        if b + 1 < len(W) and (b + 1) not in mantidas and W[b + 1]["s"] - W[b]["e"] < PAUSA_MAX:
            lim_fim = max(W[b + 1]["s"], e)
            borda_fim = "take"
        cortes_internos = sorted((x for x in sil if x["dur"] > PAUSA_MAX and s < x["s"] < e), key=lambda x: x["s"])
        cur_s, cur_bi, cur_li = s, borda_ini, lim_ini
        for x in cortes_internos:
            pecas.append([cur_s, x["s"], cur_bi, "pausa", cur_li, x["e"]])
            cur_s, cur_bi, cur_li = max(x["e"], x["s"]), "pausa", x["s"]
        pecas.append([cur_s, e, cur_bi, borda_fim, cur_li, lim_fim])

    # 2) bordas por energia + folga/respiro, em frames
    segs = []
    prev_out = 0
    for n, (s, e, bi, bf, li, lf) in enumerate(pecas, 1):
        on, colado_i = inicio_por_energia(db, s, li, min(e, s + 0.15))
        off, colado_f = fim_por_energia(db, e, max(s, e - 0.3), lf)
        pad_i = RESPIRO / 2 if bi == "pausa" else FOLGA
        pad_f = RESPIRO / 2 if bf == "pausa" else FOLGA
        s2 = max(li + (0.02 if bi == "take" else 0.0), on - pad_i)
        e2 = min(lf - (0.02 if bf == "take" else 0.0), off + pad_f)
        f_in = max(tempo.frame(max(0.0, s2), fps), prev_out)
        f_out = tempo.frame(min(dur_bruto, e2), fps)
        if f_out <= f_in:
            continue
        prev_out = f_out
        sid = f"s{n0 + len(segs) + 1:03d}"
        idx = [w["i"] for w in W if w["i"] in mantidas and w["s"] >= s - 0.05 and w["s"] < e]
        fr_ids = sorted({f["id"] for f in frases if any(f["i_ini"] <= i <= f["i_fim"] for i in idx)})
        texto = " ".join(W[i]["w"] for i in idx)
        segs.append({"id": sid, "parte": parte, "in_f": f_in, "out_f": f_out,
                     "s": round(tempo.segundos(f_in, fps), 3), "e": round(tempo.segundos(f_out, fps), 3),
                     "frases": fr_ids, "texto": texto})
        if bi == "take" and colado_i:
            auto_marc.append({"tipo": "hesitação", "t": round(s, 3),
                              "texto": f"{sid}: voz colada na borda de entrada (fala descartada logo antes); conferir"})
        if bf == "take" and colado_f:
            auto_marc.append({"tipo": "hesitação", "t": round(e, 3),
                              "texto": f"{sid}: voz colada na borda de saída (fala descartada logo depois); conferir"})

    return segs


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
