---
name: videomotion-imagem
description: "Prepara a imagem da pessoa no videomotion: enquadramento automático do rosto para a tela cheia e para o card de baixo da tela dividida, e uma correção de cor leve e natural. Mostra quadros de antes e depois. Use em /videomotion-imagem, após a videomotion-cortes."
---

# videomotion-imagem

Entrega como a pessoa aparece: o enquadramento de cada trecho e a cor. Não decide quando é tela cheia ou dividida (isso é da `videomotion-mapa`).

- **Lê:** bloco `cortes` (ou o bruto inteiro); perfil `estilo-videomotion.md` (enquadramentos) e `estilo-cor.md` (se existir).
- **Escreve:** `_CLAUDE\imagem\rostos.json`; bloco `imagem` (`enquadramentos` por segmento: centro do rosto, escala para tela cheia e para o card; `cor`; `versao`, `base_cortes_versao`); `_CLAUDE\imagem\cor_vNN.cube` (se houver cor); quadros de conferência em `_CLAUDE\imagem\quadros\`.
- **Próximo passo:** `/videomotion-mapa`

Se `cortes` não estiver `concluido` nem `nao_precisa`, pare.

## Ofício
- **Dois enquadramentos por trecho:**
  - **Tela cheia (1080×1920):** rosto no terço de cima/meio, olhos ~y 700–800, cabeça sem cortar o topo; a legenda no meio (~y 1000) não pode cobrir a boca.
  - **Card da tela dividida (~1000×740, cantos arredondados):** plano médio, rosto centrado, olhos no terço de cima do card.
- **Bruto 16:9:** recorte vertical seguindo o rosto (mediana por segmento, sem tremer). Bruto vertical: só ajuste de escala e posição.
- **Estável:** câmera fixa → um centro por segmento (mediana de poucos quadros). Nada de "seguir" o rosto quadro a quadro.
- **Resolução:** não ampliar além de ~1,5×; avise se a tela cheia ficar mole.
- **Cor leve:** correção natural primeiro (branco, exposição, contraste, pele); sem look forte. Só na imagem da pessoa, nunca no motion. Mostre antes e depois em 2–3 quadros.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\rosto.py` | `py rosto.py <pasta> [--quadros 5]` → rosto por segmento (YuNet, `<base>\_sistema\modelos\`). | Escrito para 1920×1080 no `/editar`: no primeiro videomotion, conferir a leitura dos segmentos e a orientação. |
| `<S>\cor_amostras.py`, `lut.py` | Quadros de amostra e LUT `.cube`. | Conferir o uso no primeiro videomotion. |
| (a criar) `<S>\vm_imagem.py` | Calcula os dois enquadramentos por segmento e grava o bloco `imagem` + quadros de conferência. Nasce no primeiro videomotion. | Pixels do bruto → coordenadas do quadro 9:16 numa função só. |

## Passo a passo
1. Status; `imagem` = `em_andamento`.
2. Rostos; enquadramentos; quadros de conferência (um por segmento, nas duas versões).
3. Cor leve (se a pessoa quiser); antes/depois.
4. Mostrar os quadros e o que foi decidido.

## Aprovação
`imagem` = `concluido`. Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
