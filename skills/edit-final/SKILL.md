---
name: edit-final
description: "Fecha o vídeo: teste curto aprovado, render final 16:9 em qualidade cheia (só FFmpeg: corte, cor na hora, câmera, componentes com vidro, logo e rodapé, voz e efeitos, −14 LUFS), legenda .srt guardada (e queimada só se pedirem), promoção dos componentes e referências aprovados ao kit, e limpeza dos temporários com o 'sim'. Também resolve ajustes pedidos depois do final. Use em /edit-final, após a edit-sfx."
---

# edit-final

O vídeo final sai daqui, inteiro, só com FFmpeg e o estado. Depois, o que deu certo vira asset para os próximos vídeos.

- **Lê:** o estado inteiro (por blocos); `<base>/kit/LEIAME.md`; `Referencias/` do vídeo; `inicio.legenda_queimada`.
- **Escreve:** `Renders/final/<projeto>_final_vNN.mp4`; `Renders/final/<projeto>.srt` (+ cópia em `_CLAUDE/legenda/`); bloco `final`;
  promovidos no `<base>/kit/` (com o "sim"); referências promovidas a fixas (com o "sim").
- **Próximo passo:** fim do fluxo (o vídeo está pronto para o YouTube).

Se `sfx` não estiver `concluido` ou `nao_precisa`, pare e sugira terminá-la.

## Passo a passo
1. Status. `final` = `em_andamento`. Alertas de desatualizado: resolver antes (corte mudou depois de algo).
2. **Teste curto** (~20–30 s, o gancho + vinheta + começo): `render_final.py <pasta> --de 0 --ate 30`. Olhar 2–3 quadros, conferir o
   volume (−14 LUFS, pico ≤ −1 dBTP) e enviar no chat. Só com o "sim" segue.
3. **Render inteiro** em segundo plano: `render_final.py <pasta>` (~8 quadros/s em 1080p: um vídeo de 12 min leva ~45 min; avisar).
   Conferir no arquivo: duração = a sequência, quadros, 1920×1080, 30 fps, volume. Enviar no chat.
4. **Legenda:** `legenda.py <pasta>` → `.srt` (sempre). Queimar na imagem só se `inicio.legenda_queimada` for sim: isso ainda não está
   pronto neste fluxo — avise e ofereça o `.srt` para subir no YouTube.
5. **Promover ao kit** (com o "sim", depois do final aprovado): liste os componentes que **entraram na versão final**, ficaram bons e ainda
   não estão no kit. Para cada um que a pessoa aprovar: amostra (um quadro em que ele está completo, só o componente:
   `render_motion.py <pasta> moNN --still <frame>`), e `kit.py promover <pasta> kit-<nome> --arquivo src/videos/<projeto>/<Arquivo>.tsx
   --amostra <png> --para "…" --props "…" --tamanho "…" --item moNN`. Antes de promover, confira que o componente recebe **tudo por
   props** (o script avisa texto de exemplo e import local). Sons que funcionaram muito bem: marcar `favorito` no `indice.json`.
6. **Referências do vídeo:** alguma de `Referencias/` serviu e vale para todos? Com o "sim", copie para
   `_sistema/referencias/fixas/imagens/` e acrescente uma linha na tabela do `referencias/fixas/LEIAME.md` (mudança no fluxo).
7. **Limpeza:** `limpeza.py relatorio <pasta>` → mostre os temporários deste vídeo com o tamanho (e os "opcionais", que só servem para
   refazer o vídeo). Apague só o que a pessoa disser (`limpeza.py apagar <ids|todos> <pasta> --confirmado`). Lembre que dá para pedir a
   limpeza depois, a qualquer momento.
8. Caderno: quantos aprendizados ficaram anotados; sugira `/editar aprendizados`.
9. **Reaproveitar o mesmo bruto** (`~/.claude/skills/editar/reaproveitar.md`): ofereça, uma linha cada, os outros três fluxos —
   - **cortes 9:16** (`/editcuts`): 3–6 trechos de 30–60 s só com a pessoa, legenda e o encerramento vertical (fica nesta pasta:
     `derivar.py <pasta> cuts`);
   - **videomotion** (`/videomotion`): um Reels de 40–55 s com motion em cima e a pessoa embaixo, de um trecho (`derivar.py <pasta> videomotion`);
   - **motion** (`/motion`): um Reels só de animação, a partir do briefing e das pesquisas deste vídeo (`derivar.py <pasta> motion`).
   Com o "sim", rode o `derivar.py` e diga a pasta e a mestra: **"Pode dar `/clear` e digitar `/<mestra>` para começar."**

## Ajuste depois do final
"Tira o mo07", "1:32 o som está alto", "corta a frase X": ache pelo id ou pela minutagem qual etapa resolve, volte só a ela (marque essa
etapa e as seguintes como `aguardando_aprovacao`), refaça só o trecho, mostre uma **prévia curta** daquele ponto (`previa.py --de --ate`)
e, com o "sim", gere o final novo (`_v02`). Nunca sobrescrever o final anterior (fica até a limpeza).

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `render_final.py` | `<pasta> [--de --ate] [--crf 16] [--lufs -14]` | cor aplicada na hora (precisa de `cor.lut`); vidro desfocado; vinheta com o som dela; nunca sobrescreve |
| `legenda.py` | `<pasta> [--max 42] [--linhas 2]` | aplica `transcricao.correcoes`; sem hesitações; a vinheta fica sem legenda |
| `kit.py` | `promover … ` · `listar` · `tamanho` | id `kit-<nome>`; itens base protegidos |
| `limpeza.py` | `relatorio [<pasta>]` · `apagar <ids\|todos> [<pasta>] --confirmado` | apagar só com o "sim" no chat |

## Resumo no chat
O arquivo final (duração, tamanho, volume), a legenda, o que foi para o kit, o que foi limpo e quanto espaço liberou. Etapa `concluido`
quando a pessoa aprovar o final.

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca sobrescrever um final; nunca apagar sem o "sim". O kit só cresce aqui, com o "sim".
- Nunca mover, renomear ou apagar arquivos da pessoa. Falar em português, de forma curta.
