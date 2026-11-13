---
name: motion-iniciar
description: "Abre um vídeo novo de Reels motion graphics narrado: cria a pasta do vídeo e o estado, pergunta a origem da voz (gerada ou áudio gravado) e organiza o briefing. Não lê o documento a fundo nem gera nada. Use em /motion-iniciar, no começo de cada vídeo de motion."
---

# motion-iniciar

Abre o vídeo e organiza o briefing. Não resume o documento (isso é da `motion-roteiro`).

- **Lê:** `config.json`; a pasta atual ou `<base>\videos`; `Docs\`, `Brutos\` e `Assets\`, só para saber o que existe; `<base>\kit\reels\LEIAME.md` (só o índice).
- **Escreve:** a pasta do vídeo; `_CLAUDE\projeto.json`, `_CLAUDE\briefing.md`, `_CLAUDE\aprendizados.md`.
- **Próximo passo:** `/motion-roteiro`

## Ofício
- **Pasta do vídeo:** cada vídeo tem a sua. Se a pessoa ainda não tem, proponha `<base>\videos\<data de hoje>_<Tema-curto>\` e crie com o "sim", com `Docs\`, `Brutos\`, `Assets\referencia\`, `Renders\` e `_CLAUDE\`. Se já existe, crie só as subpastas que faltarem (vazias). Nunca mover arquivos para dentro: peça para a pessoa copiar o documento para `Docs\` e o áudio para `Brutos\`.
- **Nada do kit é copiado:** logo, legenda, fundo, quadro de seguir e componentes vêm de `<base>_ferramentas
emotion-reels` e `<base>kit` na hora do render. Diga isso em uma linha.
- **Vídeo já iniciado** (`projeto.json` existe): não sobrescreva; mostre o status e pergunte se é só para atualizar o briefing. Se for videomotion, mande para `/videomotion`.
- **Perfil:** `perfil_padrao` do config; se houver mais de um em `<base>\_sistema\perfis\`, pergunte de quem é o vídeo.
- **Origem da voz** (grave em `voz_origem`):
  - `gerada` (padrão): Edge TTS lê o roteiro.
  - `gravada`: a pessoa tem um áudio (em `Brutos\`). O Whisper transcreve, o texto vira a legenda e o áudio vira a narração. Nesse caso a `motion-roteiro` vira a revisão da transcrição.
  - Se a pessoa tem **vídeo** gravado, ofereça o `/videomotion-iniciar`.
- **Briefing:** peça numa mensagem curta: "Me conta, do jeito que vier, sobre o que é esse vídeo e qualquer direcionamento que você já tenha." Confira, sem formulário, só o que faltar: **duração** (40–55s), **quadro final de seguir** (padrão: sim, `mg-cta` com @eleva_grupo e site, `identidade.md`), **referência em vídeo** em `Assets\referencia\`.
  - Organize sem inventar, preservando as palavras e a intenção. Seções: sobre o vídeo; direcionamentos; observações por etapa; termos e nomes próprios (para a voz e a legenda). Omita as vazias.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_estado.py` | `init "<pasta>" --perfil eleva --fluxo motion` cria o estado (recusa se já existe). Demais comandos nas regras comuns, seção 2. | Escrita atômica; UTF-8; nunca reformatar blocos que não mudou. |

## Passo a passo
0. **Reaproveitar?** Pergunte se o conteúdo já tem um projeto em outro fluxo (vídeo aula, cortes ou videomotion). Se sim: `<S>\derivar.py <origem> motion --nome <Tema>` (`~/.claude/skills/editar/reaproveitar.md`) e siga na pasta criada (briefing, Docs e Referencias já vêm; a voz pode ser um trecho do bruto, ver `motion-voz`).
1. Conferir ou criar a pasta. Se o estado já existe, mostrar o status e parar.
2. `mg_estado.py init <pasta> --perfil <p> --fluxo motion`; `--set voz_origem "gerada|gravada"`; `--set cta true|false`.
3. Pedir o briefing, organizar, salvar em `_CLAUDE\briefing.md`, mostrar.
4. Criar `_CLAUDE\aprendizados.md` com `# Caderno de aprendizados — <vídeo>` e o formato da linha.
5. Dizer o que falta: documento em `Docs\` (ou o áudio em `Brutos\`).

## Aprovação
Quando a pessoa aprovar o briefing: `iniciar` = `concluido`. Em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
