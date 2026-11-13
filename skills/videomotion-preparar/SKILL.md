---
name: videomotion-preparar
description: "Prepara o bruto do videomotion: extrai o áudio, transcreve localmente com WhisperX (tempo por palavra), mapeia silêncios e hesitações e acha notas faladas. Não corta nada. Use em /videomotion-preparar, após a videomotion-iniciar."
---

# videomotion-preparar

Transforma o bruto em texto com tempo. É a base da legenda, dos cortes e do plano.

- **Lê:** bloco `bruto`; briefing (termos e nomes próprios).
- **Escreve:** `_CLAUDE\preparar\audio.wav` (16 kHz mono), `palavras.json`, `silencios.json`, `notas.md`; blocos `transcricao`, `silencios`, `notas_edicao`.
- **Próximo passo:** `/videomotion-cortes` (ou `/videomotion-imagem` se `cortes` = `nao_precisa`).

Se `iniciar` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **Transcrição herdada** (`origem.transcricao_herdada` = true, projeto criado pelo `derivar.py`): não transcreva de novo. Confira que
  `_CLAUDE\preparar\palavras.json` existe, mostre a amostra das frases e marque `preparar` = `concluido` com o "ok".
- **Áudio para transcrever:** `ffmpeg -i <bruto> -vn -ac 1 -ar 16000 _CLAUDE\preparar\audio.wav`. Vários brutos: um áudio por arquivo, na ordem.
- **Transcrição local (WhisperX, GPU):** tempo por palavra; termos do briefing como contexto. Sem GPU, avisar e pedir o "sim" para CPU (bem mais lento).
- **Confira a grafia** de nomes e termos e marque os erros óbvios (o texto vira legenda).
- **Silêncios ≥ 0,3s** e hesitações ("é…", "tipo", repetições): só mapear.
- **Notas faladas:** "nota de edição … fim da nota" saem do corte e viram instrução para a etapa citada.
- **Bruto já editado:** mesmo assim transcreva (a legenda e o plano precisam do tempo por palavra); não precisa do mapa de cortes, só de silêncios longos para o ritmo.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\transcrever.py` | `"<python>" transcrever.py <pasta> [--termos "Eleva, …"]` → `palavras.json` e bloco `transcricao`. | Usa `_CLAUDE\preparar\audio.wav`; testa a GPU; palavras sem tempo herdam dos vizinhos. Escrito para o `/editar`: no primeiro videomotion, conferir que grava no estado sem mexer nas etapas. |
| `<S>\silencios.py` | `py silencios.py <pasta>` → `silencios.json`. | Só mapeia. |
| `<S>\notas.py` | `py notas.py <pasta>` → `notas.md` e bloco `notas_edicao`. | A interpretação é do Claude. |

## Passo a passo
1. Status. `preparar` = `em_andamento`.
2. Extrair o áudio; transcrever em segundo plano.
3. Silêncios e notas.
4. Mostrar: duração falada, nº de palavras, silêncios longos, hesitações, notas encontradas, termos corrigidos.

## Aprovação
`preparar` = `concluido` (com a grafia conferida). Em destaque: **"Pode dar `/clear` e digitar `/videomotion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
