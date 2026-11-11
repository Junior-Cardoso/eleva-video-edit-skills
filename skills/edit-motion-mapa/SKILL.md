---
name: edit-motion-mapa
description: "Planeja os componentes animados do vídeo longo (formato aula, 2–3 por minuto, só nos momentos importantes): citações de notícia e pesquisa com grifo e fonte, gráficos, citações, imagens e vídeos de apoio da pessoa, tema da abertura e de cada bloco, CTA; onde entra cada um, com que dado, de que lado, e a intenção da câmera em volta. Procura primeiro no kit, depois nas referências fixas. Não anima nada; aprova no chat. Use em /edit-motion-mapa, após a edit-cortes."
---

# edit-motion-mapa

A etapa que mais decide a qualidade do vídeo. Planeja onde entra cada componente, o que mostra e como, e a intenção da câmera.
**Não anima nada**: propõe no chat, ajusta com a pessoa e grava o plano. Aqui mudar é barato; depois do render, custa uma rodada.

- **Lê:** `cortes`, `notas_edicao`, `apoio`, `inicio` do estado; `_CLAUDE/motion/fala_sequencia.md`; `_CLAUDE/briefing.md`;
  `<base>/kit/LEIAME.md`; `_sistema/referencias/fixas/LEIAME.md` (e só as imagens e trechos do `animacoes.ts` que precisar);
  `Referencias/` do vídeo; `~/.claude/skills/editar/oficio-motion.md`; o perfil (abaixo).
- **Escreve:** bloco `motions` (itens `mo01`… com status) e `camera.intencoes`; bloco `fixos` (logo e rodapé);
  `_CLAUDE/motion/plano.md` (legível).
- **Próximo passo:** `/edit-assets` (ou `/edit-motion-render`, se nada faltar)

Se `cortes` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **O conteúdo decide o componente.** Para cada ideia, o tipo que explica melhor *aquela* ideia, com os dados reais dela.
  Nada de usar o mesmo card para tudo. Variar entradas e lados ao longo do vídeo.
- **Densidade do perfil: 2–3 por minuto** (vídeo de 12 min ≈ 24–36 componentes), só onde dá ênfase real. Cada item com uma linha de
  "por quê". Respiros limpos entre blocos. Uma coisa protagonista por vez; no máximo 3 componentes de conteúdo ao mesmo tempo.
- **Onde procurar (nesta ordem):** 1) kit (`kit-…` aprovado: reaproveitar com outros dados por props) → 2) referências fixas
  (as 9 imagens + o manifesto `animacoes.ts`) → 3) referências do vídeo. Diga no plano de onde vem cada item (`kit-citacao` /
  `ref: 07 barras` / `novo`). Referência é inspiração: o render cria do zero.
- **Dados reais sempre.** Cada item já leva o que vai mostrar. Dado que a pessoa precisa confirmar vira pendência.

### Tipos que mais entram (perfil `estilo-aula.md`)
1. **Citação de notícia/pesquisa:** texto importante **transcrito** (curto, 1–3 linhas), palavras-chave do grifo (as que ele fala), data
   e **fonte só com o domínio** (`sebrae.com.br`). Sem fonte no roteiro: marque `pesquisar` — a `edit-assets` procura a matéria real,
   transcreve o trecho e mostra para aprovar. Nunca inventar número, citação ou fonte.
2. **Gráfico** (barras, linha, rosca, funil, ranking, medidor, KPIs): os números, a unidade, a fonte.
3. **Citação** (frase-chave dita ou de alguém): o texto e o autor.
4. **Apoio** (`ap01`… do estado): o que mostra e onde entra. Padrão: **card de vidro na lateral** (o vídeo/imagem dentro do card,
   com legenda curta); **tela cheia** (B-roll) quando a ideia pede o quadro todo (a voz continua por baixo). Pergunte de novo, no plano,
   se há algum material de apoio que ainda não veio.
5. **Tema do bloco** em cada virada de capítulo: o tema direto ("Como sair do operacional"), nunca "Neste bloco".
6. **Tema do vídeo** na abertura, logo depois do gancho e da vinheta: o tema direto, nunca "Neste vídeo você vai ver".
7. **CTA** no fim (próximo passo, diagnóstico), quando a fala pedir — o "seguir" já está no encerramento.

### Trechos
- Proponha: fim do gancho, começo da aula (depois da vinheta), **blocos** (mudanças de assunto) e começo do fechamento. Confirme numa
  mensagem curta, já com a proposta ("Gancho até 0:28, aula de 0:33, blocos em 3:10, 6:40, 9:55, fechamento em 12:05. Confere?").
- Planeje **o gancho primeiro e com mais detalhe**, quase frase a frase (storyboard abaixo). O corpo, em lista, por bloco.

