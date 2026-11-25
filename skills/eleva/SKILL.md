---
name: eleva
description: "Fluxo simples e padronizado de edição Eleva: a pessoa escolhe o formato (aula 16:9 ou cortes 9:16), manda o bruto e aprova os cortes; o resto (componentes de modelos fixos, logo, rodapé, cor, câmera, efeitos, −14 LUFS, .srt) sai sozinho no Padrão Eleva, com só 2 paradas e pouco gasto de tokens. Use em /eleva, ou quando a pessoa quiser editar rápido sem passar etapa por etapa. Para controle fino de cada etapa, o /editar continua existindo."
---

# /eleva — 3 toques, 2 paradas

`<PY>` = `<base>/_ferramentas/.venv/Scripts/python.exe`, `<S>` = `<base>/_sistema/scripts` (`python <S>/caminhos.py` mostra).
Sem `skills/editar/config.json` (primeiro uso): mande a pessoa rodar `/editar` uma vez (escolhe a base e instala); depois volte.
O Padrão Eleva fica em `padrao.json` (nesta pasta). Não pergunte o que ele já decide.

## Fluxo
1. **Entrada** (`/eleva aula D:\bruto.mp4`). Falta formato ou bruto → pergunte só isso, numa frase. Aceite junto, se vier:
   minutagem dos cortes (texto → salve como `decupagem.txt` no formato MANTER/CORTAR/GANCHO e passe `--decupagem`), tema, nome e cargo
   para o rodapé, roteiro ou pesquisas com fonte. Não faça entrevista.
   `<PY> <S>/eleva.py novo <aula|cortes> "<bruto>" --nome <Tema> [--decupagem <arq>]`
   `<PY> <S>/eleva.py preparar "<pasta>"` em segundo plano (WhisperX: minutos). Sem placa de vídeo, o script avisa; aí `--cpu`.
2. **PARADA 1: cortes.** Leia `_CLAUDE/preparar/frases.md` **uma vez** (é a única leitura grande do fluxo). Escreva `cortes.json`
   (formato no topo do `eleva.py`) por ids de frase:
   - aula: tire erros, regravações (fica o último take bom), notas faladas e enrolação; gancho = a frase mais forte (pergunta,
     número, provocação), 1 só. Com minutagem, ela manda.
   - cortes: 3–6 de 30–60 s, primeira frase forte, fim que fecha a ideia; `chaves` = 1–3 palavras por corte.
   Mostre em no máximo 10 linhas (gancho + blocos com tempo, ou a lista dos cortes) e pergunte "ok?". Com o ok:
   `<PY> <S>/eleva.py cortes "<pasta>" <cortes.json>` (cortes 9:16 já devolvem as prévias → vá para a PARADA 2).
3. **Montagem automática (aula), sem perguntar.** Com o `frases.md` que você já leu, escreva `plano.json`:
   - 2–3 componentes por minuto, só nos momentos fortes; um `tema` no começo de cada bloco; `dado` quando um número é dito;
     `frase` para a ideia central; `lista` quando ele enumera; `citacao` **só** com texto e fonte reais (do roteiro ou da
     pessoa; sem fonte, use `frase`); 1 `cta` quando ele pede inscrição. `palavra` = a palavra exata dita no destaque.
   - 2–4 `punches` nas frases de impacto; `rodape` se souber nome e cargo.
   `<PY> <S>/eleva.py montar "<pasta>" <plano.json>` em segundo plano (renders: minutos).
4. **PARADA 2: prévia.** Envie a prévia com SendUserFile. Diga em 2 linhas o que entrou (`mo01 tema, mo02 dado…`) e os avisos.
   - "ok" → `<PY> <S>/eleva.py final "<pasta>"` (cortes de um vídeo aula: `--verticais`) em segundo plano → envie o MP4 e o .srt.
   - Ajuste por id: mude só o item no `plano.json`/`cortes.json` e rode de novo o mesmo comando (`montar` ou `cortes`).
     "tira o mo03" → remova; "mo02 do outro lado" → `"lado"`; "sem punch em f014" → tire do `punches`; corte → `cortes.json`.
5. **Fim.** Ofereça numa linha reaproveitar o mesmo bruto: cortes verticais (`<PY> <S>/derivar.py "<pasta>" cuts` →
   `eleva.py cortes` com `{"cortes": [...]}` → `eleva.py final --verticais`), ou `/videomotion` e `/motion` (fluxos completos).

## Economia de tokens (sempre)
- Leia só o `frases.md` (uma vez) e o resumo que cada comando imprime. Nada de `palavras.json`, `eleva.log`, `fala_sequencia.md`
  ou relatórios, a não ser que um comando falhe (aí leia só a cauda do `_CLAUDE/eleva.log`).
- Não abra imagens nem quadros. A prévia vai direto para a pessoa; só olhe um quadro se ela apontar um problema visual.
- Não carregue as skills `edit-*`/`editcuts-*`: o `eleva.py` já chama os scripts delas com o Padrão Eleva.
- Comando longo → segundo plano; não fique conferindo o andamento.
- Respostas curtas: o que mudou e a próxima parada.

## Nunca
- Apagar ou mover arquivo da pessoa sem o "sim" (o bruto é ligado, não movido). Pedir ou digitar token (HF_TOKEN é da pessoa).
- Inventar dado, citação ou fonte. Escrever componente novo em TSX dentro deste fluxo: se a pessoa quiser um componente que os
  modelos (`tema`, `dado`, `frase`, `citacao`, `lista`, `cta`) não cobrem, diga que isso é no `/editar`.
- Mudar o `padrao.json` ou `remotion-base/src/base/modelos.tsx` sem o "sim": muda todos os vídeos.
