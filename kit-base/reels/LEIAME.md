# Kit — Reels Motion Graphics (Eleva)

**A pasta-fonte dos assets do formato.** Todo vídeo novo (`/motion` ou `/videomotion`) procura aqui primeiro: reaproveita como está (muda só texto e tempo, por props) ou usa como inspiração para criar um novo. Nada daqui é copiado para a pasta do vídeo; o render puxa direto.

- **Código:** `<base>\_ferramentas\remotion-reels\src\vertical\` (peças-base) e `src\vertical\mg\` (componentes). Regras técnicas: `src\vertical\mg\README.md`.
- **Amostras:** `amostras\<id>.png` (quadro do vídeo final onde o componente está completo).
- **Marca:** `marca\<perfil>\` (logos, `marca.json` com cores, fontes, @, site, termos a evitar).
- **Estilo:** `perfis\<perfil>\estilo-motion-vertical.md` e `estilo-videomotion.md`.

## Como entra coisa nova aqui
Só na última etapa (`motion-som` / `videomotion-som`), depois do final aprovado e com o "sim": os componentes que **entraram na versão final** e ainda não estão nesta lista. Para cada um, uma linha na tabela, a amostra em `amostras\` e o código em `src\vertical\mg\`. O que ficou só em prévia não entra. O Radar e as referências nunca entram como estão: só o que foi refeito nativo.

## Peças-base (todo vídeo)
| Peça | Arquivo | Para que serve | Regras |
|---|---|---|---|
| `Palco9x16` | `vertical/Palco.tsx` | Quadro 1080×1920 | — |
| `Fundo` | `vertical/Palco.tsx` | Brilho quente da base, vinho nas laterais, topo escuro, movimento lento | Começa com degradê presente (~60%) e cresce até o fim (`base`, `k` por frame) |
| `MarcaFixa` | `vertical/Palco.tsx` | Logo fixo no topo (y 190, 240 de largura) | Só no motion narrado; sai (`sai`) quando entra o `mg-cta`. Logo em `marca\eleva\logo-eleva-claro.png` |
| `LegendaCinetica` | `vertical/LegendaCinetica.tsx` | Legenda palavra por palavra | Palavra surge na posição final (fade + desfoque); chave em laranja; motion: top 330; videomotion: ~y 1000 |
| `CameraTrilha` | `vertical/CameraTrilha.tsx` | **Câmera do formato:** move o mundo dos componentes por uma lista de movimentos (`camera.json`): revela, aproxima, recua, punch, desliza, segue, vai, chicote, atravessa; deriva por baixo; desfoque de movimento direcional | Desenhada na etapa `motion-camera`/`videomotion-camera`; legenda, logo e fundo ficam fora; demo em `src/videos/kit-camera-demo` |
| `CameraVirtual` | `vertical/Palco.tsx` | Câmera simples do piloto (deriva + aproximação) | Substituída pela `CameraTrilha` nos vídeos novos |
| `Cena` | `vertical/Palco.tsx` | Janela de tempo de uma cena | — |
| `Centro`, `Vidro`, `Icone`, `Pilula`, `Rotulo`, `Titulo`, `Barra`, `conta` | `vertical/mg/kit.tsx` | Blocos para montar componentes | Tamanho fixo; `Centro` no eixo x 540, faixa `FAIXA` (y 610–1500) |
| `ap`, `recua`, `saida` | `vertical/mg/kit.tsx` | Entrada com desfoque, perda de foco, troca com desfoque cruzado | Entrada 20 f + foco 12 f; saída 14 f começando 8 f antes |

## Componentes (`mg-*`)
Todos nasceram no vídeo `2026-11-10_Atrair-e-reter-pessoas` (final v09). Props: `f` (frame) + `t` (frames de cada batida); textos no próprio componente hoje — ao reaproveitar com outro conteúdo, passar os textos por props (ou criar um inspirado).

| id | Amostra | Arquivo / função | Para que serve | Batidas (`t`) | Tamanho |
|---|---|---|---|---|---|
| `mg-curriculo-lupa` | `amostras/mg-curriculo-lupa.png` | `gancho.tsx` `CurriculoFace` + `Lupa` | Documento sendo "lido" (linhas acendem em laranja); gancho de questionamento | `lidas[]` 0→1 | card 580×760 |
| `mg-selo-pergunta` | (dentro da amostra acima) | `gancho.tsx` `SeloPergunta` | Selo com ícone e pergunta curta ("Só isso?"), pop discreto | `p` 0→1, `sai` | — |
| `mg-card-passo` | `amostras/mg-card-passo.png` | `gancho.tsx` `PassoFace` | Verso do card: chip "Passo N", título por palavra, seta que vira | `emChip`, `emTitulo`, `emSeta` | card 580×760 (gira com o currículo) |
| `mg-soft-hard` | `amostras/mg-soft-hard.png` | `softskills.tsx` `MgSoftHard` | Dois cards lado a lado (1º/2º) + barra de ordem | `soft`, `hard`, `barra` | ~720 |
| `mg-tecnicas` | `amostras/mg-tecnicas.png` | `MgTecnicas` | Card com grade 2×2 de itens com barras + pílula | `card`, `tiles[]`, `pilula`, `tecnica` | ~620 |
| `mg-trilha` | `amostras/mg-trilha.png` | `MgTrilha` | Progresso até 100% + checklist (destaque no último) | `card`, `barra`, `itens[]` | ~620 |
| `mg-orbita` | `amostras/mg-orbita.png` | `MgOrbita` | Pessoa no centro com atributos girando em volta + pílula | `centro`, `tags[]`, `pilula`, `giro0` | ~760 |
| `mg-soft-medidas` | `amostras/mg-soft-medidas.png` | `MgSoftMedidas` | Lista de 3 habilidades com barra e medidor | `cards[]`, `barras[]` | ~640 |
| `mg-entrevista` | `amostras/mg-entrevista.png` | `MgEntrevista` | Ficha de avaliação: 1º em destaque com estrelas, 2º secundário | `card`, `item1`, `estrelas`, `item2` | ~640 |
| `mg-time` | `amostras/mg-time.png` | `MgTime` | Dois grupos de avatares que se misturam ("Time integrado") | `card`, `novos`, `antigos`, `mistura` | ~640 |
| `mg-mentoria` | `amostras/mg-mentoria.png` | `MgMentoria` | Quem sabe → quem chega, pacotes viajando + barra + pílula | `card`, `sabe`, `chega`, `linha`, `barra`, `pilula` | ~640 |
| `mg-pesquisa` | `amostras/mg-pesquisa.png` | `MgPesquisa` | Cartão de estudo com fonte + barras comparativas + selo "+N p.p." | `card`, `fonte`, `grafico`, `b26`, `b45`, `marca`, `grifo` | ~700; legenda de 4 linhas → `y` mais baixo |
| `mg-valores` | `amostras/mg-valores.png` | `MgValores` | Pílula-título + 3 valores subindo em cascata | `titulo`, `valores[]` | ~560 |
| `mg-cta` | `amostras/mg-cta.png` | `MgCta` | **Quadro final de seguir:** logo, @, pílulas, botão "+ Seguir" com cursor e clique → "Seguindo", site | `card`, `pilulas`, `botao`, `cursor`, `clique`, … | ~600; props `logo`, `arroba`, `site` |

## Regras de componente (valem para os novos)
1. Tamanho fixo (até 820 de largura), entra por `<Centro>` em x 540; nada de medir o DOM no render.
2. Card justo ao conteúdo; respiro interno (barra presa embaixo com o padding inteiro).
3. Entradas com `ap`, trocas com `saida`, perda de foco com `recua`; valores de transformação e desfoque arredondados (sem tremor).
4. Textos e tempos por props; nada de texto de exemplo no vídeo.
5. Id `mg-<nome>`; uma linha nesta tabela e uma amostra quando promovido.

## Vinheta de abertura e encerramento (prontos para usar)
Em `kit\vinhetas\`, cada um em vertical (1080×1920) e horizontal (1920×1080), nas **cores vivas** (padrão desde 11/11/2026), com trilha lo-fi e efeitos:

| Arquivo | O que é | Duração |
|---|---|---|
| `vinheta-vertical.mp4`, `vinheta-horizontal.mp4` | Abertura: o degradê aparece e cresce, o logo nasce do desfoque com halo e brilho atravessando, fio de luz, chip `elevamentoria.com.br` nasce do desfoque, cursor clica, grow lento e encerramento com tudo desfocando | 5s |
| `encerramento-vertical.mp4`, `encerramento-horizontal.mp4` | O quadro de seguir (`mg-cta`) do piloto, sem narração e sem legenda, com o fundo do vídeo | 6,2s |

- No horizontal o degradê abre mais para os lados e o centro fica mais baixo (`Fundo` com `largo` 1,4 e `desce` 6).
- Código: `<base>\_ferramentas\remotion-reels\src\videos\kit-vinhetas\` (composições `kit-vinheta-vertical/horizontal`, `kit-encerramento-vertical/horizontal`, prop `vivo`, padrão 1). Som: `scripts\mg_som_sem_voz.py`.
- **Cores vivas = padrão** (aprovado em 11/11/2026): o `Fundo` usa `vivo = 1` (laranja e vinho mais vivos e menos opacos, sem exagero) e os componentes (`kit.tsx`: degradês, bordas de vidro, pílulas) ficaram um pouco mais vivos. `vivo = 0` só para refazer o look do piloto (o piloto passa `vivo={0}`). A marca continua `#e77c20` / `#b9254e`.

