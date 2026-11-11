---
name: edit-camera
description: "Desenha a câmera do vídeo depois dos componentes prontos: troca de plano a cada corte (disfarça os cortes de erro), punches nas frases fortes, aproximação lenta, transição de bloco, chegada depois de tela cheia, tudo casado com a entrada e a saída dos componentes; mais suave em calls e podcasts. Mostra a prévia no chat. Use em /edit-camera, após a edit-motion-render."
---

# edit-camera

O movimento de câmera sobre o vídeo da pessoa, desenhado **depois** dos componentes prontos, casado com a fala e com cada componente.
Vira keyframes de escala e posição que a montagem aplica (prévia e final). Não mexe na vinheta nem nos componentes.

- **Lê:** `cortes`, `motions` (tempos, lado, eventos), `camera.intencoes`, `inicio.formato` do estado; `_CLAUDE/motion/fala_sequencia.md`;
  `~/.claude/skills/editar/oficio-motion.md` (§2–§4).
- **Escreve:** bloco `camera` (movimentos `cam01`…, base, eventos para o som, `keyframes`); `_CLAUDE/camera/` (`movimentos_vNN.json`,
  `keyframes_vNN.json`, `plano.md`, `rostos.json`); prévia.
- **Próximo passo:** `/edit-cor`

Se `motion_render` não estiver `concluido` ou `nao_precisa`, pare e sugira terminá-la.

## Ofício
### 1. Base automática (script)
- **Troca de plano a cada corte:** aberto (100%, o enquadramento original) ↔ fechado (escala do perfil). Disfarça os cortes de erro.
- O plano de cada corte sai de onde a câmera **de fato** terminou no take anterior: o corte sempre muda de plano. Primeiro segmento,
  bloco novo e a aula depois da vinheta começam abertos. A vinheta não tem câmera.
- **Aproximação lenta** por baixo, numa camada própria, só onde o perfil pede (reflexão, história).
- **Centro do zoom = rosto** (`rosto.py`, YuNet, poucos quadros por segmento, com cache): olhos a ~35% da altura no plano fechado.

### 2. Casar com os componentes
- **Componente lateral na tela = plano aberto** (ou médio, com a pessoa deslocada para longe dele): abrir suave ~0,3–0,5 s antes da entrada,
  ou fazer a entrada coincidir com um corte para o aberto.
- **Sem punch enquanto há componente na tela.**
- **Ao voltar de uma tela cheia** (apoio B-roll, tema): abrir rápido (~0,3 s, `expo.out`) e revelar os componentes já no lugar.
- Sob tela cheia a câmera não aparece: não gaste movimento ali.

### 3. Ênfases e transições
- **Punch** na palavra de ápice: entra acima do plano atual e assenta (~0,25–0,3 s, `power2.out`); volta no próximo corte.
  Frequência máxima do perfil (corpo: ~3/min).
- **Transição de bloco:** zoom rápido (~0,4–0,6 s, `power4.in` → corte → `expo.out`).
- Variar as formas; não repetir a mesma em sequência.
- **Calls e podcasts:** bem mais suave (perfil). Podcast com troca de câmera no bruto: não somar zoom em cima da troca.

### 4. Cuidados (cada um pareceu bug quando aconteceu)
- Nada de salto de escala no meio de um take visível: salto só no corte ou na saída de tela cheia.
- Todo movimento parte de onde a câmera está; não inverter a direção no corte.
- Nunca mostrar a borda do quadro (escala ≥ 100%, deslocamento limitado pela margem).
- Não seguir o rosto e não mudar o enquadramento original sem mostrar um print antes.

## Perfil
`perfis/eleva/estilo-camera.md` — escala do plano fechado, punch, aproximação, casamento com componentes, calls e podcasts, por trecho.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `rosto.py` | `<pasta>` → `_CLAUDE/camera/rostos.json` | câmera fixa: poucos quadros bastam; a vinheta fica de fora |
| `camera.py` | `<pasta> _CLAUDE/camera/movimentos_vNN.json [--gravar]` (formato no topo do script) | posição derivada da escala; nunca mostrar borda; avisos de conflito com componentes |
| `previa.py` | `<pasta> --etapa camera --de --ate --quadros …` | mostra escala e ids no canto |

## Passo a passo
1. Status. `camera` = `em_andamento`.
2. `rosto.py`. Ler `camera.intencoes` e os tempos dos componentes. Escrever o rascunho numerado (`cam01`…: o quê, onde — palavra, tempo
   ou corte —, duração, curva, de quanto a quanto) em `movimentos_vNN.json`.
3. `camera.py … --gravar` → base + movimentos + avisos. Corrigir avisos antes de mostrar.
4. Prévia por trecho (começando pelo gancho) + 2–3 quadros (um aberto, um fechado, um punch). Pode ir por trecho.

## Resumo no chat
Quantos movimentos e de que tipo, punches por minuto, avisos que ficaram, prévia e quadros. Etapa `aguardando_aprovacao`.

## Revisão
Por número: "cam07 mais lento", "cam05 mais forte", "cam12 tira", "no s014 não precisa punch". Componente mudou: recalcular.
Preferências gerais → caderno.

## Aprovação
Marque `concluido` (os eventos para o som ficam gravados). Diga quantos aprendizados ficaram anotados e:
**"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos da pessoa. Falar em português, de forma curta.
