"""Biblioteca de sons: padroniza a pasta de entrada e gera o índice.

Uso:
  python indexar_sons.py            # padroniza sons\\_entrada\\ (se houver) e reindexa tudo
  python indexar_sons.py --so-indice

Entrada: sons\\_entrada\\<categoria>__<id>__<nome>.(wav|mp3)  (Mixkit)
Saída:   sons\\<categoria>\\<nome>__mk<id>.wav  (WAV 48 kHz estéreo 24 bit, silêncio inicial removido)
Índice:  sons\\indice.json  (duração útil, tempo até o pico, forma, brilho, picos, fonte, licença)
Mantém favorito / a_conferir / notas de índices anteriores. Os arquivos de _entrada não são apagados.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caminhos  # noqa: E402
SONS = Path(caminhos.SONS)
ENTRADA = SONS / "_entrada"
INDICE = SONS / "indice.json"
SR = 48000
CATEGORIAS = ["whoosh", "impacto", "grave", "riser", "pop", "clique", "ui", "ding", "transicao"]
FONTES = {
    "mk": ("Mixkit", "Mixkit Free License (uso comercial, sem crédito)", "https://mixkit.co/free-sound-effects/download/{id}/"),
}


def padronizar():
    if not ENTRADA.exists():
        return
    for f in sorted(ENTRADA.iterdir()):
        if f.suffix.lower() not in (".wav", ".mp3"):
            continue
        partes = f.stem.split("__")
        if len(partes) != 3 or partes[0] not in CATEGORIAS:
            print("ignorado (nome fora do padrão):", f.name)
            continue
        cat, sid, nome = partes
        dest = SONS / cat / f"{nome}__mk{sid}.wav"
        if dest.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        # silenceremove: tira só o silêncio do começo (abaixo de -60 dB)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(f),
               "-af", "silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0",
               "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(dest)]
        subprocess.run(cmd, check=True)
        print("ok", dest.relative_to(SONS))


def analisar(path):
    sr, x = wavfile.read(path)
    if x.dtype == np.int32:
        x = x / 2**31
    elif x.dtype == np.int16:
        x = x / 2**15
    x = x.astype(np.float64)
    mono = x.mean(axis=1) if x.ndim > 1 else x
    n = len(mono)
    dur = n / sr
    pico_abs = float(np.max(np.abs(x))) or 1e-9
    # envelope RMS em janelas de 10 ms
    w = int(sr * 0.01)
    k = max(1, n // w)
    env = np.sqrt(np.mean(mono[: k * w].reshape(k, w) ** 2, axis=1)) + 1e-12
    env_db = 20 * np.log10(env)
    i_pico = int(np.argmax(env))
    t_pico = (i_pico + 0.5) * 0.01
    # duração útil: até o envelope cair 40 dB abaixo do máximo de vez
    lim = env_db.max() - 40
    acima = np.where(env_db > lim)[0]
    dur_util = (acima[-1] + 1) * 0.01 if len(acima) else dur
    # forma
    rel = t_pico / max(dur_util, 1e-6)
    if t_pico < 0.06:
        forma = "impulsiva"
    elif rel > 0.6:
        forma = "crescente"
    elif rel < 0.3:
        forma = "decrescente"
    else:
        forma = "arco"
    # brilho: centroide espectral (Hz) da parte útil
    seg = mono[: int(dur_util * sr)] if dur_util > 0.02 else mono
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    freqs = np.fft.rfftfreq(len(seg), 1 / sr)
    centroide = float((spec * freqs).sum() / (spec.sum() + 1e-12))
    brilho = "grave" if centroide < 800 else ("medio" if centroide < 3000 else "agudo")
    rms_db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
    return {
        "duracao_s": round(dur, 3),
        "duracao_util_s": round(float(dur_util), 3),
        "pico_s": round(float(t_pico), 3),
        "forma": forma,
        "centroide_hz": round(centroide),
        "brilho": brilho,
        "pico_dbfs": round(20 * np.log10(pico_abs), 1),
        "rms_dbfs": round(float(rms_db), 1),
    }


def loudness_max(path):
    """Maior loudness momentânea (janela 400 ms, LUFS) — base para o nível do efeito sob a voz."""
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "apad=pad_dur=0.4,ebur128",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    ms = [float(x) for x in re.findall(r"\bM:\s*(-?[\d.]+)", r.stderr)]
    return round(max(ms), 1) if ms else None


def indexar():
    antigo = {}
    if INDICE.exists():
        for s in json.loads(INDICE.read_text(encoding="utf-8")).get("sons", []):
            antigo[s["arquivo"]] = s
    sons = []
    for cat in CATEGORIAS:
        for f in sorted((SONS / cat).glob("*.wav")):
            rel = f.relative_to(SONS).as_posix()
            nome, _, tag = f.stem.rpartition("__")
            item = {"arquivo": rel, "categoria": cat, "nome": nome or f.stem}
            if tag[:2] in FONTES:
                fonte, lic, url = FONTES[tag[:2]]
                item.update(fonte=fonte, licenca=lic, url=url.format(id=tag[2:]))
            else:
                item.update(fonte="?", licenca="?")
            item.update(analisar(f))
            item["lufs_m_max"] = loudness_max(f)
            velho = antigo.get(rel, {})
            item["favorito"] = velho.get("favorito", False)
            item["a_conferir"] = velho.get("a_conferir", False)
            item["notas"] = velho.get("notas", "")
            if cat == "riser" and item["forma"] != "crescente" and not velho:
                item["a_conferir"] = True
                item["notas"] = f"não sobe (forma {item['forma']}): não usar como riser"
            sons.append(item)
    INDICE.write_text(json.dumps({"versao": 1, "sr": SR, "sons": sons}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"índice: {len(sons)} sons")
    for s in sons:
        print(f"  {s['categoria']:9} {s['nome']:34} util {s['duracao_util_s']:5.2f}s pico {s['pico_s']:5.2f}s {s['forma']:11} {s['brilho']:6} {s['pico_dbfs']:6.1f} dBFS")


if __name__ == "__main__":
    if "--so-indice" not in sys.argv:
        padronizar()
    indexar()
