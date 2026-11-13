---
name: motion
description: "Ponto de entrada do fluxo Reels de motion graphics narrado (vídeo só de animação, sem filmagem, com voz gerada ou áudio gravado, skills motion-*): mostra onde o vídeo está (etapas, pendências, alertas, aprendizados) e abre a etapa certa. Também aplica os aprendizados (/motion aprendizados). Use em /motion, ao retomar um vídeo de motion depois de um /clear, ou quando a pessoa perguntar em que pé está o vídeo."
---

# motion

Fluxo: motion-iniciar → motion-roteiro → motion-voz → motion-mapa → motion-render → motion-camera → motion-som

Antes de tudo, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` da mesma pasta, uma vez por sessão.

**É por aqui que se retoma.** Depois de cada etapa a pessoa dá `/clear` e digita `/motion`: esta skill lê o estado e continua de onde parou, sem precisar do histórico.

## /motion
1. **Sem projeto:** se não houver `_CLAUDE\projeto.json` na pasta atual (ou na pasta de vídeo citada), diga que o vídeo ainda não foi iniciado e ofereça o `/motion-iniciar`. Se a pasta não parecer um vídeo, pergunte se o Claude Code foi aberto no lugar certo e liste os vídeos em `<base>\videos` para escolher.
   - Estado do videomotion (`fluxo: videomotion`): diga que é um videomotion e use `/videomotion`.
   - Estado de outro fluxo (etapas `cortes`/`camera` do `/editar`): avise e pergunte se quer converter (`mg_estado.py <pasta> converter`); nunca sem o "sim".
2. **Status:** `mg_estado.py <pasta> status`. Mostre curto: etapas, pendências, alertas, aprendizados anotados.
3. **Próximo passo:** diga qual é e pergunte se segue. Com o "sim", abra a skill da etapa e siga as instruções dela.
   - Etapa `aguardando_aprovacao`: o próximo passo é continuar essa etapa (revisão), nunca pular.
   - Alerta de desatualizado: mostre primeiro e espere a decisão.
   - Pedido de outra etapa ou de um lote ("só as cenas c01 a c04"): abra essa etapa e passe o pedido.
4. **Uma etapa por vez.** Não encadear etapas e não dar `/clear` (isso é da pessoa).
5. **Modelo:** lembre, numa linha, o modelo sugerido para a etapa (regras comuns, seção 9).

## /motion aprendizados
Siga a seção 8 das regras comuns.

## Regras
- Não gerar roteiro, voz, render nem som aqui: isso é das etapas.
- Nunca mover, renomear ou apagar arquivos do vídeo.
