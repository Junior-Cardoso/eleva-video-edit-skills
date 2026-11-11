---
name: edit-assets
description: "Junta o que os componentes precisam e o render não desenha: logos de marcas, ícones, o texto real de notícias e pesquisas citadas (com a fonte, pesquisado se não veio no roteiro), e o material de apoio da pessoa preparado para o vídeo. Mostra opções numa folha de contato. Use em /edit-assets, após a edit-motion-mapa, ou avulso ('busca o logo do Sebrae')."
---

# edit-assets

Busca e prepara o que os componentes precisam. Pula sozinha se nada faltar.

- **Lê:** `motions` (assets, `pesquisar`, `apoio` por item) e `apoio` do estado; `Apoio/`; `<base>/kit/marca/`.
- **Escreve:** arquivos em `_CLAUDE/assets/` (`mo04_logo-sebrae.svg`…); textos de citação em `motions.itens[].dados`; bloco `assets`;
  `_CLAUDE/assets/folha_rNN.jpg` (folhas de contato); `_CLAUDE/creditos.md`; tela cheia de apoio em `Renders/apoio/`.
- **Próximo passo:** `/edit-motion-render`

Se `motion_mapa` não estiver `concluido`, pare e sugira terminá-la (salvo pedido avulso).

## Ofício
| Precisa de… | Quem resolve |
|---|---|
| Logo de marca/ferramenta, ícone | esta etapa (folha de contato) |
| **Texto de notícia/pesquisa citada** | esta etapa: achar a fonte real, transcrever o trecho, mostrar para aprovar |
| Vídeo/imagem de apoio da pessoa | esta etapa prepara; o render põe no card ou em tela cheia |
| Gráfico, forma, diagrama, card | o render, no código |
| Foto da pessoa, tela logada, gravação | a pessoa: só lembrar |
| Foto ou vídeo de banco | só com licença clara; senão, a pessoa manda |

### Notícias e pesquisas (o que mais entra)
- Com fonte no roteiro: abra a página e **transcreva** o trecho importante (curto). Sem fonte: pesquise a notícia ou pesquisa real que
  a fala cita (o mesmo dado, a mesma instituição) e **mostre as opções com o link** para a pessoa escolher. Nunca inventar nem "arredondar".
- No componente vai **só o texto transcrito e o domínio** (`sebrae.com.br`), sem print da matéria e sem a URL inteira.
- Grave em `motions.itens[n].dados`: `{"texto": "…", "grifo": ["7 em cada 10", "para quando se afastam"], "fonte": "sebrae.com.br",
  "url": "<link completo, só para registro>", "data": "10.NOV.2026"}`. A URL completa fica só no estado e no `creditos.md`.
- Citação longa: resuma com as palavras da fonte e diga que foi encurtada; trecho entre aspas só o que está na fonte.

### Logos e ícones
- Logo: kit/marca primeiro, depois SVG oficial da marca e Iconify (`logos`, `devicon`). Ícone: Iconify (Lucide, Phosphor, Tabler), SVG de
  uma cor que o render recolore. Pesquise as fontes e licenças atuais antes de escrever o script.
- **Mostrar:** uma folha de contato numerada por rodada (opções lado a lado sobre o fundo escuro da Eleva). Descarte antes o claramente
  errado (empresa-mãe no lugar do produto, logo antigo). Recomendação = opção 1. A pessoa responde por número ("a1 1, a3 2, a4 eu mando").
- Logo com fundo branco: tirar o fundo e manter a cor oficial sobre o vidro escuro (aprovado no 1º vídeo).

### Material de apoio
- **Card na lateral** (padrão): o render usa o arquivo de `Apoio/` direto (copiado para o `public/` do Remotion). Conferir só se abre
  e se o trecho escolhido (`de`/`ate` no item) existe.
- **Tela cheia** (B-roll): `apoio.py <pasta> tela-cheia moNN [--de 3.5] [--zoom 1.06]` gera o vídeo opaco 1920×1080 da duração do item
  (imagem: movimento lento) e registra no estado. O som do apoio não entra.

## Licenças
- Logos: marca oficial, sem redesenhar nem distorcer; sem a oficial, fica faltando, nunca um "parecido".
- Ícones: coleções abertas (MIT, ISC, Apache, CC BY). CC BY → crédito em `_CLAUDE/creditos.md` (para a descrição do vídeo).
- Citações: sempre com a fonte. Downloads ficam em `_CLAUDE/assets/baixados/` e nunca são executados.

## Perfil
`perfis/eleva/identidade.md` (fundo carvão e laranja, para a folha de contato mostrar como vai ficar).

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `apoio.py` | `<pasta> inventario` · `<pasta> tela-cheia moNN [--de s] [--zoom z]` | item precisa de `apoio: apNN` e lado "tela cheia" |
| `buscar_assets.py`, `folha_assets.py` | ainda não existem: escreva na primeira vez que precisar (Iconify/SVG oficial; folha numerada no fundo escuro), teste e anote aqui o uso | conferir a marca certa; registrar fonte e licença de cada arquivo |

## Passo a passo
1. Status. `assets` = `em_andamento`. Sem asset, citação ou apoio pendente: `nao_precisa` e seguir.
2. Citações a pesquisar → opções com link → a pessoa escolhe → gravar `dados`.
3. Logos e ícones → folha de contato → escolha → gravar.
4. Apoio: conferir os de card; preparar os de tela cheia.

## Resumo no chat
O que entrou (arquivo, fonte, licença), as citações com o texto e o domínio, o apoio preparado, o que ficou faltando e o que **a pessoa**
precisa mandar. O render põe um marcador visível no lugar do que faltar. Etapa `aguardando_aprovacao`.

## Revisão
Trocas por número. Preferências gerais ("sempre logo branco") → caderno.

## Aprovação
Marque `concluido` e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar o que a pessoa pôs em `Apoio/` ou `Referencias/`. Nunca inventar dado, citação ou fonte.
- Falar em português, de forma curta.
