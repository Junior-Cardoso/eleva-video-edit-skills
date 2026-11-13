# Reaproveitar o mesmo bruto em outro fluxo (vale para os 4 fluxos)

Os quatro fluxos do repositório saem do mesmo material, um projeto de cada vez:

| Fluxo | Mestra | O que sai | Usa do bruto |
|---|---|---|---|
| Vídeo aula 16:9 | `/editar` | o vídeo longo do YouTube com componentes | o bruto inteiro (ou a decupagem) |
| Cortes 9:16 | `/editcuts` | 3–6 Reels/Shorts só com a pessoa, legenda e o encerramento vertical | trechos de 30–60 s |
| Videomotion 9:16 | `/videomotion` | um Reels de 40–55 s com motion em cima e a pessoa embaixo | um trecho escolhido |
| Motion 9:16 | `/motion` | um Reels só de animação, narrado | o briefing e as pesquisas; a voz pode ser um trecho do bruto |

**O que é reaproveitado:** o bruto (link físico, sem ocupar espaço de novo), a transcrição do WhisperX (`_CLAUDE/preparar/`: palavras,
frases, silêncios, notas), a decupagem, as correções de grafia, o briefing, `Docs/`, `Apoio/` e `Referencias/`. No vídeo aula → cortes,
também a cor (LUT).

## Como
`<PY> <S>/derivar.py <pasta de origem> <aula|cuts|motion|videomotion> [--nome Tema-curto]`
- **cuts a partir do vídeo aula:** fica na mesma pasta (bloco `cuts` do estado).
- **os outros casos:** cria `<origem>/derivados/<fluxo>_<AAAA-MM-DD>_<Tema>/` com tudo ligado e o estado novo já com a transcrição herdada
  (`origem.transcricao_herdada`). A etapa de preparar do fluxo novo pula a transcrição.
- A origem pode ser qualquer projeto, inclusive um derivado: o novo vai para a pasta `derivados/` da origem principal.
- Depois: abrir o Claude Code na pasta indicada e digitar a mestra do fluxo novo.

## Quando oferecer (sempre com uma linha, sem insistir)
- **No fim de cada fluxo** (etapa final aprovada: `edit-final`, `editcuts-final`, `motion-som`, `videomotion-som`): "Quer reaproveitar este
  material? Dá para fazer agora: …" e liste os **outros três** em uma linha cada, com o que sairia. Com o "sim", rode o `derivar.py` e diga a
  pasta e a mestra. A pessoa decide se segue agora (depois de `/clear`) ou outro dia.
- **No começo de qualquer fluxo** (cada `*-iniciar`): pergunte se o vídeo já tem um projeto em outro fluxo (o mesmo bruto ou o mesmo tema).
  Se sim, ofereça derivar dele em vez de começar do zero.
- No `/videomotion` e no `/motion` derivados de um bruto longo, a escolha do trecho segue o ofício da `editcuts-selecao` (começo forte, fim que
  fecha a ideia), na duração de cada formato.
