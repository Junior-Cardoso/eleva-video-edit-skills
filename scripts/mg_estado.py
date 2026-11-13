# -*- coding: utf-8 -*-
"""Estado do vídeo dos fluxos Reels (/motion e /videomotion): lê e muda _CLAUDE/projeto.json por partes.

Uso:
  py mg_estado.py init <pasta> [--perfil eleva] [--fluxo motion|videomotion]
  py mg_estado.py <pasta> converter        (estado do /editar -> etapas mg, preserva o resto)
  py mg_estado.py <pasta> status
  py mg_estado.py <pasta> <bloco> [--json]
  py mg_estado.py <pasta> --item <id>
  py mg_estado.py <pasta> --set <caminho.com.pontos> <valor>     (valor em JSON, ou texto)
  py mg_estado.py <pasta> --etapa <etapa>=<status>
  py mg_estado.py <pasta> --pendencia <etapa> "<texto>"
  py mg_estado.py <pasta> --resolver <id>
"""
import json
import os
import sys
import tempfile
from datetime import datetime

FLUXOS = {
    "motion": ["iniciar", "roteiro", "voz", "motion_mapa", "motion_render", "camera", "som"],
    "videomotion": ["iniciar", "preparar", "cortes", "imagem", "motion_mapa", "motion_render", "camera", "som"],
}
ETAPAS = FLUXOS["motion"]
FLUXO = "motion"


def etapas_de(d):
    return FLUXOS.get(d.get("fluxo"), ETAPAS)
# bloco -> (bloco de origem, campo da base): alerta quando a origem mudou depois
DEPENDE = {"voz": ("roteiro", "base_roteiro_versao"),
           "cenas": ("voz", "base_voz_versao"),
           "render": ("cenas", "base_cenas_versao"),
           "camera": ("cenas", "base_cenas_versao"),
           "som": ("render", "base_render_versao")}
STATUS = {"pendente", "em_andamento", "aguardando_aprovacao", "concluido", "nao_precisa"}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def caminho_estado(pasta):
    return os.path.join(pasta, "_CLAUDE", "projeto.json")


def ler(pasta):
    p = caminho_estado(pasta)
    if not os.path.exists(p):
        sys.exit(f"Sem estado: {p} não existe. Rode a /mg-iniciar.")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def gravar(pasta, dados):
    """Escrita atômica: arquivo temporário na mesma pasta + renomear."""
    p = caminho_estado(pasta)
    d = os.path.dirname(p)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".projeto_", suffix=".tmp", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, p)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def agora():
    return datetime.now().isoformat(timespec="seconds")


def init(pasta, perfil, fluxo=FLUXO):
    if fluxo not in FLUXOS:
        sys.exit(f"Fluxo desconhecido: {fluxo}. Válidos: {', '.join(FLUXOS)}")
    if os.path.exists(caminho_estado(pasta)):
        sys.exit("Estado já existe; nada foi alterado.")
    nome = os.path.basename(os.path.normpath(os.path.abspath(pasta)))
    dados = {
        "projeto": nome,
        "perfil": perfil,
        "fluxo": fluxo,
        "formato": {"largura": 1080, "altura": 1920, "fps": 30},
        "criado_em": agora(),
        "etapas": {e: "pendente" for e in FLUXOS[fluxo]},
        "historico": [],
        "pendencias": [],
    }
    dados["etapas"]["iniciar"] = "em_andamento"
    dados["historico"].append({"quando": agora(), "etapa": "iniciar", "status": "em_andamento"})
    gravar(pasta, dados)
    print(f"Estado criado: {caminho_estado(pasta)} (perfil {perfil}, fluxo {fluxo})")


def resumo(valor, limite=6):
    if isinstance(valor, dict):
        partes = []
        for k, v in valor.items():
            if isinstance(v, (dict, list)):
                partes.append(f"  {k}: {type(v).__name__} ({len(v)})")
            else:
                partes.append(f"  {k}: {v}")
        return "\n".join(partes)
    if isinstance(valor, list):
        linhas = [f"  {len(valor)} itens"]
        for it in valor[:limite]:
            if isinstance(it, dict):
                ident = it.get("id", "?")
                txt = it.get("texto") or it.get("status") or ""
                linhas.append(f"  - {ident}: {str(txt)[:80]}")
            else:
                linhas.append(f"  - {str(it)[:80]}")
        if len(valor) > limite:
            linhas.append(f"  … mais {len(valor) - limite}")
        return "\n".join(linhas)
    return f"  {valor}"


def alertas(d):
    a = []
    if d.get("fluxo") not in FLUXOS:
        a.append("Este estado não é de um fluxo Reels (rode 'converter' com o sim da pessoa).")
    for bloco, (origem, campo) in DEPENDE.items():
        base = (d.get(bloco) or {}).get(campo)
        atual = (d.get(origem) or {}).get("versao")
        if base is not None and atual is not None and base != atual:
            a.append(f"{bloco} foi feito sobre {origem} v{base}, mas {origem} atual é v{atual}.")
    return a


def converter(pasta):
    d = ler(pasta)
    if d.get("fluxo") == FLUXO:
        sys.exit("Já é do fluxo motion; nada foi alterado.")
    antigas = d.get("etapas", {})
    d["etapas_fluxo_anterior"] = antigas
    d["etapas"] = {e: "pendente" for e in ETAPAS}
    d["etapas"]["iniciar"] = antigas.get("iniciar", "em_andamento")
    d["fluxo"] = FLUXO
    d.setdefault("formato", {"largura": 1080, "altura": 1920, "fps": 30})
    d.setdefault("historico", []).append({"quando": agora(), "etapa": "converter", "status": "fluxo motion"})
    gravar(pasta, d)
    print("Convertido para o fluxo motion (etapas antigas guardadas em etapas_fluxo_anterior).")