### Storyboard (obrigatório no gancho, opcional no corpo)
| Campo | O que descreve |
|---|---|
| conceito | a ideia visual numa frase, amarrada ao que está sendo falado |
| componente | tipo + origem (kit / ref / novo) |
| dados | texto, números, fonte, já com os valores reais |
| lado | esquerda, direita ou rodapé, fora da zona do rosto (x 620–1300, y 0–700), dentro das margens (56 px; 48 px topo e base) |
| batidas | palavras-gatilho com tempo (entrada ~0,3 s antes; grifo na palavra; número contando); viram pontos de som |
| vida | o movimento secundário dentro do componente |
| completa | o que ele ganha depois (segunda barra, seta) em vez de trocar |
| saída | corte seco no corte do vídeo, ou fade curto |

### Duração e sincronia
- O componente dura o trecho que ilustra: mínimo ~2 s, típico 4–8 s (citação 6–10 s pelo tempo de leitura). Acima de ~12 s, ele se completa.
- Com texto: termina ~1–1,5 s depois da última palavra, salvo corte ou outro componente.
- **Borda no corte:** começando ou terminando junto com um corte, use o **tempo exato do corte** (`fala_sequencia.md`), não o da palavra.
- Nada sobre a abertura nem sobre o encerramento (a montagem nem desenha componente em cima deles). No gancho, só o essencial.
- **CTA:** o encerramento da marca já faz o "seguir @eleva_grupo". Componente de CTA só para outra chamada (diagnóstico, link),
  antes do encerramento.

### Fixos (uma vez por vídeo)
Logo no canto superior direito o vídeo todo (pode entrar depois da vinheta: `logo_de_s`). Rodapé com o nome (do `inicio`): só com uma
pessoa; janelas típicas: os primeiros 6–8 s da aula e ~5 s ao voltar de um bloco longo, fora de onde há componente no rodapé.
Grave: `estado.py <pasta> --set fixos '{"logo": true, "logo_de_s": 12.4, "rodape": {"nome": "Drebes Jr.", "cargo": "Fundador do Grupo
Eleva", "iniciais": "DJ", "janelas_s": [[12.4, 19.0], [190.0, 195.0]]}}'`.

### Câmera em volta (intenção em palavras)
Por item: **antes** ("abre para o plano aberto"), **durante** ("aberto, parado"), **depois** ("volta ao fechado no próximo corte").
Batidas fora dos componentes ("punch em 'nunca'"). Sob tela cheia a câmera não aparece.

## Perfil
`perfis/eleva/estilo-aula.md` (densidade, tipos, estrutura), `identidade.md` (tokens, fixos, o que nunca fazer), `estilo-camera.md`.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `fala_sequencia.py` | `<pasta>` (já gerado nos cortes; refazer se o corte mudou) | marca GANCHO e VINHETA; tempos exatos de corte |
| `plano_motion.py` | grava/atualiza `motions` e `camera.intencoes` a partir do plano aprovado (veja o uso no topo do script) | preservar status do que já foi aprovado; avisar item que atravessa corte |

Cada item do plano leva: `id`, `ini`/`fim` (s da sequência), `lado`, `componente`, `origem`, `dados`, `batidas` [{t, palavra, acao}],
`apoio` (apNN, se for apoio), `camera`, `assets` (o que falta buscar). `props` (textos e números) entram aqui ou no render.

## Passo a passo
1. Status. `motion_mapa` = `em_andamento`.
2. Ler `fala_sequencia.md`, o briefing, o kit e as referências fixas (o índice).
3. Propor os trechos e confirmar. Perguntar se falta algum material de apoio.
4. Gancho: storyboard → mostrar → ajustar. Corpo e fechamento: lista por bloco (vídeo longo: aprovar por bloco).
5. Fixos. Gravar com `plano_motion.py`. Gerar `plano.md`.

## Resumo no chat
Primeiro uma linha dos fixos. Depois o plano numerado, uma linha por item:
`mo04 · 02:13–02:20 · esquerda · citação (kit-citacao): "7 em cada 10 donos…" grifo "7 em cada 10", "para quando se afastam" · fonte sebrae.com.br (confirmar) · câmera: aberto`.
Depois: contagem por minuto, itens a pesquisar e assets necessários. Etapa `aguardando_aprovacao`.

## Revisão
Aprovar, ajustar ou riscar por número ("mo04 troca para gráfico", "risca mo07"). Regravar preservando o status do que já foi aprovado.
Preferências gerais → caderno.

## Aprovação
Marque `concluido` (o plano trava). Diga quantos aprendizados ficaram anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos da pessoa. Nunca inventar dado, citação ou fonte.
- Falar em português, de forma curta.
