# Peças do formato (`@base/…`)

Versionadas no repositório (`_sistema/remotion-base/src/base/`). O projeto de render (`<base>/_ferramentas/remotion`) importa daqui
pelo alias `@base`, e os componentes aprovados do kit pelo alias `@kit` (`<base>/kit/componentes/<id>/`).

| arquivo | exporta | para quê |
|---|---|---|
| `Palco.tsx` | `Palco`, `Em` | palco 1920×1080 transparente; posicionar por coordenada |
| `Vidro.tsx` | `Vidro`, `Kicker` | cartão de vidro Eleva (sem `backdrop-filter`) e kicker com ponto |
| `Grifo.tsx` | `Grifo` | grifo que varre a palavra-chave no frame em que é dita |
| `anim.tsx` | `EASE_IN`, `EASE_OUT`, `EASE_INOUT`, `prog`, `saida`, `Entra`, `cascata`, `conta`, `pulso`, `r2` | curvas e entradas do Radar |
| `fixos.tsx` | `Fixos`, `LogoCanto`, `RodapeNome`, `fixosMetadata` | logo e rodapé (composição `fixos`) |
| `tipos.ts` | `CompDef`, `PropsItem`, `PALCO` | tipos e medidas do palco |
| `fontes.ts` | — | carrega Manrope e Unbounded |

## Regras (valem para todo componente)
1. Tamanho fixo, posição por coordenada (`Em`), nada de medir o DOM no render. Margens: 56 px nas laterais, 48 px no topo e na base.
   Zona do rosto (x 620–1300, y 0–700) livre.
2. Fundo do componente = `Vidro` (translúcido): o alfa vira a máscara do desfoque feito na montagem. Nada de fundo opaco do quadro.
3. Animação só por frame (`useCurrentFrame`); valores de transformação e blur arredondados (`r2`) para não tremer.
4. Textos, números, fontes e tempos (`b`) sempre por props. Nenhum texto de exemplo.
5. Mudar uma peça daqui é mudar o formato inteiro: só com o "sim" da pessoa, e conferir que os vídeos antigos ainda renderizam.
