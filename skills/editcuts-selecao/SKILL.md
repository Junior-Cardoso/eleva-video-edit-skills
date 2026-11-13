---
name: editcuts-selecao
description: "Escolhe os cortes verticais pela transcrição do WhisperX: propõe 3–6 trechos de 30–60 s com começo forte (a primeira frase é o gancho) e fim que fecha a ideia, tira erros, repetições e pausas dentro de cada um, e grava os segmentos e a legenda de cada corte. Aprova no chat (lista e prévia curta). Use em /editcuts-selecao, após a editcuts-preparar."
---

# editcuts-selecao

A etapa que decide se o corte funciona sozinho. Lê a fala inteira, propõe os cortes, a pessoa escolhe, e o script calcula as bordas.

- **Lê:** `_CLAUDE/preparar/frases.md` (por frase); `cuts.preferencias`, `cuts.graficos`, `decupagem`, `transcricao.correcoes`; no projeto aula,
  também `_CLAUDE/briefing.md` (tema, pontos-chave).
- **Escreve:** `_CLAUDE/cuts/selecao_vNN.json`; `cuts.itens` (segmentos `c01s01`…, encerramento `c01fec`, legenda); relatório.
- **Próximo passo:** `/editcuts-montar`

## Ofício
- **Um corte é uma ideia completa:** quem só vê aqueles 30–60 s entende o assunto e sai com algo (uma virada, um número, um conselho).
- **Começo = gancho:** a primeira frase prende sozinha (pergunta, número forte, afirmação que contraria o senso comum, promessa). Nada de
  começar no meio do raciocínio ("e aí", "então, como eu disse"). Se a frase forte vem depois, pode **trazer ela para o começo** como um
  trecho próprio no `manter` (antes do resto), desde que o sentido continue certo.
- **Fim que fecha:** termina numa conclusão, numa frase de efeito ou num conselho — nunca no meio de uma frase ou de uma lista. Logo depois
  vem o encerramento (card de seguir): não precisa de "me siga" falado.
- **Dentro do corte:** fica o último take bom; saem erros, repetições, hesitações e pausas longas (mesmo ofício da `edit-cortes`). Pode pular
  frases do meio que não fazem falta para encurtar (duas ou mais faixas em `manter`), sem mudar o sentido do que foi dito.
- **Duração:** fala de 30–60 s (o script avisa fora disso). Mais curto, se a ideia fecha antes.
- **Variedade:** cortes de assuntos diferentes; não repetir o mesmo argumento.
- **Evitar:** trechos com gráfico gravado (MP4 editado), dados sensíveis, assuntos que a pessoa vetou; frases que dependem do que veio antes
  ("como eu falei", "isso aqui que eu mostrei").
- **Chaves da legenda:** 2–5 palavras ou expressões por corte que viram laranja (números já viram sozinhos). Poucas: só o que pesa.
- **Mais de uma pessoa:** diga, por segmento, em quem o recorte fica (`foco`: `esq`, `dir` ou o x em px do bruto), pela transcrição
  (falantes) e por um quadro do trecho.

## Passo a passo
1. `cuts.selecao = em_andamento`. Ler `frases.md` inteiro.
2. Propor a lista (3–6), uma linha por corte: `c01 · 12:40–13:35 (≈ 42 s) · "Se você sumisse 30 dias…" → "…a empresa para." · por quê`.
   Na dúvida entre dois começos, mostre os dois. Espere a escolha (pode ser "c01, c03 e c05", "c02 mais curto").
3. Escrever `_CLAUDE/cuts/selecao_vNN.json` (formato no topo do `cuts.py`) com os índices de palavra (`i_ini`/`i_fim` em `frases.json`;
   para cortar dentro de uma frase, liste as palavras com índice por script).
4. `<PY> <S>/cuts.py <pasta> _CLAUDE/cuts/selecao_vNN.json` → segmentos e legenda; ler o relatório e os avisos.
5. Prévia rápida de um corte (o primeiro) para conferir o sentido e o ritmo: `render_cuts.py <pasta> c01 --previa` (a montagem fina é na
   próxima etapa; aqui o que importa é o corte de fala).

## Resumo no chat
Os cortes escolhidos (id, título, duração da fala, primeira e última frase, chaves), avisos, a prévia. `cuts.selecao = aguardando_aprovacao`.

## Revisão
Por id: "c02 começa em 'Se você…'", "c03 termina antes de 'e outra coisa'", "c01 tira a parte do exemplo". Nova seleção (`_vNN`), `cuts.py` de
novo (o status dos cortes que não mudaram é mantido).

## Aprovação
`cuts.selecao = concluido` e o status de cada corte: `estado.py <pasta> --cut-status c01=aprovado,c02=aprovado,c04=fora`. **"Pode dar `/clear` e digitar `/editcuts` para seguir."**

## Regras comuns
`~/.claude/skills/editar/regras-comuns.md` e a seção Cortes de `~/.claude/skills/editcuts/SKILL.md`.

## Regras
- Nunca mudar o sentido do que a pessoa disse ao juntar trechos. Nunca mover, renomear ou apagar arquivos da pessoa.
