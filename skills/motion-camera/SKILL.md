---
name: motion-camera
description: "Desenha a câmera do Reels de motion depois dos componentes aprovados: zooms, punches nas palavras fortes, deslizes entre itens, recuos que revelam e transições com desfoque de movimento (chicote, atravessa), casados com a voz e com a entrada e saída de cada componente. Gera o camera.json, renderiza a prévia e a imagem nova. Use em /motion-camera, após a motion-render."
---

# motion-camera

A câmera é o que dá ritmo ao Reels para além das animações internas de cada componente: o mundo dos componentes aproxima, recua, desliza, dá punch e troca de cena com movimento. A legenda, o logo e o fundo **não** se movem com ela. Desenhada **depois** dos componentes prontos, como a `edit-camera` do fluxo de edição.

- **Lê:** blocos `cenas` (intenção de câmera de cada cena) e `render` (eventos); `dados.json` (palavras e cenas em frames); perfil `estilo-motion-vertical.md` (seção Câmera); `<base>\kit\reels\LEIAME.md` (seção Câmera); ofício `~/.claude/skills/fluxo-de-edicao/guias/etapa-camera.md` e `oficio-motion.md` §3–§4 (se existirem; primeira vez da sessão).
- **Escreve:** `_CLAUDE\camera\rascunho_vNN.json`, `_CLAUDE\camera\plano_vNN.md`; `<base>\_ferramentas\remotion-reels\src\videos\<projeto>\camera.json`; bloco `camera` (movimentos, `eventos_som`, avisos, `base_cenas_versao`); prévias em `_CLAUDE\previas\`; imagem nova em `Renders\motion\<projeto>_imagem_vNN.mp4` (bloco `render` sobe de versão).
- **Próximo passo:** `/motion-som`

Se `motion_render` não estiver `concluido`, pare e sugira terminá-la.

## Vocabulário (peça `CameraTrilha` do kit)
| Tipo | O que faz | Quando | Duração / curva |
|---|---|---|---|
| `revela` | Começa aproximado (`inicio.s`) e recua até o plano | Abertura do vídeo ou de um mundo novo | 1,2–2s, `circOut` |
| `aproxima` / `recua` | Muda a escala e assenta | Foco num detalhe que fica / soltar o foco | 0,5–1s, `expoOut` / `p2out` |
| `punch` | Sobe +4–7% e volta (pico em ~30%) | Palavra de ápice, número que chega, selo | 0,6–0,9s |
| `desliza` | Leva a câmera até outro ponto do mundo (pode aproximar junto) | Ir de um item ao vizinho (carrossel, passos, lado a lado) | 0,5–0,8s, `p4inout`, desfoque leve |
| `segue` | Acompanha algo em velocidade constante | Barra que enche, lupa que passa, linha do tempo | o tempo do que segue, `linear` |
| `vai` | Vai para uma pose qualquer (volta ao centro, desce para o que está embaixo) | Recentralizar, descer até cards de baixo | 0,5–0,8s, `p2inout` |
| `chicote` | A cena acelera para um lado com desfoque de movimento, corta no meio, a próxima chega na mesma direção e freia | Troca de cena entre ideias ligadas | 0,5–0,7s, meio no corte |
| `atravessa` | Zoom para dentro com desfoque, corta, a cena nova chega crescendo | Mudança de assunto, "entrar" no detalhe | 0,5–0,7s, meio no corte |

Por baixo de tudo, a **deriva** (camada interna, linear, ~+3% no vídeo inteiro) mantém a câmera viva sem engasgar.

## Ofício
- **Casar com os componentes** (é o que mais dá dinamismo): a câmera chega antes do componente entrar (o lugar já está enquadrado); sai junto com ele na troca (chicote/atravessa no lugar do desfoque cruzado padrão, quando a ideia pede); componente que entra pelo lado → `desliza` até ele; recuo que revela segue recuando devagar, sem voltar.
- **Ênfase no lugar certo:** `punch` só na palavra de ápice (no máximo ~1 a cada 6–8s); variar as formas, nunca a mesma em sequência.
- **Fluida, não truncada:** um movimento emenda no outro sem a velocidade chegar a zero; todo movimento parte de onde a câmera está (a peça encadeia sozinha).
- **Sem tremor de texto:** aproximação lenta sobre texto (variação de escala pequena por mais de 1s) treme no render. Para movimentos lentos, prefira `desliza` ou a deriva; mudanças de escala rápidas e curtas (punch, transições) não tremem.
- **Nada encosta:** com zoom, o componente não pode invadir a legenda nem a interface do Instagram; escala entre 0,85 e 1,35.
- **Legenda, logo e fundo ficam fora** da câmera (só o mundo dos componentes se move).
- **Eventos para o som:** o script grava `eventos_som` (chicote/atravessa → whoosh no corte; punch → pop leve no pico; desliza → whoosh suave). A `motion-som` lê esses eventos junto com os do render.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_camera.py` | `py mg_camera.py <pasta> --rascunho _CLAUDE/camera/rascunho_vNN.json`. Resolve o tempo de cada movimento (palavra, cena, frame; `no_corte` para transições), confere e grava `camera.json`, o plano e o bloco `camera`. Avisa: movimentos sobrepostos, escala fora do limite, aproximação lenta (tremor), transição fora do corte, forma repetida. | Corrigir os avisos antes de renderizar; versão nova a cada rodada. |
| `<S>\mg_render.py` | Prévia e final com a câmera (`--previa`, `--de/--ate`, `--final`). | Nunca sobrescreve; a imagem nova sobe `render.versao` (a `motion-som` usa a última). |
| Peça `<base>\_ferramentas\remotion-reels\src\vertical\CameraTrilha.tsx` | Aplica o `camera.json`: pose encadeada, deriva, desfoque de movimento direcional. Demo em `src\videos\kit-camera-demo\` (composição `kit-camera-demo`). | A composição do vídeo precisa envolver o mundo dos componentes com `<CameraTrilha dados={camera} total={TOTAL}>` (a `motion-render` já monta assim). |

## Passo a passo
1. Status; alerta se as cenas mudaram depois da última câmera. `camera` = `em_andamento`.
2. Ler as intenções de câmera do plano e os tempos (frases e cenas, não o JSON inteiro).
3. Escrever o rascunho numerado (`cam01`…: tipo, onde — palavra, cena ou corte —, duração, de quanto a quanto) e rodar o `mg_camera.py`. Corrigir os avisos.
4. Prévia de um trecho com 3–4 movimentos variados (gancho + uma transição) em 540×960 → aprovação. **Ponto salvo.**
5. Vídeo inteiro: prévia → revisão → final 1080×1920.
6. Mostrar: quantos movimentos e de que tipo, punches por minuto, avisos que ficaram, caminho da prévia.

## Revisão
Por número: "cam07 mais lento", "cam05 mais forte", "cam12 tira", "na c06 desliza em vez de chicote". Versão nova do rascunho a cada lote. Se um componente mudar depois, recalcular. Preferências gerais → caderno.

## Aprovação
`camera` = `concluido` (sem câmera desenhada, `nao_precisa`). Diga quantos aprendizados ficaram anotados e, em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
