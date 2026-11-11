# -*- coding: utf-8 -*-
"""Kit de assets aprovados (<base>/kit): listar, promover, remover, tamanho. O índice é o kit/indice.json;
o kit/LEIAME.md é gerado dele (não editar o LEIAME à mão).

Uso:
  python kit.py iniciar                 -> cria <base>/kit a partir do kit-base do sistema (não sobrescreve nada)
  python kit.py listar [--tipo componente|peca|marca|lut]
  python kit.py tamanho                 -> quanto ocupa e quantos itens por tipo
  python kit.py promover <pasta vídeo> <id> --arquivo <src/videos/<projeto>/X.tsx> --amostra <png>
                --para "para que serve" [--props "dur, b, titulo…"] [--tamanho "680×420"] [--item mo04]
        -> copia o componente para kit/componentes/<id>/ (importável por "@kit/<id>/<Arquivo>"),
           a amostra para kit/amostras/<id>.png e registra no índice (origem = o vídeo)
  python kit.py remover <id> --confirmado    -> move para kit/_lixo/ (itens "base" são protegidos: recusa)
  python kit.py esvaziar-lixo --confirmado   -> apaga de vez o kit/_lixo/
  python kit.py leiame                       -> regrava o kit/LEIAME.md a partir do índice
Os comandos com --confirmado só rodam depois do "sim" da pessoa no chat.
"""
import json
import os
import re
import shutil
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KIT = caminhos.KIT
INDICE = os.path.join(KIT, "indice.json")


def ler():
    if not os.path.exists(INDICE):
        sys.exit(f"Kit não iniciado em {KIT}. Rode: python kit.py iniciar")
    return json.load(open(INDICE, encoding="utf-8"))


def gravar(ix):
    tmp = INDICE + ".tmp"
    json.dump(ix, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, INDICE)
    leiame(ix)


def tam(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(r, a)) for r, _, fs in os.walk(p) for a in fs)


def leiame(ix=None):
    ix = ix or ler()
    L = ["# Kit — assets aprovados (YouTube 16:9, formato aula)", "",
         "**Gerado pelo `kit.py` a partir do `indice.json`: não edite à mão.** Para mudar, peça ao Claude",
         "(\"remove o kit-xyz do kit\", \"promove o mo04 como kit-…\").", "",
         "Ordem de busca ao planejar e animar: **1) este kit** (reaproveitar como está, só trocando dados por props, ou",
         "inspirar um novo) → **2) referências fixas** (`_sistema/referencias/fixas/`) → **3) referências do vídeo**",
         "(`videos/<vídeo>/Referencias/`). Referência nunca entra como está: é refeita nativa no Remotion.", "",
         "Itens **base** são o padrão do formato e não podem ser removidos.", ""]
    por = {}
    for x in ix["itens"]:
        por.setdefault(x["tipo"], []).append(x)
    nomes = {"peca": "Peças do formato (Remotion, `@base/…`)", "componente": "Componentes aprovados (`@kit/<id>/…`)",
             "marca": "Marca", "lut": "Cor (LUTs)"}
    for tipo in ("peca", "componente", "marca", "lut"):
        lst = por.get(tipo, [])
        L += [f"## {nomes[tipo]}", ""]
        if not lst:
            L += ["_(nenhum ainda: cresce no fim de cada vídeo aprovado)_", ""]
            continue
        L += ["| id | base | para que serve | onde | amostra | props / tamanho | origem |", "|---|---|---|---|---|---|---|"]
        for x in lst:
            am = f"![]({x['amostra']})" if x.get("amostra") else ""
            pt = " · ".join(v for v in (x.get("props"), x.get("tamanho")) if v)
            L.append(f"| `{x['id']}` | {'sim' if x.get('base') else ''} | {x.get('para', '')} | `{x.get('onde', '')}` | {am} | {pt} | {x.get('origem', '')} |")
        L.append("")
    open(os.path.join(KIT, "LEIAME.md"), "w", encoding="utf-8").write("\n".join(L))


def iniciar():
    src = caminhos.KIT_BASE
    for raiz, _, arqs in os.walk(src):
        for a in arqs:
            o = os.path.join(raiz, a)
            dst = os.path.join(KIT, os.path.relpath(o, src))
            if not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(o, dst)
    for sub in ("componentes", "amostras", "luts", "_lixo"):
        os.makedirs(os.path.join(KIT, sub), exist_ok=True)
    leiame()
    print(f"kit pronto em {KIT}")


def listar(tipo=None):
    for x in ler()["itens"]:
        if tipo and x["tipo"] != tipo:
            continue
        print(f"{x['id']:28} {x['tipo']:10} {'BASE ' if x.get('base') else '     '}{x.get('para', '')[:70]}  [{x.get('onde', '')}]")


