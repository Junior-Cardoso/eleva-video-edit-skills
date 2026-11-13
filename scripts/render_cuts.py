# -*- coding: utf-8 -*-
"""Monta os cortes verticais (/editcuts): 1080×1920, pessoa enquadrada pelo rosto, legenda palavra por palavra, cor,
encerramento vertical. Sem componentes de motion. Prévia leve ou final.

Uso:
  python render_cuts.py <pasta do vídeo> <c01|c01,c03|todos> [--previa] [--quadros 3,12.5] [--sem-legenda] [--lufs -14]

- Enquadramento: recorte 9:16 do bruto centrado no rosto (YuNet, poucos quadros por segmento, cache em
  _CLAUDE/cuts/rostos.json); olhos a ~36% da altura. Nos jump cuts o recorte alterna aberto/fechado (1,00 ↔ 1,12) para
  disfarçar o pulo. `foco` do corte escolhe a pessoa num segmento (esq | dir | x em px do bruto).
- Cor: origem "projeto" usa cor.lut do vídeo aula; "bruto" usa cuts.lut (se aprovada); "mp4_editado" fica como veio.
- Legenda: composição Remotion `legenda-vertical` (alfa), com as frases de cuts.itens[].legenda.
- Som: voz com crossfade de 2 f nas junções + som do encerramento; loudnorm (final: 2 passadas, −14 LUFS).
Saídas: prévia -> _CLAUDE/previas/corte_<id>_vNN.mp4 (540×960) · final -> Renders/cortes/<id>_vNN.mp4 + <id>.srt.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
import estado  # noqa: E402
import montagem  # noqa: E402
import rosto  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

Z_FECHADO = 1.12
OLHOS = 0.36
NPX = "npx.cmd" if os.name == "nt" else "npx"


def srt(leg, fps, saida):
    def tc(f):
        ms = int(round(tempo.segundos(f, fps) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    L = []
    for k, fr in enumerate(leg, 1):
        L += [str(k), f"{tc(fr['f0'])} --> {tc(max(fr['f1'], fr['f0'] + 15))}", " ".join(p["w"] for p in fr["palavras"]), ""]
    open(saida, "w", encoding="utf-8").write("\n".join(L))


def rostos_cut(pasta, d, it, W, H, fps):
    cache_p = os.path.join(pasta, "_CLAUDE", "cuts", "rostos.json")
    cache = json.load(open(cache_p, encoding="utf-8")) if os.path.exists(cache_p) else {}
    arq = os.path.join(pasta, d["midia"]["principal"]) if not os.path.isabs(d["midia"]["principal"]) else d["midia"]["principal"]
    if not os.path.exists(arq):
        arq = os.path.join(pasta, "Brutos", os.path.basename(d["midia"]["principal"]))
    det = cv2.FaceDetectorYN.create(rosto.MODELO, "", (W, H), 0.7)
    for s in it["segmentos"]:
        if s.get("arquivo"):
            continue
        chave = f"{s['in_f']}-{s['out_f']}"
        if chave in cache:
            continue
        res = []
        for u in (0.2, 0.5, 0.8):
            img = rosto.quadro(arq, tempo.segundos(int(s["in_f"] + (s["out_f"] - s["in_f"]) * u), fps), W, H)
            r = rosto.detectar(det, img) if img is not None else None
            if r:
                res.append(r)
        cache[chave] = {"cx": float(np.median([r["cx"] for r in res])), "olhos_y": float(np.median([r["olhos_y"] for r in res])),
                        "n": len(res)} if res else {"n": 0}
    os.makedirs(os.path.dirname(cache_p), exist_ok=True)
    json.dump(cache, open(cache_p, "w", encoding="utf-8"), indent=1)
    return cache


def janela(cx, oy, z, W, H, foco=None):
    ch = H / z
    cw = ch * 9 / 16
    if foco == "esq":
        cx = W * 0.3
    elif foco == "dir":
        cx = W * 0.7
    elif isinstance(foco, (int, float)):
        cx = float(foco)
    x0 = min(max(0.0, cx - cw / 2), W - cw)
    y0 = min(max(0.0, oy - OLHOS * ch), H - ch)
    ev = lambda v: int(round(v / 2)) * 2  # noqa: E731
    return ev(cw), ev(ch), ev(x0), ev(y0)


def render_legenda(pasta, it, total, previa):
    pd = os.path.join(pasta, "_CLAUDE", "cuts", "legendas")
    os.makedirs(pd, exist_ok=True)
    props = {"dur": total, "frases": it["legenda"]}
    pp = os.path.join(pd, f"{it['id']}.json")
    json.dump(props, open(pp, "w", encoding="utf-8"), ensure_ascii=False)
    out = os.path.join(pd, f"{it['id']}{'_previa' if previa else ''}.mov")
    cmd = [NPX, "remotion", "render", "legenda-vertical", out, f"--props={pp}", "--log=error", "--concurrency=4",
           "--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"]
    if previa:
        cmd.append("--scale=0.5")
    r = subprocess.run(cmd, cwd=caminhos.REMOTION)
    if r.returncode != 0:
        r = subprocess.run(cmd + ["--gl=angle"], cwd=caminhos.REMOTION)
    if r.returncode != 0:
        sys.exit(f"{it['id']}: render da legenda falhou")
    return out


def cor_do_corte(d):
    c = d.get("cuts") or {}
    origem = c.get("origem", "bruto")
    if origem == "mp4_editado":
        return None
    if origem == "projeto":
        return montagem.filtro_cor(d)
    if c.get("lut"):
        return montagem.filtro_cor({"cor": {"lut": c["lut"], "vinheta_angulo": c.get("vinheta_angulo")}})
    return None


def main(pasta, ids, previa, quadros_t, com_legenda, lufs):
    d = estado.ler(pasta)
    c = d.get("cuts") or {}
    fps = c.get("fps") or d["cortes"]["fps"]
    info = next(a for a in d["midia"]["arquivos"] if a["arquivo"] == os.path.basename(d["midia"]["principal"]))
    W, H = info["video"]["largura"], info["video"]["altura"]
    fonte = os.path.join(pasta, "Brutos", os.path.basename(d["midia"]["principal"]))
    cor = cor_do_corte(d)
    w, h = (540, 960) if previa else (1080, 1920)
    alvo = c.get("itens", []) if ids == ["todos"] else [x for x in c.get("itens", []) if x["id"] in ids]
    for it in alvo:
        t0 = time.time()
        faces = rostos_cut(pasta, d, it, W, H, fps)
        segs, pos, k = [], 0, 0
        for s in it["segmentos"]:
            n = s["out_f"] - s["in_f"]
            x = {**s, "a": pos, "b": pos + n, "vinheta": bool(s.get("arquivo"))}
            if x["vinheta"]:
                r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                    "-of", "csv=p=0", s["arquivo"]], capture_output=True, text=True)
                x["tem_audio"] = bool(r.stdout.strip())
            else:
                fc = faces.get(f"{s['in_f']}-{s['out_f']}") or {}
                if not fc.get("n"):
                    viz = [faces.get(f"{y['in_f']}-{y['out_f']}") for y in it["segmentos"] if not y.get("arquivo")]
                    fc = next((v for v in viz if v and v.get("n")), {"cx": W / 2, "olhos_y": H * 0.32})
                z = 1.0 if k % 2 == 0 else Z_FECHADO
                x["crop"] = janela(fc["cx"], fc["olhos_y"], z, W, H, it.get("foco", {}).get(s["id"]))
                k += 1
            segs.append(x)
            pos += n
        total = pos
        leg = render_legenda(pasta, it, total, previa) if com_legenda and it.get("legenda") else None
        ctx = {"fps": fps, "fonte": fonte, "dur_file": info["video"]["frames"], "pasta": pasta, "sons": [], "segs": segs}
        tmp = tempfile.mkdtemp(prefix="cuts_")
        wav = os.path.join(tmp, "mix.wav")
        montagem.mix_audio(ctx, 0, total, False, wav, lufs=lufs, duas_passadas=not previa)

        def quadros_gen():
            leit_leg = montagem.Leitor(leg, w, h, 0, fps, alfa=True) if leg else None
            for s in segs:
                if s["vinheta"]:
                    cap = montagem.Leitor(s["arquivo"], w, h, s["in_f"], fps)
                else:
                    cw, ch, x0, y0 = s["crop"]
                    vf = (cor + "," if cor else "") + f"crop={cw}:{ch}:{x0}:{y0}"
                    cap = montagem.Leitor(fonte, w, h, s["in_f"], fps, vf=vf)
                for f in range(s["a"], s["b"]):
                    img = cap.ler()
                    if img is None:
                        img = np.zeros((h, w, 3), np.uint8)
                    q = leit_leg.ler() if leit_leg else None
                    if q is not None and not s["vinheta"]:
                        al = q[:, :, 3:4].astype(np.float32) / 255.0
                        if al.max() > 0:
                            img = (img.astype(np.float32) * (1 - al) + q[:, :, :3].astype(np.float32) * al + 0.5).clip(0, 255).astype(np.uint8)
                    yield np.ascontiguousarray(img)
                cap.fechar()
            if leit_leg:
                leit_leg.fechar()

        if previa:
            od = os.path.join(pasta, "_CLAUDE", "previas")
            saida = montagem.versao_livre(os.path.join(od, f"corte_{it['id']}"))
        else:
            od = os.path.join(pasta, "Renders", "cortes")
            saida = montagem.versao_livre(os.path.join(od, it["id"]))
        os.makedirs(od, exist_ok=True)
        alvos_q = sorted(tempo.frame(float(x), fps) for x in quadros_t)
        feitos = []

        def com_q(gen):
            for i, img in enumerate(gen):
                if i in alvos_q:
                    p = os.path.join(pasta, "_CLAUDE", "previas", "quadros", f"corte_{it['id']}_{i:05d}.png")
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    cv2.imwrite(p, img)
                    feitos.append(p)
                yield img

        n = montagem.codificar(com_q(quadros_gen()), w, h, fps, wav, saida, crf=30 if previa else 18,
                               preset="veryfast" if previa else "slow", audio_kbps=128 if previa else 320)
        try:
            os.remove(wav)
            os.rmdir(tmp)
        except OSError:
            pass
        d = estado.ler(pasta)
        x = next(y for y in d["cuts"]["itens"] if y["id"] == it["id"])
        rel = os.path.relpath(saida, pasta).replace("\\", "/")
        if previa:
            x["previa"] = rel
        else:
            srt_p = os.path.join(od, f"{it['id']}.srt")
            srt(it["legenda"], fps, srt_p)
            x["final"] = rel
            x["srt"] = os.path.relpath(srt_p, pasta).replace("\\", "/")
        estado.gravar(pasta, d)
        print(f"{it['id']}: {saida} ({n} quadros, {time.time() - t0:.0f}s)" + ("\n  " + "\n  ".join(feitos) if feitos else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)

    def opt(nome, dv=None):
        return a[a.index(nome) + 1] if nome in a else dv

    q = opt("--quadros", "")
    main(a[0], a[1].split(","), "--previa" in a, [x for x in q.split(",") if x], "--sem-legenda" not in a,
         float(opt("--lufs", -14.0)))
