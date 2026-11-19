---
name: editcuts-iniciar
description: "Começa os cortes verticais para Reels/Shorts: pergunta de onde vêm (vídeo bruto não editado, um vídeo aula deste fluxo em andamento ou pronto, ou um MP4 já editado por fora), cria ou reaproveita a pasta e o estado (bloco cuts), e anota quem fala, quantos cortes e o que a pessoa já tem em mente. Use em /editcuts-iniciar, ou no fim do /edit-final quando o editor quiser gerar cortes."
---

# editcuts-iniciar

- **Lê:** a pasta atual (vídeo aula existente?) e o que a pessoa disser.
- **Escreve:** bloco `cuts` no estado (`origem`, etapas, preferências); pasta nova em `<base>/videos/` quando não há vídeo aula.
- **Próximo passo:** `/editcuts-preparar` (ou direto `/editcuts-selecao`, se a origem for `projeto` com transcrição pronta)

## Passo a passo
0. **Reaproveitar?** Se os cortes vêm de um projeto de outro fluxo (videomotion ou motion com bruto), use
   `<PY> <S>/derivar.py <origem> cuts` (`~/.claude/skills/editar/reaproveitar.md`); de um vídeo aula, fica na mesma pasta.
1. **De onde vêm os cortes?** Pergunte sempre (com a sugestão já marcada pelo que a pasta mostra):
   - **Vídeo aula deste fluxo** (`projeto`): a pasta atual tem `_CLAUDE/projeto.json` com transcrição. Reaproveita transcrição, decupagem,
     correções e cor. Os cortes saem do **bruto**, sem componentes, logo nem rodapé. `estado.py <pasta> --cuts-iniciar projeto`.
   - **Vídeo bruto não editado** (`bruto`): crie `<base>/videos/AAAA-MM-DD_Cortes-<nome>/` com `Brutos/`, `Docs/`, `Renders/`, `_CLAUDE/`,
     peça para a pessoa **copiar** o bruto para `Brutos/`, e `estado.py init <pasta> --perfil eleva --fluxo cuts`; depois
     `estado.py <pasta> --set cuts.origem bruto`.
   - **MP4 já editado por fora** (`mp4_editado`): igual ao bruto (pasta nova, `--fluxo cuts`), `cuts.origem = mp4_editado`. Avise que
     gráficos já gravados na imagem não saem: a seleção evita esses trechos.
2. **Minutagem primeiro** (origem `bruto` ou `mp4_editado`; sozinha, antes das outras): "Já sabe de quais trechos quer tirar os cortes
   (minutagem do que fica ou do que sai)? Com ela eu transcrevo só esses trechos, em vez do vídeo inteiro." Se tiver, converta para o
   formato da decupagem (`MANTER`/`CORTAR`/`fim`, como na `edit-iniciar`) e grave `_CLAUDE/decupagem.txt`; se for ver depois, anote
   `cuts.preferencias.decupagem = "depois"` (a `editcuts-preparar` pergunta de novo antes de transcrever).
3. **Demais perguntas** (num bloco, cada uma com a sugestão):
   - Quem fala (nomes)? Uma pessoa no centro (o comum) ou mais? *Ajuda a decidir o enquadramento.*
   - Quantos cortes? *Sugestão: eu proponho 3–6, de 30–60 s, e você escolhe.*
   - Já tem assuntos em mente (sem minutagem)? *A seleção procura por eles na transcrição.*
   - Algum assunto que não pode virar corte?
4. Grave: `estado.py <pasta> --set cuts.preferencias '{"pessoas": [...], "quantos": "3-6", "trechos": [...], "evitar": [...],
   "decupagem": true}'` (`decupagem`: `true` · `"depois"` · `false`).
5. `cuts.iniciar = concluido` (`estado.py <pasta> --etapa cuts.iniciar=concluido`). Se a origem é `projeto` e a transcrição já existe,
   marque também `cuts.preparar = nao_precisa`.

## Resumo no chat
Origem, pasta, minutagem (se veio), respostas, próximo passo. **"Pode dar `/clear` e digitar `/editcuts` para seguir."**

## Regras comuns
`~/.claude/skills/editar/regras-comuns.md` e a seção Cortes de `~/.claude/skills/editcuts/SKILL.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos da pessoa. Num vídeo aula, não mexer em nada do fluxo principal (só o bloco `cuts`).
