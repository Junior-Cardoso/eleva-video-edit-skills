---
name: edit-preparar
description: "Prepara o bruto para a edição: inventário da mídia, pergunta da minutagem dos cortes antes de transcrever (se ainda não veio), decupagem aplicada (só o que fica é transcrito), transcrição local com WhisperX (tempo por palavra; placa de vídeo ou processador; ou importação de transcrição pronta), identificação opcional de quem fala, silêncios, hesitações e notas faladas. Não corta nada. Use em /edit-preparar, após a edit-iniciar."
---

# edit-preparar

Transforma o bruto em algo que o Claude consegue ler: inventário, transcrição com tempo por palavra, silêncios e notas faladas.
Não corta nada (isso é da `edit-cortes`).

- **Lê:** `Brutos/`, `_CLAUDE/decupagem.txt`, `_CLAUDE/briefing.md` (termos), `Docs/` (só grafia), bloco `inicio` do estado.
- **Escreve:** blocos `midia`, `decupagem`, `transcricao`, `silencios`, `notas_edicao`, `apoio`; `_CLAUDE/preparar/`: `audio.wav`,
  `palavras.json` (por palavra, só scripts), `frases.md` (por frase: é isso que as etapas leem), `silencios.json`, `notas.md`, `decupagem.md`.
- **Próximo passo:** `/edit-cortes`

Se `iniciar` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **Transcrição herdada** (`origem.transcricao_herdada`, projeto criado pelo `derivar.py`): não transcreva de novo. Confira os arquivos em
  `_CLAUDE/preparar/`, rode só o que faltar (notas, frases), mostre a amostra e siga para a aprovação.
- **Inventário** (`inventario.py`): duração, fps, resolução, codec, áudio. Alertas: ilegível, sem áudio, fps diferente, **VFR**.
  Vídeo principal = o bruto; todos os tempos do corte ficam no tempo dele. Mais de um arquivo (call rara com duas gravações):
  pergunte qual é o principal e se o outro entra como apoio.
- **Minutagem dos cortes antes de transcrever (sempre).** Nunca transcreva o bruto inteiro sem passar por aqui:
  - **Tem `_CLAUDE/decupagem.txt`:** `decupagem.py` → mostre a tabela (`decupagem.md`, com quanto deixa de ser transcrito) e espere
    o "confere". Erro de leitura ou aviso (trecho fora do bruto, CORTAR fora de MANTER): mostre e corrija com a pessoa.
  - **Não tem** (`inicio.decupagem` = `"depois"` ou sem resposta): logo depois do inventário, antes de extrair o áudio, pergunte de novo
    com a duração do bruto: *"O bruto tem 1h42. Antes de transcrever: já tem a minutagem dos cortes (o que fica ou o que sai)? Com ela
    transcrevo só esses trechos; sem ela, transcrevo as 1h42 inteiras."* Se mandar: converta, grave `_CLAUDE/decupagem.txt`, rode
    `decupagem.py` e mostre a tabela. Se não: siga com o bruto inteiro e grave `inicio.decupagem = false`.
  - **`inicio.decupagem` = `false`** (já disse que não tem): bruto com menos de 20 min, siga sem perguntar; com 20 min ou mais,
    confirme numa linha ("transcrevo as 1h42 inteiras ou prefere mandar a minutagem antes?").
  - A pessoa pode mandar só o que sai (lista de CORTAR) e usar `fim`; minutos acima de 59 valem (`75:30`). Formato na `edit-iniciar`.
- **Transcrição** (`transcrever.py`, WhisperX `large-v3`, idioma `pt`, termos do briefing como contexto):
  - Áudio do bruto inteiro em WAV 16 kHz mono (`ffmpeg -i <bruto> -vn -ac 1 -ar 16000 _CLAUDE/preparar/audio.wav`; só áudio, é rápido
    mesmo em bruto longo); com decupagem, o script cola só os trechos que ficam, transcreve só eles e devolve os tempos no tempo do bruto.
    O vídeo não é recortado nem reprocessado: todas as etapas seguem lendo o bruto original pela minutagem.
  - **Sem placa NVIDIA** (o script para com `SEM_GPU`): explique que no processador leva ~1–3× a duração do que vai ser transcrito e
    pergunte se segue (`--cpu`). Com decupagem, é bem menos.
  - **Transcrição pronta** (raro): `--importar <arquivo>`. Com tempos (SRT, VTT, Meet/Zoom com horário, JSON) o script só alinha as palavras.
    Texto corrido sem tempo (`SEM_TEMPO`) não serve para cortar: transcreva normal e use o texto só para conferir grafia.
  - O WhisperX limpa hesitações e engole takes repetidos: depois, `recuperar.py` procura trechos com som e sem palavra (só dentro da
    decupagem) e retranscreve sem contexto. O que voltar entra marcado (`recuperado`, `hesitacao`). Avise a etapa de cortes.
  - O roteiro serve só para conferir a grafia. Nunca troque o que foi falado.