## Câmera (`CameraTrilha` + `mg_camera.py`)
Os movimentos que dão ritmo além das animações internas (referência: `Recording 2026-11-10 140408.mp4` do piloto):

| Tipo | Uso típico | Duração |
|---|---|---|
| `revela` | abrir aproximado e recuar (abertura, mundo novo) | 1,2–2s |
| `aproxima` / `recua` | foco que fica / soltar o foco | 0,5–1s |
| `punch` | palavra de ápice, número que chega (+4–7%, volta) | 0,6–0,9s |
| `desliza` | ir de um item ao vizinho, com desfoque leve | 0,5–0,8s |
| `segue` | acompanhar barra, lupa, linha do tempo | o tempo do que segue |
| `vai` | recentralizar, descer até o que está embaixo | 0,5–0,8s |
| `chicote` | troca de cena com speed ramp lateral e desfoque de movimento; meio no corte | 0,5–0,7s |
| `atravessa` | zoom para dentro, corte, a cena nova nasce crescendo; meio no corte | 0,5–0,7s |

Regras: todo movimento parte de onde a câmera está; um emenda no outro; punch no máximo ~1 a cada 6–8s; nunca a mesma forma em sequência; aproximação lenta sobre texto treme (prefira deslize ou deriva); escala 0,85–1,35; nada invade a legenda nem a interface.

## Videomotion
As peças do videomotion (`QuadroVideomotion`, `VideoPessoa`, `CardVideo`, `PilulaCapitulo`, `TituloCapitulo`) nascem no primeiro videomotion, em `src\vertical\videomotion\`, e entram nesta lista na promoção.
