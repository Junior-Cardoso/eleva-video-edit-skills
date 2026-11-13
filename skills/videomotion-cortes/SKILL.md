---
name: videomotion-cortes
description: "Faz o corte do bruto do videomotion: escolhe os takes, tira erros, regravações, notas faladas e pausas longas, e trava a sequência que vira o relógio do vídeo. Pula se o bruto já vem editado. Aprova no chat com uma prévia. Use em /videomotion-cortes, após a videomotion-preparar."
---

# videomotion-cortes

Entrega o corte travado: a lista de trechos do bruto que ficam, na ordem. Esse corte é o relógio do resto.

- **Lê:** `palavras.json`, `silencios.json`, `notas.md`; briefing; perfil `estilo-videomotion.md` (ritmo).
- **Escreve:** `_CLAUDE\cortes\decisoes_vNN.json`; blocos `cortes` (segmentos em frames, `versao`) e `marcadores`; `_CLAUDE\cortes\fala_vNN.wav` (áudio do corte); `_CLAUDE\cortes\palavras_corte_vNN.json` (palavras no tempo do corte); prévia `_CLAUDE\previas\<projeto>_corte_vNN.mp4`.
- **Próximo passo:** `/videomotion-imagem`

Se `preparar` não estiver `concluido`, pare. Se `cortes` = `nao_precisa`, diga e mande para a `videomotion-imagem`: nesse caso o corte é o bruto inteiro (um segmento) e as palavras ficam no tempo do bruto.

## Ofício
- **Bruto longo** (herdado de um vídeo aula, ou um bruto de muitos minutos): antes do corte fino, **escolha o trecho**. Proponha 2–4
  candidatos de ~40–55 s (começo forte que prende sozinho, fim que fecha a ideia, um assunto só; ofício da `editcuts-selecao`), com tempo,
  primeira e última frase e por quê. A pessoa escolhe um; o corte fino é dentro dele.
- **Ler por frases, decidir por frases:** para cada frase, manter ou tirar. Regravação → fica o último take bom. Erro, gaguejo longo, "deixa eu refazer", nota falada → sai.
- **Pausas:** acima de ~0,6s viram respiro de ~0,25s. Reels pede ritmo: prefira enxuto.
- **Duração alvo:** 40–55s. Se passar, proponha o que tirar (frase inteira, nunca meio raciocínio).
- **Não reescreve o que a pessoa disse:** só escolhe trechos.
- **Marcadores de dúvida:** quando não tiver certeza ("esse take ou o anterior?"), marque e pergunte.
- **Prévia do corte:** vídeo simples (bruto cortado, 540×960 com o vídeo inteiro no quadro) para a pessoa conferir o conteúdo e o ritmo antes do motion.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\cortes.py` | `py cortes.py <pasta> <decisoes.json>` → segmentos com bordas por energia e folga, blocos `cortes` e `marcadores`, relatório. | Escrito para o `/editar` (16:9): no primeiro videomotion, conferir os campos que ele grava e anotar aqui. |
| `<S>\fala_sequencia.py` | Monta o áudio da fala na ordem dos segmentos. | Conferir o uso no primeiro videomotion. |
| (a criar) `<S>\vm_corte.py` | Gera `palavras_corte_vNN.json` (tempos no relógio do corte) e a prévia do corte. Nasce no primeiro videomotion. | Frames numa função só; versão nova sempre. |

## Passo a passo
1. Status; `cortes` = `em_andamento`.
2. Ler as frases (texto, não o JSON inteiro); decidir; gravar as decisões.
3. Rodar os scripts; prévia do corte.
4. Mostrar: duração antes/depois, o que saiu (por frase, uma linha), dúvidas marcadas, o caminho da prévia.

## Revisão
"Volta a frase X", "tira o trecho em 0:12", "esse take não". Versão nova a cada rodada.

## Aprovação
`cortes` = `concluido` (corte travado). Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