def contar_aprendizados(pasta):
    p = os.path.join(pasta, "_CLAUDE", "aprendizados.md")
    if not os.path.exists(p):
        return 0
    with open(p, encoding="utf-8") as f:
        return sum(1 for l in f if l.lstrip().startswith("- [ ]"))


def status(pasta):
    d = ler(pasta)
    print(f"Projeto: {d.get('projeto')}  ·  fluxo: {d.get('fluxo')}  ·  perfil: {d.get('perfil')}")
    print("Etapas:")
    for e in etapas_de(d):
        print(f"  {e:<14} {d['etapas'].get(e, 'pendente')}")
    for bloco in ("roteiro", "voz", "transcricao", "cortes", "imagem", "cenas", "render", "camera", "som"):
        b = d.get(bloco) or {}
        if b.get("versao") is not None:
            extra = f", {b['duracao']:.1f}s" if isinstance(b.get("duracao"), (int, float)) else ""
            print(f"  {bloco}: v{b['versao']}{extra}")
    abertas = [p for p in d.get("pendencias", []) if not p.get("resolvida")]
    print(f"Pendências abertas: {len(abertas)}")
    for p in abertas:
        print(f"  - {p['id']} [{p['etapa']}] {p['texto']}")
    al = alertas(d)
    print(f"Alertas: {len(al)}")
    for x in al:
        print(f"  ! {x}")
    print(f"Aprendizados anotados (- [ ]): {contar_aprendizados(pasta)}")


def achar_item(obj, ident):
    if isinstance(obj, dict):
        if obj.get("id") == ident:
            return obj
        for v in obj.values():
            r = achar_item(v, ident)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = achar_item(v, ident)
            if r is not None:
                return r
    return None


def set_campo(pasta, caminho, valor):
    d = ler(pasta)
    try:
        v = json.loads(valor)
    except json.JSONDecodeError:
        v = valor
    alvo = d
    chaves = caminho.split(".")
    for k in chaves[:-1]:
        alvo = alvo.setdefault(k, {})
    alvo[chaves[-1]] = v
    gravar(pasta, d)
    print(f"{caminho} = {json.dumps(v, ensure_ascii=False)}")


def set_etapa(pasta, arg):
    etapa, _, st = arg.partition("=")
    d = ler(pasta)
    if etapa not in etapas_de(d):
        sys.exit(f"Etapa desconhecida: {etapa}. Válidas: {', '.join(etapas_de(d))}")
    if st not in STATUS and not st.startswith("aguardando_"):
        sys.exit(f"Status inválido: {st}. Válidos: {', '.join(sorted(STATUS))}")
    d["etapas"][etapa] = st
    d.setdefault("historico", []).append({"quando": agora(), "etapa": etapa, "status": st})
    gravar(pasta, d)
    print(f"{etapa} = {st}")


def pendencia(pasta, etapa, texto):
    d = ler(pasta)
    ps = d.setdefault("pendencias", [])
    n = max([int(p["id"][1:]) for p in ps if p.get("id", "").startswith("p")] or [0]) + 1
    pid = f"p{n:02d}"
    ps.append({"id": pid, "etapa": etapa, "texto": texto, "criada_em": agora()})
    gravar(pasta, d)
    print(f"Pendência {pid} anotada.")


def resolver(pasta, pid):
    d = ler(pasta)
    for p in d.get("pendencias", []):
        if p.get("id") == pid:
            p["resolvida"] = agora()
            gravar(pasta, d)
            print(f"Pendência {pid} resolvida.")
            return
    sys.exit(f"Pendência {pid} não encontrada.")


def main(a):
    if not a:
        sys.exit(__doc__)
    if a[0] == "init":
        perfil = a[a.index("--perfil") + 1] if "--perfil" in a else "eleva"
        fluxo = a[a.index("--fluxo") + 1] if "--fluxo" in a else FLUXO
        return init(a[1], perfil, fluxo)
    pasta, resto = a[0], a[1:]
    if not resto or resto[0] == "status":
        return status(pasta)
    if resto[0] == "converter":
        return converter(pasta)
    cmd = resto[0]
    if cmd == "--item":
        it = achar_item(ler(pasta), resto[1])
        if it is None:
            sys.exit(f"Item {resto[1]} não encontrado.")
        return print(json.dumps(it, ensure_ascii=False, indent=2))
    if cmd == "--set":
        return set_campo(pasta, resto[1], resto[2])
    if cmd == "--etapa":
        return set_etapa(pasta, resto[1])
    if cmd == "--pendencia":
        return pendencia(pasta, resto[1], resto[2])
    if cmd == "--resolver":
        return resolver(pasta, resto[1])
    d = ler(pasta)
    if cmd not in d:
        sys.exit(f"Bloco '{cmd}' ainda não existe. Blocos: {', '.join(d.keys())}")
    if "--json" in resto:
        return print(json.dumps(d[cmd], ensure_ascii=False, indent=2))
    print(f"{cmd}:")
    print(resumo(d[cmd]))


if __name__ == "__main__":
    main(sys.argv[1:])
