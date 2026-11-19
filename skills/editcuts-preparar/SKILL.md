---
name: editcuts-preparar
description: "Prepara o vídeo dos cortes verticais: inventário, decupagem (se houver), transcrição local com WhisperX (tempo por palavra), silêncios e frases — os mesmos scripts da edit-preparar. Pula quando os cortes vêm de um vídeo aula já transcrito. Use em /editcuts-preparar, após a editcuts-iniciar."
---

# editcuts-preparar

Igual à `edit-preparar` do fluxo principal, só o que os cortes precisam. **Leia a `~/.claude/skills/edit-preparar/SKILL.md`** e siga o
ofício e os scripts de lá (`inventario.py`, `decupagem.py`, `transcrever.py`, `recuperar.py`, `silencios.py`, `frases.py`), com estas
diferenças:

- **Origem `projeto` com `_CLAUDE/preparar/frases.md` pronto:** nada a fazer → `estado.py <pasta> --etapa cuts.preparar=nao_precisa`.
- **Minutagem antes de transcrever:** a mesma trava da `edit-preparar` (lendo `cuts.preferencias.decupagem` no lugar de
  `inicio.decupagem`). A pergunta aqui é "já sabe de quais trechos quer tirar os cortes?": com a minutagem, só esses trechos são
  transcritos e a seleção procura só neles.
- **Notas faladas e material de apoio:** não precisam (os cortes não têm componentes). Quem fala (`--falantes`): só se houver mais de
  uma pessoa e a pessoa quiser (token só pela variável `HF_TOKEN`, como lá).
- **MP4 já editado:** a transcrição é do MP4 inteiro (ele é o "bruto" deste estado). Tire alguns quadros espalhados
  (`ffmpeg -ss <t> -frames:v 1`) e anote em `cuts.graficos` os trechos com gráfico ou letreiro gravado na imagem (a seleção evita).
- Etapas no estado: `cuts.preparar` (não as do fluxo principal).

## Resumo no chat
Duração, palavras/frases, alertas, falantes, trechos com gráfico gravado (MP4). `cuts.preparar = aguardando_aprovacao`; com o "ok",
`concluido` e **"Pode dar `/clear` e digitar `/editcuts` para seguir."**

## Regras comuns
`~/.claude/skills/editar/regras-comuns.md` e a seção Cortes de `~/.claude/skills/editcuts/SKILL.md`.
