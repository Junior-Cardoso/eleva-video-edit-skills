---
name: editcuts-final
description: "Fecha os cortes verticais: render final de cada corte aprovado em 1080×1920 a −14 LUFS com o encerramento vertical, legenda .srt de cada um, e a limpeza dos temporários com o 'sim'. Também resolve ajustes pedidos depois. Use em /editcuts-final, após a editcuts-montar."
---

# editcuts-final

- **Lê:** `cuts.itens` aprovados.
- **Escreve:** `Renders/cortes/cNN_vNN.mp4` e `cNN.srt`; `cuts.itens[].final`.
- **Próximo passo:** fim (os cortes estão prontos para Reels, Shorts e TikTok).

Se `cuts.montar` não estiver `concluido`, pare e sugira terminá-la.

## Passo a passo
1. `cuts.final = em_andamento`.
2. Render final em segundo plano, só os aprovados (`cuts.itens[].status = aprovado`), de uma vez:
   `<PY> <S>/render_cuts.py <pasta> c01,c02,c03` (sem `--previa`).
   Cada corte de ~45 s leva poucos minutos.
3. Conferir cada arquivo: 1080×1920, 30 fps, duração = fala + 6,2 s, volume (−14 LUFS, pico ≤ −1 dBTP:
   `ffmpeg -i <arq> -af ebur128=peak=true -f null -`). Enviar os finais no chat.
4. **Limpeza:** `limpeza.py relatorio <pasta>` → mostrar prévias e legendas antigas com o tamanho; apagar só com o "sim"
   (`limpeza.py apagar <ids> <pasta> --confirmado`).
5. Preferências anotadas no caderno → sugerir `/editar aprendizados`.
6. **Reaproveitar:** ofereça em uma linha cada um dos outros três fluxos com o mesmo bruto — o vídeo aula (`/editar`), um videomotion e um
   motion (`~/.claude/skills/editar/reaproveitar.md`). Com o "sim", `derivar.py` e diga a pasta e a mestra.

## Ajuste depois do final
"c02 termina antes", "c01 legenda errada em 0:20": volte à etapa certa (seleção ou montar), mostre a prévia daquele corte e gere o final novo
(`_v02`), sem sobrescrever o anterior.

## Resumo no chat
Os arquivos (duração, tamanho, volume) e as legendas. `cuts.final = concluido` quando a pessoa aprovar.

## Regras comuns
`~/.claude/skills/editar/regras-comuns.md` e a seção Cortes de `~/.claude/skills/editcuts/SKILL.md`.

## Regras
- Nunca sobrescrever um final; nunca apagar sem o "sim". Nunca mover, renomear ou apagar arquivos da pessoa.
