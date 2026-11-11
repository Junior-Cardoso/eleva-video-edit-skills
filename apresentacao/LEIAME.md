# Apresentação

`Eleva-YouTube-Aula.pdf`: 18 slides 1920×1080 (tutorial de instalação, pasta base, as 10 etapas, decupagem, estrutura, componentes, kit, render, som, limpeza).

Para editar: mude `fonte/build.js` (textos) ou `fonte/estilo.css`, rode `node build.js` com `react`, `react-dom` e `lucide-react` no `NODE_PATH` (ex.: `<base>/_ferramentas/remotion/node_modules`) e imprima o `fonte/index.html` em PDF no Chrome (o tamanho da página já é 1920×1080), ou:

```
chrome --headless=new --no-pdf-header-footer --virtual-time-budget=15000 --print-to-pdf=Eleva-YouTube-Aula.pdf fonte/index.html
```
