# Apresentação

`Eleva-Video-Edit-Skills.pdf`: 21 slides 1920×1080 escritos para quem nunca usou o projeto: o que é, os 4 tipos de vídeo,
mini dicionário, como baixar do GitHub e instalar (passo a passo), como começar um vídeo, o que cada fluxo faz
(/editar, /editcuts, /videomotion, /motion), como reaproveitar uma gravação nos 4 e como pedir ajustes.

Para editar: mude `fonte/build.js` (textos) ou `fonte/estilo.css`, rode `node build.js` com `react`, `react-dom` e `lucide-react` no `NODE_PATH` (ex.: `<base>/_ferramentas/remotion/node_modules`) e imprima o `fonte/index.html` em PDF no Chrome (o tamanho da página já é 1920×1080), ou:

```
chrome --headless=new --no-pdf-header-footer --virtual-time-budget=15000 --print-to-pdf=Eleva-Video-Edit-Skills.pdf fonte/index.html
```

A apresentação técnica antiga do vídeo aula (18 slides) ficou só como fonte em `fonte/build-youtube-aula.js`; a do Reels está em `reels/Eleva-Reels-Motion.pdf`.
