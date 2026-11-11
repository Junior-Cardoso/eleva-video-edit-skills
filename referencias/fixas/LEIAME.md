# Referências fixas — YouTube 16:9, formato aula (Grupo Eleva)

**Valem para todos os vídeos.** São inspiração, nunca peça pronta: o Claude identifica o componente, reaproveita o raciocínio
(e trechos do código, se servirem) e **cria do zero** um componente nativo no Remotion, com as peças de `@base/…`.
Importar o código do Radar direto no render quebra (desalinha, treme, o vidro some).

Ordem de busca ao planejar e animar: **1) kit** (`<base>/kit/LEIAME.md`: o que já foi aprovado) → **2) estas referências**
→ **3) referências do vídeo** (`videos/<vídeo>/Referencias/`, só daquele vídeo).

## Imagens (`imagens/`): repertório de componentes sobre o vídeo
Nas imagens aparecem vários componentes ao mesmo tempo só para mostrar o repertório. No vídeo real: **no máximo 3 ao mesmo tempo**,
2–3 por minuto, e os **fixos são só o logo e, opcional, o rodapé com o nome** (`perfis/eleva/identidade.md`).

| arquivo | componentes | usar quando |
|---|---|---|
| `01-citacao-pesquisa-apoio-rodape.webp` | citação de pesquisa com grifo e fonte; card de imagem de apoio ("EXEMPLO"); rodapé com nome; miniatura de participante | a fala cita pesquisa/notícia; ilustrar com material de apoio |
| `02-dado-em-foco-chat-tema-bloco.webp` | card de dado ("8 de 10") com barra segmentada; painel de chat; tarja de tema do bloco; rodapé de redes | número de impacto; perguntas do público; virada de bloco (usar o **tema direto**, sem "Neste bloco") |
| `03-abertura-titulo-topicos-progresso.webp` | título do episódio com palavra em degradê; lista de tópicos com tempos; barra de progresso | abertura (usar o **tema direto**, sem "Neste vídeo você vai ver") |
| `04-abertura-titulo-topicos.webp` | a mesma abertura, sem a barra de progresso | abertura mais limpa |
| `05-comparativo-enquete-metodo-notificacao.webp` | comparativo sem × com; enquete; etapas do método (linha do tempo); notificação "levantou a mão" | antes × depois; pergunta ao público; passo a passo |
| `06-cta-depoimento-proximo-video.webp` | CTA com QR; depoimento com estrelas; próximo vídeo; reações; tarja de contato | fechamento e chamada |
| `07-graficos-barras-linha-kpis.webp` | barras (última em degradê); linha com área e selo +%; cards de KPI | crescimento, tendência, resumo de case |
| `08-funil-rosca-pizza.webp` | funil de vendas; rosca de %; pizza com legenda | conversão, uma porcentagem, composição |
| `09-ranking-mapa-calor-medidor.webp` | ranking com barras; mapa de calor da agenda; medidor de meta | prioridades, sobrecarga, meta |

## Radar Eleva (`radar-youtube/`): cópia da pasta `src/components/video-assets/youtube` do projeto Radar
| arquivo | para quê |
|---|---|
| `README.md` | regras de layout (margens, zona do rosto, máx. 3 overlays), identidade e linguagem de animação |
| `animacoes.ts` | **manifesto por id**: contexto, quando usar, entrada, saída, animações internas e duração em tela |
| `componentes.tsx`, `componentes-2.tsx`, `graficos.tsx` | o desenho de cada componente (Tailwind); referência de tamanhos, espaçamentos e hierarquia |
| `Palco16x9.tsx` | o palco e a classe `vidro` |
| `styles-radar.css` | tokens (cores, degradês, fontes) |
| `imagens/` | imagens de exemplo do Radar (só para entender o card de apoio e o próximo vídeo; nunca usar no vídeo) |

Atualizar esta cópia (se o Radar mudar) é uma mudança no fluxo: pedir ao Claude, com o "sim".

## Referências de um vídeo só
Ficam em `videos/<vídeo>/Referencias/` (prints, vídeos, links num `.md`). Valem só para aquele vídeo. No fim do vídeo, a etapa
final pergunta se alguma vira fixa (aí ela vem para cá, com uma linha nesta tabela).
