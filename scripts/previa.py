# -*- coding: utf-8 -*-
"""Prévia leve da sequência para revisar no chat (baixa qualidade, rápida, sempre com o que já foi aprovado).

Uso:
  python previa.py <pasta do vídeo> [--de 0 --ate 60] [--largura 960] [--sem-rotulo] [--sem-sfx]
                   [--etapa cortes|motion|camera|cor|sfx|final] [--quadros 0:12.5,1:03] [--so-quadros]

Monta tudo o que existe no estado (corte, cor, câmera, componentes, fixos, efeitos), igual ao render final,
mas pequeno (960×540, CRF 30, áudio normalizado numa passada). Rótulo no canto: tempo · segmento ·
componentes e sons ativos, para a pessoa pedir ajustes pelo id.
--quadros: também tira PNGs nesses tempos da sequência (para mostrar no chat); --so-quadros: só os PNGs.
--sobre <still.png>: com --so-quadros, compõe um still do Remotion (com alfa) sobre o quadro (conferir antes do render).
Saída: _CLAUDE/previas/previa_<etapa>_<de>-<ate>_vNN.mp4 (nunca sobrescreve) e _CLAUDE/previas/quadros/.
Tempos --de/--ate no tempo da SEQUÊNCIA (s). Trechos curtos (1–3 min) renderizam em poucos minutos.
"""
import os
import subprocess
import sys
import tempfile
import time

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montagem  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def tc_seg(txt):
    p = [float(x) for x in str(txt).split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else (p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0])


def main(pasta, de, ate, largura, rotulo, com_sfx, etapa, quadros_t, so_quadros, sobre=None):
    t0 = time.time()
    ctx = montagem.carregar(pasta)
    fps, W, H, total = ctx["fps"], ctx["W"], ctx["H"], ctx["total"]
    w = largura
    h = int(round(H * w / W / 2)) * 2
    f_de = tempo.frame(de or 0, fps)
    f_ate = min(total, tempo.frame(ate, fps)) if ate else total
    pd = os.path.join(pasta, "_CLAUDE", "previas")
    os.makedirs(os.path.join(pd, "quadros"), exist_ok=True)

    def rot(img, f, s):
        t = tempo.segundos(f, fps)
        txt = f"{int(t // 60)}:{t % 60:05.2f}  {s['id']}" + ("" if s.get("parte") in (None, "aula") else f" {s['parte']}")
        on = [x["id"] for x in ctx["comps"] if x["a"] <= f < x["b"] and not x.get("fixo")]
        if on:
            txt += "  [" + " ".join(on) + "]"
        soa = [x["id"] for x in ctx["sons"] if com_sfx and x["ini_f"] <= f < x["ini_f"] + max(9, x["out_f"] - x["in_f"])]
        if soa:
            txt += "  " + " ".join(soa)
        cv2.rectangle(img, (0, h - 26), (min(w, 12 + 9 * len(txt)), h), (0, 0, 0), -1)
        cv2.putText(img, txt, (6, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        return img

    alvos = sorted(tempo.frame(tc_seg(x), fps) for x in quadros_t) if quadros_t else []
    feitos = []

    def com_quadros(gen):
        for i, img in enumerate(gen):
            f = f_de + i
            if f in alvos:
                p = os.path.join(pd, "quadros", f"{etapa}_{f:06d}.png")
                cv2.imwrite(p, img)
                feitos.append(p)
            yield img

    if so_quadros:
        for f in alvos:
            for img in montagem.quadros(ctx, f, f + 1, w * 2, h * 2, rotulo=None):
                if sobre:
                    s = cv2.imread(sobre, cv2.IMREAD_UNCHANGED)
                    s = cv2.resize(s, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)
                    if s.shape[2] == 4:
                        al = s[:, :, 3:4].astype("float32") / 255.0
                        img = (img.astype("float32") * (1 - al) + s[:, :, :3].astype("float32") * al).clip(0, 255).astype("uint8")
                p = os.path.join(pd, "quadros", f"{etapa}_{f:06d}{'_sobre' if sobre else ''}.png")
                cv2.imwrite(p, img)
                feitos.append(p)
        print("quadros:\n  " + "\n  ".join(feitos))
        return

    base = os.path.join(pd, f"previa_{etapa}_{int(f_de / 30)}-{int(f_ate / 30)}")
    saida = montagem.versao_livre(base)
    tmp = tempfile.mkdtemp(prefix="previa_")
    wav = os.path.join(tmp, "mix.wav")
    montagem.mix_audio(ctx, f_de, f_ate, com_sfx, wav, duas_passadas=False)
    gen = montagem.quadros(ctx, f_de, f_ate, w, h, rotulo=rot if rotulo else None, interp_cv=cv2.INTER_LINEAR)
    n = montagem.codificar(com_quadros(gen), w, h, fps, wav, saida, crf=30, preset="veryfast", audio_kbps=128)
    try:
        os.remove(wav)
        os.rmdir(tmp)
    except OSError:
        pass
    print(f"prévia: {saida} ({n} quadros, {time.time() - t0:.0f}s)")
    if feitos:
        print("quadros:\n  " + "\n  ".join(feitos))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)

    def opt(n, dv=None, tp=float):
        return tp(a[a.index(n) + 1]) if n in a else dv

    q = opt("--quadros", "", str)
    main(a[0], tc_seg(opt("--de", "0", str)), tc_seg(opt("--ate", "0", str)) or None, opt("--largura", 960, int),
         "--sem-rotulo" not in a, "--sem-sfx" not in a, opt("--etapa", "previa", str),
         [x for x in q.split(",") if x], "--so-quadros" in a, opt("--sobre", None, str))
