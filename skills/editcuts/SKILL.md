---
name: editcuts
description: "Ponto de entrada dos cortes verticais para Reels/Shorts (9:16) do eleva-video-edit-skills: trechos de um vídeo bruto, de um vídeo aula do fluxo (em andamento ou pronto) ou de um MP4 já editado, só com a pessoa falando enquadrada, legenda palavra por palavra e o encerramento vertical da Eleva — sem componentes de motion. Mostra onde os cortes estão e abre a etapa certa. Use em /editcuts, ao retomar os cortes depois de um /clear, ou quando a pessoa perguntar em que pé estão os cortes."
---

# editcuts

Fluxo: editcuts-iniciar → editcuts-preparar → editcuts-selecao → editcuts-montar → editcuts-final

Antes de tudo, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão) e a seção **Cortes** abaixo.

| Etapa | Skill | O que entrega | Revisão (no chat) |
|---|---|---|---|
| iniciar | `/editcuts-iniciar` | origem (bruto, projeto aula, MP4 editado), pasta, estado | respostas |
| preparar | `/editcuts-preparar` | transcrição com tempo por palavra (pula se veio do projeto aula) | amostra das frases |
| selecao | `/editcuts-selecao` | 3–6 cortes de 30–60 s escolhidos pela transcrição, cada um com começo forte e fim que fecha a ideia | lista + prévia curta |
| montar | `/editcuts-montar` | enquadramento 9:16 pelo rosto, legenda palavra por palavra, cor, encerramento | prévia e quadros de cada corte |
| final | `/editcuts-final` | MP4 1080×1920 −14 LUFS + `.srt` por corte, limpeza | os finais |

## /editcuts
1. **Sem estado de cortes:** se a pasta atual não tem `_CLAUDE/projeto.json` com o bloco `cuts`, ofereça a `/editcuts-iniciar`.
2. **Status:** `<PY> <S>/estado.py <pasta> status` (a parte "Cortes para Reels") e `<PY> <S>/limpeza.py verificar`. Mostre curto: etapas,
   cortes (id, duração, status), pendências.
3. **Próximo passo:** diga qual é e pergunte se segue; com o "sim", abra a skill da etapa. Etapa aguardando revisão: continuar nela.
4. **Uma etapa por vez.** `/clear` é sempre da pessoa. Ao fim de cada etapa: **"Pode dar `/clear` e digitar `/editcuts` para seguir."**
5. Modelo: iniciar e preparar → leve/intermediário; seleção → o mais capaz (alto); montar e final → o mais capaz (médio).

## Cortes (regras deste fluxo)
- **Formato:** vertical 9:16, 1080×1920, 30 fps. Cada corte = fala (30–60 s) + **encerramento vertical** (`kit/marca/<perfil>/vertical/`,
  6,2 s, card de seguir). **Sem abertura** (o corte começa direto na fala: a primeira frase é o gancho).
- **Só a pessoa e a legenda:** nada dos componentes de motion, do logo fixo ou do rodapé do vídeo aula. Sem música, sem efeitos.
- **Origem** (gravada em `cuts.origem`): `bruto` (vídeo não editado), `projeto` (vídeo aula deste fluxo: reaproveita transcrição, decupagem,
  correções e a LUT; os cortes saem do bruto, nunca do render final com componentes) ou `mp4_editado` (vídeo pronto feito por fora:
  transcreve; se tiver gráfico gravado na imagem, evitar esses trechos ou enquadrar sem eles).
- **Enquadramento:** recorte 9:16 do quadro inteiro centrado no rosto (olhos a ~36% da altura). Nos jump cuts, troca leve aberto/fechado para
  disfarçar o pulo. Com duas ou mais pessoas, o recorte vai para quem fala (`foco` por segmento, decidido pela transcrição e pelos quadros).
- **Legenda:** palavra por palavra, no lugar final, palavra-chave em laranja (Manrope 700/800, sombra suave), uma frase por vez, no
  terço de baixo sem cobrir o rosto. Grafia pelas `transcricao.correcoes`. Sempre também o `.srt`.
- **Cor:** projeto → a mesma LUT do vídeo; bruto → a LUT fraca da Eleva com antes/depois aprovado; MP4 editado → como veio.
- **Volume:** −14 LUFS, pico −1 dBTP.
- **Ids:** cortes `c01`…, segmentos `c01s01`…, encerramento `c01fec`. Ajustes pelo id ("c02 começa na frase X", "c03 tira o c03s02").
- Pastas: os cortes ficam no vídeo de origem (`_CLAUDE/cuts/`, prévias em `_CLAUDE/previas/`, finais em `Renders/cortes/`).

## Regras
- Não renderizar nem decidir cortes aqui: isso é das etapas. Nunca mover, renomear ou apagar arquivos da pessoa.
