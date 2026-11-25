# -*- coding: utf-8 -*-
"""Fluxo simples /eleva: escolhe o formato, manda o bruto, escolhe os cortes; o resto sai no Padrão Eleva.

Uso (cada comando imprime só um resumo curto; detalhes ficam nos arquivos):
  py eleva.py novo <aula|cortes> <bruto> [--nome Tema] [--decupagem arquivo.txt]   -> cria o projeto
  py eleva.py preparar <pasta> [--cpu]                     -> inventário, decupagem, WhisperX, frases.md
  py eleva.py cortes <pasta> <cortes.json>                 -> PARADA 1 aplicada (aula: corte; cortes: prévias)
  py eleva.py montar <pasta> <plano.json>                  -> aula: componentes, logo, cor, câmera, sfx e prévia
  py eleva.py final <pasta> [--verticais]                  -> PARADA 2 aprovada: MP4 final (+ .srt)
  Cortes verticais de um vídeo aula: derivar.py <pasta> cuts  ->  eleva.py cortes <pasta> <json com "cortes">
                                     ->  eleva.py final <pasta> --verticais
  py eleva.py status <pasta>

cortes.json, escrito pelo Claude a partir de frases.md (frases por id; "f010-f018" = da f010 à f018, inclusive;
um par de índices de palavra [i, j] também vale, para borda fina):
  aula:   {"gancho": ["f088-f090"], "manter": ["f001-f040", "f044-f120"], "sem_vinheta": false}
  cortes: {"cortes": [{"titulo": "...", "manter": ["f120-f131"], "chaves": ["300 lojas"]}]}

plano.json (aula), frases no tempo do bruto; "palavra" = palavra dita que dispara o destaque:
  {"componentes": [
     {"modelo": "tema",    "em": "f012", "titulo": "Por que a empresa trava"},
     {"modelo": "citacao", "em": "f020", "palavra": "crescem", "antes": "...", "grifo": "...", "depois": "...", "fonte": "sebrae.com.br", "kicker": "Pesquisa · 2025"},
     {"modelo": "frase",   "em": "f033", "palavra": "agenda", "antes": "A empresa cresce do tamanho da", "grifo": "agenda", "depois": "do dono"},
     {"modelo": "dado",    "em": "f005", "palavra": "300", "valor": 300, "prefixo": "+", "legenda": "lojas na rede"},
     {"modelo": "lista",   "em": "f040", "itens": ["Processo", "Pessoas", "Números"], "palavras": ["processo", "pessoas", "números"]},
     {"modelo": "cta",     "em": "f150", "titulo": "Se inscreve no canal", "sub": "toda semana um vídeo novo"}],
   "punches": ["f008:segura", "f051:contrário"],
   "rodape": {"nome": "Drebes Jr.", "cargo": "Fundador do Grupo Eleva"}}
  Opcional por componente: "lado": "esquerda|direita" (padrão: alterna), "dur": segundos.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import caminhos  # noqa: E402
import estado  # noqa: E402
import tempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PADRAO = json.load(open(os.path.join(caminhos.SISTEMA, "skills", "eleva", "padrao.json"), encoding="utf-8"))
PY = caminhos.PYTHON if os.path.exists(caminhos.PYTHON) else sys.executable
LOG = None


# ---------------------------------------------------------------- utilidades
def rodar(script, *args, ok_falha=False):
    """Roda um script do sistema; a saída inteira vai para o log, só a última linha útil para a tela."""
    cmd = [PY, os.path.join(AQUI, script), *[str(a) for a in args]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    saida = (r.stdout or "") + (r.stderr or "")
    if LOG:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"\n$ {script} {' '.join(map(str, args))}\n{saida}")
    if r.returncode != 0 and not ok_falha:
        cauda = "\n".join(saida.strip().splitlines()[-12:])
        sys.exit(f"ERRO em {script} (log: {LOG}):\n{cauda}")
    return saida


RUIDO = re.compile(r"^avisos?:?\s*$|atravessa corte|tempo mudou depois do render|usar o tempo exato do corte", re.I)


def avisos_de(saida):
    """Só o que pede atenção; o que o Padrão Eleva aceita (componente sobre jump cut) fica no log."""
    ls = [l.strip() for l in saida.splitlines() if re.search(r"aviso|⚠|atenç", l, re.I)]
    return [l for l in ls if not RUIDO.search(l.lstrip("⚠ ").strip())][:8]


def abrir_log(pasta):
    global LOG
    os.makedirs(os.path.join(pasta, "_CLAUDE"), exist_ok=True)
    LOG = os.path.join(pasta, "_CLAUDE", "eleva.log")


def etapas(pasta, nomes, status="concluido", cuts=False):
    for n in nomes:
        rodar("estado.py", pasta, "--etapa", f"{'cuts.' if cuts else ''}{n}={status}")


def setar(pasta, chave, valor):
    rodar("estado.py", pasta, "--set", chave, json.dumps(valor, ensure_ascii=False))


def gravar_json(pasta, rel, dados):
    p = os.path.join(pasta, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    return p


def proxima_versao(pasta, rel_dir, prefixo):
    d = os.path.join(pasta, rel_dir)
    os.makedirs(d, exist_ok=True)
    vs = [int(m.group(1)) for a in os.listdir(d) if (m := re.match(rf"{prefixo}_v(\d+)\.json$", a))]
    return os.path.join(rel_dir, f"{prefixo}_v{max(vs, default=0) + 1:02d}.json")


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9%]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def frases(pasta):
    fr = json.load(open(os.path.join(pasta, "_CLAUDE", "preparar", "frases.json"), encoding="utf-8"))
    return {f["id"]: f for f in (fr.get("frases", []) if isinstance(fr, dict) else fr)}


def faixa(pasta, item, fr):
    """'f010-f018' | 'f010' | [i, j] -> [i_ini, i_fim, obs] (índices de palavra, inclusive)."""
    if isinstance(item, list):
        return [int(item[0]), int(item[1]), str(item[2]) if len(item) > 2 else ""]
    a, _, b = str(item).partition("-")
    a, b = a.strip(), (b or a).strip()
    if a not in fr or b not in fr:
        sys.exit(f"frase não existe em frases.md: {item}")
    if fr[b]["i_fim"] < fr[a]["i_ini"]:
        sys.exit(f"faixa invertida: {item}")
    return [fr[a]["i_ini"], fr[b]["i_fim"], f"{a}-{b}"]


def pasta_de(arg):
    p = os.path.abspath(arg)
    if not os.path.exists(os.path.join(p, "_CLAUDE", "projeto.json")):
        alt = os.path.join(caminhos.VIDEOS, arg)
        if os.path.exists(os.path.join(alt, "_CLAUDE", "projeto.json")):
            return alt
        sys.exit(f"projeto não encontrado: {arg}")
    return p


# ---------------------------------------------------------------- novo
def novo(formato, bruto, nome=None, decupagem=None):
    if formato not in ("aula", "cortes"):
        sys.exit("formato: aula | cortes   (videomotion e motion: use /videomotion e /motion por enquanto)")
    bruto = os.path.abspath(bruto)
    if not os.path.isfile(bruto):
        sys.exit(f"bruto não encontrado: {bruto}")
    tema = re.sub(r"[^\w-]+", "-", (nome or os.path.splitext(os.path.basename(bruto))[0]).strip()).strip("-")[:40]
    pasta = os.path.join(caminhos.VIDEOS, f"{date.today():%Y-%m-%d}_{tema}")
    if os.path.exists(os.path.join(pasta, "_CLAUDE", "projeto.json")):
        sys.exit(f"já existe: {pasta}  (siga com: eleva.py status \"{pasta}\")")
    os.makedirs(os.path.join(pasta, "Brutos"), exist_ok=True)
    abrir_log(pasta)
    destino = os.path.join(pasta, "Brutos", os.path.basename(bruto))
    if not os.path.exists(destino):
        try:
            os.link(bruto, destino)
            como = "ligado (sem ocupar espaço de novo)"
        except OSError:
            shutil.copy2(bruto, destino)
            como = "copiado (outro disco)"
    else:
        como = "já estava lá"
    rodar("estado.py", "init", pasta, "--perfil", PADRAO["perfil"], "--fluxo", "aula" if formato == "aula" else "cuts")
    if formato == "cortes":
        setar(pasta, "cuts.origem", "bruto")
    setar(pasta, "eleva", {"formato": formato, "padrao": "padrao.json"})
    if decupagem:
        shutil.copy2(decupagem, os.path.join(pasta, "_CLAUDE", "decupagem.txt"))
    etapas(pasta, ["iniciar"], cuts=formato == "cortes")
    print(f"projeto: {pasta}\nbruto: {os.path.basename(bruto)} {como}"
          f"{chr(10) + 'decupagem: copiada' if decupagem else ''}\nsegue: eleva.py preparar \"{pasta}\"")


# ---------------------------------------------------------------- preparar
def preparar(pasta, cpu=False):
    abrir_log(pasta)
    d = estado.ler(pasta)
    cuts = d.get("fluxo") == "cuts"
    rodar("inventario.py", pasta)
    if os.path.exists(os.path.join(pasta, "_CLAUDE", "decupagem.txt")):
        rodar("decupagem.py", pasta)
    if not (d.get("origem") or {}).get("transcricao_herdada"):
        rodar("transcrever.py", pasta, *(["--cpu"] if cpu else []))
        rodar("recuperar.py", pasta, ok_falha=True)
    for s in ("silencios.py", "notas.py", "frases.py"):
        rodar(s, pasta)
    etapas(pasta, ["preparar"], cuts=cuts)
    fr = frases(pasta)
    md = os.path.join(pasta, "_CLAUDE", "preparar", "frases.md")
    dur = max((f["e"] for f in fr.values()), default=0)
    print(f"frases: {len(fr)} ({int(dur // 60)} min {int(dur % 60)} s de fala)\nleia: {md}\n"
          f"PARADA 1: escreva o cortes.json e rode eleva.py cortes")


# ---------------------------------------------------------------- cortes (parada 1)
def cortes(pasta, arq):
    abrir_log(pasta)
    d = estado.ler(pasta)
    entrada = json.load(open(arq, encoding="utf-8"))
    fr = frases(pasta)
    if d.get("fluxo") == "cuts" or "cortes" in entrada:  # vertical: projeto de cortes ou cortes de um vídeo aula
        if not d.get("cuts"):
            sys.exit("este projeto não tem os cortes verticais ligados: rode antes  derivar.py <pasta> cuts")
        return cortes_verticais(pasta, d, entrada, fr)
    est = PADRAO["aula"]["estrutura"]
    dec = {"gancho": [faixa(pasta, x, fr) for x in entrada.get("gancho", [])],
           "vinheta": est["vinheta"] and not entrada.get("sem_vinheta"),
           "fechamento": est["fechamento"] and not entrada.get("sem_fechamento"),
           "manter": [faixa(pasta, x, fr) for x in entrada["manter"]], "marcadores": []}
    rel = proxima_versao(pasta, os.path.join("_CLAUDE", "cortes"), "decisoes")
    gravar_json(pasta, rel, dec)
    out = rodar("cortes.py", pasta, os.path.join(pasta, rel))
    rodar("fala_sequencia.py", pasta)
    etapas(pasta, ["cortes"])
    d = estado.ler(pasta)
    total = sum(s["out_f"] - s["in_f"] for s in d["cortes"]["segmentos"])
    av = avisos_de(out)
    print(f"corte: {len(d['cortes']['segmentos'])} segmentos, {tempo.segundos(total, d['cortes']['fps']) / 60:.1f} min"
          + ("".join(f"\n  {a}" for a in av)) +
          f"\nleia: {os.path.join(pasta, '_CLAUDE', 'motion', 'fala_sequencia.md')} (só se precisar)"
          f"\nsegue: escreva o plano.json (componentes nas frases do frases.md) e rode eleva.py montar")


def cortes_verticais(pasta, d, entrada, fr):
    sel = {"cortes": []}
    for k, c in enumerate(entrada["cortes"], 1):
        sel["cortes"].append({"id": c.get("id") or f"c{k:02d}", "titulo": c.get("titulo", ""), "porque": c.get("porque", ""),
                              "manter": [faixa(pasta, x, fr) for x in c["manter"]], "chaves": c.get("chaves", []),
                              **({"foco": c["foco"]} if c.get("foco") else {}),
                              "encerramento": c.get("encerramento", PADRAO["cortes"]["encerramento"])})
    rel = proxima_versao(pasta, os.path.join("_CLAUDE", "cuts"), "selecao")
    gravar_json(pasta, rel, sel)
    out = rodar("cuts.py", pasta, os.path.join(pasta, rel))
    if not (d.get("cuts") or {}).get("lut") and d["cuts"].get("origem") == "bruto":
        setar(pasta, "cuts.lut", PADRAO["cortes"]["lut"])
    etapas(pasta, ["selecao"], cuts=True)
    ids = ",".join(c["id"] for c in sel["cortes"])
    prev = rodar("render_cuts.py", pasta, ids, "--previa")
    etapas(pasta, ["montar"], status="aguardando_aprovacao", cuts=True)
    arqs = re.findall(r"(?:prévia|previa)[^:]*:\s*(\S+\.mp4)", prev)
    print(f"cortes: {ids}" + "".join(f"\n  {a}" for a in avisos_de(out)) +
          "\nprévias:" + ("".join(f"\n  {a}" for a in arqs) or f" {os.path.join(pasta, '_CLAUDE', 'previas')}") +
          "\nPARADA 2: mande as prévias; com o ok, eleva.py final")


# ---------------------------------------------------------------- montar (aula)
def seq_palavras(pasta):
    import fala_sequencia as fs
    c, fps, palavras, frs = fs.carregar(pasta)
    segs = fs.mapear(c, fps, palavras, frs)
    lista = []  # (frase_id, palavra, s_seq, e_seq, parte)
    for sg in segs:
        for g in sg["frases"]:
            for w in g["w"]:
                lista.append({"f": g["id"], "w": w["w"], "s": w["s"], "e": w["e"], "parte": sg["parte"]})
    return lista, fps


def achar(lista, fid, palavra=None, depois=0.0):
    """Primeira palavra da frase (ou a palavra pedida) no tempo da sequência; prefere a aula ao gancho."""
    cand = [w for w in lista if w["f"] == fid and w["s"] >= depois]
    if not cand:
        return None
    aula = [w for w in cand if w["parte"] != "gancho"]
    cand = aula or cand
    if palavra:
        alvo = norm(palavra)
        for w in cand:
            if alvo and (norm(w["w"]).startswith(alvo) or alvo in norm(w["w"])):
                return w
        for w in [w for w in lista if w["s"] >= cand[0]["s"]][:60]:  # a palavra pode estar na frase seguinte
            if alvo and alvo in norm(w["w"]):
                return w
    return cand[0]


def montar(pasta, arq):
    abrir_log(pasta)
    P = PADRAO["aula"]
    d = estado.ler(pasta)
    if d.get("fluxo") == "cuts":
        sys.exit("formato cortes não tem montar: as prévias já saem no eleva.py cortes")
    plano = json.load(open(arq, encoding="utf-8"))
    lista, fps = seq_palavras(pasta)
    rate = float(tempo.taxa(fps))
    total_s = tempo.segundos(sum(s["out_f"] - s["in_f"] for s in d["cortes"]["segmentos"]), fps)
    cortes_s, pos = [], 0
    for s in d["cortes"]["segmentos"]:
        pos += s["out_f"] - s["in_f"]
        cortes_s.append(tempo.segundos(pos, fps))

    def encaixa(t):  # borda a menos de 0,35 s de um corte vai para o tempo exato do corte
        perto = min(cortes_s, key=lambda c: abs(c - t), default=t)
        return perto if abs(perto - t) < 0.35 else t

    avisos, itens, lado = [], [], "direita"
    for k, c in enumerate(plano.get("componentes", []), 1):
        mid = f"mo{k:02d}"
        modelo = c["modelo"]
        w0 = achar(lista, c["em"])
        if not w0:
            avisos.append(f"{mid}: frase {c['em']} ficou fora do corte, componente pulado")
            continue
        ini = max(0.0, w0["s"] - P["antecipa_s"])
        bat = []
        if modelo == "lista":
            t_ult = w0["s"]
            for p in c.get("palavras", []):
                w = achar(lista, c["em"], p, depois=w0["s"] - 0.01)
                if w:
                    bat.append({"t": w["s"], "palavra": w["w"], "acao": "item"})
                    t_ult = max(t_ult, w["s"])
            dur = c.get("dur") or (t_ult - ini + P["duracao_s"]["lista_apos_ultimo"])
        else:
            if c.get("palavra"):
                w = achar(lista, c["em"], c["palavra"])
                if w:
                    bat.append({"t": w["s"], "palavra": w["w"], "acao": "destaque"})
                else:
                    avisos.append(f"{mid}: palavra '{c['palavra']}' não achada; destaque logo na entrada")
            dur = c.get("dur") or P["duracao_s"].get(modelo, 6.0)
        fim = min(encaixa(ini + dur), total_s - 0.1)
        ini = encaixa(ini)
        if itens and ini < itens[-1]["fim"] + 0.3:
            avisos.append(f"{mid}: colado no anterior ({itens[-1]['id']}), começa depois dele")
            ini = itens[-1]["fim"] + 0.3
            if fim - ini < 2.5:
                avisos.append(f"{mid}: sem espaço, pulado")
                continue
        lado = c.get("lado") or ("esquerda" if lado == "direita" else "direita")
        dados = {x: v for x, v in c.items() if x not in ("modelo", "em", "palavra", "palavras", "lado", "dur")}
        itens.append({"id": mid, "ini": round(ini, 3), "fim": round(fim, 3), "trecho": c["em"], "lado": lado,
                      "componente": modelo, "origem": f"modelo:{modelo}", "dados": dados, "batidas": bat,
                      "props": {**dados, "lado": lado}, "saida": "fade", "status": "aprovado",
                      "porque": "padrão eleva"})
    rel = proxima_versao(pasta, os.path.join("_CLAUDE", "motion"), "plano")
    gravar_json(pasta, rel, {"itens": itens, "camera_batidas": []})
    out = rodar("plano_motion.py", pasta, os.path.join(pasta, rel))
    avisos += avisos_de(out)
    d = estado.ler(pasta)
    gerar_composicoes(d, fps)

    # fixos: logo depois da vinheta + rodapé no começo da aula
    segs, pos, fim_vinheta = d["cortes"]["segmentos"], 0, 0.0
    for s in segs:
        pos += s["out_f"] - s["in_f"]
        if s.get("parte") == "vinheta":
            fim_vinheta = tempo.segundos(pos, fps)
    fixos = {"logo": True, "logo_de_s": round(fim_vinheta, 3)}
    if plano.get("rodape"):
        a = fim_vinheta + 1.0
        fixos["rodape"] = {**plano["rodape"], "janelas_s": [[round(a, 2), round(a + P["rodape_s"], 2)]]}
    setar(pasta, "fixos", fixos)
    etapas(pasta, ["motion_mapa", "assets"])

    # render dos componentes (fila) e registro
    ids = [it["id"] for it in itens]
    if ids:
        avisos += avisos_de(rodar("render_motion.py", pasta, ",".join(ids)))
        for i in ids:
            arq_mov = sorted(glob.glob(os.path.join(pasta, "Renders", "motion", f"{i}_v*.mov")))
            if arq_mov:
                avisos += avisos_de(rodar("conferir_render.py", pasta, arq_mov[-1], "--registrar", ok_falha=True))
            else:
                avisos.append(f"{i}: render não saiu")
    rodar("render_motion.py", pasta, "fixos")
    fx = sorted(glob.glob(os.path.join(pasta, "Renders", "motion", "fixos_v*.mov")))
    if fx:
        rodar("conferir_render.py", pasta, fx[-1], "--registrar", ok_falha=True)
    etapas(pasta, ["motion_render"])

    # cor fixa
    setar(pasta, "cor", P["cor"])
    etapas(pasta, ["cor"])

    # câmera: base automática + punches
    rodar("rosto.py", pasta)
    movs = []
    for k, p in enumerate(plano.get("punches", []), 1):
        fid, _, pal = str(p).partition(":")
        w = achar(lista, fid.strip(), pal.strip() or None)
        if w:
            movs.append({"id": f"cam{k:02d}", "tipo": "punch", "t": round(w["s"], 3), "dur": P["camera"]["punch_dur_s"],
                         "curva": P["camera"]["punch_curva"], "motivo": pal or fid})
        else:
            avisos.append(f"punch {p}: não achado no corte")
    relc = proxima_versao(pasta, os.path.join("_CLAUDE", "camera"), "movimentos")
    gravar_json(pasta, relc, {"planos": P["camera"]["planos"], "punch": P["camera"]["punch"], "segmentos": {}, "movimentos": movs})
    avisos += avisos_de(rodar("camera.py", pasta, os.path.join(pasta, relc), "--gravar"))
    etapas(pasta, ["camera"])

    # efeitos sonoros automáticos
    n_sfx = sfx_auto(pasta, avisos)
    etapas(pasta, ["sfx"] if n_sfx is not None else [], status="concluido")
    if n_sfx is None:
        etapas(pasta, ["sfx"], status="nao_precisa")

    # prévia inteira (baixa)
    prev = rodar("previa.py", pasta, "--etapa", "eleva")
    arq_prev = re.findall(r"prévia:\s*(\S.*?\.mp4)", prev)
    etapas(pasta, ["final"], status="aguardando_aprovacao")
    resumo = ", ".join(i["id"] + " " + i["componente"] for i in itens)
    print(f"componentes: {len(itens)} ({resumo})\n"
          f"punches: {len(movs)} · sfx: {n_sfx if n_sfx is not None else 'sem biblioteca de sons'} · cor: {P['cor']['intensidade']}"
          + "".join(f"\n  aviso: {a}" for a in avisos[:10]) +
          f"\nprévia: {arq_prev[-1] if arq_prev else os.path.join(pasta, '_CLAUDE', 'previas')}"
          f"\nPARADA 2: mande a prévia; ajustes por id (mo03, cam02, sfx05); com o ok, eleva.py final")


def gerar_composicoes(d, fps):
    """src/videos/<projeto>/index.tsx + eventos.json apontando cada item para um modelo fixo (@base/modelos)."""
    pv = os.path.join(caminhos.REMOTION, "src", "videos", d["projeto"])
    os.makedirs(pv, exist_ok=True)
    rate = float(tempo.taxa(fps))
    pref = "v" + d["projeto"][:10].replace("-", "")
    linhas = ["// GERADO pelo eleva.py (modelos fixos do Padrão Eleva): não editar à mão.",
              'import { Modelos } from "@base/modelos";', 'import type { CompDef } from "@base/tipos";', "",
              "export const composicoes: CompDef[] = ["]
    eventos = {}
    for it in d["motions"]["itens"]:
        if not str(it.get("origem", "")).startswith("modelo:"):
            continue
        n = it["fim_f"] - it["ini_f"]
        b = [int(round((x["t"] - it["ini"]) * rate)) for x in it.get("batidas", [])]
        props = {"dur": n, "b": b, **(it.get("props") or {})}
        linhas.append(f'  {{ id: "{pref}-{it["id"]}", component: Modelos[{json.dumps(it["componente"])}], '
                      f"durationInFrames: {n}, defaultProps: {json.dumps(props, ensure_ascii=False)} }},")
        eventos[it["id"]] = [{"f": 0, "tipo": "entrada"}] + [{"b": i, "tipo": "destaque"} for i in range(len(b))]
    linhas += ["];", ""]
    open(os.path.join(pv, "index.tsx"), "w", encoding="utf-8").write("\n".join(linhas))
    json.dump(eventos, open(os.path.join(pv, "eventos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def sfx_auto(pasta, avisos):
    idx_p = os.path.join(caminhos.SONS, "indice.json")
    if not os.path.exists(idx_p):
        avisos.append("biblioteca de sons vazia: vídeo sem efeitos (o /editar instala com 'baixar sons')")
        return None
    rodar("eventos_som.py", pasta)
    ev = json.load(open(os.path.join(pasta, "_CLAUDE", "sfx", "eventos.json"), encoding="utf-8"))
    sons = json.load(open(idx_p, encoding="utf-8"))["sons"]
    por_cat = {}
    for s in sons:
        por_cat.setdefault(s["categoria"], []).append(s["arquivo"].rsplit("__", 1)[0])
    regras = PADRAO["aula"]["sfx"]
    rate = float(tempo.taxa(ev["fps"]))
    itens, ult_f, giro = [], -10 ** 9, {}
    for e in ev["eventos"]:
        tipo = e["tipo"]
        chave = "corte" if e.get("fonte") == "corte" else tipo
        r = regras.get(chave)
        if not r or e.get("sob_tela_cheia"):
            continue
        if e["frame"] - ult_f < regras["intervalo_min_s"] * rate:
            continue
        cands = por_cat.get(r["categoria"])
        if not cands:
            continue
        g = giro.get(r["categoria"], 0)
        giro[r["categoria"]] = g + 1
        itens.append({"id": f"sfx{len(itens) + 1:02d}", "evento": e["id"], "camada": r.get("camada", "principal"),
                      "som": cands[g % len(cands)], "alinhar": r.get("alinhar", "pico"), "desloc_f": r.get("desloc_f", 0),
                      "db": r.get("db", 0), "nota": "auto"})
        ult_f = e["frame"]
    rel = proxima_versao(pasta, os.path.join("_CLAUDE", "sfx"), "rascunho")
    gravar_json(pasta, rel, {"itens": itens})
    avisos += avisos_de(rodar("sfx.py", pasta, os.path.join(pasta, rel), ok_falha=True))
    return len(itens)


# ---------------------------------------------------------------- final
def final(pasta, verticais=False):
    abrir_log(pasta)
    d = estado.ler(pasta)
    if d.get("fluxo") == "cuts" or verticais:
        ids = ",".join(c["id"] for c in d["cuts"].get("itens", []) if c.get("status") != "fora")
        out = rodar("render_cuts.py", pasta, ids, "--lufs", PADRAO["cortes"]["lufs"])
        etapas(pasta, ["montar", "final"], cuts=True)
        arqs = re.findall(r"(\S+\.mp4)", out)
        print("finais:" + "".join(f"\n  {a}" for a in dict.fromkeys(arqs)) + f"\nlegendas .srt em {os.path.join(pasta, '_CLAUDE', 'cuts', 'legendas')}")
        return
    F = PADRAO["aula"]["final"]
    out = rodar("render_final.py", pasta, "--crf", F["crf"], "--lufs", F["lufs"])
    srt = rodar("legenda.py", pasta) if F.get("legenda_srt") else ""
    etapas(pasta, ["final"])
    m = re.findall(r"final:\s*(\S.*?\.mp4)", out)
    s = re.findall(r"(\S+\.srt)", srt)
    print(f"final: {m[-1] if m else os.path.join(pasta, 'Renders')}" + (f"\nlegenda: {s[-1]}" if s else "") +
          "\nreaproveitar: eleva.py novo cortes … (ou /editcuts, /videomotion, /motion)")


def status(pasta):
    d = estado.ler(pasta)
    cuts = d.get("fluxo") == "cuts"
    et = d.get("cuts", {}).get("etapas", {}) if cuts else d.get("etapas", {})
    feitas = [k for k, v in et.items() if v in ("concluido", "nao_precisa")]
    prox = next((k for k, v in et.items() if v not in ("concluido", "nao_precisa")), None)
    mapa = {"preparar": "eleva.py preparar", "cortes": "PARADA 1 → eleva.py cortes", "selecao": "PARADA 1 → eleva.py cortes",
            "motion_mapa": "eleva.py montar", "montar": "PARADA 2 → eleva.py final", "final": "PARADA 2 → eleva.py final"}
    print(f"{d['projeto']} · formato {'cortes' if cuts else 'aula'} · feitas {len(feitas)}/{len(et)}"
          f"\npróximo: {mapa.get(prox, prox) if prox else 'pronto'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)

    def opt(n):
        return a[a.index(n) + 1] if n in a else None

    cmd = a[0]
    if cmd == "novo":
        novo(a[1], a[2], opt("--nome"), opt("--decupagem"))
    elif cmd == "preparar":
        preparar(pasta_de(a[1]), "--cpu" in a)
    elif cmd == "cortes":
        cortes(pasta_de(a[1]), a[2])
    elif cmd == "montar":
        montar(pasta_de(a[1]), a[2])
    elif cmd == "final":
        final(pasta_de(a[1]), "--verticais" in a)
    elif cmd == "status":
        status(pasta_de(a[1]))
    else:
        sys.exit(__doc__)