- **Quem fala (opcional; podcasts e calls):** pergunte se a pessoa quer separar as falas por pessoa. Explique com um desenho simples:
  ```
  sem separar:  [ fala ][ fala ][ fala ][ fala ]          → um texto corrido
  separando:    [Drebes][ Ana ][Drebes][Convidado]        → cada frase com o nome de quem disse
                  └─ ajuda a cortar a conversa, pôr o nome certo e não cortar no meio da troca
  ```
  Precisa de um **token gratuito do Hugging Face**: a pessoa cria em huggingface.co, aceita os termos dos modelos `pyannote` e grava
  ela mesma o token numa variável do Windows, num terminal dela (`setx HF_TOKEN <token>`, e abre o Claude Code de novo).
  **O Claude nunca pede, lê, digita nem grava o token** (nem no chat, nem em comando, nem em arquivo): o script lê sozinho a variável
  `HF_TOKEN`. Rode com `--falantes [--min 2 --max 4]`; se sair `SEM_TOKEN`, a variável não está lá.
  Depois, mostre uma frase de cada `SPEAKER_00`, `SPEAKER_01`… e pergunte quem é quem; grave em `transcricao.nomes_falantes`.
- **Silêncios** (`silencios.py`): trechos sem fala ≥ ~0,3 s (palavras + `silencedetect` de apoio). Só mapeia.
- **Notas faladas** (`notas.py`): "nota de edição" … "fim da nota"; o trecho inteiro sai do corte; preencha a interpretação de cada uma.
- **`frases.md`** (`frases.py`): uma linha por frase com timecode do bruto, pausas, hesitações e recuperados marcados, notas destacadas.
- **Apoio:** `apoio.py <pasta> inventario` lista `Apoio/` (`ap01`…). Grave uma descrição curta de cada um no estado
  (`apoio.itens[n].descricao`), com o que a pessoa contou.

## Perfil
`perfis/eleva/estilo-cortes.md` — "Como o Drebes grava" (termos que o reconhecimento erra) e o jeito de calls e podcasts.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `inventario.py` | `<pasta> [--principal <arquivo>]` | VFR; acento/espaço no nome |
| `decupagem.py` | `<pasta> [_CLAUDE/decupagem.txt]` · `--limpar` | grava só sem erro; mostra a tabela para confirmar; `fim` e "só CORTAR" pedem o inventário antes |
| `transcrever.py` | `<pasta> [--cpu] [--tudo] [--falantes [--min N --max N]] [--importar <arq>] [--termos "…"]` (token só pela variável `HF_TOKEN`) | GPU fraca: `int8_float16` + batch 4 (cai para int8 sozinho); `SEM_GPU` = perguntar antes do `--cpu` |
| `recuperar.py` | `<pasta>` | não duplicar palavras; só dentro da decupagem |
| `silencios.py`, `notas.py`, `frases.py` | `<pasta>` | timecodes no tempo do bruto |
| `apoio.py` | `<pasta> inventario` | só lista; nada é movido |

Todos em `<S>`, com `<PY>`. Transcrição em segundo plano (avise quanto tempo deve levar).

## Passo a passo
1. Status (`estado.py <pasta> status`). `preparar` = `em_andamento`.
2. Inventário → alertas, se houver.
3. **Minutagem dos cortes:** com `decupagem.txt` → `decupagem.py` → tabela → "confere?"; sem ela → perguntar antes de transcrever
   (Ofício). Só siga quando houver decupagem conferida ou um "transcreve tudo" da pessoa.
4. Extrair o áudio → (quem fala? perguntar) → transcrever → recuperar.
5. Silêncios, notas, frases, apoio. Ler `frases.md` por amostragem (começo, meio, fim).

## Resumo no chat
Curto: duração do bruto e do que foi transcrito (com decupagem, quanto deixou de ser transcrito), alertas, palavras/frases, trechos recuperados, notas faladas (lista curta),
falantes (se ligou), material de apoio, termos que pareceram errados. Etapa `aguardando_aprovacao`.

## Revisão
Grafia: `transcricao.correcoes` (`{"errado": "certo"}`), nunca editar o `palavras.json` à mão. Decupagem errada: corrigir o `.txt`,
rodar `decupagem.py` e transcrever de novo só se os trechos mudaram. Preferências gerais → caderno.

## Aprovação
Marque `concluido`, diga quantos aprendizados ficaram anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos da pessoa. O token do Hugging Face é da pessoa: só pela variável `HF_TOKEN`.
- Falar em português, de forma curta.
