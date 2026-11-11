# -*- coding: utf-8 -*-
"""Montagem da sequência (base comum da prévia e do render final). Não é chamado direto.

O que monta, a partir do estado do vídeo:
  V1  corte (gancho -> vinheta -> aula), com a COR aplicada na hora (LUT .cube + vinheta do perfil, sem cópia
      do bruto) e a CÂMERA (camera.keyframes); a vinheta da marca entra com o arquivo dela, sem cor nem câmera
  V2  componentes com alfa (motions.itens[].render). Debaixo do vidro, o fundo é desfocado de verdade
      (máscara = alfa do componente), como o backdrop-filter do Radar; `render.vidro: false` desliga
  V3  telas cheias (componente ou vídeo de apoio opaco, `render.opaco: true`, que substitui o quadro)
  A   voz do bruto com crossfade de 2 frames nas junções, áudio da vinheta, efeitos (sfx.itens)
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402
import estado  # noqa: E402
import tempo  # noqa: E402

LIMIAR_VIDRO = 0.35      # alfa acima disso = área do vidro (sombra suave fica de fora)
DESFOQUE_VIDRO = 24      # px em 1920 de largura (o blur(24px) do Radar)


class Leitor:
    """Lê quadros crus de um arquivo via ffmpeg, já no tamanho pedido, com filtro extra opcional (cor)."""

    def __init__(self, arq, w, h, inicio_f, fps, alfa=False, vf=None):
        self.n = w * h * (4 if alfa else 3)
        self.shape = (h, w, 4 if alfa else 3)
        t = tempo.segundos(inicio_f, fps)
        filtros = ([vf] if vf else []) + [f"scale={w}:{h}:flags=bicubic"]
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", arq, "-vf", ",".join(filtros),
               "-f", "rawvideo", "-pix_fmt", "bgra" if alfa else "bgr24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=self.n * 4)

    def ler(self):
        b = self.p.stdout.read(self.n)
        return None if len(b) < self.n else np.frombuffer(b, np.uint8).reshape(self.shape)

    def fechar(self):
        try:
            self.p.stdout.close()
            self.p.kill()
        except Exception:
            pass


def interp(kfs, w):
    """Escala/posição no frame w (relativo ao clipe), linear entre keyframes densos."""
    if w <= kfs[0]["when"]:
        k = kfs[0]
        return k["escala"], k["x"], k["y"]
    for a, b in zip(kfs, kfs[1:]):
        if a["when"] <= w <= b["when"]:
            u = (w - a["when"]) / max(1, b["when"] - a["when"])
            return tuple(a[c] + (b[c] - a[c]) * u for c in ("escala", "x", "y"))
    k = kfs[-1]
    return k["escala"], k["x"], k["y"]


def filtro_cor(d):
    """Cadeia do FFmpeg que aplica a cor aprovada na hora. None se a etapa cor não rodou."""
    cor = d.get("cor") or {}
    lut = cor.get("lut")
    if not lut:
        return None
    if not os.path.isabs(lut):
        cand = [os.path.join(caminhos.KIT, lut), os.path.join(caminhos.LUTS, os.path.basename(lut))]
        lut = next((c for c in cand if os.path.exists(c)), cand[0])
    if not os.path.exists(lut):
        print(f"AVISO: LUT {lut} não existe; sem cor.", flush=True)
        return None
    cadeia = ("scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrp16le,"
              f"lut3d=file='{caminhos.ffmpeg_caminho(lut)}':interp=tetrahedral")
    vin = cor.get("vinheta_angulo")  # ex.: "PI/7"; vazio = sem vinheta
    if vin:
        cadeia += f",vignette=angle={vin}"
    return cadeia + ",format=gbrp"


def carregar(pasta):
    d = estado.ler(pasta)
    c = d["cortes"]
    fps = c["fps"]
    info = next(a for a in d["midia"]["arquivos"] if a["arquivo"] == os.path.basename(c["fonte"]))
    W, H = info["video"]["largura"], info["video"]["altura"]
    segs, pos = [], 0
    for s in c["segmentos"]:
        n = s["out_f"] - s["in_f"]
        x = {**s, "a": pos, "b": pos + n, "vinheta": s.get("parte") in ("vinheta", "fechamento")}
        if x["vinheta"]:
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", s["arquivo"]], capture_output=True, text=True)
            x["tem_audio"] = bool(r.stdout.strip())
        segs.append(x)
        pos += n
    kf = None
    cam = d.get("camera") or {}
    if cam.get("keyframes") and os.path.exists(os.path.join(pasta, cam["keyframes"])):
        kf = json.load(open(os.path.join(pasta, cam["keyframes"]), encoding="utf-8"))
    comps = []
    for m in (d.get("motions") or {}).get("itens", []):
        r = m.get("render")
        if r and r.get("arquivo"):
            arq = r["arquivo"] if os.path.isabs(r["arquivo"]) else os.path.join(pasta, r["arquivo"])
            comps.append({"id": m["id"], "a": m["ini_f"], "b": m["ini_f"] + r["frames"], "v3": r.get("trilha") == "V3",
                          "opaco": bool(r.get("opaco")), "vidro": r.get("vidro", True) and r.get("trilha") != "V3",
                          "arq": arq})
    fx = (d.get("fixos") or {}).get("render")  # logo + rodapé: um render com alfa da duração da sequência
    if fx and fx.get("arquivo"):
        arq = fx["arquivo"] if os.path.isabs(fx["arquivo"]) else os.path.join(pasta, fx["arquivo"])
        comps.append({"id": "fixos", "a": fx.get("ini_f", 0), "b": fx.get("ini_f", 0) + fx["frames"], "v3": False,
                      "opaco": False, "vidro": False, "arq": arq, "fixo": True})
    comps.sort(key=lambda q: (q["v3"], q.get("fixo", False), q["a"]))
    return {"d": d, "pasta": pasta, "fps": fps, "W": W, "H": H, "fonte": os.path.join(pasta, c["fonte"]),
            "dur_file": info["video"]["frames"], "segs": segs, "total": pos, "kf": kf, "comps": comps,
            "cor": filtro_cor(d), "sons": (d.get("sfx") or {}).get("itens", [])}


# ---------------- áudio ----------------
def mix_audio(ctx, f_de, f_ate, com_sfx, wav_out, lufs=-14.0, duas_passadas=True):
    """Voz (crossfade de 2 f nas junções) + vinheta + efeitos do trecho [f_de, f_ate) -> WAV 48 kHz normalizado."""
    fps = ctx["fps"]
    S = lambda f: tempo.segundos(f, fps)  # noqa: E731
    um = S(1)
    partes = [s for s in ctx["segs"] if s["b"] > f_de and s["a"] < f_ate]
    ins, idx_arq = ["-i", ctx["fonte"]], {ctx["fonte"]: 0}
    filt, labs = [], []
    for i, s in enumerate(partes):
        ini = s["in_f"] + max(0, f_de - s["a"])
        fim = s["out_f"] - max(0, s["b"] - f_ate)
        if s["vinheta"] and not s.get("tem_audio"):
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={S(fim - ini):.5f}[v{i}]")
            labs.append((f"[v{i}]", 0, 0))
            continue
        if s["vinheta"]:
            arq = s["arquivo"]
            if arq not in idx_arq:
                idx_arq[arq] = len(idx_arq)
                ins += ["-i", arq]
            k = idx_arq[arq]
            filt.append(f"[{k}:a]atrim=start={S(ini):.5f}:end={S(fim):.5f},asetpts=PTS-STARTPTS,"
                        f"aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={S(fim - ini):.5f}[v{i}]")
            labs.append((f"[v{i}]", 0, 0))
            continue
        viz_ant = i > 0 and not partes[i - 1]["vinheta"]
        viz_pos = i < len(partes) - 1 and not partes[i + 1]["vinheta"]
        alca_ini = 1 if (viz_ant and ini > 0) else 0
        alca_fim = 1 if (viz_pos and fim < ctx["dur_file"]) else 0
        filt.append(f"[0:a]atrim=start={S(ini - alca_ini):.5f}:end={S(fim + alca_fim):.5f},asetpts=PTS-STARTPTS,"
                    f"aformat=sample_rates=48000:channel_layouts=stereo[v{i}]")
        labs.append((f"[v{i}]", alca_ini, alca_fim))
    cur = labs[0][0]
    for i in range(1, len(labs)):
        if labs[i - 1][2] + labs[i][1] >= 2:
            filt.append(f"{cur}{labs[i][0]}acrossfade=d={2 * um:.5f}:c1=tri:c2=tri[x{i}]")
        else:
            filt.append(f"{cur}{labs[i][0]}concat=n=2:v=0:a=1[x{i}]")
        cur = f"[x{i}]"
    total_s = S(f_ate - f_de)
    filt.append(f"{cur}afade=t=in:d={um:.5f},afade=t=out:st={max(0, total_s - um):.5f}:d={um:.5f}[voz]")
    mix = ["[voz]"]
    if com_sfx:
        sons = [x for x in ctx["sons"] if f_de <= x["ini_f"] < f_ate]
        for j, x in enumerate(sons):
            arq = x["arquivo"] if os.path.isabs(x["arquivo"]) else os.path.join(ctx["pasta"], x["arquivo"])
            k = len(ins) // 2
            ins += ["-i", arq]
            dur = S(x["out_f"] - x["in_f"])
            atraso = int(round(S(x["ini_f"] - f_de) * 1000))
            filt.append(f"[{k}:a]atrim=start={S(x['in_f']):.5f}:end={S(x['out_f']):.5f},asetpts=PTS-STARTPTS,"
                        f"aformat=sample_rates=48000:channel_layouts=stereo,volume={x['ganho_db']}dB,"
                        f"afade=t=in:d={um:.5f},afade=t=out:st={max(0, dur - um):.5f}:d={um:.5f},adelay={atraso}|{atraso}[s{j}]")
            mix.append(f"[s{j}]")
    if len(mix) > 1:
        filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,atrim=end={total_s:.5f}[m]")
    else:
        filt.append(f"[voz]atrim=end={total_s:.5f}[m]")
    graph = ";".join(filt)
    alvo = f"I={lufs}:TP=-1:LRA=11"
    me = None
    if duas_passadas:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *ins, "-filter_complex",
                            graph + f";[m]loudnorm={alvo}:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
        if not m:
            sys.exit("loudnorm (1ª passada) falhou:\n" + r.stderr[-2000:])
        me = json.loads(m.group(0))
        norm = (f"loudnorm={alvo}:measured_I={me['input_i']}:measured_TP={me['input_tp']}:measured_LRA={me['input_lra']}:"
                f"measured_thresh={me['input_thresh']}:offset={me['target_offset']}:linear=true")
    else:
        norm = f"loudnorm={alvo}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph + f";[m]{norm},aresample=48000[o]",
                    "-map", "[o]", "-c:a", "pcm_s24le", wav_out], check=True)
    return me


# ---------------- vídeo ----------------
def _vidro(img, al, k):
    """Desfoca o fundo debaixo do vidro do componente (máscara = alfa acima do limiar)."""
    mask = al > int(LIMIAR_VIDRO * 255)
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return img
    pad = int(DESFOQUE_VIDRO * k * 2) + 2
    y0, y1 = max(0, ys.min() - pad), min(img.shape[0], ys.max() + 1 + pad)
    x0, x1 = max(0, xs.min() - pad), min(img.shape[1], xs.max() + 1 + pad)
    reg = img[y0:y1, x0:x1]
    sig = max(1.0, DESFOQUE_VIDRO * k / 2)
    borr = cv2.GaussianBlur(reg, (0, 0), sig)
    m = cv2.GaussianBlur(mask[y0:y1, x0:x1].astype(np.float32), (3, 3), 0)[..., None]
    img[y0:y1, x0:x1] = reg * (1 - m) + borr * m
    return img


def quadros(ctx, f_de, f_ate, w, h, rotulo=None, interp_cv=cv2.INTER_CUBIC, ao_segmento=None):
    """Gera os quadros BGR (h, w, 3) uint8 da sequência no trecho [f_de, f_ate)."""
    fps, W, H = ctx["fps"], ctx["W"], ctx["H"]
    k = w / W
    abertos = {}
    for s in [s for s in ctx["segs"] if s["b"] > f_de and s["a"] < f_ate]:
        a0, b0 = max(s["a"], f_de), min(s["b"], f_ate)
        kfs = None if s["vinheta"] or not ctx["kf"] else ctx["kf"]["segmentos"].get(s["id"])
        if s["vinheta"]:
            cap = Leitor(s["arquivo"], w, h, s["in_f"] + (a0 - s["a"]), fps)
        elif kfs:
            cap = Leitor(ctx["fonte"], W, H, s["in_f"] + (a0 - s["a"]), fps, vf=ctx["cor"])
        else:
            cap = Leitor(ctx["fonte"], w, h, s["in_f"] + (a0 - s["a"]), fps, vf=ctx["cor"])
        for f in range(a0, b0):
            img = cap.ler()
            if img is None:
                img = np.zeros((H, W, 3) if kfs else (h, w, 3), np.uint8)
            if kfs:
                sc, px, py = interp(kfs, f - s["a"])
                sc /= 100.0
                M = np.float32([[sc * k, 0, (px - sc * W / 2) * k], [0, sc * k, (py - sc * H / 2) * k]])
                img = cv2.warpAffine(img, M, (w, h), flags=interp_cv, borderMode=cv2.BORDER_REPLICATE)
            out = None
            for x in ctx["comps"]:
                if not (x["a"] <= f < x["b"]):
                    continue
                if x["id"] not in abertos:
                    abertos[x["id"]] = Leitor(x["arq"], w, h, f - x["a"], fps, alfa=not x["opaco"])
                q = abertos[x["id"]].ler()
                if q is None or s["vinheta"]:  # vinheta e encerramento da marca: nada por cima (lê para não perder o passo)
                    continue
                if x["opaco"]:
                    out = q.astype(np.float32)
                    continue
                if out is None:
                    out = img.astype(np.float32)
                al = q[:, :, 3]
                if x["vidro"]:
                    out = _vidro(out, al, k)
                ys, xs = np.nonzero(al)
                if len(ys) == 0:
                    continue
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                aa = al[y0:y1, x0:x1, None].astype(np.float32) / 255.0
                out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - aa) + q[y0:y1, x0:x1, :3].astype(np.float32) * aa
            for x in ctx["comps"]:  # fecha depois de ler o último quadro do componente
                if x["id"] in abertos and f >= x["b"] - 1:
                    abertos.pop(x["id"]).fechar()
            if out is not None:
                img = np.clip(out + 0.5, 0, 255).astype(np.uint8)
            if rotulo:
                if not img.flags.writeable:
                    img = img.copy()
                img = rotulo(img, f, s)
            yield np.ascontiguousarray(img)
        cap.fechar()
        if ao_segmento:
            ao_segmento(s)
    for x in abertos.values():
        x.fechar()


def codificar(gerador, w, h, fps, wav, saida, crf=16, preset="slow", audio_kbps=320):
    fr = tempo.taxa(fps)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
         "-r", f"{fr.numerator}/{fr.denominator}", "-i", "-", "-i", wav,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-af", "apad", "-c:a", "aac", "-b:a", f"{audio_kbps}k", "-shortest", "-movflags", "+faststart", saida],
        stdin=subprocess.PIPE)
    n = 0
    for img in gerador:
        enc.stdin.write(img.tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    return n


def versao_livre(base, ext=".mp4"):
    n = 1
    while os.path.exists(f"{base}_v{n:02d}{ext}"):
        n += 1
    return f"{base}_v{n:02d}{ext}"
