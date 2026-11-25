# eleva-video-edit-skills — edição de vídeo da Eleva com o Claude Code (YouTube e Reels)

Quatro fluxos de edição, etapa por etapa, num repositório só — e o mesmo bruto pode alimentar os quatro, um projeto de cada vez,
reaproveitando a transcrição, o briefing e as referências:

| Fluxo | Mestra | O que sai |
|---|---|---|
| Vídeo aula 16:9 | `/editar` | o vídeo longo do YouTube: a pessoa no centro, componentes ao redor só nos momentos importantes (citações com grifo e fonte, gráficos, apoio, tema dos blocos), gancho → abertura → aula → encerramento |
| Cortes 9:16 | `/editcuts` | 3–6 Reels/Shorts de 30–60 s, só a pessoa com legenda e o encerramento vertical |
| Videomotion 9:16 | `/videomotion` | um Reels de 40–55 s com motion em cima e a pessoa embaixo (tela dividida e tela cheia) |
| Motion 9:16 | `/motion` | um Reels só de animação, narrado (voz gerada, gravada ou um trecho do bruto) |

Junta o antigo `eleva-youtube-aula` (YouTube + cortes) e o `eleva-reels-motion` (motion e videomotion).

Usa a metodologia do [fluxo-de-edicao](https://github.com/LeiteZ/fluxo-de-edicao) (Lucas Leite, MIT): uma skill por etapa, o estado do
vídeo num arquivo, `/clear` entre as etapas para economizar limite, caderno de aprendizados. **Tudo acontece no Claude:** a revisão é por
prévia e quadros no chat, e o vídeo final sai renderizado pelo próprio fluxo (FFmpeg + Remotion), sem Premiere.

## Como instalar
1. Escolha uma **pasta base** (uma por marca; ex.: `D:\EDICAO-ELEVA`) e clone o repositório dentro dela, como `_sistema`:
   ```
   git clone https://github.com/Junior-Cardoso/eleva-video-edit-skills "D:\EDICAO-ELEVA\_sistema"
   ```
2. No PowerShell, dentro de `_sistema`:
   ```
   powershell -ExecutionPolicy Bypass -File .\instalar.ps1
   ```
   Liga as skills ao Claude Code e cria a estrutura da pasta base.
3. Abra o Claude Code e digite **`/editar`** (ou a mestra do fluxo que quer usar). No primeiro uso ele confere o que falta (Python 3.12,
   FFmpeg, Node, WhisperX, os dois projetos Remotion — 16:9 e vertical —, sons) e instala **uma coisa de cada vez, com o seu "sim"**.
   Funciona com placa NVIDIA ou só no processador (mais lento).

Requisitos: Windows 10/11, Claude Code, Python 3.12, FFmpeg, Node 20+, Git. Espaço: ~6 GB de ferramentas + os vídeos.

## Pasta base
```
<base>/
  _sistema/        este repositório (skills, scripts, remotion-base, kit-base, referências fixas, perfis)
  _ferramentas/    .venv (Python), remotion (render 16:9), remotion-reels (render vertical), sons (biblioteca de efeitos)
  kit/             assets aprovados: componentes, amostras, marca (logo, vinheta), LUTs  ← cresce a cada vídeo
  videos/
    2026-11-11_Nome/   Brutos/ Docs/ Apoio/ Referencias/ Renders/ _CLAUDE/
```
Outra marca ou cliente = outra pasta base (com o próprio kit). Atualizar o sistema: `git pull` em `_sistema` (os vídeos, o kit e os sons
ficam fora do repositório).

## Jeito rápido: `/eleva` (3 toques, 2 paradas)

Para editar sem passar etapa por etapa: escolha o formato, mande o bruto e aprove os cortes; o resto sai no **Padrão Eleva**
(`skills/eleva/padrao.json`): componentes de modelos fixos (tema, dado, frase, citação, lista, CTA), logo e rodapé, cor
`eleva_fraca`, câmera automática com punches, efeitos sonoros por regra, −14 LUFS e `.srt`.

```
/eleva aula D:\BRUTOS\gravacao.mp4
```

1. O Claude transcreve e propõe os cortes (ou usa a sua minutagem) → **parada 1**: você diz "ok" ou ajusta.
2. Monta tudo sozinho e manda a prévia → **parada 2**: "ok" gera o MP4 final; ajustes por id ("tira o mo03").

Formatos: `aula` (YouTube 16:9) e `cortes` (9:16). Cortes do mesmo vídeo aula: o Claude oferece no fim.
Por trás, o `scripts/eleva.py` chama os mesmos scripts do `/editar`; os modelos ficam em `remotion-base/src/base/modelos.tsx`.
Gasta bem menos tokens: o Claude lê a transcrição uma vez e não abre imagens. Para controle fino, use o `/editar`
(nada dele mudou). `/videomotion` e `/motion` continuam pelos fluxos completos.

## Como usar
Abra o Claude Code na pasta base (ou na pasta do vídeo) e digite `/editar`. Ele mostra onde o vídeo está e abre a etapa certa.
A cada etapa terminada: **`/clear` e `/editar`** de novo.

| Etapa | O que faz |
|---|---|
| `/edit-iniciar` | cria a pasta do vídeo e o estado; **pergunta primeiro a minutagem dos cortes**; depois formato (aula, call, podcast), quem fala, transcrição pronta, apoio, legenda; organiza o briefing (roteiro em forma de orientações) |
| `/edit-preparar` | sem minutagem ainda, pergunta de novo **antes de transcrever**; aplica a decupagem (só o que fica é transcrito), transcreve com WhisperX (tempo por palavra), quem fala (opcional), silêncios, notas faladas |
| `/edit-cortes` | escolhe takes, tira erros e pausas, monta **gancho → abertura → aula → encerramento** |
| `/edit-motion-mapa` | planeja os componentes (2–3 por minuto), com os dados reais, o lado e a intenção de câmera |
| `/edit-assets` | logos, ícones, o texto real das notícias citadas (com o domínio da fonte), o material de apoio |
| `/edit-motion-render` | cria os componentes no Remotion (inspirados nas referências, do zero), por trecho, com prévia no chat |
| `/edit-camera` | troca de plano nos cortes, punches, aproximação, transições |
| `/edit-cor` | LUT leve aplicada na hora (sem cópia do bruto) |
| `/edit-sfx` | efeitos sonoros alinhados às animações (sem trilha de música; só a da abertura e do encerramento) |
| `/edit-final` | render final 16:9 a −14 LUFS, legenda `.srt`, promoção ao kit, limpeza |

Ajustes depois do final: peça pelo id ou pela minutagem ("tira o mo07", "1:32 o som está alto"); o fluxo volta só à etapa necessária.

### Minutagem dos cortes antes de transcrever (decupagem)
É a primeira pergunta do `/edit-iniciar` e o `/edit-preparar` confere de novo antes de transcrever. Com ela, só o que fica é
transcrito: num bruto longo, a transcrição (a parte mais demorada) e o texto que as etapas leem encolhem na mesma proporção.
O vídeo não é recortado: as etapas seguem lendo o bruto original pela minutagem.
```
MANTER 00:02:10 - 00:14:35 | abertura e bloco 1
CORTAR 00:05:02 - 00:05:40 | erro, regravou
MANTER 00:16:00 - fim
GANCHO 00:41:12 - 00:41:38 | frase que resume o vídeo
```
Tudo o que não está em MANTER/GANCHO sai e nem é transcrito. Também vale mandar **só o que sai** (só linhas CORTAR): fica o bruto
inteiro menos esses trechos. `fim` = até o final do bruto; minutos podem passar de 59 (`75:30`). Pode escrever solto no chat
("de 2:10 a 14:35 fica, tira 5:02–5:40"): o Claude converte e mostra a tabela, com quanto deixou de transcrever, para conferir.

## Reaproveitar o mesmo bruto entre os fluxos
No fim de cada fluxo, o Claude oferece os outros três; no começo de cada um, pergunta se o material já tem um projeto. Por baixo:
```
python scripts/derivar.py <pasta de origem> <aula|cuts|motion|videomotion> [--nome Tema]
```
Cortes de um vídeo aula ficam na mesma pasta; os outros viram `<origem>/derivados/<fluxo>_<data>_<Tema>/`, com o bruto e a transcrição
ligados por link físico (sem ocupar espaço de novo) e o estado já com a transcrição herdada. Detalhes em `skills/editar/reaproveitar.md`.

## Motion e videomotion (Reels)
`/motion`: documento → roteiro → voz → mapa de cenas → render → câmera → som (trilha lo-fi original, −16 LUFS).
`/videomotion`: bruto → transcrição → corte (com escolha do trecho, se o bruto for longo) → imagem → mapa → render → câmera → som.
Kit vertical em `kit-base/reels/` (índice e amostras dos componentes `mg-*`); código em `remotion-reels/src/vertical/`. Regras em
`skills/reels-comum/regras-comuns.md`. Apresentação antiga do formato: `apresentacao/reels/Eleva-Reels-Motion.pdf`.

## Abertura e encerramento
Os dois vêm prontos no kit, com trilha e efeitos: `kit-base/marca/eleva/vinheta/Eleva_entrada_horizontal.mp4` (5 s) e
`kit-base/marca/eleva/fechamento/Eleva_encerramento_horizontal.mp4` (6,2 s, card de seguir @eleva_grupo). O fluxo coloca a abertura
depois do gancho e o encerramento no fim. O código Remotion deles está em `remotion-base/src/vinhetas/eleva-vinhetas/` (composições
`eleva-entrada-horizontal` e `eleva-encerramento-horizontal`, e as verticais), para ajustar e renderizar de novo.

## Cortes verticais para Reels/Shorts (`/editcuts`)
Um segundo fluxo, no mesmo repositório, para cortes 9:16 (1080×1920) **só com a pessoa falando, legenda palavra por palavra e o
encerramento vertical** (`kit-base/marca/eleva/vertical/`) — sem componentes de motion, logo ou rodapé, sem música.

| Etapa | O que faz |
|---|---|
| `/editcuts-iniciar` | pergunta a origem: vídeo bruto, vídeo aula deste fluxo (em andamento ou pronto) ou MP4 já editado |
| `/editcuts-preparar` | transcrição com WhisperX (pula se veio do vídeo aula) |
| `/editcuts-selecao` | o Claude propõe 3–6 cortes de 30–60 s pela transcrição (começo forte, fim que fecha a ideia); você escolhe |
| `/editcuts-montar` | recorte 9:16 seguindo o rosto, legenda, cor (a mesma LUT do vídeo), encerramento; prévia de cada corte |
| `/editcuts-final` | MP4 de cada corte a −14 LUFS + `.srt` |

Para retomar: `/clear` e `/editcuts`. No fim do vídeo aula, a `/edit-final` pergunta se você quer gerar cortes dele.

## Kit e referências
- **Referências fixas** (`referencias/fixas/`): as 9 imagens de repertório e a cópia dos componentes 16:9 do Radar Eleva. São
  inspiração: o Claude cria cada componente do zero (importar o código do Radar direto quebra).
- **Referências de um vídeo** ficam na pasta dele; no fim, o fluxo pergunta se alguma vira fixa.
- **Kit** (`<base>/kit/`): começa só com a base (peças do formato, marca, LUTs). No fim de cada vídeo, com o seu "sim", os componentes que
  entraram no final aprovado viram assets. Peça "o que tem no kit?", "quanto pesa?", "tira o kit-xyz": a base nunca é apagada.

## O que tem aqui
| Pasta | O que tem |
|---|---|
| `skills/` | `eleva` (fluxo rápido, `padrao.json`); `editar` (mestra, regras comuns, primeiro uso, reaproveitar, ofício de motion) + 10 etapas `edit-*`; `editcuts` + 5 etapas; `motion` + 7 etapas; `videomotion` + 8 etapas; `reels-comum` (regras dos Reels) |
| `scripts/` | as contas: estado, decupagem, transcrição, cortes, câmera, cor, som, montagem, prévia, render final, legenda, kit, limpeza |
| `remotion-base/` | o projeto Remotion 16:9 (peças `@base/…`: palco, vidro, grifo, animação, logo e rodapé; vinhetas; legenda vertical dos cortes) |
| `remotion-reels/` | o projeto Remotion vertical do motion/videomotion (`src/vertical/`, componentes `mg-*`, vídeos de exemplo) |
| `kit-base/` | o kit inicial (marca Eleva, LUTs, índice) |
| `referencias/fixas/` | imagens e componentes de referência |
| `perfis/eleva/` | identidade e estilo (aula, cortes, câmera, cor, som) |
| `modelos/` | detector de rosto (YuNet, OpenCV) |
| `apresentacao/` | apresentação do projeto em PDF para leigos (`Eleva-Video-Edit-Skills.pdf`, 21 slides: instalação do zero e o que cada fluxo faz) e a fonte editável (`fonte/build.js` → HTML → PDF) |

## Licenças e créditos
Ver `CREDITOS.md`. Remotion: licença gratuita para pessoa física e empresas pequenas; acima de 3 pessoas, licença de empresa.
