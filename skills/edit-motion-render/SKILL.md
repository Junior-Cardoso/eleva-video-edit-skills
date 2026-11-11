---
name: edit-motion-render
description: "Constrói do zero no Remotion (16:9, fundo transparente) cada componente aprovado no plano — citações com grifo e fonte, gráficos, apoio em card, tema do bloco, CTA — reaproveitando o kit e inspirado nas referências fixas, mais o logo e o rodapé; renderiza e mostra prévia e quadros no chat, trecho por trecho ('até 5:00', 'o gancho'). Use em /edit-motion-render, após a edit-assets."
---

# edit-motion-render

Anima cada componente aprovado e renderiza, **trecho por trecho**, firmando um antes de passar ao próximo. É a etapa mais longa.

- **Lê:** `motions`, `fixos`, `assets`, `apoio` do estado; `_CLAUDE/motion/plano.md`; `<base>/kit/LEIAME.md` e o código do kit que for
  reaproveitar; `_sistema/referencias/fixas/` (as imagens e o trecho do `animacoes.ts`/`componentes*.tsx` do tipo que está fazendo);
  `~/.claude/skills/editar/oficio-motion.md`; o perfil; a skill `remotion-best-practices`, se estiver instalada.
- **Escreve:** código em `<base>/_ferramentas/remotion/src/videos/<projeto>/` (`index.tsx` + um arquivo por componente);
  `eventos.json` e `marcadores.json` nessa pasta; renders em `Renders/motion/moNN_vNN.mov` e `fixos_vNN.mov`;
  `motions.itens[].render` e `fixos.render` no estado; prévias e quadros em `_CLAUDE/previas/`.
- **Próximo passo:** `/edit-camera`

Se `assets` não estiver `concluido` ou `nao_precisa`, pare e sugira terminá-la.

## Como nasce cada componente
1. **Kit primeiro:** se há um `kit-…` que serve, importe de `@kit/<id>/<Arquivo>` e passe os dados reais por props.
2. **Senão, inspirado nas referências fixas:** olhe a imagem e o componente do Radar daquele tipo (`referencias/fixas/radar-youtube/`:
   tamanhos, hierarquia, espaçamentos; `animacoes.ts`: entrada, saída, internos, duração) e **escreva um componente novo, do zero**,
   com as peças `@base/…`. Nunca importe nem cole o arquivo do Radar inteiro: reaproveite só o raciocínio e trechos pequenos.
3. **Componente novo** = função com props (textos, números, fonte, tempos `b`), tamanho fixo, nome claro (`CitacaoPesquisa`,
   `GraficoBarras`…). Pensando em virar asset: genérico, sem texto de exemplo, sem depender de arquivo do vídeo.

## Peças do formato (`@base/…`, em `_sistema/remotion-base/src/base/`)
| peça | para quê |
|---|---|
| `Palco`, `Em` | palco 1920×1080 **transparente**; `Em x y` posiciona sem medir o DOM; `fundo` só em still de conferência |
| `Vidro`, `Kicker` | cartão de vidro (sem `backdrop-filter`: o desfoque é feito na montagem), faixa em degradê; kicker com ponto |
| `Grifo` | degradê que varre a palavra-chave no frame `em` (a palavra sendo dita) |
| `anim` | `EASE_IN/OUT` do Radar, `Entra` (fade + 40 px + blur 8→0), `saida`, `cascata`, `conta`, `pulso`, `r2` |
| `fixos` | `LogoCanto`, `RodapeNome`, composição `fixos` |
| `tipos` | `CompDef`, `PropsItem` (`dur`, `b`), `PALCO` (margens, zona do rosto) |
Exemplo completo de um vídeo: `src/videos/_exemplo/index.tsx` (uma citação com grifo e fonte).

## Ciclo (por trecho)
1. **Por item do trecho:** tipo, origem (kit/ref/novo), dados (props), lado, batidas, intenção da câmera.
2. **Tempo:** frame 0 da composição = início do item na sequência. `b[i] = round((t_batida − ini) × 30)` (o `render_motion.py` calcula).
   O componente entra **~0,3 s antes** da palavra-chave; o grifo na palavra.
