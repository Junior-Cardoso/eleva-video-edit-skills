# -*- coding: utf-8 -*-
"""Render final do vídeo, só com FFmpeg e os dados do estado (sem programa de edição).

Uso:
  python render_final.py <pasta do vídeo> [--de 44 --ate 62] [--crf 16] [--preset slow] [--lufs -14] [--sem-sfx]

Monta o mesmo que a prévia (montagem.py), em qualidade cheia:
  gancho -> vinheta -> aula; cor aplicada na hora (LUT, sem cópia do bruto); câmera com interpolação cúbica;
  componentes com alfa e vidro desfocado de verdade; telas cheias e vídeos de apoio; logo e rodapé (fixos);
  voz com crossfade de 2 frames; efeitos; loudnorm em 2 passadas (−14 LUFS, −1 dBTP).
Saída: Renders/final/<projeto>_final_vNN.mp4 (H.264 High, yuv420p, CRF 16, AAC 320k, faststart);
       com --de/--ate: Renders/final/teste_final_<de>-<ate>_vNN.mp4. Nunca sobrescreve.
Ajuste depois do final: refazer só o que mudou e mostrar prévias curtas; o final novo sai como _v02.
~8 quadros/s em 1080p numa máquina comum: rodar em segundo plano.
"""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import montagem  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main(pasta, de, ate, crf, preset, lufs, com_sfx):
    t0 = time.time()
    ctx = montagem.carregar(pasta)
    fps, W, H, total = ctx["fps"], ctx["W"], ctx["H"], ctx["total"]
    f_de = tempo.frame(de or 0, fps)
    f_ate = min(total, tempo.frame(ate, fps)) if ate else total
    pd = os.path.join(pasta, "Renders", "final")
    os.makedirs(pd, exist_ok=True)
    if de or ate:
        saida = montagem.versao_livre(os.path.join(pd, f"teste_final_{int(de or 0)}-{int(ate or total / 30)}"))
    else:
        saida = montagem.versao_livre(os.path.join(pd, f"{ctx['d']['projeto']}_final"))
    if not ctx["cor"]:
        print("AVISO: sem cor aprovada (bloco cor.lut vazio): sai sem LUT.", flush=True)

    tmp = tempfile.mkdtemp(prefix="render_final_")
    wav = os.path.join(tmp, "mix.wav")
    me = montagem.mix_audio(ctx, f_de, f_ate, com_sfx, wav, lufs=lufs)
    print(f"áudio: entrada {me['input_i']} LUFS / {me['input_tp']} dBTP -> alvo {lufs} LUFS ({time.time() - t0:.0f}s)", flush=True)

    feitos = [0]

    def progresso(s):
        feitos[0] = min(s["b"], f_ate) - f_de
        print(f"  {s['id']} ok · {feitos[0]}/{f_ate - f_de} quadros · {time.time() - t0:.0f}s", flush=True)

    gen = montagem.quadros(ctx, f_de, f_ate, W, H, ao_segmento=progresso)
    n = montagem.codificar(gen, W, H, fps, wav, saida, crf=crf, preset=preset)
    try:
        os.remove(wav)
        os.rmdir(tmp)
    except OSError:
        pass
    if n != f_ate - f_de:
        print(f"AVISO: {n} quadros gerados, esperava {f_ate - f_de}.")
    if not (de or ate):
        d = estado.ler(pasta)
        fin = d.get("final") or {}
        fin.setdefault("versoes", []).append({"arquivo": os.path.relpath(saida, pasta).replace("\\", "/"),
                                              "quadros": n, "lufs": lufs, "quando": estado.agora(),
                                              "base_cortes_versao": d["cortes"].get("versao")})
        fin["atual"] = fin["versoes"][-1]["arquivo"]
        fin["base_cortes_versao"] = d["cortes"].get("versao")
        d["final"] = fin
        estado.gravar(pasta, d)
    print(f"final: {saida} ({n} quadros, {time.time() - t0:.0f}s)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)

    def opt(n, dv=None, tp=float):
        return tp(a[a.index(n) + 1]) if n in a else dv

    main(a[0], opt("--de"), opt("--ate"), opt("--crf", 16, int), opt("--preset", "slow", str), opt("--lufs", -14.0),
         "--sem-sfx" not in a)
