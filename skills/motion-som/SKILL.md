---
name: motion-som
description: "Fecha o Reels de motion: trilha lo-fi hip hop original, efeitos sonoros discretos alinhados às animações, voz por cima, mixagem com níveis que não atrapalham a narração e o MP4 final 9:16; depois promove ao kit os componentes novos do final. Use em /motion-som, após a motion-render."
---

# motion-som

O som entra por último, sobre a imagem travada. Entrega o vídeo final e alimenta o kit.

- **Lê:** blocos `voz`, `render` (eventos), `camera` (`eventos_som`), `cenas`; perfil `estilo-som.md`; `<base>\_ferramentas\sons\indice.json`.
- **Escreve:** bloco `som` (`musica`, `rascunho`, `versao`, `base_render_versao`, `final`); `_CLAUDE\som\rascunho_vNN.json`, `trilha_vNN.wav`, `mix_vNN.wav`; prévias em `_CLAUDE\previas\`; `Renders\<projeto>_final_vNN.mp4`.
- **Próximo passo:** promover ao kit; depois fim do fluxo.

Se `camera` não estiver `concluido` nem `nao_precisa`, pare e sugira terminá-la. A imagem é a do último `render` (a da câmera).

## Ofício
- **A narração vem primeiro.** Trilha e efeitos nunca atrapalham a fala.
- **Trilha:** lo-fi hip hop original (`musica_lofi_hiphop.py`), **caixa macia** (`--caixa 0.4`: caixa marcada demais incomoda), ~80–84 BPM, duração do vídeo + 1s. Gere 2 opções (sementes diferentes) e deixe a pessoa escolher; anote BPM, semente e caixa no estado. Entrada com fade ~0,5s, saída ~1,5s. Trip hop ficou estranho; o lo-fi suave (`musica_lofi.py`) ficou sem beat.
- **Níveis (padrão do perfil):** vídeo final **−16 LUFS**, pico −1 dBTP. Trilha ~15 dB abaixo da voz enquanto ela fala (sobe 3 dB nas pausas; ataque 0,2s, retorno 0,6s). Efeitos ~9 dB abaixo da voz, 3 dB a menos quando caem sobre a fala.
- **"Mais volume" na trilha ou nos efeitos = subir só eles em relação à voz.** Nunca subir o volume geral para isso (a narração fica alta demais). "Volume geral alto/baixo" = mudar só o `lufs_alvo`.
- **Efeitos (discretos):** o som segue o que se vê. Entrada de card e deslize → whoosh suave (pico no frame em que o elemento freia); selos e pílulas → pop curto; check → ding baixo; cursor → clique; contagem → tique sutil ou nada. Um protagonista por momento, no máximo 2 camadas; não repetir o mesmo arquivo em ~20s. O mais forte vai no ápice do gancho.
- **Faltou som?** Use o melhor possível ou deixe sem, e anote em `<base>\_ferramentas\sons\faltando.md`.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\musica_lofi_hiphop.py` | `<saida.wav> --dur <s> --bpm 80 --seed <n> --caixa 0.4`. A semente escolhe a progressão e as variações. | Saída sempre versionada em `_CLAUDE\som\opcoes\`. |
| `<S>\mg_som.py` | `py mg_som.py <pasta> --rascunho _CLAUDE/som/rascunho_vNN.json --previa|--final [--versao N]`. O rascunho tem `trilha` (arquivo, `abaixo_da_voz_db`, `sobe_nas_pausas_db`, fades), `efeitos_abaixo_da_voz_db`, `extra_sob_fala_db`, `lufs_alvo` e `itens` (`sfxNN`: f, evento, camada, arquivo, `alinhar` pico/inicio, `ajuste_db`). Corta o silêncio, alinha, nivela pela voz, faz o ducking, mixa, normaliza (loudnorm linear) e junta com a imagem. Avisa: som não achado, repetido em <20s, efeitos colados. | Nunca sobrescreve (para se o arquivo existir); prévia 540×960, final copia o vídeo 1080×1920. |

## Passo a passo
1. Status; alerta se o render mudou depois do último som.
2. Duas opções de trilha; a pessoa escolhe (pode ouvir as duas).
3. Ler os eventos do render e os `eventos_som` da câmera (whoosh no corte do chicote/atravessa, pop leve no punch); escrever o rascunho (`sfxNN`) com os níveis do perfil.
4. `mg_som.py --previa`; mostrar o caminho, a lista curta dos efeitos e o loudness.
5. Com a aprovação, `mg_som.py --final` com o mesmo rascunho; conferir (ffprobe + loudness).

## Revisão
Por id: "sfx04 mais baixo" (−3 dB), "sfx07 tira", "trilha mais alta" (+2–3 dB só nela), "outra trilha". Prévia nova a cada lote. Preferência de nível ou de som que vale para outros vídeos vai para o caderno.

## Promover ao kit (depois do final)
1. Liste os componentes que entraram na versão final (da composição do vídeo) e marque os que **não** estão no `kit\LEIAME.md`.
2. Pergunte se promove. Com o "sim", para cada um: o código já está em `src\vertical\mg\`; extraia uma amostra `.png` do final (no frame em que ele está completo) para `kit\amostras\<id>.png`; escreva a ficha no `kit\LEIAME.md` (id, para que serve, props, tamanho, vídeo de origem).
3. Componente que ficou só em prévia não entra.

## Aprovação
`som` = `concluido` com o caminho do MP4 final. Diga quantos aprendizados ficaram anotados, sugira `/motion aprendizados`. **Reaproveitar:** ofereça em uma linha cada um dos outros três fluxos com o mesmo material (`~/.claude/skills/editar/reaproveitar.md`). Em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
