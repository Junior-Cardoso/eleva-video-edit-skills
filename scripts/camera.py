# -*- coding: utf-8 -*-
"""Câmera do Drebes: base por corte + movimentos desenhados -> keyframes densos de Escala e Posição.

Uso:
  py camera.py <pasta do vídeo> <movimentos_vNN.json> [--gravar]

Entrada (_CLAUDE/camera/movimentos_vNN.json, escrito pelo Claude; tempos no tempo da SEQUÊNCIA):
  planos {aberto:100, medio:106, fechado:112}, punch (+%), segmentos {sNNN: {inicio: plano}} (exceções),
  movimentos [{id, tipo: abre|fecha|assenta|chegada|punch|aprox, t, dur, curva, para|delta, motivo}]
Também lê: cortes e motions do estado; _CLAUDE/camera/rostos.json (rosto.py).

Base automática (ofício §1–§2):
  - cada corte troca de plano pelo lugar onde a câmera DE FATO terminou o take anterior
    (terminou > 105% -> aberto; senão -> fechado). Primeiro segmento: aberto.
  - componente lateral na tela no começo do take (ou entrando nos 2,5 s iniciais) e a base pedir fechado
    -> 'medio', com o Drebes deslocado para longe do componente.
Posição sempre derivada da escala (rosto no centro na horizontal, olhos ~35% na vertical),
limitada pela margem: nunca mostra a borda. Camadas: base (planos/punch) + aprox (aproximação lenta), somadas.

Saída: _CLAUDE/camera/keyframes_vNN.json, _CLAUDE/camera/plano.md, avisos no terminal.
  --gravar -> bloco camera do estado (base, movimentos, eventos para o som, arquivos), sem mexer em intencoes.
Keyframe: when = frame relativo ao início do clipe na sequência (0 = 1º quadro visível), escala em %,
  posição em px do quadro (a montagem.py usa direto: escala e centro do quadro).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import tempo   # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CURVAS = {
    "none": lambda t: t,
    "power1.inOut": lambda t: -(math.cos(math.pi * t) - 1) / 2,
    "sine.inOut": lambda t: -(math.cos(math.pi * t) - 1) / 2,
    "sine.out": lambda t: math.sin(t * math.pi / 2),
    "power2.out": lambda t: 1 - (1 - t) ** 2,
    "power3.out": lambda t: 1 - (1 - t) ** 3,
    "power2.inOut": lambda t: 2 * t * t if t < .5 else 1 - (-2 * t + 2) ** 2 / 2,
    "power4.in": lambda t: t ** 4,
    "expo.out": lambda t: 1 if t >= 1 else 1 - 2 ** (-10 * t),
    "circ.out": lambda t: math.sqrt(1 - (t - 1) ** 2),
}
OLHOS_ALVO = 0.35
LIMIAR_FECHADO = 105.0
JANELA_ENTRADA_S = 2.5


def lado_comp(m):
    l = (m.get("lado") or "").lower()
    if "tela cheia" in l or "canto" in l:
        return None
    if "dois" in l or "os dois" in l:
        return "ambos"
    if "esq" in l:
        return "esq"
    if "dir" in l:
        return "dir"
    return None


def main(pasta, arq_mov, gravar=False):
    d = estado.ler(pasta)
    c = d["cortes"]
    fps = c["fps"]
    info = next(a for a in d["midia"]["arquivos"] if a["arquivo"] == os.path.basename(c["fonte"]))
    W, H = info["video"]["largura"], info["video"]["altura"]
    plan = json.load(open(arq_mov if os.path.isabs(arq_mov) else os.path.join(pasta, arq_mov), encoding="utf-8"))
    PL = plan["planos"]
    rostos = json.load(open(os.path.join(pasta, "_CLAUDE", "camera", "rostos.json"), encoding="utf-8"))
    comps = []
    for m in d["motions"]["itens"]:
        n = (m.get("render") or {}).get("frames") or (m["fim_f"] - m["ini_f"])
        comps.append({"id": m["id"], "ini": m["ini_f"], "fim": m["ini_f"] + n, "lado": lado_comp(m),
                      "cheia": "tela cheia" in (m.get("lado") or "")})
    avisos = []

    # segmentos na sequência
    segs, pos = [], 0
    for s in c["segmentos"]:
        n = s["out_f"] - s["in_f"]
        r = rostos.get(s["id"]) or {}
        segs.append({"id": s["id"], "a": pos, "b": pos + n, "in_f": s["in_f"], "rosto": r,
                     "vinheta": s.get("parte") in ("vinheta", "fechamento")})
        pos += n
    # rosto ausente -> vizinho
    for i, s in enumerate(segs):
        if not s["rosto"].get("n"):
            viz = next((segs[j]["rosto"] for j in (i - 1, i + 1) if 0 <= j < len(segs) and segs[j]["rosto"].get("n")), None)
            s["rosto"] = viz or {"cx": W / 2, "olhos_y": H * .3}
            if not s["vinheta"]:
                avisos.append(f"{s['id']}: sem rosto detectado, usei o do vizinho")

    movs = sorted(plan["movimentos"], key=lambda m: m["t"])
    for m in movs:
        m["f0"] = tempo.frame(m["t"], fps)
        m["n"] = max(1, tempo.frame(m["dur"], fps))

    def comps_em(f0, f1, so_laterais=True):
        return [x for x in comps if x["ini"] < f1 and x["fim"] > f0 and (x["lado"] or not so_laterais)]

    def plano_val(p):
        return float(PL[p]) if isinstance(p, str) else float(p)

    base_seg, quadros = [], []  # quadros: (escala, px, py) por frame da sequência
    fim_anterior = None
    eventos = []
    for i, s in enumerate(segs):
        a, b = s["a"], s["b"]
        exc = plan.get("segmentos", {}).get(s["id"], {})
        if i > 0 and segs[i - 1]["vinheta"]:
            fim_anterior = None  # a aula depois da vinheta começa aberta, como um primeiro segmento
        if exc.get("inicio"):
            inicio, motivo = exc["inicio"], exc.get("motivo", "exceção")
        elif fim_anterior is None:
            inicio, motivo = "aberto", "primeiro segmento"
        else:
            inicio = "aberto" if fim_anterior > LIMIAR_FECHADO else "fechado"
            motivo = f"take anterior terminou em {fim_anterior:.0f}%"
        ativos = comps_em(a, a + tempo.frame(JANELA_ENTRADA_S, fps))
        lados = {x["lado"] for x in ativos}
        vies = None
        if inicio == "fechado" and ativos and not exc.get("inicio"):
            inicio = "medio"
            motivo += f"; {'/'.join(x['id'] for x in ativos)} na tela -> médio"
        if inicio == "medio":
            vies = None if ("ambos" in lados or len(lados) > 1) else ("dir" if "esq" in lados else "esq" if "dir" in lados else None)
        base = [plano_val(inicio)] * (b - a)
        aprox = [0.0] * (b - a)
        for m in movs:
            if not (a <= m["f0"] < b):
                continue
            f0 = m["f0"] - a
            n = m["n"]
            if m["f0"] + n > b:
                avisos.append(f"{m['id']}: passa do corte ({s['id']}), cortado no fim do take")
                n = b - m["f0"]
            cur = CURVAS[m["curva"]]
            if m["tipo"] == "aprox":
                de, para = aprox[f0], aprox[f0] + float(m.get("delta", 4))
                arr = aprox
            else:
                de = base[f0]
                para = de + float(plan.get("punch", 10)) if m["tipo"] == "punch" else plano_val(m["para"])
                arr = base
            for k in range(f0, b - a):
                tt = min(1.0, (k - f0) / n) if n else 1.0
                arr[k] = de + (para - de) * cur(tt)
            m["seg"] = s["id"]
            m["de"], m["para_val"] = round(de, 2), round(para, 2)
            # conflitos com componentes
            na_tela = comps_em(m["f0"], m["f0"] + n)
            if m["tipo"] == "punch" and na_tela:
                avisos.append(f"{m['id']}: punch com componente na tela ({', '.join(x['id'] for x in na_tela)})")
            if m["tipo"] == "punch":
                eventos.append({"id": m["id"], "tipo": "punch", "frame": m["f0"] + n // 2, "forca": "media"})
            if m["tipo"] == "chegada":
                eventos.append({"id": m["id"], "tipo": "chegada rapida", "frame": m["f0"], "forca": "forte"})
        r = s["rosto"]
        for k in range(b - a):
            S = (base[k] + aprox[k]) / 100.0
            mx, my = (S - 1) * W / 2, (S - 1) * H / 2
            px = W / 2 - S * (r["cx"] - W / 2)
            if vies:
                px = W / 2 + (mx * 0.8 if vies == "dir" else -mx * 0.8)
            py = H * OLHOS_ALVO - S * (r["olhos_y"] - H / 2)
            px = min(W / 2 + mx, max(W / 2 - mx, px))
            py = min(H / 2 + my, max(H / 2 - my, py))
            quadros.append((round(S * 100, 3), round(px, 2), round(py, 2)))
        fim = quadros[-1][0]
        # componente lateral na tela com plano mais fechado que o médio
        for x in comps_em(a, b):
            for k in range(max(a, x["ini"]), min(b, x["fim"])):
                if quadros[k][0] > PL["medio"] + 0.5:
                    avisos.append(f"{s['id']}: {x['id']} na tela com câmera em {quadros[k][0]:.0f}% (seq {tempo.segundos(k, fps):.2f}s)")
                    break
        # troca no corte
        if i > 0:
            dif = abs(quadros[a][0] - quadros[a - 1][0])
            cheia = any(x["cheia"] and x["ini"] <= a < x["fim"] for x in comps)
            if dif < 5 and not cheia:
                avisos.append(f"corte {segs[i-1]['id']}->{s['id']}: mudança de só {dif:.1f}%")
        # salto no meio do take
        rapidos = [(m["f0"], m["f0"] + m["n"]) for m in movs if m["tipo"] == "chegada" and a <= m["f0"] < b]
        for k in range(a + 1, b):
            if any(r0 <= k <= r1 for r0, r1 in rapidos):
                continue  # chegada rápida (saída de tela cheia) é rápida de propósito
            if abs(quadros[k][0] - quadros[k - 1][0]) > 2.5:
                avisos.append(f"{s['id']}: salto de escala no frame {k} ({quadros[k-1][0]:.0f}->{quadros[k][0]:.0f}%)")
                break
        base_seg.append({"id": s["id"], "inicio": inicio, "motivo": motivo, "vies": vies,
                         "escala_ini": quadros[a][0], "escala_fim": fim})
        fim_anterior = fim

    # keyframes por segmento (só onde muda, mais o ponto de partida de cada mudança)
    kfs = {}
    for s in segs:
        a, b = s["a"], s["b"]
        idx = {a, b - 1}
        for k in range(a + 1, b):
            if quadros[k] != quadros[k - 1]:
                idx.update((k - 1, k))
        kfs[s["id"]] = [{"when": k - a, "escala": quadros[k][0], "x": quadros[k][1], "y": quadros[k][2]} for k in sorted(idx)]

    pasta_cam = os.path.join(pasta, "_CLAUDE", "camera")
    ver = plan.get("versao", 1)
    out = {"versao": ver, "fps": fps, "largura": W, "altura": H, "movimentos": os.path.basename(arq_mov),
           "base": base_seg, "segmentos": kfs}
    arq_kf = os.path.join(pasta_cam, f"keyframes_v{ver:02d}.json")
    json.dump(out, open(arq_kf, "w", encoding="utf-8"), ensure_ascii=False)

    # plano.md
    L = [f"# Câmera · plano v{ver:02d}", "", f"Planos: aberto {PL['aberto']}% · médio {PL['medio']}% · fechado {PL['fechado']}% · punch +{plan.get('punch', 10)}%", "",
         "## Base por corte", "", "| seg | seq | começa | motivo |", "|---|---|---|---|"]
    for bs, s in zip(base_seg, segs):
        v = f" (Drebes p/ {bs['vies']})" if bs["vies"] else ""
        L.append(f"| {bs['id']} | {tempo.segundos(s['a'], fps):.2f}–{tempo.segundos(s['b'], fps):.2f} | {bs['escala_ini']:.0f}%{v} | {bs['motivo']} |")
    L += ["", "## Movimentos", "", "| id | seg | tipo | seq | dur | curva | de → para | motivo |", "|---|---|---|---|---|---|---|---|"]
    for m in movs:
        L.append(f"| {m['id']} | {m.get('seg','?')} | {m['tipo']} | {m['t']:.2f} | {m['dur']}s | {m['curva']} | {m.get('de','?')} → {m.get('para_val','?')}{'%' if m['tipo']!='aprox' else ' (camada aprox)'} | {m.get('motivo','')} |")
    L += ["", "## Avisos", ""] + ([f"- {x}" for x in avisos] or ["- nenhum"])
    open(os.path.join(pasta_cam, "plano.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    dur_min = tempo.segundos(len(quadros), fps) / 60
    np_ = sum(1 for m in movs if m["tipo"] == "punch")
    print(f"{len(movs)} movimentos · {np_} punches ({np_ / dur_min:.1f}/min) · {sum(len(v) for v in kfs.values())} keyframes")
    print("avisos:" if avisos else "avisos: nenhum")
    for x in avisos:
        print("  -", x)
    print(f"keyframes: {arq_kf}")

    if gravar:
        d = estado.ler(pasta)
        cam = d.setdefault("camera", {})
        cam.update({"versao": ver, "versao_cortes": c.get("versao"), "atualizado": estado.agora(),
                    "movimentos_arquivo": f"_CLAUDE/camera/{os.path.basename(arq_mov)}",
                    "keyframes": f"_CLAUDE/camera/keyframes_v{ver:02d}.json", "plano": "_CLAUDE/camera/plano.md",
                    "base": base_seg,
                    "movimentos": [{k: m[k] for k in ("id", "tipo", "t", "dur", "curva", "seg", "de", "para_val", "motivo") if k in m} for m in movs],
                    "eventos_som": eventos, "avisos": avisos})
        estado.gravar(pasta, d)
        print("estado: bloco camera gravado")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    main(a[0], a[1], "--gravar" in a)
