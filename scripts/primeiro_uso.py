# -*- coding: utf-8 -*-
"""Primeiro uso e dependências (o /editar chama; cada instalação só com o "sim" da pessoa).

Uso (roda com qualquer Python 3.10+; o do sistema serve: `py` no Windows):
  py primeiro_uso.py verificar                 -> JSON com o que existe e o que falta (não instala nada)
  py primeiro_uso.py configurar "<pasta base>" -> grava skills/editar/config.json e cria a estrutura:
        <base>/_ferramentas  <base>/kit (do kit-base)  <base>/videos   (o sistema é este repositório)
  py primeiro_uso.py instalar <item>          -> instala um item: venv | pacotes | whisperx [--gpu cu128] |
        remotion | remotion-reels | sons | tudo-basico (venv + pacotes + os dois Remotion)
  py primeiro_uso.py remotion                  -> (re)monta <base>/_ferramentas/remotion a partir do remotion-base
        (atualiza config e peças; nunca apaga src/videos/* de vídeos)
  py primeiro_uso.py remotion-reels            -> (re)monta <base>/_ferramentas/remotion-reels (vertical), sem sobrescrever src/
Pasta base: uma por marca/fluxo. Todos os vídeos dessa marca ficam em <base>/videos/AAAA-MM-DD_Nome/.
"""
import json
import os
import platform
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
SISTEMA = os.path.dirname(AQUI)
CONFIG = os.path.join(SISTEMA, "skills", "editar", "config.json")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def cfg():
    if os.path.exists(CONFIG):
        return json.load(open(CONFIG, encoding="utf-8-sig"))
    return {}


def base():
    b = cfg().get("base")
    return os.path.abspath(b) if b else None


def venv_py(b):
    return os.path.join(b, "_ferramentas", ".venv", "Scripts" if os.name == "nt" else "bin",
                        "python.exe" if os.name == "nt" else "python")


def rodar(cmd, **kw):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=kw.pop("timeout", 120), **kw)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as ex:
        return -1, str(ex)


def tem(prog):
    return shutil.which(prog) is not None


