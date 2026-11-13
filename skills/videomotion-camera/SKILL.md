---
name: videomotion-camera
description: "Desenha a câmera do videomotion depois do render aprovado: no motion de cima, zooms, punches, deslizes e transições com desfoque de movimento (chicote, atravessa); na pessoa, troca de plano a cada corte, punch na frase forte e chegada com movimento ao sair de uma tela cheia. Gera o camera.json, renderiza a prévia e a imagem nova. Use em /videomotion-camera, após a videomotion-render."
---

# videomotion-camera

Igual à `motion-camera` (leia o vocabulário e o ofício dela uma vez), com duas câmeras no quadro:

- **Câmera do motion** (a parte animada de cima, ou o motion em tela cheia): o mesmo vocabulário da `motion-camera` (`revela`, `aproxima`, `punch`, `desliza`, `segue`, `vai`, `chicote`, `atravessa`), dentro da faixa do motion. Nunca invade a linha da legenda nem o card da pessoa.
- **Câmera da pessoa** (o vídeo, no card ou em tela cheia), herdada da `edit-camera`:
  - **Troca de plano a cada corte:** aberto ↔ fechado (~+12–20%), escolhido por onde a câmera de fato terminou no take anterior. É o principal disfarce dos cortes de erro. Primeiro segmento e capítulo novo começam abertos.
  - **Punch** na frase forte (+5–7%, ~0,3s, volta no próximo corte).
  - **Saída da tela cheia:** a pessoa chega com movimento (~0,4s, `expoOut`) quando o card encolhe, nunca parada.
  - **Olhos a ~35% da altura** no plano fechado (do bloco `imagem`); nunca mostrar a borda do vídeo; não seguir o rosto quadro a quadro.
- **Transições de modo** (card ↔ tela cheia) já têm o movimento do card; a câmera não soma outro por cima.
- **Eventos para o som:** os da câmera do motion (como na `motion-camera`) + chegadas rápidas da pessoa.

- **Lê:** blocos `cenas` (blocos e itens), `cortes`, `imagem`, `render`; `dados.json`; perfil `estilo-videomotion.md` e `estilo-motion-vertical.md` (seção Câmera); `<base>\kit\reels\LEIAME.md`.
- **Escreve:** `_CLAUDE\camera\…`; `camera.json` com duas listas (`movimentos` = motion, `pessoa` = vídeo); bloco `camera`; prévias; imagem nova em `Renders\motion\`.
- **Próximo passo:** `/videomotion-som`

Se `motion_render` não estiver `concluido`, pare.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_camera.py` | Câmera do motion (igual à `motion-camera`). No primeiro videomotion, estender para a lista `pessoa` (troca de plano por corte, punch, chegada da tela cheia) e anotar aqui. | Relógio do corte; corrigir os avisos antes do render. |
| Peça `CameraTrilha` | Câmera do motion. Para a pessoa, a `VideoPessoa` do videomotion recebe a lista `pessoa` (nasce no primeiro videomotion). | Nunca mostrar a borda do vídeo. |

## Passo a passo
1. Status; `camera` = `em_andamento`.
2. Rascunho numerado (`cam01`… para o motion, `pes01`… para a pessoa) → `mg_camera.py` → avisos.
3. Prévia de um trecho (gancho + uma troca de modo) → aprovação. **Ponto salvo.**
4. Inteiro: prévia → revisão → final.

## Aprovação
`camera` = `concluido` (ou `nao_precisa`). Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
