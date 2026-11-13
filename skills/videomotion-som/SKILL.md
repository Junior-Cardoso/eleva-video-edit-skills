---
name: videomotion-som
description: "Fecha o videomotion: áudio original da pessoa (limpo e nivelado), trilha lo-fi hip hop original, efeitos discretos alinhados ao motion e às trocas de modo, mixagem e MP4 final 9:16; depois promove ao kit os componentes novos do final. Use em /videomotion-som, após a videomotion-render."
---

# videomotion-som

Igual à `motion-som` (leia o ofício dela uma vez), com estas diferenças:

- **A voz é a da pessoa:** o áudio do corte (`_CLAUDE\cortes\fala_vNN.wav`, ou do bruto se já veio editado). Antes de mixar: limpar ruído de fundo leve (só se precisar), cortar graves abaixo de ~80 Hz, normalizar a −16 LUFS. Nunca mudar o que foi dito.
- **Relógio:** o corte travado (frame 0 = início do corte).
- **Efeitos:** além das entradas do motion, as **trocas de modo** (card ↔ tela cheia) podem levar um whoosh bem suave. Em tela cheia, quase nada: é a pessoa falando.
- **Quadro final sem narração** (se a pessoa não falou o CTA): a trilha sobe ~3 dB no fecho, com o clique e o ding do botão "+ Seguir".
- **Níveis** (perfil `estilo-som.md`): final −16 LUFS, pico −1 dBTP; trilha ~15 dB abaixo da voz na fala; efeitos ~9 dB abaixo (3 dB a menos sobre a fala). "Mais volume" na trilha/efeitos = só eles.

- **Lê:** blocos `cortes`, `render` (eventos), `camera` (`eventos_som`), `cenas`; perfil `estilo-som.md`; `<base>\_ferramentas\sons\indice.json`.
- **Escreve:** bloco `som`; `_CLAUDE\som\…`; `Renders\<projeto>_final_vNN.mp4`.
- **Próximo passo:** promover ao kit; fim do fluxo.

Se `camera` não estiver `concluido` nem `nao_precisa`, pare. A imagem é a do último `render`.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\musica_lofi_hiphop.py` | Trilha (`--caixa 0.4`). | Duração = corte + fecho + 1s. |
| `<S>\mg_som.py` | Mixagem e MP4 final (ver `motion-som`). Lê a voz do bloco `voz`: no primeiro videomotion, apontar para o áudio do corte (`--voz <wav>` + frases do corte) e anotar aqui. | Nunca sobrescreve. |

## Passo a passo
1. Status. 2. Preparar o áudio da pessoa. 3. Duas trilhas, escolha. 4. Rascunho de efeitos. 5. Prévia → revisão → final. 6. Promover ao kit (igual à `motion-som`, só o que entrou no final, inclusive as peças do videomotion).

## Aprovação
`som` = `concluido` com o caminho do MP4. Aprendizados anotados, sugira `/videomotion aprendizados`. **Reaproveitar:** ofereça em uma linha cada um dos outros três fluxos com o mesmo bruto (`~/.claude/skills/editar/reaproveitar.md`). Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