def verificar():
    b = base()
    out = {"sistema": SISTEMA, "so": f"{platform.system()} {platform.release()}", "base": b,
           "config": os.path.exists(CONFIG)}
    out["python_sistema"] = sys.version.split()[0]
    c, t = rodar(["py", "-3.12", "--version"]) if os.name == "nt" else rodar(["python3.12", "--version"])
    out["python_3_12"] = t if c == 0 else None
    for p in ("ffmpeg", "ffprobe", "node", "npm", "git"):
        out[p] = tem(p)
    c, t = rodar(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    out["gpu_nvidia"] = t.splitlines()[0] if c == 0 and t else None
    if b:
        out["pastas"] = {k: os.path.isdir(os.path.join(b, k)) for k in ("_ferramentas", "kit", "videos")}
        vp = venv_py(b)
        out["venv"] = os.path.exists(vp)
        if out["venv"]:
            c, t = rodar([vp, "-c", "import numpy, scipy, cv2; print('ok')"])
            out["pacotes"] = c == 0
            c, t = rodar([vp, "-c", "import torch, whisperx; print(torch.__version__, torch.cuda.is_available())"], timeout=300)
            out["whisperx"] = t.splitlines()[-1] if c == 0 else None
        rem = os.path.join(b, "_ferramentas", "remotion")
        out["remotion"] = os.path.isdir(os.path.join(rem, "node_modules"))
        out["remotion_reels"] = os.path.isdir(os.path.join(b, "_ferramentas", "remotion-reels", "node_modules"))
        out["sons"] = os.path.exists(os.path.join(b, "_ferramentas", "sons", "indice.json"))
        out["kit"] = os.path.exists(os.path.join(b, "kit", "indice.json"))
        try:
            u = shutil.disk_usage(b)
            out["disco_livre_pct"] = round(u.free / u.total * 100, 1)
            out["disco_livre_gb"] = round(u.free / 1024 ** 3, 1)
        except OSError:
            pass
    out["modelo_rosto"] = os.path.exists(os.path.join(SISTEMA, "modelos", "face_detection_yunet_2023mar.onnx"))
    falta = []
    if not out["config"]:
        falta.append("configurar (escolher a pasta base)")
    for p in ("ffmpeg", "node", "git"):
        if not out[p]:
            falta.append(p)
    if not out["python_3_12"]:
        falta.append("python 3.12 (o WhisperX pede 3.10–3.12)")
    if b:
        if not out.get("venv"):
            falta.append("instalar venv")
        elif not out.get("pacotes"):
            falta.append("instalar pacotes")
        if not out.get("whisperx"):
            falta.append("instalar whisperx" + (" --gpu" if out["gpu_nvidia"] else " (processador)"))
        if not out.get("remotion"):
            falta.append("instalar remotion")
        if not out.get("remotion_reels"):
            falta.append("instalar remotion-reels (só para /motion e /videomotion)")
        if not out.get("sons"):
            falta.append("instalar sons")
    out["falta"] = falta
    print(json.dumps(out, ensure_ascii=False, indent=1))


def configurar(pasta):
    b = os.path.abspath(pasta)
    if os.path.normcase(b) == os.path.normcase(SISTEMA) or os.path.normcase(SISTEMA).startswith(os.path.normcase(os.path.join(b, "videos"))):
        sys.exit("A pasta base não pode ser a pasta do sistema.")
    for k in ("_ferramentas", "kit", "videos"):
        os.makedirs(os.path.join(b, k), exist_ok=True)
    c = cfg()
    c.update({"base": b.replace("\\", "/"), "perfil_padrao": c.get("perfil_padrao", "eleva")})
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    import importlib
    import caminhos
    importlib.reload(caminhos)
    import kit
    importlib.reload(kit)
    kit.iniciar()
    esperado = os.path.normcase(os.path.join(b, "_sistema"))
    if os.path.normcase(SISTEMA) != esperado:
        print(f"Observação: o sistema está em {SISTEMA} (o padrão é {esperado}). Funciona igual; os caminhos vêm do config.")
    print(f"config: {CONFIG}\nbase: {b}")


def remotion():
    b = base()
    if not b:
        sys.exit("Configure a pasta base primeiro.")
    src = os.path.join(SISTEMA, "remotion-base")
    dst = os.path.join(b, "_ferramentas", "remotion")
    os.makedirs(os.path.join(dst, "src", "videos"), exist_ok=True)
    os.makedirs(os.path.join(dst, "public"), exist_ok=True)
    for rel in ("package.json", "remotion.config.ts", "tsconfig.json", os.path.join("src", "index.ts"),
                os.path.join("src", "Root.tsx"), os.path.join("src", "tema.css")):
        shutil.copy2(os.path.join(src, rel), os.path.join(dst, rel))
    reg = os.path.join(dst, "src", "videos", "registro.ts")
    if not os.path.exists(reg):
        shutil.copy2(os.path.join(src, "src", "videos", "registro.ts"), reg)
    ex = os.path.join(dst, "src", "videos", "_exemplo")
    if os.path.isdir(ex):
        shutil.rmtree(ex)
    shutil.copytree(os.path.join(src, "src", "videos", "_exemplo"), ex)
    with open(os.path.join(dst, "caminhos.json"), "w", encoding="utf-8") as f:
        json.dump({"sistema": SISTEMA.replace("\\", "/"), "kit": os.path.join(b, "kit").replace("\\", "/")}, f, indent=1)
    print(f"remotion montado em {dst}")
    return dst


def remotion_reels():
    """Projeto de render vertical (/motion e /videomotion): copia o que falta; config e pacotes sempre atualizados;
    nunca sobrescreve src/ que já existe (o kit vertical cresce em src/vertical/mg e os vídeos em src/videos)."""
    b = base()
    if not b:
        sys.exit("Configure a pasta base primeiro.")
    src = os.path.join(SISTEMA, "remotion-reels")
    dst = os.path.join(b, "_ferramentas", "remotion-reels")
    for raiz, _, arqs in os.walk(src):
        for a in arqs:
            o = os.path.join(raiz, a)
            rel = os.path.relpath(o, src)
            d = os.path.join(dst, rel)
            sempre = rel in ("package.json", "remotion.config.ts", "tsconfig.json")
            if sempre or not os.path.exists(d):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(o, d)
    os.makedirs(os.path.join(dst, "public"), exist_ok=True)
    with open(os.path.join(dst, "caminhos.json"), "w", encoding="utf-8") as f:
        json.dump({"sistema": SISTEMA.replace("\\", "/"), "kit": os.path.join(b, "kit").replace("\\", "/")}, f, indent=1)
    print(f"remotion vertical montado em {dst}")
    return dst


def instalar(item, extra):
    b = base()
    if not b:
        sys.exit("Configure a pasta base primeiro.")
    vp = venv_py(b)
    if item in ("venv", "tudo-basico"):
        if not os.path.exists(vp):
            cmd = ["py", "-3.12", "-m", "venv"] if os.name == "nt" else ["python3.12", "-m", "venv"]
            subprocess.run(cmd + [os.path.join(b, "_ferramentas", ".venv")], check=True)
        subprocess.run([vp, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        print("venv ok")
    if item in ("pacotes", "tudo-basico"):
        subprocess.run([vp, "-m", "pip", "install", "-r", os.path.join(SISTEMA, "requirements.txt")], check=True)
        print("pacotes ok")
    if item == "whisperx":
        subprocess.run([vp, "-m", "pip", "install", "whisperx"], check=True)
        if "--gpu" in extra:
            i = extra.index("--gpu")
            cu = extra[i + 1] if i + 1 < len(extra) and not extra[i + 1].startswith("--") else "cu128"
            c, v = rodar([vp, "-c", "import torch; print(torch.__version__.split('+')[0])"])
            ver = v.strip().splitlines()[-1] if c == 0 else ""
            pk = [f"torch=={ver}", "torchaudio"] if ver else ["torch", "torchaudio"]
            r = subprocess.run([vp, "-m", "pip", "install", "--force-reinstall", "--no-deps", *pk,
                                "--index-url", f"https://download.pytorch.org/whl/{cu}"])
            if r.returncode != 0:
                print(f"AVISO: não achei o PyTorch {ver} para {cu}. Pesquise a combinação certa (whisperx + torch + CUDA) e instale à mão.")
        c, t = rodar([vp, "-c", "import torch; print('cuda' if torch.cuda.is_available() else 'cpu')"], timeout=300)
        print(f"whisperx ok · dispositivo: {t.splitlines()[-1] if t else '?'}")
    if item in ("remotion", "tudo-basico"):
        dst = remotion()
        npm = "npm.cmd" if os.name == "nt" else "npm"
        subprocess.run([npm, "install"], cwd=dst, check=True)
        print("remotion ok")
    if item in ("remotion-reels", "tudo-basico"):
        dst = remotion_reels()
        npm = "npm.cmd" if os.name == "nt" else "npm"
        subprocess.run([npm, "install"], cwd=dst, check=True)
        print("remotion vertical ok")
    if item == "sons":
        subprocess.run([vp, os.path.join(AQUI, "baixar_sons.py")], check=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "verificar":
        verificar()
    elif a[0] == "configurar" and len(a) > 1:
        configurar(a[1])
    elif a[0] == "remotion":
        remotion()
    elif a[0] == "remotion-reels":
        remotion_reels()
    elif a[0] == "instalar" and len(a) > 1:
        instalar(a[1], a[2:])
    else:
        sys.exit(__doc__)
