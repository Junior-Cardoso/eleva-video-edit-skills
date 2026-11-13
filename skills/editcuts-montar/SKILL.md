---
name: editcuts-montar
description: "Monta cada corte vertical: recorte 9:16 seguindo o rosto (troca leve de enquadramento nos jump cuts; quem fala, se houver mais de uma pessoa), legenda palavra por palavra com palavras-chave em laranja, cor e o encerramento vertical da Eleva. Mostra prévia e quadros de cada corte no chat. Use em /editcuts-montar, após a editcuts-selecao."
---

# editcuts-montar

Transforma cada corte aprovado num vídeo vertical para conferir. Sem componentes de motion, logo ou rodapé: só a pessoa, a legenda e o
encerramento.

- **Lê:** `cuts.itens` (segmentos, legenda, foco), `cuts.origem`, `cor.lut` (projeto) ou `cuts.lut` (bruto).
- **Escreve:** legendas (`_CLAUDE/cuts/legendas/`), cache de rostos (`_CLAUDE/cuts/rostos.json`), prévias (`_CLAUDE/previas/corte_cNN_vNN.mp4`)
  e quadros; `cuts.itens[].previa`.
- **Próximo passo:** `/editcuts-final`

Se `cuts.selecao` não estiver `concluido`, pare e sugira terminá-la.

## Passo a passo
1. `cuts.montar = em_andamento`.
2. **Cor** (só na primeira vez):
   - `projeto`: usa a LUT aprovada do vídeo aula (nada a perguntar).
   - `bruto`: mostre um quadro antes/depois com `kit/luts/eleva_fraca_v01.cube` (`cor_amostras.py` não serve aqui; faça um quadro com
     `ffmpeg … lut3d=…`) e, com o "ok", `estado.py <pasta> --set cuts.lut "luts/eleva_fraca_v01.cube"` (e `cuts.vinheta_angulo` se quiser
     vinheta). Sem "ok": sem cor.
   - `mp4_editado`: sem cor.
3. **Prévia de cada corte** (em segundo plano, um por vez): `<PY> <S>/render_cuts.py <pasta> c01 --previa --quadros 1.5,<meio>,<fim-8>`.
   Olhe os quadros antes de mostrar: rosto inteiro e com espaço em cima, legenda legível e longe do rosto, nada de borda preta, encerramento
   no fim. Envie a prévia e os quadros no chat.
4. **Ajustes de enquadramento:** rosto cortado ou mal centrado num segmento → `foco` nesse segmento (na seleção, `cuts.py` de novo);
   duas pessoas → `foco` em quem fala. Legenda: chaves erradas ou grafia → `chaves` na seleção ou `transcricao.correcoes`, e `cuts.py` de novo.

## Script
| Script | Uso | Armadilhas |
|---|---|---|
| `render_cuts.py` | `<pasta> <c01\|c01,c02\|todos> [--previa] [--quadros s,s] [--sem-legenda] [--lufs -14]` | a legenda é a composição Remotion `legenda-vertical` (renderiza a cada vez); a cor vem da origem; recorte nunca sai do quadro |

## Resumo no chat
Uma linha por corte (duração, enquadramento, observação), as prévias e os quadros. `cuts.montar = aguardando_aprovacao`.

## Revisão
Por id e tempo: "c02 em 0:12 o rosto está cortado", "c01 legenda: 'Sebrae' com S", "c03 a chave é 'dono', não 'empresa'". Ajuste só o citado e
mostre a prévia de novo. Preferências que valem para outros cortes → caderno de aprendizados.

## Aprovação
`cuts.montar = concluido`. **"Pode dar `/clear` e digitar `/editcuts` para seguir."**

## Regras comuns
`~/.claude/skills/editar/regras-comuns.md` e a seção Cortes de `~/.claude/skills/editcuts/SKILL.md`.

## Regras
- Nunca colocar componentes de motion, logo ou rodapé nos cortes. Nunca mover, renomear ou apagar arquivos da pessoa.
