---
name: motion-render
description: "Anima no Remotion o Reels de motion vertical a partir do plano aprovado: fundo, legenda cinética, logo fixo, cenas com os componentes do kit (ou novos, nativos) e câmera virtual, sincronizado com a voz. Teste curto antes, depois por lote ou inteiro. Use em /motion-render, após a motion-mapa."
---

# motion-render

Entrega a imagem do vídeo, com a voz por baixo como guia. Trilha e efeitos entram na `motion-som`.

- **Lê:** blocos `cenas`, `voz`, `roteiro`; perfil `identidade.md`, `estilo-motion-vertical.md`; **`<base>\kit\reels\LEIAME.md`** e o código do kit (`<base>\_ferramentas\remotion-reels\src\vertical\`); ofício de motion `~/.claude/skills/fluxo-de-edicao/guias/oficio-motion.md` (se existir; primeira vez da sessão).
- **Escreve:** `<base>\_ferramentas\remotion-reels\src\videos\<projeto>\` (composição, `dados.json`, `eventos.json`); componentes novos em `<base>\_ferramentas\remotion-reels\src\vertical\mg\`; logo do vídeo em `<base>\_ferramentas\remotion-reels\public\<projeto>\` (copiado de `kit\marca\<perfil>\`); prévias em `_CLAUDE\previas\`; imagem final em `Renders\motion\<projeto>_imagem_vNN.mp4`; bloco `render`.
- **Próximo passo:** `/motion-camera`

Se `motion_mapa` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **Peças do kit** (`src\vertical\`): `Palco9x16`, `Fundo`, `MarcaFixa` (logo), `LegendaCinetica`, `CameraTrilha`, `Cena`, e o kit `mg\` (`kit.tsx`: `Centro`, `Vidro`, `Pilula`, `Barra`, `ap`, `recua`, `saida`, tokens). Reaproveite; não reescreva o que existe. As regras de cada uma estão em `src\vertical\mg\README.md` e no `kit\LEIAME.md`.
- **Radar e referências = inspiração:** nunca injetar HTML de fora (deixou tudo desalinhado, tremendo e quebrado no piloto). Refazer nativo.
- **Componente novo:** id `mg-<nome>`, **tamanho fixo** (até 820 de largura), entra por `<Centro>` no eixo x 540; textos e tempos por props; nada de medir o DOM no render; card justo ao conteúdo com respiro interno (barra presa embaixo com o padding inteiro).
- **Câmera:** monte a composição já com o mundo dos componentes dentro de `<CameraTrilha dados={camera} total={TOTAL}>` e um `camera.json` só com a deriva (`{"deriva": {"de": 1, "para": 1.03}, "movimentos": []}`). Legenda, logo e fundo ficam fora. Os movimentos (zoom, punch, deslize, chicote, atravessa) são desenhados na `motion-camera`, depois dos componentes aprovados; aqui, só as animações internas de cada componente.
- **Dados por props:** `mg_dados.py` gera `dados.json` do estado (frases, palavras→frames, cenas, batidas, grafia).
- **Tempo:** frame = `round(s × 30)`; batida ~2 f antes da palavra.
- **Movimento:** entrada `ap` (20 f de movimento + 12 f de foco, desfoque 10→0); cascata 3–5 f; troca `saida` (desfoque 0→14 px + fade em 14 f, começando 8 f antes do fim, a próxima nasce do desfoque); desfoque estratégico só onde o foco muda (`recua`). Nada de corte seco, quique forte, pulsação contínua, zoom sobre texto ou tremor.
- **Legenda:** cada palavra surge **já na posição final** (linha centrada desde o início), com fade e desfoque suave; nada de subir de baixo nem empurrar as outras. Palavra-chave em laranja.
- **Fundo:** brilho quente da base (laranja amarronzado, vinho nas laterais, topo escuro), movimento lento; começa com degradê presente (~60%) e cresce aos poucos até o fim, sem salto no fecho.
- **Eventos para o som:** anote em `eventos.json` cada entrada, saída, batida, deslize e microinteração (frame, tipo, material, força).
- **Teste curto primeiro:** gancho (c01–c02) em 540×960 com a voz; a pessoa aprova antes do resto.
- **Conferir:** 1080×1920, 30 fps, frames = voz + fecho; 3 quadros (gancho, meio, fecho) antes de mostrar.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_dados.py` | Gera `dados.json` a partir do estado. | Grafia vem do roteiro, não da pronúncia; frames inteiros. |
| `<S>\mg_render.py` | Registra a composição no `Root.tsx`, renderiza (`--previa` 540×960, `--de/--ate`, `--final`), versão nova sempre, em segundo plano; confere e registra no estado. | Nunca sobrescrever; não remover composições de outros vídeos; a voz é só guia. |

## Passo a passo
1. Status; alerta se cenas ou voz mudaram depois do último render.
2. `mg_dados.py`; montar a composição cena por cena, reaproveitando o kit.
3. Teste do gancho → aprovação. **Ponto salvo** (anotar o que falta; oferecer `/clear` + `/motion`).
4. Restante por lote ou inteiro; prévia → revisão → final 1080×1920.

## Revisão
Por id e tempo ("c04 mais lento", "em 0:12 a legenda atrasou"). Feedback geral ("básico", "sem vida") pede refazer a cena com nova direção, não retocar. `motion_render` = `aguardando_aprovacao` enquanto houver revisão.

## Aprovação
`motion_render` = `concluido`. Diga quantos aprendizados ficaram anotados e, em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
