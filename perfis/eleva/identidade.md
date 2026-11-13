# Identidade visual — Grupo Eleva (YouTube 16:9, formato aula)

Fonte da verdade: o projeto **Radar Eleva**. A cópia que vale para este fluxo está em
`_sistema/referencias/fixas/radar-youtube/` (`README.md`, `animacoes.ts`, `styles-radar.css`, componentes de referência)
e nas 9 imagens de `_sistema/referencias/fixas/imagens/`. Tudo isso é **inspiração**: o componente é refeito nativo
no Remotion (`@base/…`), nunca importado como está (importar direto do Radar quebra: desalinha, treme e perde o vidro).

## Tokens
- Fundo carvão, texto branco, **laranja predominante** `--brand-coral #e77c20`; `--brand-rose #c35d25`.
- Rosa e vinho só em pontos de destaque: `--brand-platform-pink #cf496b`, `--brand-wine #b9254e`.
- Degradês: `--gradient-platform` (destaques, grifo, faixa lateral) e `--gradient-platform-button` (botões). **Botões nunca amarelos.**
- Fontes: Unbounded (títulos) e Manrope (texto).
- Vidro: fundo `oklch(0.14 0 0 / 55%)`, borda `oklch(1 0 0 / 12%)`, sombra suave. O desfoque do fundo (o `blur(24px)` do Radar)
  é feito na montagem, com o alfa do componente.

## Fixos do formato
- **Logo** do Grupo Eleva no canto superior direito, o vídeo todo (`kit/marca/eleva/`, versão clara para fundo escuro).
- **Rodapé com o nome** (opcional): só quando há uma pessoa só falando. Padrão: "Drebes Jr. · Fundador do Grupo Eleva",
  nos primeiros segundos e ao voltar de um trecho longo. Com mais de uma pessoa (podcast, call): sem rodapé.
- Selo "ao vivo", contador de participantes, barra de controles de call e botão de inscrever-se **não** são fixos:
  apareceram nas referências só como repertório. Entram como componente pontual, se o plano pedir.

## Marca
- Instagram **@eleva_grupo**; site **elevamentoria.com.br** (`kit/marca/eleva/marca.json`).
- Termos: evitar "tribo" e "família" para falar de time; preferir companheirismo.

## Nunca
- Cobrir o rosto (faixa central ~x 620–1300, y 0–700 em 1920×1080; conferir num quadro do bruto, porque ele se inclina).
- Mais de 3 componentes de conteúdo ao mesmo tempo.
- Deixar texto ou número de exemplo no vídeo final (tudo vem por props, com dado real).
- Trocar o fundo, recortar a pessoa ou aplicar efeito estilizado na imagem dela.

## Reels (fluxos /motion e /videomotion) — aprovado no piloto de 10/11/2026
- **No Reels, o Radar é inspiração, nunca peça pronta.** Os componentes são refeitos nativos no Remotion (kit `mg-*`, `<base>\kit\reels\`). Injetar o HTML do Radar deixou tudo desalinhado, tremendo e quebrado. (No YouTube vale o mesmo: referência é inspiração.)
- **CTA padrão:** seguir o Instagram **@eleva_grupo**; o site **elevamentoria.com.br** aparece só na tela. Quadro final = `mg-cta` do kit.
- **Logo:** `kit\marca\eleva\` (claro para fundo escuro). No motion narrado fica fixo no topo até o fecho; no videomotion não aparece durante o vídeo.
- **Termos:** evitar "tribo" e "família" para falar de time; preferir companheirismo.
- **Tom do roteiro:** didático, explicando com exemplo; nada de listas longas nem contagens.