def tamanho():
    ix = ler()
    print(f"kit: {tam(KIT) / 1024 ** 2:.1f} MB em {KIT}")
    por = {}
    for x in ix["itens"]:
        por[x["tipo"]] = por.get(x["tipo"], 0) + 1
    print("itens: " + ", ".join(f"{k} {v}" for k, v in sorted(por.items())))
    lixo = os.path.join(KIT, "_lixo")
    if os.path.isdir(lixo) and os.listdir(lixo):
        print(f"_lixo: {tam(lixo) / 1024 ** 2:.1f} MB (esvaziar com o 'sim' da pessoa)")


def promover(pasta, kid, arquivo, amostra, para, props, tamanho_txt, item):
    ix = ler()
    if not re.match(r"^kit-[a-z0-9-]+$", kid):
        sys.exit("id do kit: kit-<nome-curto> (minúsculas e hífen), ex.: kit-citacao-pesquisa")
    if any(x["id"] == kid for x in ix["itens"]):
        sys.exit(f"{kid} já existe no kit (escolha outro id ou remova o antigo)")
    src = arquivo if os.path.isabs(arquivo) else os.path.join(caminhos.REMOTION, arquivo)
    if not os.path.exists(src):
        sys.exit(f"não achei {src}")
    codigo = open(src, encoding="utf-8").read()
    locais = re.findall(r'from\s+"(\.{1,2}/[^"]+)"', codigo)
    if locais:
        print("AVISO: o componente importa arquivos locais do vídeo " + ", ".join(locais)
              + " — copie-os junto ou troque por @base/… antes de promover.")
    if re.search(r"\b(exemplo|lorem)\b", codigo, re.I):
        print("AVISO: o código tem texto de exemplo; o componente do kit recebe tudo por props.")
    dd = os.path.join(KIT, "componentes", kid)
    os.makedirs(dd, exist_ok=True)
    shutil.copy2(src, os.path.join(dd, os.path.basename(src)))
    am_rel = ""
    if amostra:
        os.makedirs(os.path.join(KIT, "amostras"), exist_ok=True)
        shutil.copy2(amostra, os.path.join(KIT, "amostras", f"{kid}.png"))
        am_rel = f"amostras/{kid}.png"
    ix["itens"].append({"id": kid, "tipo": "componente", "base": False, "para": para, "props": props, "tamanho": tamanho_txt,
                        "onde": f"@kit/{kid}/{os.path.basename(src)[:-4]}", "amostra": am_rel,
                        "origem": f"{os.path.basename(os.path.normpath(pasta))}" + (f" ({item})" if item else ""),
                        "criado": datetime.now().isoformat(timespec="seconds")})
    gravar(ix)
    print(f"promovido: {kid} -> {dd}")


def remover(kid, confirmado):
    if not confirmado:
        sys.exit("Faltou --confirmado: só remova depois do 'sim' da pessoa.")
    ix = ler()
    x = next((i for i in ix["itens"] if i["id"] == kid), None)
    if not x:
        sys.exit(f"{kid} não está no kit")
    if x.get("base"):
        sys.exit(f"{kid} é do kit base (padrão do formato) e não pode ser removido.")
    destino = os.path.join(KIT, "_lixo", f"{kid}_{datetime.now():%Y%m%d-%H%M}")
    os.makedirs(destino, exist_ok=True)
    for p in (os.path.join(KIT, "componentes", kid), os.path.join(KIT, x.get("amostra") or "_nada_")):
        if os.path.exists(p):
            shutil.move(p, os.path.join(destino, os.path.basename(p)))
    ix["itens"] = [i for i in ix["itens"] if i["id"] != kid]
    gravar(ix)
    print(f"removido do kit: {kid} (guardado em {destino}; 'esvaziar-lixo' apaga de vez)")


def esvaziar(confirmado):
    if not confirmado:
        sys.exit("Faltou --confirmado.")
    lixo = os.path.join(KIT, "_lixo")
    n = tam(lixo) if os.path.isdir(lixo) else 0
    if os.path.isdir(lixo):
        shutil.rmtree(lixo)
    os.makedirs(lixo, exist_ok=True)
    print(f"_lixo do kit esvaziado ({n / 1024 ** 2:.1f} MB)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)

    def opt(n, dv=None):
        return a[a.index(n) + 1] if n in a else dv

    c = a[0]
    if c == "iniciar":
        iniciar()
    elif c == "listar":
        listar(opt("--tipo"))
    elif c == "tamanho":
        tamanho()
    elif c == "leiame":
        leiame()
    elif c == "promover" and len(a) >= 3:
        promover(a[1], a[2], opt("--arquivo"), opt("--amostra"), opt("--para", ""), opt("--props", ""),
                 opt("--tamanho", ""), opt("--item"))
    elif c == "remover" and len(a) >= 2:
        remover(a[1], "--confirmado" in a)
    elif c == "esvaziar-lixo":
        esvaziar("--confirmado" in a)
    else:
        sys.exit(__doc__)
