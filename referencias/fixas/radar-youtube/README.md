# Assets de vídeo — tema YouTube (instruções para Claude Code)

Página de referência: `/assets-video/youtube` (`src/routes/_authenticated/assets-video.youtube.tsx`).
As novas cenas verticais 9:16 estão em `../shorts/`; leia seu README e manifesto próprios.
As oito cenas deste diretório continuam em 16:9 e não usam as posições verticais.
Formato: vídeos do **Drebes Jr. falando direto para a câmera**, 16:9, ele no centro. Os componentes
são sobreposições (overlays) que entram e saem enquanto ele fala, com estética de **call (Meet/Zoom)**
e identidade Grupo Eleva.

## Como ler este diretório
| Arquivo | Conteúdo |
| --- | --- |
| `Palco16x9.tsx` | Palco fixo 1920×1080 (escala só para preview) + classe `vidro` (vidro escuro com blur). |
| `componentes.tsx` | Cenas 01–02: citação, imagem de apoio, rodapé de call, chat, dado, tarja. |
| `componentes-2.tsx` | Cenas 03–05: abertura, comparativo, método, enquete, CTA, fechamento. |
| `graficos.tsx` | Cenas 06–08: barras, linha, KPI, funil, rosca, pizza, ranking, mapa de calor, medidor. |
| `animacoes.ts` | **Manifesto**: para cada `id`, contexto, quando usar, animação de entrada/saída e duração. Fonte da verdade para animar. |

Cada componente tem um `id` no elemento raiz (ex.: `#citacao-pesquisa`) — use-o como seletor/chave.

## Regras de layout (não quebrar)
- Coordenadas em px dentro de 1920×1080. Margem de segurança: **56px** (`left-14`/`right-14`), topo 48px (`top-12`), base 48px (`bottom-12`).
- **Zona do rosto do Drebes**: faixa central ~x 620–1300, y 0–700. Nunca cobrir o rosto; overlays ficam nas laterais ou no rodapé.
- No máximo **3 overlays de conteúdo ativos** ao mesmo tempo + elementos fixos de call (selo ao vivo, logo, rodapé).
- Elementos fixos (persistem o vídeo inteiro): `selo-ao-vivo`, `contador-participantes`, `logo-canto`, `rodape-nome`, `barra-controles-call`, `botao-inscrevase`.

## Identidade visual
- Fundo carvão, texto branco, **laranja predominante** (`--brand-coral`), rosa/vinho só pontual (`--brand-platform-pink`, `--brand-wine`).
- Degradês: `var(--gradient-platform)` (destaques) e `var(--gradient-platform-button)` (botões). **Botões nunca amarelos.**
- Vidro: fundo `oklch(0.14 0 0 / 55%)` + `backdrop-filter: blur(24px)` (só a propriedade padrão, sem `-webkit-`).

## Linguagem de animação (padrão Eleva)
- Curva padrão: `cubic-bezier(0.22, 1, 0.36, 1)` (easeOutQuint). Saída: `cubic-bezier(0.64, 0, 0.78, 0)`.
- Entrada padrão: fade + deslocamento 40px vindo da borda mais próxima + leve blur (8px → 0). 500–700ms.
- Saída: inverso, 300–400ms. Stagger entre filhos: 60–90ms.
- Números contam de 0 ao valor (contador) em 900–1200ms. Barras/linhas crescem da base/esquerda.
- Grifos (`<Grifo>`) revelam da esquerda para a direita (`background-size` 0% → 100%) depois do texto aparecer, sincronizados com a fala.
- Nada pisca ou quica forte: movimento sóbrio, de autoridade. Pulso suave só no "ao vivo" e no indicador "falando agora".
- Sincronize as entradas com a fala: o overlay entra ~0,3s **antes** da palavra-chave ser dita.

## Textos
Todos os textos/números atuais são **exemplos fictícios**. Ao animar um vídeo real, receba os dados por props (todos os componentes já são parametrizados) — não deixe exemplo no vídeo final.
