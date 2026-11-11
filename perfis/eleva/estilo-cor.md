# Estilo de cor — Eleva

Origem: grade aprovado nos Reels Eleva e no 1º vídeo de YouTube (06/11/2026: intensidade **fraca** escolhida). Tendência, não regra,
exceto o bloco "Nunca".

## Como a cor entra (leve no disco)
- A etapa cor só gera a **LUT `.cube`** (kilobytes, em `kit/luts/`) e quadros de antes e depois para aprovar.
- A LUT é aplicada **na hora**, dentro de cada prévia e do render final. Nunca gerar cópia do bruto com cor
  (no teste de 06/11, uma cópia de 3 min ocupou 4,9 GB).
- A vinheta (escurecer as bordas) é espacial: não entra na LUT; vai em `cor.vinheta_angulo` (ex.: `PI/7`, leve) ou fica vazia.

## Look base
Contraste leve (pretos um pouco mais baixos, brancos protegidos), pele levemente quente, azul tirado das altas, saturação +12%:
```
curves=master='0/0 0.12/0.07 0.5/0.52 0.85/0.9 1/1':r='0/0 0.5/0.53 1/1':b='0/0.02 0.5/0.46 1/0.95',colorbalance=bs=0.03:rm=0.03:bm=-0.03:rh=0.03:bh=-0.03,hue=s=1.12
```
- O cenário do YouTube é luz do dia (madeira, parede clara, neon branco): conferir se os brancos aguentam a curva.

## Intensidades
- **Fraca:** ~50% do look base (padrão; `kit/luts/eleva_fraca_v01.cube`).
- **Média:** o look base inteiro (`eleva_media_v01.cube`).
- Forte: não oferecer.

## Limites
- Saturação: no máximo +12%. Pele natural e quente, nunca laranja. Preto da camiseta com detalhe; neon e parede sem estourar.
- Calls e podcasts: só correção (branco, exposição); o look só se a imagem for da câmera da Eleva.

## Nunca
- Violeta ou lavanda, look "vintage", filtro estilizado, troca de fundo. Nunca pintar os componentes (eles já nascem nas cores da marca).
