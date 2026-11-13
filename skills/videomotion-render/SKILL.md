---
name: videomotion-render
description: "Monta no Remotion o videomotion vertical: o vídeo da pessoa enquadrado (tela cheia ou card de baixo), o motion de cima com os componentes do kit, a legenda na linha do meio, pílulas e títulos de capítulo e o quadro final opcional, sincronizado com o corte. Teste curto antes, depois inteiro. Use em /videomotion-render, após a videomotion-mapa."
---

# videomotion-render

Entrega a imagem final do videomotion, com o áudio do corte por baixo como guia.

- **Lê:** blocos `cenas` (blocos e itens), `cortes`, `imagem`; palavras do corte; perfil `estilo-videomotion.md`, `estilo-motion-vertical.md`, `identidade.md`; **`<base>\kit\reels\LEIAME.md`** e o código do kit (`<base>\_ferramentas\remotion-reels\src\vertical\`).
- **Escreve:** `<base>\_ferramentas\remotion-reels\src\videos\<projeto>\` (composição, `dados.json`, `eventos.json`); peças novas do formato em `src\vertical\videomotion\`; o vídeo do corte em `<base>\_ferramentas\remotion-reels\public\<projeto>\`; prévias em `_CLAUDE\previas\`; `Renders\motion\<projeto>_imagem_vNN.mp4`; bloco `render`.
- **Próximo passo:** `/videomotion-camera`

Se `motion_mapa` não estiver `concluido`, pare.

## Ofício
- **Peças do videomotion** (`src\vertical\videomotion\`, nascem no primeiro vídeo e entram no kit): `QuadroVideomotion` (alterna os modos por bloco), `VideoPessoa` (o corte com o enquadramento do bloco `imagem`: tela cheia ou card), `CardVideo` (card arredondado ~y 1060–1800, margem ~40, cantos ~32, sombra suave), `PilulaCapitulo` (~y 1600), `TituloCapitulo` (topo do motion, laranja, sem marca), e a `LegendaCinetica` do kit com posição por modo (~y 1000 nos dois).
- **O motion de cima reaproveita o kit** (`mg\`): mesmas entradas, saídas, desfoque e tamanho fixo, só que numa faixa menor (~y 120–960). Componente novo: id `mg-<nome>`, tamanho fixo, centrado em x 540.
- **Troca de modo:** o card cresce até a tela cheia (ou encolhe dela) em ~12–16 f, com o motion de cima desfocando e sumindo; nunca corte seco.
- **Vídeo da pessoa:** `OffthreadVideo` com o corte já montado (um arquivo, no relógio do corte) ou os segmentos em sequência; som desligado no Remotion (o áudio final é da `videomotion-som`).
- **Câmera:** o motion de cima fica dentro de `<CameraTrilha>` com um `camera.json` só com a deriva; a pessoa entra sem movimento de câmera. Zooms, punches, troca de plano por corte e transições são da `videomotion-camera`.
- **Fundo do motion:** o mesmo fundo quente do kit atrás da parte de cima.
- **Sem logo durante o vídeo.** Quadro final opcional (`mg-cta` do kit).
- **Eventos para o som:** `eventos.json` com entradas, saídas, trocas de modo, batidas.
- **Teste curto primeiro:** os primeiros ~7s (gancho + a primeira troca de modo) em 540×960.
- **Conferir:** 1080×1920, 30 fps, duração = corte (+ fecho); quadros de um bloco em tela cheia, um dividido e uma troca.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_dados.py` | Gera `dados.json`. No primeiro videomotion, estender para blocos, enquadramentos e o arquivo do vídeo. | Relógio do corte; frames inteiros. |
| `<S>\mg_render.py` | Registra a composição, renderiza (`--previa`, `--de/--ate`, `--final`), confere e registra. | Nunca sobrescrever; não remover composições de outros vídeos. |

## Passo a passo
1. Status; alerta se plano, corte ou imagem mudaram depois do último render.
2. Peças do videomotion faltando? Construir (primeira vez) e anotar no kit.
3. `mg_dados.py`; composição bloco por bloco.
4. Teste curto → aprovação. **Ponto salvo.**
5. Inteiro; prévia → revisão → final 1080×1920.

## Revisão
Por id e tempo ("b03 entra antes", "c04 mais lento"). `motion_render` = `aguardando_aprovacao` enquanto houver revisão.

## Aprovação
`motion_render` = `concluido`. Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