3. **Construir:** composição `v<AAAAMMDD>-moNN` no `index.tsx` do vídeo (exporta `composicoes`). Regras:
   - Palco 1920×1080 transparente, só o componente. Margens de 56 px nas laterais e 48 px no topo e na base. **Zona do rosto** x 620–1300,
     y 0–700 nunca coberta (conferir num quadro do bruto: ele se inclina).
   - **Fundo do componente sempre o vidro translúcido** (`Vidro`), nunca um retângulo opaco do quadro inteiro: o alfa vira a máscara do
     desfoque na montagem. Componente sem vidro (só texto solto): `"vidro": false` no item.
   - No máximo 3 componentes de conteúdo ao mesmo tempo.
   - **Animação só por frame** (`useCurrentFrame`): CSS animation, `transition`, `animate-pulse` não aparecem no render.
   - **Nunca texto ou número de exemplo:** tudo vem de `motions.itens[].dados`/`props`. Asset faltando: marcador visível no lugar.
   - **Apoio em card:** `OffthreadVideo`/`Img` de `staticFile("<projeto>/<arquivo de Apoio>")` (o `render_motion.py` sincroniza o `public/`),
     com `startFrom` do trecho escolhido, sem som (`muted`), Ken Burns leve na imagem.
   - **Tema do bloco / tema do vídeo:** o tema direto, sem "Neste bloco" / "Neste vídeo você vai ver".
   - **Eventos para o som:** em `eventos.json`, por item, cada batida `{"f" ou "b": índice, "tipo": "entrada"|"cresce"|"conta"|"impacto"|"saida"}`.
   - Movimento sóbrio (README do Radar). Algo vivo dentro do componente; ele **se completa** em vez de trocar.
4. **Conferir antes do render:** `render_motion.py <pasta> moNN --still <frame>` nos momentos-chave (entrada, ápice, saída) e
   `previa.py <pasta> --so-quadros --quadros <t> --sobre _CLAUDE/motion/stills/moNN_f<frame>.png` para ver sobre o vídeo. Olhe: alinhamento,
   rosto livre, fonte carregada (Manrope/Unbounded), grifo no lugar, nada de exemplo.
5. **Renderizar** (segundo plano, fila): `render_motion.py <pasta> mo04,mo05,…` → ProRes 4444 com alfa (`--gl=angle` sozinho se falhar).
6. **Conferir e registrar:** `conferir_render.py <pasta> Renders/motion/moNN_vNN.mov --registrar --quadros _CLAUDE/motion/quadros`
   (recusa resolução, fps, quadros ou alfa errados).
7. **Fixos** (uma vez, e de novo se o corte mudar): `render_motion.py <pasta> fixos` → `conferir_render.py … fixos_vNN.mov --registrar`.
8. **Prévia do trecho:** `previa.py <pasta> --etapa motion --de <ini> --ate <fim> --quadros <2–4 tempos>`. Envie a prévia e os quadros no
   chat. A pessoa aprova o trecho ou pede ajuste por id; só então o próximo trecho.

**Primeira vez de todas:** antes do lote, um componente de teste (a citação do gancho, de preferência) renderizado e mostrado ao lado da
referência; só com o "sim" o resto segue.

## Por trecho
A pessoa escolhe ("até 5:00", "mo08 a mo15", "o gancho", "o resto"). Construa só os itens que **começam** no trecho. Cada trecho lê os
anteriores para não repetir a mesma entrada, o mesmo lado e o mesmo tipo em sequência.

## Perfil
`perfis/eleva/identidade.md`, `estilo-aula.md`; o `README.md` e o `animacoes.ts` em `referencias/fixas/radar-youtube/`; `estilo-camera.md`.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `render_motion.py` | `<pasta> <ids\|todos\|fixos> [--still N] [--so-props]` · `<pasta> --registrar` | regrava `registro.ts` e sincroniza `public/`; versão nova a cada render |
| `conferir_render.py` | `<pasta> <arquivo.mov> [--registrar] [--quadros <pasta>]` | recusa o que não bate; lê `eventos.json` e `marcadores.json` |
| `previa.py` | `<pasta> --etapa motion --de --ate --quadros …` · `--so-quadros --sobre <png>` | baixa qualidade, rápida; mostra os ids |

Remotion: `<base>/_ferramentas/remotion` (versão no `package.json`). Licença gratuita para pessoa física e empresas pequenas; acima de
3 pessoas, licença de empresa — lembrar uma vez.

## Resumo no chat
Itens renderizados no trecho (id, tipo, origem, versão), o que ficou diferente do plano e por quê, assets faltando, a prévia e os quadros.
Etapa `aguardando_aprovacao` (ou o trecho).

## Revisão
- Por número: "mo04 mais lento", "mo07 tira", "grifo no mo03 entra antes". Ajuste só os citados, versão nova, prévia só daquele ponto.
- **Feedback geral** ("básico", "sem vida", "amador") pede **refazer**, não retocar: reler o ofício e a referência, dizer numa frase a nova
  direção de cada item e construir de novo.
- Se a pessoa mexeu direto no código, preserve o que ela mudou.

## Aprovação
Marque `concluido`. Anote no caderno os componentes que ficaram muito bons (candidatos ao kit, promovidos na etapa final). Diga quantos
aprendizados ficaram anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca alterar `_sistema/remotion-base` nem o kit sem o "sim" da pessoa (o kit só cresce na etapa final).
- Nunca mover, renomear ou apagar arquivos da pessoa. Falar em português, de forma curta.
