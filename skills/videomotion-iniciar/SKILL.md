---
name: videomotion-iniciar
description: "Abre um vídeo novo de Reels videomotion (motion graphics intercalado com vídeo bruto da pessoa): cria a pasta e o estado, confere o bruto, pergunta se ele já vem editado, se há referência e quadro final de seguir, e organiza o briefing. Use em /videomotion-iniciar, no começo de cada videomotion."
---

# videomotion-iniciar

Abre o vídeo e organiza o briefing. Não transcreve (isso é da `videomotion-preparar`).

- **Lê:** `config.json`; a pasta atual ou `<base>\videos`; `Brutos\`, `Docs\`, `Assets\` (só para saber o que existe); `<base>\kit\reels\LEIAME.md` (índice).
- **Escreve:** a pasta do vídeo; `_CLAUDE\projeto.json`, `_CLAUDE\briefing.md`, `_CLAUDE\aprendizados.md`.
- **Próximo passo:** `/videomotion-preparar`

## Ofício
- **Pasta do vídeo:** uma por vídeo. Proponha `<base>\videos\<data de hoje>_<Tema-curto>\` e crie com o "sim" (`Docs\`, `Brutos\`, `Assets\referencia\`, `Renders\`, `_CLAUDE\`). Nunca mover arquivos: peça para a pessoa copiar o bruto para `Brutos\`.
- **Nada do kit é copiado:** legenda, fundo, quadro de seguir e componentes vêm de `<base>_ferramentas
emotion-reels` e `<base>kit` no render.
- **Vídeo já iniciado:** mostre o status e pare. Se for motion narrado, mande para `/motion`.
- **O bruto** (`ffprobe`, sem abrir): duração, resolução, orientação, fps, áudio. Grave em `bruto`.
  - **Só áudio** (sem vídeo): ofereça o `/motion-iniciar` com voz gravada; não siga aqui.
  - Horizontal 16:9 ou vertical: os dois servem (a `videomotion-imagem` enquadra); avise se a resolução for baixa para a tela cheia vertical (< 1080 de altura útil no rosto).
- **Perguntas (só o que faltar, sugestão já dita):**
  - **O bruto já vem editado?** Sim → `cortes` = `nao_precisa`. Não → a `videomotion-cortes` tira erros, regravações e pausas.
  - **Referência:** algum vídeo em `Assets\referencia\`? Sem referência, vale o padrão do perfil (`estilo-videomotion.md`).
  - **Quadro final de seguir:** opcional (padrão: sim). Pode entrar sem narração se a pessoa não falou o CTA (só trilha e efeitos).
  - **Proporção:** a tendência é **mais motion** (tela dividida na maior parte); o plano propõe e a pessoa ajusta.
- **Briefing:** "Me conta, do jeito que vier, sobre o que é esse vídeo e qualquer direcionamento." Organize sem inventar: sobre o vídeo; direcionamentos; observações por etapa; termos e nomes próprios (vão para a transcrição).

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_estado.py` | `init "<pasta>" --perfil eleva --fluxo videomotion` cria o estado com as etapas do videomotion. | Recusa se já existe. |

## Passo a passo
0. **Reaproveitar?** Pergunte se o bruto já tem um projeto em outro fluxo (vídeo aula, cortes ou motion). Se sim: `<S>\derivar.py <origem> videomotion --nome <Tema>` (`~/.claude/skills/editar/reaproveitar.md`): bruto, transcrição, briefing e referências vêm junto; o bloco `bruto` já vem preenchido.
1. Conferir ou criar a pasta. Estado existe → status e parar.
2. `init … --fluxo videomotion`; `--set bruto {…}`; `--set cta true|false`; se editado, `--etapa cortes=nao_precisa`.
3. Briefing → `_CLAUDE\briefing.md`; mostrar.
4. Criar o caderno de aprendizados.

## Aprovação
Briefing aprovado: `iniciar` = `concluido`. Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
