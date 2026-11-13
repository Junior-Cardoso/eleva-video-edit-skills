---
name: videomotion
description: "Ponto de entrada do fluxo Reels videomotion (motion graphics intercalado com o vídeo bruto da pessoa: tela cheia e tela dividida, legenda na linha do meio, skills videomotion-*): mostra onde o vídeo está e abre a etapa certa. Também aplica os aprendizados (/videomotion aprendizados). Use em /videomotion, ao retomar um videomotion depois de um /clear, ou quando a pessoa perguntar em que pé está."
---

# videomotion

Fluxo: videomotion-iniciar → videomotion-preparar → videomotion-cortes → videomotion-imagem → videomotion-mapa → videomotion-render → videomotion-camera → videomotion-som

Antes de tudo, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` da mesma pasta, uma vez por sessão.

**É por aqui que se retoma.** Depois de cada etapa a pessoa dá `/clear` e digita `/videomotion`.

## /videomotion
1. **Sem projeto:** sem `_CLAUDE\projeto.json`, diga que o vídeo ainda não foi iniciado e ofereça o `/videomotion-iniciar`. Pasta errada: liste os vídeos em `<base>\videos`.
   - Estado do motion narrado (`fluxo: motion`): mande para `/motion`.
2. **Status:** `mg_estado.py <pasta> status`. Mostre curto: etapas, pendências, alertas, aprendizados.
3. **Próximo passo:** diga qual é e pergunte se segue. Com o "sim", abra a skill da etapa.
   - `cortes` = `nao_precisa` (bruto já editado): pular para `imagem`.
   - Etapa `aguardando_aprovacao`: continuar a revisão, nunca pular.
   - Alerta de desatualizado (ex.: o corte mudou depois do plano): mostre e espere.
4. **Uma etapa por vez.** Não encadear e não dar `/clear`.
5. **Modelo:** lembre, numa linha, o modelo sugerido (regras comuns, seção 9).

## /videomotion aprendizados
Siga a seção 8 das regras comuns.

## Regras
- Não transcrever, cortar, renderizar nem mixar aqui: isso é das etapas.
- Nunca mover, renomear ou apagar arquivos do vídeo (o bruto é intocável).
