# Estilo — Reels motion graphics vertical (9:16) — Eleva

Consolidado no piloto `2026-11-10_Atrair-e-reter-pessoas` (10/11/2026), a partir da referência inicial (`Recording 2026-11-10 140408.mp4`) e das revisões da pessoa. Vale para o `/motion` e para a parte animada do `/videomotion`. Cores e fontes: `identidade.md`. Código: kit `<base>\kit\reels\` + `<base>\_ferramentas\remotion-reels\src\vertical\`. (Versão anterior guardada no `_lixo` do piloto.)

## Quadro (1080×1920) — motion narrado
- **Logo** da Eleva fixo, centralizado no topo (y ~190), o vídeo inteiro; sai só no fecho, quando entra o quadro de seguir.
- **Legenda cinética** a partir de y ~330, até ~y 540 (4 linhas: até ~610).
- **Ilustração**: uma por vez, numa faixa própria **y 610–1500**, centrada no **eixo do quadro x 540** (não no centro da área útil).
- Nada encosta na legenda nem na interface do Instagram (base e direita). Componente mais perto da legenda do que da base.

## Legenda
- Palavra por palavra, no tempo da voz. Cada palavra **surge já na posição final** (linha centrada desde o início), só com fade e desfoque suave. Nada de subir de baixo nem de empurrar as outras.
- Branco, palavra-chave em laranja `--brand-coral`.

## Componentes
- Refeitos nativos no Remotion com id `mg-…`; o Radar e as referências são só inspiração.
- **Tamanho fixo** (até 820 de largura), entra por `<Centro>`; nada de medir o DOM no render.
- **Card justo ao conteúdo**, sem espaço sobrando; **respiro interno**: barras e rodapés nunca colados na borda de baixo (presos embaixo com o padding inteiro).
- Pode criar componentes novos a partir do contexto do vídeo, sempre com id novo.

## Movimento — fluidez acima de tudo
- Entrada: movimento ~20 f (cubic out) + foco ~12 f (desfoque 10→0). Cascata 3–5 f.
- Troca de cena: **desfoque cruzado** — quem sai desfoca (0→14 px) e some em ~14 f; quem entra nasce do desfoque, sobrepostos.
- **Desfoque estratégico** só onde o foco muda: quem perde protagonismo recua um pouco (desfoque leve + esmaece) e volta quando faz sentido.
- Nada de corte seco, quique forte, pulsação contínua, zoom lento sobre texto (treme) ou tremor. Movimentos de câmera: seção abaixo.
- Batida ~2 f antes da palavra.

## Câmera (etapa `motion-camera`)
- A câmera move só o mundo dos componentes; legenda, logo e fundo ficam parados.
- Como na referência inicial: deslize lateral entre itens de uma fileira (vizinhos desfocados nas bordas), punch no número que chega, aproximação suave no card quando entra o selo, câmera acompanhando a lupa, recuo que revela e desce até o que está embaixo, troca de cena com desfoque de movimento, card saindo pelo lado.
- Vocabulário e regras: `kit\LEIAME.md` (seção Câmera). Fluida: um movimento emenda no outro; deriva lenta por baixo.

## Fundo
- **Cores vivas por padrão** (11/11/2026): laranja e vinho do brilho mais vivos e menos opacos, sem exagero (`Fundo` com `vivo = 1`); componentes com degradês e bordas um pouco mais vivos.
- Brilho quente forte saindo da base no centro (laranja amarronzado), vinho nas laterais, topo escuro; movimento fluido e lento o vídeo todo.
- **Começa com degradê presente (~60%)** — nunca escuro demais — e cresce aos poucos até o fim, sem salto no fecho.

## Ritmo e roteiro
- Uma cena por frase (~2–4s); 40–55s ≈ 10–13 ideias. Didático: aprofundar uma ideia vale mais que listar.

## Fecho
- Quadro de seguir (`mg-cta`): logo, @eleva_grupo, pílulas de tema, botão "+ Seguir" com cursor e clique (vira "Seguindo"), site. ~2–3s depois da última palavra.
