---
name: videomotion-mapa
description: "Planeja o videomotion: divide o vídeo em blocos de tela cheia (só a pessoa) e tela dividida (motion em cima, pessoa embaixo), escolhe as cenas de motion de cada bloco (componentes do kit ou novos), a legenda, os títulos de capítulo e o quadro final opcional. Não anima nada; aprova no chat. Use em /videomotion-mapa, após a videomotion-imagem."
---

# videomotion-mapa

Decide o que aparece em cada momento. Mudar aqui é barato; depois do render custa uma rodada.

- **Lê:** palavras no tempo do corte (frases, sob demanda); blocos `cortes` e `imagem`; perfil `identidade.md`, `estilo-videomotion.md`, `estilo-motion-vertical.md` (linguagem do motion); **`<base>\kit\reels\LEIAME.md`**; `Assets\referencia\` (se houver).
- **Escreve:** bloco `cenas` (`blocos` `bNN` e `itens` `cNN`, `versao`, `base_cortes_versao`); `_CLAUDE\motion\plano_vNN.md`.
- **Próximo passo:** `/videomotion-render`

Se `imagem` não estiver `concluido`, pare.

## Ofício
- **Dois modos de quadro** (perfil `estilo-videomotion.md`):
  - **Tela cheia:** só a pessoa; legenda no meio (~y 1000); **pílula de capítulo** embaixo (~y 1600), com a palavra-chave em laranja.
  - **Dividido:** motion em cima (faixa ~y 120–960), com o **título do capítulo** em laranja no topo (sem marca nem logo); **legenda na linha que divide** (~y 1000); pessoa no **card** arredondado embaixo (~y 1060–1800).
- **Proporção:** tendência **mais motion** (dividido na maior parte). Tela cheia pede motivo: gancho, frase de emoção ou opinião forte, pergunta direta à câmera, abertura de capítulo. Proponha e deixe a pessoa ajustar.
- **Blocos `bNN`:** cada um com modo, início e fim (no relógio do corte), capítulo, motivo. Trocas de modo em fim de frase ou respiro, nunca no meio de palavra; transição suave (o card cresce até a tela cheia ou encolhe dela, com desfoque leve).
- **Capítulos:** 3–5 por vídeo, nomes curtos (2–4 palavras: "O contrário", "Uma provocação"). A pílula da tela cheia e o título do dividido usam o mesmo nome.
- **Cenas de motion `cNN`** dentro dos blocos divididos: uma ideia por vez, componente do kit **como está**, **inspirado** ou **novo**, com palavras-gatilho. Linguagem do kit: objetos da marca, cards de interface, etiquetas, contadores, barras. Radar e referências só como inspiração.
- **Intenção de câmera** por bloco e cena, em palavras (motion: "desliza até o 2º", "atravessa para o capítulo"; pessoa: "punch na frase X"). O desenho fino é da `videomotion-camera`.
- **Legenda:** 2–4 palavras por vez, palavra-chave em laranja, surge no lugar (fade + desfoque), igual ao motion.
- **Sem logo durante o vídeo.** Fecho opcional (`cta`): quadro de seguir do kit (`mg-cta`), com ou sem narração. Sem fala: o quadro entra depois da última frase, só com trilha e efeitos (~3s).
- **Assets:** peça o que faltar.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_plano.py` | Grava o plano e gera `plano_vNN.md`. No primeiro videomotion, estender para `blocos` (modo, ini, fim, capítulo) e conferir que blocos cobrem o corte inteiro sem buraco. | Tempos no relógio do corte; ids estáveis. |

## Passo a passo
1. Status; alerta se o corte ou a imagem mudaram depois do último plano.
2. Ler o kit e as frases com tempo.
3. Propor os blocos (linha do tempo) e as cenas; gravar.
4. Mostrar: `b02 · 0:05–0:12 · dividido · capítulo "Trabalhar mais"` e, embaixo, as cenas `c03 · 0:06–0:09 · componente (kit/inspirado/novo) · ideia`. Gancho com storyboard. Assets que faltam.

## Revisão
Por id ("b03 em tela cheia", "c05 usa o contador"). Preserva o aprovado. Preferência geral vai para o caderno.

## Aprovação
`motion_mapa` = `concluido`. Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
