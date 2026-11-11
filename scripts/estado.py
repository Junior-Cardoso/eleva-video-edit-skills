# -*- coding: utf-8 -*-
"""Estado do vídeo (_CLAUDE/projeto.json): lê e muda por partes.

Uso:
  py estado.py init <pasta> [--perfil eleva]
  py estado.py <pasta> status
  py estado.py <pasta> <bloco> [--json]
  py estado.py <pasta> --item <id>
  py estado.py <pasta> --set <caminho.com.pontos> <valor>     (valor em JSON, ou texto)
  py estado.py <pasta> --etapa <etapa>=<status>
  py estado.py <pasta> --pendencia <etapa> "<texto>"
  py estado.py <pasta> --resolver <id>
"""
import json
import os
import sys
import tempfile
from datetime import datetime

ETAPAS = ["iniciar", "preparar", "cortes", "motion_mapa", "assets",
          "motion_render", "camera", "cor", "sfx", "final"]
STATUS = {"pendente", "em_andamento", "aguardando_aprovacao", "concluido", "nao_precisa"}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def caminho_estado(pasta):
    return os.path.join(pasta, "_CLAUDE", "projeto.json")


def ler(pasta):
    p = caminho_estado(pasta)
    if not os.path.exists(p):
        sys.exit(f"Sem estado: {p} não existe. Rode a /edit-iniciar.")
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


def init(pasta, perfil):
    if os.path.exists(caminho_estado(pasta)):
        sys.exit("Estado já existe; nada foi alterado.")
    nome = os.path.basename(os.path.normpath(os.path.abspath(pasta)))
    dados = {
        "projeto": nome,
        "perfil": perfil,
        "criado_em": agora(),
        "etapas": {e: "pendente" for e in ETAPAS},
        "historico": [],
        "pendencias": [],
    }
    dados["etapas"]["iniciar"] = "em_andamento"
    dados["historico"].append({"quando": agora(), "etapa": "iniciar", "status": "em_andamento"})
    gravar(pasta, dados)
    print(f"Estado criado: {caminho_estado(pasta)} (perfil {perfil})")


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
    cv = (d.get("cortes") or {}).get("versao")
    for bloco in ("motions", "camera", "cor", "sfx", "final"):
        base = (d.get(bloco) or {}).get("base_cortes_versao")
        if cv is not None and base is not None and base != cv:
            a.append(f"{bloco} foi feito sobre o corte v{base}, mas o corte atual é v{cv}.")
    return a


def contar_aprendizados(pasta):
    p = os.path.join(pasta, "_CLAUDE", "aprendizados.md")
    if not os.path.exists(p):
        return 0
    with open(p, encoding="utf-8") as f:
        return sum(1 for l in f if l.lstrip().startswith("- [ ]"))


def status(pasta):
    d = ler(pasta)
    print(f"Projeto: {d.get('projeto')}  ·  perfil: {d.get('perfil')}")
    print("Etapas:")
    for e in ETAPAS:
        print(f"  {e:<14} {d['etapas'].get(e, 'pendente')}")
    trechos = (d.get("motions") or {}).get("trechos") or {}
    for bloco in ("motions", "camera", "sfx"):
        t = (d.get(bloco) or {}).get("trechos")
        if t:
            print(f"Trechos {bloco}: " + ", ".join(f"{k}={v}" for k, v in t.items()))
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
    if etapa not in ETAPAS:
        sys.exit(f"Etapa desconhecida: {etapa}. Válidas: {', '.join(ETAPAS)}")
    if st not in STATUS and not st.startswith("aguardando_"):
        sys.exit(f"Status inválido: {st}. Válidos: {', '.join(sorted(STATUS))}")
    d = ler(pasta)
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
        return init(a[1], perfil)
    pasta, resto = a[0], a[1:]
    if not resto or resto[0] == "status":
        return status(pasta)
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
