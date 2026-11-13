---
name: motion-voz
description: "Gera a narração do Reels de motion com voz neural (Edge TTS, pt-BR) a partir do roteiro aprovado, ou prepara o áudio gravado, com o tempo de cada palavra; mostra para aprovar ouvindo. Use em /motion-voz, após a motion-roteiro."
---

# motion-voz

Entrega o áudio da voz e o tempo de cada palavra. Esse áudio é o relógio do vídeo.

- **Lê:** bloco `roteiro` (frases, `pronuncia`); `voz_origem`; briefing; perfil `estilo-som.md` (voz e nível).
- **Escreve:** bloco `voz` (`voz`, `velocidade`, `arquivo`, `versao`, `duracao`, `palavras_arquivo`, `frases`, `base_roteiro_versao`); `_CLAUDE\voz\voz_vNN.wav`; `_CLAUDE\voz\palavras_vNN.json`.
- **Próximo passo:** `/motion-mapa`

Se `roteiro` não estiver `concluido`, pare e sugira terminá-lo.

## Ofício
- **Voz de um trecho do bruto** (projeto derivado com transcrição herdada): é o caminho "áudio gravado". Escolha com a pessoa o trecho
  (40–55 s, começo forte e fim que fecha), extraia o áudio só dele (`ffmpeg -ss <ini> -to <fim> -i <bruto> -vn -ac 1 -ar 48000
  Brutos\voz_trecho.wav`) e siga como áudio gravado; o tempo por palavra já existe na transcrição herdada (subtraia o início do trecho).
- **Voz do perfil** (`estilo-som.md`): Eleva = `pt-BR-FranciscaNeural`, `+0%`, **natural, sem ajuste de tom** (no teste, a voz natural ganhou da versão com tom, pausas e partes). Os ajustes do `mg_voz.py` ficam para corrigir uma frase pontual. Perfil sem voz definida: gerar o gancho em 2–3 vozes para escolher e gravar no perfil.
- **Uso comercial:** o Edge TTS usa o serviço de leitura da Microsoft sem contrato; avise na primeira vez. Alternativa garantida: Azure Speech (mesmas vozes) ou ElevenLabs.
- **Ritmo:** frase por frase, juntas com pausas (~0,25s entre frases, ~0,5s antes do fecho). Velocidade `+0%`; ajuste `--rate` só se a duração passar do alvo (até ±10%; além disso, mexer no roteiro).
- **Pronúncia:** a voz lê a coluna "voz"; a legenda usa a grafia correta.
- **Tempo por palavra:** `WordBoundary` do Edge TTS; se não vier, alinhar com o WhisperX. Palavra sem tempo é erro.
- **Nível:** voz normalizada a −16 LUFS, pico −1 dBTP (o nível final do vídeo é decidido na `motion-som`).
- **Áudio gravado:** converter para WAV 48 kHz, limpar o começo e o fim, normalizar a −16 LUFS, e usar os tempos da transcrição (o `palavras_vNN.json` vem dela, com `frase` = id do roteiro). Sem Edge TTS.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| (a criar) `<S>\mg_voz_gravada.py` | Áudio gravado → `voz_vNN.wav` normalizado + `palavras_vNN.json` a partir da transcrição. Nasce no primeiro vídeo com áudio gravado; anotar o uso aqui. | Mesmo formato de saída do `mg_voz.py`, para o resto do fluxo não mudar. |
| `<S>\mg_voz.py` | `py -I mg_voz.py <pasta> --voz pt-BR-FranciscaNeural [--rate +0%] [--frases f03,f05]`: gera, junta, normaliza, grava WAV e palavras, registra no estado. `--amostra` gera o gancho em várias vozes. | Internet; MP3 24 kHz → WAV 48 kHz antes de juntar; somar o deslocamento de cada frase; nunca sobrescrever versão. |

## Passo a passo
1. Status; alerta se o roteiro mudou depois da última voz.
2. Gerar (ou preparar o áudio gravado); conferir a duração × alvo.
3. Mostrar: caminho do WAV, duração, frases com o tempo de início.

## Revisão
Por id: "f04 mais devagar", "errou 'onboarding' na f06". Regerar só as citadas (versão nova inteira, tempos recalculados). Pronúncia corrigida vai para a lista do roteiro e, se vale para outros vídeos, para o caderno.

## Aprovação
`voz` = `concluido`. Diga quantos aprendizados ficaram anotados e, em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
